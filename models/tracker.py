from __future__ import annotations
from typing import TYPE_CHECKING, Any
from datetime import datetime

from loguru import logger

from ..rest_client import RestClient
from .user import User
from .tracker_item import TrackerItem
from .fields import FieldDefinition
from ..utils import loadable

if TYPE_CHECKING:
	from .project import Project


class Tracker:
	"""Represents a tracker in Codebeamer."""

	def __init__(self, id: int, name: str, **kwargs):
		self._id: int = id
		self._name: str = name
		self._client: RestClient = kwargs.get("client")

		self._project = kwargs.get("project")
		self._loaded = False

		# partial object from project listing
		if not isinstance(kwargs.get("type"), str):
			self._load(kwargs)

	# ------------------------------------------------------------------
	# Identity
	# ------------------------------------------------------------------

	@property
	def id(self) -> int:
		return self._id

	@property
	def name(self) -> str:
		return self._name

	# ------------------------------------------------------------------
	# Lazy-loaded metadata
	# ------------------------------------------------------------------

	@property
	@loadable
	def description(self) -> str | None:
		return self._description

	@property
	@loadable
	def description_format(self) -> str | None:
		return self._description_format

	@property
	@loadable
	def key_name(self) -> str | None:
		return self._key_name

	@property
	@loadable
	def version(self) -> int | None:
		return self._version

	@property
	@loadable
	def created_at(self) -> datetime | None:
		return self._created_at

	@property
	@loadable
	def created_by(self) -> User | None:
		return self._created_by

	@property
	@loadable
	def modified_at(self) -> datetime | None:
		return self._modified_at

	@property
	@loadable
	def modified_by(self) -> User | None:
		return self._modified_by

	@property
	@loadable
	def type(self) -> dict[str, Any] | None:
		return self._type

	@property
	@loadable
	def deleted(self) -> bool | None:
		return self._deleted

	@property
	@loadable
	def hidden(self) -> bool | None:
		return self._hidden

	@property
	@loadable
	def color(self) -> str | None:
		return self._color

	@property
	@loadable
	def using_workflow(self) -> bool | None:
		return self._using_workflow

	@property
	@loadable
	def project(self) -> Project | None:
		return self._project

	# ------------------------------------------------------------------
	# Loading
	# ------------------------------------------------------------------

	def _load(self, data: dict[str, Any] | None = None):
		if self._loaded:
			return

		if not data:
			data = self._client.get(f"trackers/{self.id}")

        # Local import to avoid circular dependency during Tracker ↔ Project hydration
		from .project import Project

		if not isinstance(self._project, Project):
			self._project = Project(**data["project"], client=self._client)

		self._description = data.get("description")
		self._description_format = data.get("descriptionFormat")
		self._key_name = data.get("keyName")
		self._version = data.get("version")
		self._created_at = self._parse_date(data.get("createdAt"))
		self._created_by = User(**data["createdBy"], client=self._client)

		modified_at = data.get("modifiedAt")
		self._modified_at = self._parse_date(modified_at) if modified_at else None

		modified_by = data.get("modifiedBy")
		self._modified_by = (
			User(**modified_by, client=self._client) if modified_by else None
		)

		self._type = data.get("type")
		self._deleted = data.get("deleted")
		self._hidden = data.get("hidden")
		self._color = data.get("color")
		self._using_workflow = data.get("usingWorkflow")

		self._loaded = True

	@staticmethod
	def _parse_date(value: str | None) -> datetime | None:
		if not value:
			return None
		return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%f")

	# ------------------------------------------------------------------
	# Fields
	# ------------------------------------------------------------------

	def get_fields(self) -> list[FieldDefinition]:
		return [
			FieldDefinition(**f, client=self._client, tracker=self)
			for f in self._client.get(f"trackers/{self.id}/fields")
		]

	def get_field(self, field: str | int) -> FieldDefinition | None:
		if isinstance(field, int):
			return self._get_field_by_id(field)
		if isinstance(field, str):
			return self._get_field_by_name(field)
		raise TypeError(f"expected str or int, got {type(field)}")

	def _get_field_by_id(self, id: int) -> FieldDefinition | None:
		try:
			return FieldDefinition(
				**self._client.get(f"trackers/{self.id}/fields/{id}"),
				client=self._client,
				tracker=self,
			)
		except Exception as e:
			logger.exception(e)
			return None

	def _get_field_by_name(self, name: str) -> FieldDefinition | None:
		fields = {f.name: f for f in self.get_fields()}
		return fields.get(name)

	def __repr__(self) -> str:
		return f"Tracker(id={self.id}, name={self.name})"

	def __eq__(self, other: object) -> bool:
		return isinstance(other, Tracker) and self.id == other.id

	def __hash__(self) -> int:
		return hash(self.id)
