-- Run as the database owner. The server connects as portfolio_reader, which can only read.
CREATE TABLE IF NOT EXISTS securities (
    ticker  text PRIMARY KEY,
    company text NOT NULL,
    sector  text NOT NULL
);
CREATE TABLE IF NOT EXISTS quotes (
    ticker   text NOT NULL REFERENCES securities,
    day      date NOT NULL,
    close    numeric(12,2) NOT NULL CHECK (close > 0),
    volume   bigint NOT NULL CHECK (volume >= 0),
    PRIMARY KEY (ticker, day)
);
CREATE TABLE IF NOT EXISTS portfolios (
    portfolio_id integer PRIMARY KEY,
    name         text NOT NULL
);
CREATE TABLE IF NOT EXISTS holdings (
    portfolio_id integer NOT NULL REFERENCES portfolios,
    ticker       text NOT NULL REFERENCES securities,
    quantity     integer NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (portfolio_id, ticker)
);

DO $$ BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'portfolio_reader') THEN
        CREATE ROLE portfolio_reader LOGIN;
    END IF;
END $$;
ALTER ROLE portfolio_reader SET default_transaction_read_only = on;
ALTER ROLE portfolio_reader SET statement_timeout = '5s';
GRANT USAGE ON SCHEMA public TO portfolio_reader;
GRANT SELECT ON securities, quotes, portfolios, holdings TO portfolio_reader;
