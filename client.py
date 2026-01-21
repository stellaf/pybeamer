from __future__ import annotations

from .rest_client import RestClient

from .api.project_api import ProjectService
from .api.tracker_api import TrackerService
from .api.tracker_item_api import TrackerItemService
from .api.user_api import UserService
from .api.fields_api import FieldService
from .api.testrun_api import TestRunService
from .api.comment_api import CommentService


class Codebeamer:
	"""
	Public entry point for the Codebeamer SDK.

	This class is intentionally thin:
	- owns RestClient
	- exposes API services
	"""

	def __init__(self, url: str, username: str, password: str, *args, **kwargs):
		self._client = RestClient(url, username, password, *args, **kwargs)

		# Lazy-initialized services
		self._projects: ProjectService | None = None
		self._trackers: TrackerService | None = None
		self._items: TrackerItemService | None = None
		self._users: UserService | None = None
		self._fields: FieldService | None = None
		self._testruns: TestRunService | None = None
		self._comments: CommentService | None = None

	# ------------------------------------------------------------------
	# Raw REST access
	# ------------------------------------------------------------------

	def get(self, path: str, *, params: dict | None = None) -> dict:
		return self._client.get(path, params=params)

	def post(self, path: str, *, json: dict | None = None) -> dict:
		return self._client.post(path, json_=json)

	# ------------------------------------------------------------------
	# Services
	# ------------------------------------------------------------------

	@property
	def projects(self) -> ProjectService:
		if self._projects is None:
			self._projects = ProjectService(self._client)
		return self._projects

	@property
	def trackers(self) -> TrackerService:
		if self._trackers is None:
			self._trackers = TrackerService(self._client)
		return self._trackers

	@property
	def items(self) -> TrackerItemService:
		if self._items is None:
			self._items = TrackerItemService(self._client)
		return self._items

	@property
	def users(self) -> UserService:
		if self._users is None:
			self._users = UserService(self._client)
		return self._users

	@property
	def fields(self) -> FieldService:
		if self._fields is None:
			self._fields = FieldService(self._client)
		return self._fields

	@property
	def testruns(self) -> TestRunService:
		if self._testruns is None:
			self._testruns = TestRunService(self._client)
		return self._testruns

	@property
	def comments(self) -> CommentService:
		if self._comments is None:
			self._comments = CommentService(self._client)
		return self._comments
