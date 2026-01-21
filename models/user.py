from __future__ import annotations
from typing import TYPE_CHECKING, Any

from loguru import logger
from datetime import datetime

from ..rest_client import RestClient
from ..utils import loadable

if TYPE_CHECKING:
	from ..api.user_api import UserService


class User:
	"""Represents a user in Codebeamer."""

	def __init__(self, id: int, name: str, **kwargs):
		self._id: int = id
		self._name: str = name
		self._email: str | None = kwargs.get("email")
		self._client: RestClient = kwargs.get("client")
		self._loaded: bool = False

		# Partial user from GET /users
		if kwargs.get("type"):
			self._init_empty()
		else:
			self._init_full(kwargs)

	# ------------------------------------------------------------------
	# Initialization helpers
	# ------------------------------------------------------------------

	def _init_empty(self):
		self._first_name = None
		self._last_name = None
		self._title = None
		self._company = None
		self._address = None
		self._zip = None
		self._city = None
		self._state = None
		self._country = None
		self._date_format = None
		self._time_zone = None
		self._language = None
		self._phone = None
		self._skills = None
		self._registry_date = None
		self._last_login_date = None
		self._status = None
		self._loaded = False

	def _init_full(self, data: dict[str, Any]):
		self._first_name = data.get("firstName")
		self._last_name = data.get("lastName")
		self._title = data.get("title")
		self._company = data.get("company")
		self._address = data.get("address")
		self._zip = data.get("zip")
		self._city = data.get("city")
		self._state = data.get("state")
		self._country = data.get("country")
		self._date_format = data.get("dateFormat")
		self._time_zone = data.get("timeZone")
		self._language = data.get("language")
		self._phone = data.get("phone")
		self._skills = data.get("skills")
		self._registry_date = self._parse_date(data.get("registryDate"))
		self._last_login_date = self._parse_date(data.get("lastLoginDate"))
		self._status = data.get("status")
		self._loaded = True

	# ------------------------------------------------------------------
	# Identity
	# ------------------------------------------------------------------

	@property
	def id(self) -> int:
		"""The ID of the user."""
		return self._id

	@property
	def name(self) -> str:
		"""The username of the user."""
		return self._name

	@property
	def email(self) -> str | None:
		"""The email of the user."""
		return self._email

	# ------------------------------------------------------------------
	# Lazy-loaded profile fields
	# ------------------------------------------------------------------

	@property
	@loadable
	def first_name(self) -> str | None:
		return self._first_name

	@property
	@loadable
	def last_name(self) -> str | None:
		return self._last_name

	@property
	@loadable
	def title(self) -> str | None:
		return self._title

	@property
	@loadable
	def company(self) -> str | None:
		return self._company

	@property
	@loadable
	def address(self) -> str | None:
		return self._address

	@property
	@loadable
	def zip(self) -> int | None:
		return self._zip

	@property
	@loadable
	def city(self) -> str | None:
		return self._city

	@property
	@loadable
	def state(self) -> str | None:
		return self._state

	@property
	@loadable
	def country(self) -> str | None:
		return self._country

	@property
	@loadable
	def date_format(self) -> str | None:
		return self._date_format

	@property
	@loadable
	def time_zone(self) -> str | None:
		return self._time_zone

	@property
	@loadable
	def language(self) -> str | None:
		return self._language

	@property
	@loadable
	def phone(self) -> str | None:
		return self._phone

	@property
	@loadable
	def skills(self) -> list[str] | None:
		return self._skills

	@property
	@loadable
	def registry_date(self) -> datetime | None:
		return self._registry_date

	@property
	@loadable
	def last_login_date(self) -> datetime | None:
		return self._last_login_date

	@property
	@loadable
	def status(self) -> str | None:
		return self._status

	# ------------------------------------------------------------------
	# Loading
	# ------------------------------------------------------------------

	def _load(self):
		"""
		Loads full user data.

		Delegates to UserService.get
		"""
		if self._loaded:
			logger.info("User already loaded, ignoring...")
			return

		from ..api.user_api import UserService
		service = UserService(self._client)
		full = service.get(self.id)

		self._init_full(full.__dict__)
		self._loaded = True

	@staticmethod
	def _parse_date(value: str | None) -> datetime | None:
		if not value:
			return None
		return datetime.strptime(value, "%Y-%m-%dT%H:%M:%S.%f")

	# ------------------------------------------------------------------
	# Dunder
	# ------------------------------------------------------------------

	def __repr__(self) -> str:
		return f"User(id={self.id}, name={self.name})"

	def __str__(self) -> str:
		return self.name

	def __eq__(self, other: object) -> bool:
		return isinstance(other, User) and self.id == other.id

	def __lt__(self, other: object) -> bool:
		return isinstance(other, User) and self.id < other.id
