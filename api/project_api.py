from typing import Any

from ..models.project import Project
from ..rest_client import RestClient


class ProjectService:
	"""Service layer for Project REST operations."""

	def __init__(self, client: RestClient):
		self._client = client

	# ------------------------------------------------------------------
	# Fetching
	# ------------------------------------------------------------------

	def list(self) -> list[Project]:
		"""Equivalent to old Codebeamer.get_projects()."""
		return [
			Project(**p, client=self._client)
			for p in self._client.get("projects")
		]

	def get(self, project_id: int) -> Project:
		"""Fetch project by ID."""
		return Project(
			**self._client.get(f"projects/{project_id}"),
			client=self._client,
		)

	def get_project(self, project: str | int) -> Project | None:
		"""
		Compatibility helper migrated from old Codebeamer client.
		"""
		if isinstance(project, int):
			return self.get(project)

		if isinstance(project, str):
			return self.get_by_name(project)

		raise TypeError(f"expected str or int, got {type(project)}")

	def get_by_name(self, name: str) -> Project | None:
		"""Equivalent to old _get_project_by_name()."""
		return next(
			(p for p in self.list() if p.name == name),
			None,
		)

	def get_by_key(self, key: str) -> Project | None:
		"""Equivalent to old get_project_by_key()."""
		search: dict[str, Any] = self._client.post(
			"projects/search",
			json_={"keyName": key},
		)

		if search.get("total", 0) == 0:
			return None

		return Project(
			**search["projects"][0],
			client=self._client,
		)
