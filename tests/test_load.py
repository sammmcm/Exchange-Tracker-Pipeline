from unittest.mock import patch, MagicMock
from load import load
import psycopg2
import pytest
from exceptions import LoadError

@patch("load.execute_values")
@patch("load.psycopg2.connect")
def test_load_successful(mock_connect, mock_execute_values):
    fake_conn = MagicMock()
    fake_cursor = MagicMock()

    fake_conn.cursor.return_value.__enter__.return_value = fake_cursor
    mock_connect.return_value.__enter__.return_value = fake_conn

    load([{"date": "2026-06-23", "base_currency": "USD", "target_currency": "MXN", "rate": 18.3, "fetched_at": "2026-06-29"}])

    mock_execute_values.assert_called_once_with(fake_cursor, """
                    INSERT INTO exchange_rates (date, base_currency, target_currency, rate, fetched_at)
                    VALUES %s
                    ON CONFLICT (date, base_currency, target_currency)
                    DO UPDATE SET rate = EXCLUDED.rate, fetched_at = EXCLUDED.fetched_at
                """, [("2026-06-23", "USD", "MXN", 18.3, "2026-06-29")])
    
@patch("load.execute_values")
@patch("load.psycopg2.connect")
def test_load_db_error(mock_connect, mock_execute_values):
    fake_conn = MagicMock()
    fake_cursor = MagicMock()

    fake_conn.cursor.return_value.__enter__.return_value = fake_cursor
    mock_connect.return_value.__enter__.return_value = fake_conn

    mock_execute_values.side_effect = psycopg2.Error("connection failed")

    with pytest.raises(LoadError, match="DB Error"):
        load([{"date": "2026-06-23", "base_currency": "USD", "target_currency": "MXN", "rate": 18.3, "fetched_at": "2026-06-29"}])

@patch("load.execute_values")
@patch("load.psycopg2.connect")
def test_load_conn_error(mock_connect, mock_execute_values):
    mock_connect.side_effect = psycopg2.Error("could not connect")

    with pytest.raises(LoadError, match="DB Error"):
        load([{"date": "2026-06-23", "base_currency": "USD", "target_currency": "MXN", "rate": 18.3, "fetched_at": "2026-06-29"}])

    mock_execute_values.assert_not_called()