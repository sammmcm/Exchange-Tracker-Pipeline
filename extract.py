from pathlib import Path
from logger import get_logger
from typing import NamedTuple
import requests
from datetime import datetime
from exceptions import ExtractionError

logger = get_logger(__name__, Path("logs/errors.log"))
BASE_URL = "https://api.frankfurter.dev/v1/latest"

class ExtractResult(NamedTuple):
    data: dict
    fetched_at: str

def extract(base: str, symbols: list[str]) -> ExtractResult:
    """
    Extracts the raw exchange rates data from the API https://api.frankfurter.dev/v1/latest.

    Args:
        base (str): The base currency.
        symbols (list[str]): The list of the currency rates to filter.

    Returns:
        ExtractResult: Named tuple with fields:
            - data (dict): Raw exchange rates from the API.
            - fetched_at (str): ISO 8601 timestamp of when the data was fetched.
    """
    try:
        symbols_str = ','.join(symbols)

        response = requests.get(
            BASE_URL,
            params={"base": base, "symbols": symbols_str},
            timeout=(3, 10)
        )
        fetched_at = datetime.now().isoformat()

        response.raise_for_status()

        if response.status_code == 200:
            data = response.json()
            logger.info(f"Successful fetch from {BASE_URL}?base={base}&symbols={symbols_str}")
            return ExtractResult(data=data, fetched_at=fetched_at)
        
        else:
            logger.error(f"HTTP {response.status_code} for {BASE_URL}?base={base}&symbols={symbols_str}")
            raise ExtractionError(f"HTTP {response.status_code} for {BASE_URL}?base={base}&symbols={symbols_str}")
        
    except requests.Timeout as e:
        logger.error(f"Fetch time out for {BASE_URL}?base={base}&symbols={symbols_str}")
        raise ExtractionError(f"Fetch time out for {BASE_URL}?base={base}&symbols={symbols_str}") from e
    
    except requests.ConnectionError as e:
        logger.error(f"Could not connect to {BASE_URL} for base={base} and symbols={symbols_str}")
        raise ExtractionError(f"Could not connect to {BASE_URL} for base={base} and symbols={symbols_str}") from e
    
    except requests.HTTPError as e:
        logger.error(f"HTTP {e.response.status_code} for base={base} and symbols={symbols_str}")
        raise ExtractionError(f"HTTP {e.response.status_code} for base={base} and symbols={symbols_str}") from e
    
    except requests.JSONDecodeError as e:
        logger.error(f"Invalid JSON response for base={base} and symbols={symbols_str}")
        raise ExtractionError(f"Invalid JSON response for base={base} and symbols={symbols_str}") from e