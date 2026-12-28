"""Test configuration.

The serving app refuses to start without an API key, so give the test
suite a fixed one. Test clients must send it as the X-API-Key header.
"""

import os

TEST_API_KEY = "test-key"
os.environ.setdefault("SCANVIK_API_KEY", TEST_API_KEY)
