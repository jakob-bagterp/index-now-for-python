import logging
from http import HTTPStatus

import pytest
from pytest import LogCaptureFixture, MonkeyPatch
from requests import Response, Session
from requests.exceptions import ConnectionError

from index_now.utility import http_client


@pytest.mark.parametrize("method", ["get", "post"])
def test_http_request_logs_method_and_status_without_request_data(
    method: str, caplog: LogCaptureFixture, monkeypatch: MonkeyPatch
) -> None:
    endpoint = "https://example.com/indexnow?access_token=secret-token"
    submitted_url = "https://example.com/private-page"
    response = Response()
    response.status_code = HTTPStatus.ACCEPTED

    def fake_request(self: Session, url: str, **kwargs: object) -> Response:
        return response

    monkeypatch.setattr(Session, method, fake_request)
    request_kwargs: dict[str, object] = (
        {"params": {"key": "secret-key", "url": submitted_url}}
        if method == "get"
        else {"json": {"key": "secret-key", "urlList": [submitted_url]}}
    )

    with caplog.at_level(logging.DEBUG, logger=http_client.__name__):
        result = getattr(http_client, method)(endpoint, retries=2, **request_kwargs)

    method_name = method.upper()
    assert result is response
    assert caplog.messages == [
        f"Sending {method_name} request (configured retries: 2)",
        f"{method_name} request completed with HTTP status {HTTPStatus.ACCEPTED}",
    ]
    assert "secret-token" not in caplog.text
    assert "secret-key" not in caplog.text
    assert submitted_url not in caplog.text


def test_http_request_logs_exception_type_and_reraises_without_error_details(
    caplog: LogCaptureFixture, monkeypatch: MonkeyPatch
) -> None:
    secret = "secret-token"
    request_error = ConnectionError(f"Request failed for {secret}")

    def fake_get(self: Session, url: str, **kwargs: object) -> Response:
        raise request_error

    monkeypatch.setattr(Session, "get", fake_get)

    with caplog.at_level(logging.WARNING, logger=http_client.__name__), pytest.raises(ConnectionError) as error:
        http_client.get("https://example.com/indexnow", retries=1)

    assert error.value is request_error
    assert caplog.messages == ["GET request failed with ConnectionError"]
    assert secret not in caplog.text


def test_http_request_warning_does_not_write_to_stderr_without_logging_configuration(
    capfd: pytest.CaptureFixture[str], monkeypatch: MonkeyPatch
) -> None:
    package_logger = logging.getLogger("index_now")
    monkeypatch.setattr(package_logger, "propagate", False)

    def fake_get(self: Session, url: str, **kwargs: object) -> Response:
        raise ConnectionError("Connection failed")

    monkeypatch.setattr(Session, "get", fake_get)

    with pytest.raises(ConnectionError):
        http_client.get("https://example.com/indexnow")

    _, standard_error = capfd.readouterr()
    assert standard_error == ""
