"""
API service layer for pybeamer.

This package contains thin service wrappers around the Codebeamer REST API.
Services encapsulate endpoint logic and return model objects.
"""

# ------------------------------------------------------------------
# Core domain services
# ------------------------------------------------------------------

from .project_api import ProjectService
from .tracker_api import TrackerService
from .tracker_item_api import TrackerItemService
from .testrun_api import TestRunService

# ------------------------------------------------------------------
# Supporting / sub-resource services
# ------------------------------------------------------------------

from .user_api import UserService
from .fields_api import FieldService
from .comment_api import CommentService

__all__ = [
	# Core services
	"ProjectService",
	"TrackerService",
	"TrackerItemService",
	"TestRunService",

	# Supporting services
	"UserService",
	"FieldService",
	"CommentService",
]
