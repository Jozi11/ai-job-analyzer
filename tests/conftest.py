# Must be set before any app module is imported (the engine is created on import).
import os

os.environ["DATABASE_URL"] = "sqlite:///./test_jobs.db"

import pytest

from app.services.job_service import clear_jobs


@pytest.fixture(autouse=True)
def reset_jobs():
    clear_jobs()
    yield
    clear_jobs()