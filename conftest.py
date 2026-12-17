from __future__ import annotations

import os
from typing import Callable, Iterator
from uuid import uuid4

import pytest

from business.calls_client import CallsClient
from mock.calls_api import CallsApiMock

MOCK_MODE: str = "mock"
LIVE_MODE: str = "live"


def _request_timeout() -> float:
    return float(os.getenv("REQUEST_TIMEOUT_SEC", "5"))


@pytest.fixture(params=[pytest.param(MOCK_MODE, marks=pytest.mark.mock), pytest.param(LIVE_MODE, marks=pytest.mark.live)])
def calls_client(request: pytest.FixtureRequest) -> Iterator[CallsClient]:
    if request.param == LIVE_MODE:
        base_url = os.getenv("BASE_URL")
        if not base_url:
            pytest.skip("BASE_URL is not set")
        yield CallsClient(base_url, _request_timeout())
        return
    with CallsApiMock() as api:
        yield CallsClient(api.base_url, _request_timeout())


@pytest.fixture
def random_id() -> Callable[..., str]:
    def make(prefix: str = "ext") -> str:
        return f"{prefix}-{uuid4()}"

    return make
