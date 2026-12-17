from __future__ import annotations

from typing import Any, Callable, Self

import polling2
import pytest
import requests

from core.contracts import BaseHttpClient


class HttpClient(BaseHttpClient):
    def __init__(self, base_url: str, timeout: float) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.response: requests.Response | None = None

    def request(self, method: str, path: str, **kwargs: Any) -> Self:
        try:
            self._send(method, path, **kwargs)
        except requests.RequestException as exc:
            pytest.fail(f"{method} {self.base_url}{path} failed: {exc!r}")
        return self

    def poll_request(
        self,
        method: str,
        path: str,
        check: Callable[[requests.Response], bool],
        timeout: float,
        step: float,
        **kwargs: Any,
    ) -> Self:
        self.response = None
        try:
            polling2.poll(
                lambda: self._send(method, path, **kwargs),
                check_success=check,
                step=step,
                timeout=timeout,
                ignore_exceptions=(requests.RequestException,),
            )
        except polling2.TimeoutException:
            message = f"{method} {self.base_url}{path}: condition not met within {timeout}s; last response: {self._describe_last()}"
            raise pytest.fail.Exception(message, pytrace=False) from None
        return self

    def _send(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        kwargs.setdefault("timeout", self.timeout)
        self.response = self.session.request(method, f"{self.base_url}{path}", **kwargs)
        return self.response

    def _describe_last(self) -> str:
        if self.response is None:
            return "none (all attempts raised network errors)"
        return f"{self.response.status_code} {self.response.text[:500]!r}"
