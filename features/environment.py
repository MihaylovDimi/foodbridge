"""Run the BDD scenarios against a temporary Django test database."""

import logging
import os
import sys
from pathlib import Path

import django

# Make the project importable when behave is run from the repository root.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.core.management import call_command  # noqa: E402
from django.test import Client  # noqa: E402
from django.test.runner import DiscoverRunner  # noqa: E402
from django.test.utils import (  # noqa: E402
    setup_test_environment,
    teardown_test_environment,
)


def before_all(context):
    """Create the test database once, before all scenarios."""
    setup_test_environment()
    # Expected "403 Forbidden" answers are tested on purpose, so Django
    # does not need to print a warning for each of them.
    logging.getLogger("django.request").setLevel(logging.ERROR)
    context.runner = DiscoverRunner(verbosity=0)
    context.old_db_config = context.runner.setup_databases()


def before_scenario(context, scenario):
    """Give each scenario a fresh browser-like client."""
    context.client = Client()


def after_scenario(context, scenario):
    """Empty the database so scenarios do not affect each other."""
    call_command("flush", verbosity=0, interactive=False)


def after_all(context):
    """Delete the test database."""
    context.runner.teardown_databases(context.old_db_config)
    teardown_test_environment()
