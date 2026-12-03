import logging
from http import HTTPStatus

from pytest import LogCaptureFixture
from requests import Response
from requests.exceptions import ConnectionError

from index_now.submit.fallback import submit_with_fallback


def make_response(status_code: HTTPStatus, text: str = "") -> Response:
    response = Response()
    response.status_code = status_code
    response._content = text.encode()
    return response


def test_fallback_logs_status_and_next_endpoint_without_response_body(caplog: LogCaptureFixture) -> None:
    endpoints = ["https://first.example/indexnow", "https://second.example/indexnow"]
    responses = iter(
        [make_response(HTTPStatus.SERVICE_UNAVAILABLE, "sensitive response body"), make_response(HTTPStatus.OK)]
    )

    def send(endpoint: str) -> Response:
        return next(responses)

    with caplog.at_level(logging.DEBUG, logger="index_now.submit.fallback"):
        status_code = submit_with_fallback(endpoints, send, "Submitted", "Failed")

    assert status_code == HTTPStatus.OK
    assert caplog.messages == [
        "Trying endpoint 1 of 2: https://first.example/indexnow",
        "Endpoint https://first.example/indexnow returned HTTP status 503",
        "Moving submission to endpoint https://second.example/indexnow "
        "after endpoint https://first.example/indexnow failed",
        "Trying endpoint 2 of 2: https://second.example/indexnow",
        "Submission accepted with HTTP status 200 on endpoint https://second.example/indexnow",
    ]
    assert "sensitive response body" not in caplog.text


def test_fallback_logs_connection_error_type_without_error_details(caplog: LogCaptureFixture) -> None:
    endpoints = ["https://first.example/indexnow", "https://second.example/indexnow"]
    secret = "secret-token"

    def send(endpoint: str) -> Response:
        if endpoint == endpoints[0]:
            raise ConnectionError(f"Connection failed for {secret}")
        return make_response(HTTPStatus.OK)

    with caplog.at_level(logging.INFO, logger="index_now.submit.fallback"):
        status_code = submit_with_fallback(endpoints, send, "Submitted", "Failed")

    assert status_code == HTTPStatus.OK
    assert f"Endpoint {endpoints[0]} failed with ConnectionError" in caplog.messages
    assert secret not in caplog.text
