from abc import ABC, abstractmethod
from typing import Any, Callable, Self

import requests


class BaseHttpClient(ABC):
    @abstractmethod
    def request(self, method: str, path: str, **kwargs: Any) -> Self: ...

    @abstractmethod
    def poll_request(
        self,
        method: str,
        path: str,
        check: Callable[[requests.Response], bool],
        timeout: float,
        step: float,
        **kwargs: Any,
    ) -> Self: ...


class BaseValidator(ABC):
    @abstractmethod
    def validate_status_code(self, expected: int) -> Self: ...

    @abstractmethod
    def validate_json_field(self, path: str, expected: Any) -> Self: ...


class BasePayloadBuilder(ABC):
    @abstractmethod
    def create(self) -> dict: ...
