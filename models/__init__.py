"""
Domain models for pybeamer.

These classes represent Codebeamer entities such as projects, trackers,
items, users, comments, and fields. They contain behavior and lazy-loading
logic, but no raw REST endpoint code.
"""

# ------------------------------------------------------------------
# Core domain models
# ------------------------------------------------------------------

from .fields import Field
from .project import Project
from .tracker import Tracker
from .tracker_item import TrackerItem
from .user import User
from .testrun import TestRun
from .comment import Comment

# ------------------------------------------------------------------
# Field models
# ------------------------------------------------------------------

from .fields import (
	Field,
	FieldDefinition,
	ChoiceField,
	ChoiceValue,
	IntegerField,
	TextField,
	ColorField,
	WikiTextField,
	DateField,
	DurationField,
	BoolField,
)

__all__ = [
	# Core models
	"Project",
	"Tracker",
	"TrackerItem",
	"User",
	"Comment",

	# Field models
	"Field",
	"FieldDefinition",
	"ChoiceField",
	"ChoiceValue",
	"IntegerField",
	"TextField",
	"ColorField",
	"WikiTextField",
	"DateField",
	"DurationField",
	"BoolField",
]
