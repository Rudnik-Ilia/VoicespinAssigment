from __future__ import annotations

import os
from typing import Callable
from uuid import uuid4

import pytest

from business.calls_client import CallsClient


@pytest.fixture
def calls_client() -> CallsClient:
    base_url = os.getenv("BASE_URL")
    if not base_url:
        pytest.skip("BASE_URL is not set")
    return CallsClient(base_url, timeout=float(os.getenv("REQUEST_TIMEOUT_SEC", "5")))


@pytest.fixture
def random_id() -> Callable[..., str]:
    def make(prefix: str = "ext") -> str:
        return f"{prefix}-{uuid4()}"

    return make
