# pylint: disable=too-few-public-methods
"""
Codebeamer item fetcher (new pybeamer API)
Directly uses pybeamer.Codebeamer exampel.
"""

import sys
import argparse
import os
import getpass

from requests.exceptions import HTTPError
from pybeamer.client import Codebeamer


def get_codebeamer_url() -> str:
	return os.getenv(
		"CODEBEAMER_URL",
		"https://localhost:8080",
	)


def get_codebeamer_credentials() -> tuple[str, str]:
	user = os.getenv("CPYBEAMER_USER")
	pwd = os.getenv("CPYBEAMER_PASSWORD")

	if not user or not pwd:
		user = getpass.getuser()
		pwd = getpass.getpass(f"Enter Codebeamer password for {user}: ")

	return user, pwd


class CodebeamerUseExample:
	"""Responsible for fetching a Codebeamer item."""

	def __init__(self, arguments):
		self.project_id = arguments.project
		self.item_id = arguments.item_id

		user, pwd = get_codebeamer_credentials()
		self.cb = Codebeamer(
			url=get_codebeamer_url(),
			username=user,
			password=pwd,
		)

	def run(self):
		"""Execute the program."""
		try:
			item = self.cb.items.get(self.item_id)
		except HTTPError as exc:
			raise RuntimeError(f"Failed to fetch item {self.item_id}: {exc}") from exc

		print("✅ ITEM FETCHED SUCCESSFULLY")
		print(item)

		# If raw JSON is needed:
		# print(item.raw)


def parse_arguments(args, docstring):
	"""Parse input arguments."""
	parser = argparse.ArgumentParser(
		description="Codebeamer Item Fetcher",
		formatter_class=argparse.RawDescriptionHelpFormatter,
		epilog=docstring,
	)

	parser.add_argument(
		"project",
		type=int,
		help="Project ID in Codebeamer (kept for CLI consistency).",
	)
	parser.add_argument(
		"item_id",
		type=int,
		help="Codebeamer item ID.",
	)

	return parser.parse_args(args)


def main(args=None):
	"""
	**Quick Usage Guide**

	Fetch a Codebeamer item using the new pybeamer API.

	**Example**
    where 123 is your project id and 12345678 is your item id.

	::

		cpybeamer 123 12345678
    """
	arguments = parse_arguments(args, main.__doc__)
	cbkiwi = CodebeamerUseExample(arguments)

	try:
		cbkiwi.run()
	except Exception as exc:
		print(f"❌ Failed: {exc}")
		return 1

	return 0


def init():
	"""Initialise codebeamer."""
	if __name__ == "__main__":
		sys.exit(main(sys.argv[1:]))


init()
