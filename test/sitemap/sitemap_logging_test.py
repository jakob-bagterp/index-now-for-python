import logging
from http import HTTPStatus

from pytest import LogCaptureFixture, MonkeyPatch
from requests import Response

from index_now import SitemapFilter
from index_now.model.authentication import IndexNowAuthentication
from index_now.submit.sitemap.filter.sitemap import SitemapUrl, filter_sitemap_urls
from index_now.submit.sitemap.parse import parse_sitemap_xml_and_get_urls
from index_now.submit.sitemap.submit import _report_sitemap_failure, submit_sitemap_to_index_now


def test_invalid_sitemap_logs_exception_type_without_content(caplog: LogCaptureFixture) -> None:
    secret = "private-sitemap-content"

    with caplog.at_level(logging.WARNING, logger="index_now.submit.sitemap.parse"):
        urls = parse_sitemap_xml_and_get_urls(secret)

    assert urls == []
    assert caplog.messages == ["Invalid sitemap XML (XMLSyntaxError)"]
    assert secret not in caplog.text


def test_sitemap_filter_logs_empty_result_with_sitemap_and_filter_settings(caplog: LogCaptureFixture) -> None:
    private_pattern = "private-filter-pattern"
    urls = [SitemapUrl(loc="https://example.com/private-page")]

    with caplog.at_level(logging.INFO, logger="index_now.submit.sitemap.filter.sitemap"):
        filtered_urls = filter_sitemap_urls(
            urls,
            SitemapFilter(contains=private_pattern),
            sitemap_location="https://example.com/sitemap.xml?token=private-sitemap-token",
        )

    assert filtered_urls == []
    assert caplog.messages == [
        "Sitemap filtering produced no URLs "
        "(sitemap=https://example.com/sitemap.xml?token=private-sitemap-token, input_count=1, "
        "filters={'contains': 'private-filter-pattern'})"
    ]
    assert private_pattern in caplog.text
    assert "private-sitemap-token" in caplog.text


def test_sitemap_failure_logs_location_and_status_without_response_body(caplog: LogCaptureFixture) -> None:
    private_token = "private-sitemap-token"
    private_response_body = "private-sitemap-response"
    response = Response()
    response.status_code = HTTPStatus.NOT_FOUND
    response._content = private_response_body.encode()

    with caplog.at_level(logging.WARNING, logger="index_now.submit.sitemap.submit"):
        status_code = _report_sitemap_failure(f"https://example.com/sitemap.xml?token={private_token}", response)

    assert status_code == HTTPStatus.NOT_FOUND
    assert caplog.messages == [
        f"Request returned HTTP status 404 for sitemap: https://example.com/sitemap.xml?token={private_token}"
    ]
    assert private_token in caplog.text
    assert private_response_body not in caplog.text


def test_sitemap_submission_logs_url_count_with_sitemap_location(
    caplog: LogCaptureFixture, monkeypatch: MonkeyPatch
) -> None:
    private_data = "private-sitemap-token"
    sitemap_location = f"https://example.com/sitemap.xml?token={private_data}"
    response = Response()
    response.status_code = HTTPStatus.OK
    response._content = (
        b'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        b"<url><loc>https://example.com/page</loc></url>"
        b"</urlset>"
    )
    monkeypatch.setattr("index_now.submit.sitemap.submit.http_client.get", lambda *args, **kwargs: response)
    monkeypatch.setattr(
        "index_now.submit.sitemap.submit.submit_urls_to_index_now", lambda *args, **kwargs: HTTPStatus.ACCEPTED
    )
    authentication = IndexNowAuthentication(
        host="example.com", api_key="test-key", api_key_location="https://example.com/test-key.txt"
    )

    with caplog.at_level(logging.INFO, logger="index_now.submit.sitemap.submit"):
        status_code = submit_sitemap_to_index_now(authentication, sitemap_location)

    assert status_code == HTTPStatus.ACCEPTED
    assert caplog.messages == [f"Prepared 1 URL(s) from sitemap: {sitemap_location}"]
    assert private_data in caplog.text
