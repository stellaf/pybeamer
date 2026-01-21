from urllib3 import disable_warnings
from urllib3.exceptions import InsecureRequestWarning

# Silence SSL warnings (Codebeamer often uses self-signed certs)
disable_warnings(InsecureRequestWarning)

from loguru import logger
logger.disable("pybeamer")

__version__ = "0.1.0"

# ------------------------------------------------------------------
# Public SDK entry point
# ------------------------------------------------------------------

from .client import Codebeamer

# ------------------------------------------------------------------
# Public domain models
# ------------------------------------------------------------------

from .models import (
	Project,
	Tracker,
	TrackerItem,
	User,
	Comment,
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

# ------------------------------------------------------------------
# Public API services
# ------------------------------------------------------------------

from .api import (
	ProjectService,
	TrackerService,
	TrackerItemService,
	TestRunService,
	UserService,
	FieldService,
	CommentService,
)

__all__ = [
	# Entry point
	"Codebeamer",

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

	# Services
	"ProjectService",
	"TrackerService",
	"TrackerItemService",
	"TestRunService",
	"UserService",
	"FieldService",
	"CommentService",
]
