from ..models.user import User
from ..rest_client import RestClient
from ..utils import clamp, pages


class UserService:
	"""Service layer for User REST operations."""

	def __init__(self, client: RestClient):
		self._client = client

	# ------------------------------------------------------------------
	# Fetching
	# ------------------------------------------------------------------

	def get(self, user_id: int) -> User:
		return User(
			**self._client.get(f"users/{user_id}"),
			client=self._client,
		)

	def list(
		self,
		page: int = 0,
		page_size: int = 25,
	) -> list[User]:
		fetch_all = page == 0
		if fetch_all:
			page = 1

		page_size = clamp(page_size, 1, 500)
		params = {"page": page, "pageSize": page_size}

		users: list[User] = []
		data = self._client.get("users", params=params)
		total_pages = pages(data["total"], page_size)

		users.extend(
			User(**u, client=self._client)
			for u in data["users"]
		)

		if fetch_all:
			while params["page"] < total_pages:
				params["page"] += 1
				data = self._client.get("users", params=params)
				users.extend(
					User(**u, client=self._client)
					for u in data["users"]
				)

		return users

	def find_by_name(self, name: str) -> User | None:
		try:
			return User(
				**self._client.get(
					"users/findByName",
					params={"name": name},
				),
				client=self._client,
			)
		except Exception:
			return None

	def find_by_email(self, email: str) -> User | None:
		try:
			return User(
				**self._client.get(
					"users/findByEmail",
					params={"email": email},
				),
				client=self._client,
			)
		except Exception:
			return None

	def get_user(self, user: str | int) -> User | None:
		"""
		Compatibility helper migrated from old Codebeamer client.

		DEPRECATED:
		- use get(user_id)
		- use find_by_name(name)
		- use find_by_email(email)
		"""
		if isinstance(user, int):
			return self.get(user)

		if isinstance(user, str):
			return (
				self.find_by_email(user)
				if "@" in user
				else self.find_by_name(user)
			)

		raise TypeError(f"expected str or int, got {type(user)}")
