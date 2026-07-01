from pathlib import Path
from logger import get_logger
import pandas as pd
from exceptions import TransformError

logger = get_logger(__name__, Path("logs/errors.log"))

def transform(data: dict, fetched_at: str) -> list[dict]:
    """
    Validates and transforms bad exchange data.

    Args:
        data (dict): Raw exchange data.
        fetched_at (str): Date where the data was fetched.

    Returns:
        list[dict]: Clean exchange data.
    """
    try: 
        if not data["rates"]:
            logger.error("There is no rates to transform.")
            raise TransformError("There is no rates to transform.")
        rows = []
        for currency, rate in data["rates"].items():
            rows.append({
                "date": data["date"], 
                "base_currency": data["base"], 
                "target_currency": currency,
                "rate": rate,
                "fetched_at": fetched_at
            })

        df = pd.DataFrame(rows)

        if df.isnull().any().any():
            logger.error("Null values found after transformation.")
            raise TransformError("Null values found after transformation.")
        else:
            logger.info(f"{len(df)} rows successfully transformed.")
            return df.to_dict(orient="records")
    except KeyError as e:
        logger.error(f"Key: {e} not found.")
        raise TransformError(f"Key: {e} not found.") from e