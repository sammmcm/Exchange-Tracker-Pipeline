from unittest.mock import patch, Mock
from extract import extract
import pytest
from exceptions import ExtractionError
import requests

@patch("extract.requests.get")
def test_extract_success(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "base": "USD",
        "date": "2026-06-23",
        "rates": {
            "MXN": 18.3,
            "GBP": 0.79,
            "JPY": 144.2
        }
    }
    mock_get.return_value = mock_response

    result = extract(base="USD", symbols=["MXN", "GBP", "JPY"])

    mock_get.assert_called_once()
    assert result.data == mock_response.json.return_value

@patch("extract.requests.get")
def test_extract_failure(mock_get):
    mock_response = Mock()
    mock_response.status_code = 201
    mock_get.return_value = mock_response

    with pytest.raises(ExtractionError, match="HTTP 201 for"):
        extract(base="USD", symbols=["MXN", "GBP", "JPY"])
    
    mock_get.assert_called_once()

@patch("extract.requests.get")
def test_extract_timeout(mock_get):
    mock_get.side_effect = requests.Timeout("time out error")

    with pytest.raises(ExtractionError, match="Fetch time out for"):
        extract(base="USD", symbols=["MXN", "GBP", "JPY"])
    
    mock_get.assert_called_once()

@patch("extract.requests.get")
def test_extract_connection_error(mock_get):
    mock_get.side_effect = requests.ConnectionError("connection error")

    with pytest.raises(ExtractionError, match="Could not connect to"):
        extract(base="USD", symbols=["MXN", "GBP", "JPY"])

    mock_get.assert_called_once()

@patch("extract.requests.get")
def test_extract_http_error(mock_get):
    fake_http_error = requests.HTTPError("403 Client Error")
    fake_http_error.response = Mock(status_code=403)

    mock_response = Mock()
    mock_response.raise_for_status.side_effect = fake_http_error
    mock_get.return_value = mock_response

    with pytest.raises(ExtractionError, match="HTTP 403 for"):
        extract(base="USD", symbols=["MXN", "GBP", "JPY"])

    mock_get.assert_called_once()

@patch("extract.requests.get")
def test_extract_json_decode_error(mock_get):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.side_effect = requests.JSONDecodeError("Expecting value", "invalid JSON", 0)
    mock_get.return_value = mock_response

    with pytest.raises(ExtractionError, match="Invalid JSON response for"):
        extract(base="USD", symbols=["MXN", "GBP", "JPY"])

    mock_get.assert_called_once()