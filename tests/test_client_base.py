"""Tests for the base API client functionality."""

import pytest
import requests
import requests_mock

from ndp_ep.client_base import APIClientBase


class TestAPIClientBase:
    """Test cases for APIClientBase class."""

    def test_ensure_protocol_adds_http_when_missing(self):
        """Test that _ensure_protocol adds http:// when missing."""
        url = "example.com"
        result = APIClientBase._ensure_protocol(url)
        assert result == "http://example.com"

    def test_ensure_protocol_keeps_existing_protocol(self):
        """Test that _ensure_protocol keeps existing protocol."""
        url = "https://example.com"
        result = APIClientBase._ensure_protocol(url)
        assert result == "https://example.com"

    def test_init_with_token(self):
        """Test initialization with token."""
        with requests_mock.Mocker() as m:
            m.get("http://example.com", status_code=200)
            # Mock the status endpoint for version checking
            m.get(
                "http://example.com/status/",
                json={"version": "1.0.0"},
                status_code=200,
            )
            client = APIClientBase(
                base_url="http://example.com", token="test-token"
            )
            assert client.token == "test-token"
            assert (
                client.session.headers["Authorization"] == "Bearer test-token"
            )

    def test_init_without_auth_checks_api_availability(self):
        """Test initialization without auth checks API availability."""
        with requests_mock.Mocker() as m:
            m.get("http://example.com", status_code=200)
            client = APIClientBase(base_url="http://example.com")
            assert client.token is None

    def test_check_api_availability_connection_error(self):
        """Test _check_api_availability with connection error."""
        with requests_mock.Mocker() as m:
            m.get(
                "http://example.com", exc=requests.exceptions.ConnectionError
            )
            with pytest.raises(ValueError, match="Failed to connect"):
                APIClientBase(base_url="http://example.com")

    def test_check_api_availability_http_error(self):
        """Test _check_api_availability with HTTP error."""
        with requests_mock.Mocker() as m:
            m.get("http://example.com", status_code=500)
            with pytest.raises(
                ValueError, match="API connection check failed"
            ):
                APIClientBase(base_url="http://example.com")

    def test_check_api_availability_request_exception(self):
        """Test _check_api_availability with general request exception."""
        with requests_mock.Mocker() as m:
            m.get(
                "http://example.com",
                exc=requests.exceptions.RequestException("Test error"),
            )
            with pytest.raises(
                ValueError, match="An error occurred while attempting"
            ):
                APIClientBase(base_url="http://example.com")

    def test_base_url_strips_trailing_slash(self):
        """Test that base_url strips trailing slash."""
        with requests_mock.Mocker() as m:
            m.get("http://example.com", status_code=200)
            client = APIClientBase(base_url="http://example.com/")
            assert client.base_url == "http://example.com"
