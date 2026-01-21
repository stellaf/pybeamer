from typing import Any
from loguru import logger

from ..models.tracker import Tracker
from ..rest_client import RestClient


class TrackerService:
	"""Service layer for Tracker REST operations."""

	def __init__(self, client: RestClient):
		self._client = client

	# ------------------------------------------------------------------
	# Fetching
	# ------------------------------------------------------------------

	def get(self, tracker_id: int) -> Tracker:
		return Tracker(
			**self._client.get(f"trackers/{tracker_id}"),
			client=self._client,
		)

	def get_tracker(self, tracker: str | int) -> Tracker | None:
		"""
		Compatibility helper migrated from old Codebeamer client.
		"""
		if isinstance(tracker, int):
			return self.get(tracker)
		if isinstance(tracker, str):
			return self.get_by_name(tracker)
		raise TypeError(f"expected str or int, got {type(tracker)}")

	def get_by_name(self, name: str) -> Tracker | None:
		for tracker in self.list_all():
			if tracker.name == name:
				return tracker
		return None

	def list_all(self) -> list[Tracker]:
		projects = self._client.get("projects")
		trackers: list[Tracker] = []

		for p in projects:
			data = self._client.get(f"projects/{p['id']}/trackers")
			trackers.extend(
				Tracker(**t, client=self._client)
				for t in data
			)

		return trackers

	# ------------------------------------------------------------------
	# Stream variant
	# ------------------------------------------------------------------

	def get_in_stream_variant(
		self,
		stream_id: int,
		tracker_id: int,
	) -> Tracker | None:
		try:
			data = self._client.get(
				f"streams/{stream_id}/trackers/{tracker_id}/variant"
			)
			return Tracker(**data, client=self._client)
		except Exception as e:
			logger.exception(e)
			return None

	# ------------------------------------------------------------------
	# Search
	# ------------------------------------------------------------------

	def search_in_project_by_key(
		self,
		project_id: int,
		key: str,
	) -> list[Tracker]:
		try:
			resp: dict[str, Any] = self._client.post(
				f"projects/{project_id}/trackers/search",
				json_={"keyName": key},
			)

			return [
				Tracker(**t, client=self._client)
				for t in resp.get("trackers", [])
			]

		except Exception as e:
			logger.exception(e)
			raise RuntimeError(
				f"Failed to search trackers in project {project_id} by key {key}"
			) from e
