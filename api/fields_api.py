from typing import Any, Iterable

from ..models.fields import ChoiceValue
from ..rest_client import RestClient
from ..utils import pages, clamp


class FieldService:
	"""REST operations for tracker & item fields."""

	def __init__(self, client: RestClient):
		self._client = client

	# ------------------------------------------------------------------
	# Tracker field definitions
	# ------------------------------------------------------------------

	def get_definition(self, tracker_id: int, field_id: int) -> dict[str, Any]:
		return self._client.get(
			f"trackers/{tracker_id}/fields/{field_id}"
		)

	# ------------------------------------------------------------------
	# Item field updates
	# ------------------------------------------------------------------

	def update_simple_field(
		self,
		item_id: int,
		field_id: int,
		field_type: str,
		value: Any,
	):
		self._client.put(
			f"items/{item_id}/fields?quietMode=true",
			json_={
				"fieldValues": [{
					"fieldId": field_id,
					"type": field_type,
					"value": value,
				}]
			},
		)

	def update_choice_field(
		self,
		item_id: int,
		field_id: int,
		values: Iterable[ChoiceValue],
	):
		self._client.put(
			f"items/{item_id}",
			json_={
				"fieldValues": [{
					"fieldId": field_id,
					"type": "ChoiceFieldValue",
					"values": [
						{"id": v.id, "type": "ChoiceOptionReference"}
						for v in values
					],
				}]
			},
		)

	# ------------------------------------------------------------------
	# Choice options (typed)
	# ------------------------------------------------------------------

	def get_choice_options(
		self,
		item_id: int,
		field_id: int,
	) -> list[ChoiceValue]:
		page = 1
		page_size = 500
		options: list[ChoiceValue] = []

		resp = self._client.get(
			f"items/{item_id}/fields/{field_id}/options",
			params={"page": page, "pageSize": page_size},
		)

		total_pages = pages(resp["total"], page_size)
		options.extend(ChoiceValue(**o) for o in resp["references"])

		while page < total_pages:
			page += 1
			resp = self._client.get(
				f"items/{item_id}/fields/{field_id}/options",
				params={"page": page, "pageSize": page_size},
			)
			options.extend(ChoiceValue(**o) for o in resp["references"])

		return options

	# ------------------------------------------------------------------
	# Choice options (raw / backward compatible)
	# ------------------------------------------------------------------

	def get_item_field_options(
		self,
		item_id: int,
		field_id: int,
		page: int = 0,
		page_size: int = 500,
	) -> list[dict[str, Any]]:
		"""
		Equivalent to old get_itembody_options().

		GET items/{itemId}/fields/{fieldId}/options
		"""
		fetch_all = page == 0
		if fetch_all:
			page = 1

		page_size = clamp(page_size, 1, 500)
		params = {"page": page, "pageSize": page_size}

		options: list[dict[str, Any]] = []

		result = self._client.get(
			f"items/{item_id}/fields/{field_id}/options",
			params=params,
		)

		options.extend(result.get("references", []))

		if fetch_all:
			total_pages = pages(result.get("total", len(options)), page_size)
			while params["page"] < total_pages:
				params["page"] += 1
				result = self._client.get(
					f"items/{item_id}/fields/{field_id}/options",
					params=params,
				)
				options.extend(result.get("references", []))

		return options
