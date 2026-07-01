CREATE TABLE IF NOT EXISTS exchange_rates (
    exchange_id SERIAL PRIMARY KEY,
    date DATE NOT NULL,
    base_currency VARCHAR(3) NOT NULL,
    target_currency VARCHAR(3) NOT NULL,
    rate NUMERIC(12, 6) NOT NULL,
    fetched_at TIMESTAMP NOT NULL,
    UNIQUE (date, base_currency, target_currency)
);