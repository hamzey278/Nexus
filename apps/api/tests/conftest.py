import sys
from pathlib import Path

# Ensure repository root is on sys.path
repo_root = str(Path(__file__).resolve().parents[3])
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

import pytest
import pytest_asyncio
from apps.api.core.database import init_db

@pytest_asyncio.fixture(autouse=True, scope="function")
async def setup_test_db():
    await init_db()
    yield
