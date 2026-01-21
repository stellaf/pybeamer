# models/comment.py
from __future__ import annotations
from typing import Any
from datetime import datetime


class Comment:
	"""Represents a comment on a tracker item."""

	def __init__(
		self,
		id: int,
		comment: str,
		created_at: datetime | None = None,
		created_by: dict | None = None,
		comment_format: str | None = None,
		**_,
	):
		self._id = id
		self._comment = comment
		self._created_at = created_at
		self._created_by = created_by
		self._comment_format = comment_format

	@property
	def id(self) -> int:
		return self._id

	@property
	def text(self) -> str:
		return self._comment

	@property
	def created_at(self) -> datetime | None:
		return self._created_at

	@property
	def created_by(self):
		return self._created_by

	@property
	def comment_format(self) -> str | None:
		return self._comment_format

	def __repr__(self) -> str:
		return f"Comment(id={self.id})"
