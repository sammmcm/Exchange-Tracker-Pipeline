from exceptions import PipelineError
from logger import get_logger
from pathlib import Path
from extract import extract
from transform import transform
from load import load

logger = get_logger(__name__, Path("logs/errors.log"))

def run() -> None:
    try:
        raw = extract(base="USD", symbols=["MXN", "GBP", "JPY"])
        clean = transform(raw.data, raw.fetched_at)
        load(clean)
        logger.info("Pipeline completed successfully.")
    except PipelineError as e:
        logger.critical(f"Pipeline failed: {e}")

if __name__ == "__main__":
    run()