from __future__ import annotations
from typing import TYPE_CHECKING, Any

from loguru import logger
from datetime import datetime

from ..rest_client import RestClient
from .user import User
from .tracker import Tracker
from ..utils import loadable

if TYPE_CHECKING:
	from ..api.project_api import ProjectService


class Project:
	"""Represents a project in Codebeamer."""

	def __init__(self, id: int, name: str, **kwargs):
		self._id: int = id
		self._name: str = name
		self._client: RestClient = kwargs.get("client")
		self._loaded = False
		self._trackers: list[Tracker] = []

		if not kwargs.get("type"):
			self._load(kwargs)
		else:
			# initialize annotated attributes to None
			for k in self.__class__.__annotations__:
				setattr(self, k, None)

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
	def version(self) -> int | None:
		return self._version

	@property
	@loadable
	def key_name(self) -> str | None:
		return self._key_name

	@property
	@loadable
	def category(self) -> str | None:
		return self._category

	@property
	@loadable
	def closed(self) -> bool | None:
		return self._closed

	@property
	@loadable
	def deleted(self) -> bool | None:
		return self._deleted

	@property
	@loadable
	def template(self) -> bool | None:
		return self._template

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

	# ------------------------------------------------------------------
	# Loading
	# ------------------------------------------------------------------

	def _load(self, data: dict[str, Any] | None = None):
		if self._loaded:
			logger.info("Project already loaded, ignoring...")
			return

		if not data:
			data = self._client.get(f"projects/{self.id}")

		self._description = data.get("description")
		self._description_format = data.get("descriptionFormat")
		self._version = data.get("version")
		self._key_name = data.get("keyName")
		self._category = data.get("category")
		self._closed = data.get("closed")
		self._deleted = data.get("deleted")
		self._template = data.get("template")
		self._created_at = self._parse_date(data.get("createdAt"))
		self._created_by = User(**data.get("createdBy"), client=self._client)
		self._modified_at = self._parse_date(data.get("modifiedAt"))
		self._modified_by = User(**data.get("modifiedBy"), client=self._client)

		self._loaded = True

	@staticmethod
	def _parse_date(value: str | None) -> datetime | None:
		if not value:
			return None
		return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%f")

	# ------------------------------------------------------------------
	# Trackers (delegation only)
	# ------------------------------------------------------------------

	def get_trackers(self) -> list[Tracker]:
		"""
		Delegates to ProjectService.get_trackers
		"""
		from ..api.project_api import ProjectService
		service = ProjectService(self._client)
		self._trackers = service.get_trackers(self)
		return self._trackers

	def get_tracker(self, tracker: str | int) -> Tracker | None:
		if not self._trackers:
			self._trackers = self.get_trackers()

		if isinstance(tracker, int):
			return next((t for t in self._trackers if t.id == tracker), None)
		elif isinstance(tracker, str):
			return next((t for t in self._trackers if t.name == tracker), None)
		else:
			raise TypeError(f"expected str or int, got {type(tracker)}")

	def create_tracker(
		self,
		name: str,
		key_name: str,
		**kwargs,
	) -> Tracker:
		"""
		Delegates to ProjectService.create_tracker
		"""
		from ..api.project_api import ProjectService
		service = ProjectService(self._client)
		return service.create_tracker(
			project=self,
			name=name,
			key_name=key_name,
			**kwargs,
		)

	# ------------------------------------------------------------------
	# Dunder
	# ------------------------------------------------------------------

	def __repr__(self) -> str:
		return f"Project(id={self.id}, name={self.name})"

	def __str__(self) -> str:
		return self.name

	def __eq__(self, other: object) -> bool:
		return isinstance(other, Project) and self.id == other.id

	def __lt__(self, other: object) -> bool:
		return isinstance(other, Project) and self.id < other.id
