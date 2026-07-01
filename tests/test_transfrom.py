import pytest
from transform import transform
from exceptions import TransformError

@pytest.fixture
def valid_data():
    return {"base": "USD", "date": "2026-06-23", "rates": {"MXN": 18.3, "GBP": 0.79, "JPY": 144.2}}

def test_transform_valid_data(valid_data):
    result = transform(valid_data, fetched_at="2026-06-26")
    assert len(result) == 3
    assert result[0] == {
        "date": "2026-06-23",
        "base_currency": "USD",
        "target_currency": "MXN",
        "rate": 18.3,
        "fetched_at": "2026-06-26"
    }

def test_transform_missing_rates(valid_data):
    valid_data["rates"] = {}
    
    with pytest.raises(TransformError, match="There is no rates"):
        transform(valid_data, fetched_at="2026-06-26")

def test_transform_nulls_values(valid_data):
    valid_data["rates"]["GBP"] = None

    with pytest.raises(TransformError, match="Null values found"):
        transform(valid_data, fetched_at="2026-06-26")

# key error
def test_transform_key_error():
    data = {"base": "USD", "rates": {"MXN": 18.3, "GBP": 0.79, "JPY": 144.2}}

    with pytest.raises(TransformError, match="Key: 'date' not found"):
        transform(data, fetched_at="2026-06-26")