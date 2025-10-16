import os
import sys

import pytest

os.environ["LOG_LEVEL"] = "CRITICAL"


@pytest.fixture(scope="function", autouse=True)
def clean_env_and_modules():
    # Save the original state of environment variables and loaded modules
    original_env = os.environ.copy()
    original_modules = sys.modules.copy()

    yield

    # Restore the original state of environment variables
    os.environ.clear()
    os.environ.update(original_env)

    if "STK_RC_CLIENT_ID" in os.environ:
        del os.environ["STK_RC_CLIENT_ID"]
    if "STK_RC_CLIENT_SECRET" in os.environ:
        del os.environ["STK_RC_CLIENT_SECRET"]
    if "STK_RC_REALM" in os.environ:
        del os.environ["STK_RC_REALM"]
    if "STK_RC_MAX_ATTEMPTS" in os.environ:
        del os.environ["STK_RC_MAX_ATTEMPTS"]

    # # Remove new modules loaded during the test
    for module in list(sys.modules.keys()):
        if "app.stk_rc." in module or module not in original_modules:
            del sys.modules[module]
