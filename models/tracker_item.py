from __future__ import annotations
from typing import TYPE_CHECKING, Any

from loguru import logger
from datetime import datetime

from ..rest_client import RestClient
from .user import User
from .fields import Field, FieldDefinition, ChoiceValue
from ..utils import loadable, clamp, pages

if TYPE_CHECKING:
	from .tracker import Tracker


class TrackerItem:
	"""Represents a tracker item in codeBeamer."""

	def __init__(self, id: int, name: str, **kwargs):
		self._id: int = id
		self._name: str = name
		self._client: RestClient = kwargs.get("client")

		self._tracker = kwargs.get("tracker")
		self._parent = None
		self._children = None
		self._fields: list[Field] = []
		self._custom_fields = None
		self._loaded = False

		parent = kwargs.get("parent")
		if isinstance(parent, TrackerItem):
			self._parent = parent
		elif isinstance(parent, dict):
			self._parent = TrackerItem(**parent, client=self._client)

		# partial item from tracker listing → lazy load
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
	# Lazy-loaded relations
	# ------------------------------------------------------------------

	@property
	@loadable
	def tracker(self) -> Tracker:
		from .tracker import Tracker
		if self._tracker and not isinstance(self._tracker, Tracker):
			self._tracker = Tracker(**self._tracker, client=self._client)
		return self._tracker

	@property
	@loadable
	def parent(self) -> TrackerItem | None:
		return self._parent

	@property
	@loadable
	def children(self) -> list[TrackerItem] | None:
		return self._children

	# ------------------------------------------------------------------
	# Metadata
	# ------------------------------------------------------------------

	@property
	@loadable
	def description(self) -> str | None:
		return self._description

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
	def priority(self) -> ChoiceValue | None:
		return self._priority

	@property
	@loadable
	def status(self) -> Field | None:
		return self._status

	# ------------------------------------------------------------------
	# Loading
	# ------------------------------------------------------------------

	def _load(self, data: dict[str, Any] | None = None):
		if self._loaded:
			return

		if not data:
			data = self._client.get(f"items/{self.id}")

		from .tracker import Tracker
		self._tracker = Tracker(**data["tracker"], client=self._client)

		self._fields = self.get_fields()

		self._description = data.get("description")
		self._created_at = self._parse_date(data.get("createdAt"))
		self._created_by = User(**data["createdBy"], client=self._client)
		self._modified_at = self._parse_date(data.get("modifiedAt"))
		self._modified_by = User(**data["modifiedBy"], client=self._client)

		self._children = [
			TrackerItem(**c, client=self._client, parent=self, tracker=self._tracker)
			for c in data.get("children", [])
		]

		priority = data.get("priority")
		self._priority = ChoiceValue(**priority) if priority else None

		status = data.get("status")
		if status:
			status_field = next(
				(f for f in self._fields if f.name == "Status"), None
			)
			if status_field:
				status_field._value = ChoiceValue(**status)
				self._status = status_field

		self._loaded = True

	@staticmethod
	def _parse_date(value: str | None) -> datetime | None:
		if not value:
			return None
		return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%f")

	# ------------------------------------------------------------------
	# Fields
	# ------------------------------------------------------------------

	def get_fields(self) -> list[Field]:
		data = self._client.get(f"items/{self.id}/fields")
		fields = [
			Field(**f, client=self._client, editable=True, item_id=self.id)
			for f in data["editableFields"]
		]
		fields += [
			Field(**f, client=self._client, editable=False, item_id=self.id)
			for f in data["readOnlyFields"]
		]
		return fields

	def get_field(self, field: str | int) -> Field | None:
		if not self._fields:
			self._fields = self.get_fields()

		if isinstance(field, int):
			return next((f for f in self._fields if f.id == field), None)
		return next((f for f in self._fields if f.name == field), None)

	def update_field(self, field: str | int, value: Any):
		f = self.get_field(field)
		if not f:
			raise KeyError(f"Field {field} not found")
		f.value = value
		self._custom_fields = None

	def get_field_definition(self, field: str | int) -> FieldDefinition:
		return self.tracker.get_field(field)

	# ------------------------------------------------------------------
	# Children
	# ------------------------------------------------------------------

	def get_children(self, page: int = 0, page_size: int = 25) -> list[TrackerItem]:
		fetch_all = page == 0
		if fetch_all:
			page = 1

		page_size = clamp(page_size, 1, 500)
		params = {"page": page, "pageSize": page_size}

		items: list[TrackerItem] = []
		data = self._client.get(f"items/{self.id}/children", params=params)
		total_pages = pages(data["total"], page_size)

		items.extend(
			TrackerItem(**c, client=self._client, parent=self, tracker=self.tracker)
			for c in data["itemRefs"]
		)

		if fetch_all:
			while params["page"] < total_pages:
				params["page"] += 1
				data = self._client.get(
					f"items/{self.id}/children", params=params
				)
				items.extend(
					TrackerItem(
						**c, client=self._client, parent=self, tracker=self.tracker
					)
					for c in data["itemRefs"]
				)

		self._children = items
		return items

	# ------------------------------------------------------------------
	# Lifecycle
	# ------------------------------------------------------------------

	def refresh(self):
		self._loaded = False
		self._load()

	def delete(self):
		self._client.delete(f"items/{self.id}")

	def __repr__(self) -> str:
		return f"TrackerItem(id={self.id}, name={self.name})"

	def __eq__(self, other: object) -> bool:
		return isinstance(other, TrackerItem) and self.id == other.id

	def __hash__(self) -> int:
		return hash(self.id)
