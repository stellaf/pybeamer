# api/testrun_api.py
from typing import Any

from ..rest_client import RestClient
from ..models.testrun import TestRun


class TestRunService:
	"""Service layer for Test Run REST operations."""

	def __init__(self, client: RestClient):
		self._client = client

	# --------------------------------------------------
	# Creation
	# --------------------------------------------------

	def create_from_testset(
		self,
		testrun_tracker_id: int,
		testset_id: int,
		name: str | None = None,
	) -> TestRun:
		"""
		Create a Test Run from a Test Set.

		POST /api/v3/trackers/{testRunTrackerId}/testruns
		"""
		payload: dict[str, Any] = {
			"testSetRefs": [{"id": testset_id}],
		}

		if name:
			payload["name"] = name

		item = self._client.post(
			f"trackers/{testrun_tracker_id}/testruns",
			json_=payload,
		)

		return TestRun(
			**item,
			client=self._client,
			tracker={"id": testrun_tracker_id},
		)

	# --------------------------------------------------
	# Update (optional mirror)
	# --------------------------------------------------

	def update(
		self,
		testrun_id: int,
		payload: dict[str, Any],
	) -> TestRun:
		item = self._client.put(
			f"testruns/{testrun_id}",
			json_=payload,
		)

		return TestRun(
			**item,
			client=self._client,
		)
