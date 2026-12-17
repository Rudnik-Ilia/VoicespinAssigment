from __future__ import annotations

from http import HTTPStatus
from typing import Any, Self

import requests

from core.contracts import BaseValidator

_MISSING: object = object()


class Validator(BaseValidator):
    response: requests.Response | None

    def validate_status_code(self, expected: HTTPStatus) -> Self:
        actual = self._last_response().status_code
        assert actual == expected, f"Expected status {expected.value} {expected.phrase}, got {actual}. {self._context()}"
        return self

    def validate_json_field(self, path: str, expected: Any) -> Self:
        return self.validate_equal(self.get_json_field(path), expected, f"field '{path}'")

    def validate_required_fields(self, *paths: str) -> Self:
        for path in paths:
            self.get_json_field(path)
        return self

    def get_json_field(self, path: str) -> Any:
        value: Any = self.json_body()
        for key in path.split("."):
            value = value.get(key, _MISSING) if isinstance(value, dict) else _MISSING
            assert value is not _MISSING, f"Required field '{path}' is missing. {self._context()}"
        return value

    def json_body(self) -> dict[str, Any]:
        try:
            body = self._last_response().json()
        except ValueError:
            raise AssertionError(f"Response body is not valid JSON. {self._context()}") from None
        self.validate_type(body, dict, "response body")
        return body

    def validate_equal(self, actual: Any, expected: Any, name: str) -> Self:
        assert actual == expected, f"{name}: expected {expected!r}, got {actual!r}. {self._context()}"
        return self

    def validate_present(self, value: Any, name: str) -> Self:
        assert value not in (None, ""), f"{name}: expected a value, got {value!r}. {self._context()}"
        return self

    def validate_type(self, value: Any, expected_type: type, name: str) -> Self:
        assert isinstance(value, expected_type), (
            f"{name}: expected {expected_type.__name__}, got {type(value).__name__}. {self._context()}"
        )
        return self

    def _last_response(self) -> requests.Response:
        assert self.response is not None, "No response to validate: no request was sent"
        return self.response

    def _context(self) -> str:
        if self.response is None:
            return "No response."
        request = self.response.request
        return f"{request.method} {request.url} -> {self.response.status_code}, body: {self.response.text[:500]!r}"
