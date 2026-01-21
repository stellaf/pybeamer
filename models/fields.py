from __future__ import annotations
from typing import TYPE_CHECKING, Any

from loguru import logger
from datetime import datetime

from ..rest_client import RestClient
from ..utils import loadable

if TYPE_CHECKING:
	from .tracker import Tracker
	from ..api.fields_api import FieldService


# ======================================================================
# Field Definition (Tracker-level metadata)
# ======================================================================

class FieldDefinition:
	"""Represents a field in a tracker in Codebeamer."""

	def __init__(self, id: int, name: str, *args, **kwargs):
		self._id: int = id
		self._name: str = name
		self._client: RestClient = kwargs.get("client")
		self._tracker = kwargs.get("tracker")
		self._type = kwargs.get("type")
		self._loaded = False

		if self._type != "FieldReference":
			self._load(kwargs)

	@property
	def id(self) -> int:
		return self._id

	@property
	def name(self) -> str:
		return self._name

	@property
	def tracker(self) -> Tracker | None:
		return self._tracker

	@property
	@loadable
	def description(self) -> str | None:
		return self._description

	@property
	@loadable
	def formula(self) -> str | None:
		return self._formula

	@property
	@loadable
	def hidden(self) -> bool | None:
		return self._hidden

	@property
	@loadable
	def mandatory_in_statuses(self) -> list[dict[str, Any]] | None:
		return self._mandatory_in_statuses

	@property
	@loadable
	def multiple_values(self) -> bool | None:
		return self._multiple_values

	@property
	@loadable
	def options(self):
		return self._options

	@property
	@loadable
	def value_model(self) -> str | None:
		return self._value_model

	def _load(self, data: dict[str, Any] = None):
		if self._loaded:
			logger.info("FieldDefinition already loaded")
			return

		if not data:
			from ..api.fields_api import FieldService
			service = FieldService(self._client)
			data = service.get_definition(self.tracker.id, self.id)

		self._description = data.get("description")
		self._formula = data.get("formula")
		self._hidden = data.get("hidden")
		self._mandatory_in_statuses = data.get("mandatoryInStatuses")
		self._multiple_values = data.get("multipleValues")
		self._value_model = data.get("valueModel")

		options = data.get("options")
		self._options = [ChoiceValue(**o) for o in options] if options else None

		self._loaded = True

	def get_choice(self, choice: str | int):
		if not self._options:
			return None
		if isinstance(choice, str):
			return {c.name: c for c in self._options}.get(choice)
		if isinstance(choice, int):
			return {c.id: c for c in self._options}.get(choice)
		raise TypeError

	def __repr__(self):
		return f"FieldDefinition(id={self.id}, name={self.name})"


# ======================================================================
# Item-level Field Values
# ======================================================================

class Field:
	def __new__(cls, *args, **kwargs):
		match kwargs.get("type"):
			case "IntegerFieldValue":
				other = IntegerField
			case "ChoiceFieldValue":
				other = ChoiceField
			case "TextFieldValue":
				other = TextField
			case "ColorFieldValue":
				other = ColorField
			case "WikiTextFieldValue":
				other = WikiTextField
			case "DateFieldValue":
				other = DateField
			case "DurationFieldValue":
				other = DurationField
			case "BoolFieldValue":
				other = BoolField
			case _:
				other = Field
		return super().__new__(other)

	def __init__(self, fieldId: int, name: str, *args, **kwargs):
		self._id = fieldId
		self._name = name
		self._type = kwargs.get("type")
		self._editable = kwargs.get("editable")
		self._client: RestClient = kwargs.get("client")
		self._item_id = kwargs.get("item_id")

	@property
	def id(self) -> int:
		return self._id

	@property
	def name(self) -> str:
		return self._name

	@property
	def type(self) -> str:
		return self._type

	@property
	def value(self):
		raise NotImplementedError


# ======================================================================
# Choice Field
# ======================================================================

class ChoiceField(Field):
	def __init__(self, *args, **kwargs):
		super().__init__(*args, **kwargs)
		self._value = [ChoiceValue(**v) for v in (kwargs.get("values") or [])]
		self._choices = None

	@property
	def value(self):
		return self._value

	@value.setter
	def value(self, v):
		if not self._editable:
			raise Exception("Not editable")

		if isinstance(v, ChoiceValue):
			v = [v]

		from ..api.fields_api import FieldService
		FieldService(self._client).update_choice_field(
			self._item_id,
			self.id,
			v,
		)

		self._value = v

	def get_options(self):
		from ..api.fields_api import FieldService
		if not self._choices:
			self._choices = FieldService(self._client).get_choice_options(
				self._item_id,
				self.id,
			)
		return self._choices


# ======================================================================
# Primitive Field Types
# ======================================================================

class IntegerField(Field):
	@property
	def value(self) -> int | None:
		return self._value

	@value.setter
	def value(self, v: int):
		from ..api.fields_api import FieldService
		FieldService(self._client).update_simple_field(
			self._item_id, self.id, self.type, v
		)
		self._value = v


class TextField(IntegerField):
	pass


class ColorField(IntegerField):
	pass


class WikiTextField(IntegerField):
	pass


class DurationField(IntegerField):
	pass


class BoolField(IntegerField):
	pass


class DateField(Field):
	@property
	def value(self) -> datetime | None:
		return self._value

	@value.setter
	def value(self, v: datetime):
		from ..api.fields_api import FieldService
		FieldService(self._client).update_simple_field(
			self._item_id,
			self.id,
			self.type,
			v.strftime("%Y-%m-%dT%H:%M:%S.%f"),
		)
		self._value = v


# ======================================================================
# Choice Value
# ======================================================================

class ChoiceValue:
	def __init__(self, id: int, name: str, type: str, **kwargs):
		self._id = id
		self._name = name
		self._type = type
		self._email = kwargs.get("email")

	@property
	def id(self):
		return self._id

	@property
	def name(self):
		return self._name

	@property
	def type(self):
		return self._type

	@property
	def json(self):
		ret = {"id": self.id, "name": self.name, "type": "ChoiceOptionReference"}
		if self._email:
			ret["email"] = self._email
		return ret

	def __eq__(self, o):
		return isinstance(o, ChoiceValue) and self.id == o.id

	def __hash__(self):
		return hash(self.id)
