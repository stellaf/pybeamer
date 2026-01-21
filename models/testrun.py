# models/testrun.py
from __future__ import annotations
from typing import Any

from datetime import datetime

from .tracker_item import TrackerItem


class TestRun(TrackerItem):
	"""
	Represents a Test Run in CodeBeamer.

	A Test Run is a TrackerItem with domain-specific
	behavior and lifecycle operations.
	"""

	# --------------------------------------------------
	# Update
	# --------------------------------------------------

	def update_result(self, payload: dict[str, Any]) -> "TestRun":
		"""
		Update this Test Run.

		PUT /api/v3/testruns/{testRunId}
		"""
		response = self._client.put(
			f"testruns/{self.id}",
			json_=payload,
		)

		self._loaded = False
		self._load(response)
		return self

	# --------------------------------------------------
	# Domain convenience methods
	# --------------------------------------------------

	def set_passed(self, comment: str | None = None) -> "TestRun":
		payload = {"result": "PASSED"}
		if comment:
			payload["comment"] = comment
		return self.update_result(payload)

	def set_failed(self, comment: str | None = None) -> "TestRun":
		payload = {"result": "FAILED"}
		if comment:
			payload["comment"] = comment
		return self.update_result(payload)

	def set_executed_at(self, executed_at: datetime) -> "TestRun":
		payload = {"executedAt": executed_at.isoformat()}
		return self.update_result(payload)
