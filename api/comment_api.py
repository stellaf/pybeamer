# api/comment_api.py
from typing import Any

from ..rest_client import RestClient
from ..models.comment import Comment


class CommentService:
	"""Service layer for tracker item comments."""

	def __init__(self, client: RestClient):
		self._client = client

	# --------------------------------------------------
	# Create
	# --------------------------------------------------

	def create(
		self,
		item_id: int,
		comment: str,
		comment_format: str = "Html",
	) -> Comment:
		data = {
			"comment": comment,
			"commentFormat": comment_format,
		}

		files = {
			"content": (
				"comment.html",
				comment.encode("utf-8"),
				"text/html; charset=UTF-8",
			),
		}

		resp = self._client.post(
			f"items/{item_id}/comments",
			data=data,
			files=files,
		)

		return Comment(**resp)

	# --------------------------------------------------
	# Read
	# --------------------------------------------------

	def list(self, item_id: int) -> list[Comment]:
		resp = self._client.get(f"items/{item_id}/comments")
		return [Comment(**c) for c in resp.get("comments", [])]

	def get(self, item_id: int, comment_id: int) -> Comment | None:
		comments = self.list(item_id)
		return next((c for c in comments if c.id == comment_id), None)

	# --------------------------------------------------
	# Update
	# --------------------------------------------------

	def update(
		self,
		item_id: int,
		comment_id: int,
		payload: dict[str, Any],
	) -> Comment:
		resp = self._client.put(
			f"items/{item_id}/comments/{comment_id}",
			json_=payload,
		)
		return Comment(**resp)

	# --------------------------------------------------
	# Delete
	# --------------------------------------------------

	def delete(
		self,
		item_id: int,
		comment_id: int,
	):
		self._client.delete(
			f"items/{item_id}/comments/{comment_id}"
		)
