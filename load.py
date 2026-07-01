from pathlib import Path
from logger import get_logger
from exceptions import LoadError
from dotenv import load_dotenv
import os
import psycopg2
from psycopg2.extras import execute_values

logger = get_logger(__name__, Path("logs/errors.log"))

load_dotenv()

def load(data: list[dict]) -> None:
    """
    Loads the clean data into the table exchange_rates.

    Args:
        data (lsit[dict]): Clean exchange data.

    Returns:
        None
    """
    conn = None
    try:
        structured_data = [
            (row["date"], row["base_currency"], row["target_currency"], row["rate"], row["fetched_at"])
            for row in data
        ]

        with psycopg2.connect(
            host=os.getenv("DB_HOST"),
            port=os.getenv("DB_PORT"),
            dbname=os.getenv("DB_NAME"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD")
        ) as conn:
            with conn.cursor() as cursor:
                execute_values(cursor, """
                    INSERT INTO exchange_rates (date, base_currency, target_currency, rate, fetched_at)
                    VALUES %s
                    ON CONFLICT (date, base_currency, target_currency)
                    DO UPDATE SET rate = EXCLUDED.rate, fetched_at = EXCLUDED.fetched_at
                """, structured_data)
                logger.info(f"Inserted {cursor.rowcount} rows into exchange_rates")
    except psycopg2.Error as e:
        logger.error(f"DB Error: {e}")
        raise LoadError(f"DB Error: {e}") from e
    finally:
        if conn:
            conn.close()