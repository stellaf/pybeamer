from typing import Any
from loguru import logger

from ..models.tracker_item import TrackerItem
from ..rest_client import RestClient
from ..utils import clamp, pages


class TrackerItemService:
	"""Service layer for TrackerItem REST operations."""

	def __init__(self, client: RestClient):
		self._client = client

	# ------------------------------------------------------------------
	# Fetching
	# ------------------------------------------------------------------

	def get(self, item_id: int) -> TrackerItem:
		"""Equivalent to old get_tracker_item()."""
		return TrackerItem(
			**self._client.get(f"items/{item_id}"),
			client=self._client,
		)

	def list_by_tracker(
		self,
		tracker_id: int,
		page: int = 0,
		page_size: int = 500,
	) -> list[TrackerItem]:
		"""Equivalent to old get_tracker_items()."""
		fetch_all = page == 0
		if fetch_all:
			page = 1

		page_size = clamp(page_size, 1, 500)
		params = {"page": page, "pageSize": page_size}

		items: list[TrackerItem] = []
		data = self._client.get(
			f"trackers/{tracker_id}/items",
			params=params,
		)

		items.extend(
			TrackerItem(**i, client=self._client)
			for i in data.get("itemRefs", [])
		)

		if fetch_all:
			total_pages = pages(data["total"], page_size)
			while params["page"] < total_pages:
				params["page"] += 1
				data = self._client.get(
					f"trackers/{tracker_id}/items",
					params=params,
				)
				items.extend(
					TrackerItem(**i, client=self._client)
					for i in data.get("itemRefs", [])
				)

		return items

	# ------------------------------------------------------------------
	# Update
	# ------------------------------------------------------------------

	def update(
		self,
		item_id: int,
		payload: dict[str, Any],
	) -> TrackerItem:
		"""
		Equivalent to old update_tracker_item().

		- PUT /items/{id}/fields if payload contains fieldValues
		- PUT /items/{id} otherwise
		"""
		if "fieldValues" in payload:
			self._client.put(
				f"items/{item_id}/fields",
				json_=payload,
			)
		else:
			self._client.put(
				f"items/{item_id}",
				json_=payload,
			)

		return self.get(item_id)

	# ------------------------------------------------------------------
	# Search
	# ------------------------------------------------------------------

	def search(
		self,
		search_body: dict[str, Any],
	) -> list[TrackerItem]:
		"""Equivalent to old search_items()."""
		try:
			resp: dict[str, Any] = self._client.post(
				"items/query",
				json_=search_body,
			)

			return [
				TrackerItem(**item, client=self._client)
				for item in resp.get("items", [])
			]

		except Exception as e:
			logger.exception(e)
			raise RuntimeError(
				f"Failed to search items with body {search_body}"
			) from e
