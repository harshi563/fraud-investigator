-- All data in these tables is simulated

CREATE TABLE users (
    user_id       VARCHAR PRIMARY KEY,
    full_name     VARCHAR NOT NULL,
    email_domain  VARCHAR,
    country       VARCHAR,
    is_verified   BOOLEAN,
    created_at    TIMESTAMP NOT NULL
);

CREATE TABLE accounts (
    account_id         VARCHAR PRIMARY KEY,
    user_id            VARCHAR NOT NULL REFERENCES users(user_id),
    account_type       VARCHAR,
    status             VARCHAR,
    avg_monthly_spend  DECIMAL(12, 2),  -- exact decimals, since it's money
    created_at         TIMESTAMP NOT NULL
);

CREATE TABLE cards (
    card_id          VARCHAR PRIMARY KEY,
    account_id       VARCHAR NOT NULL REFERENCES accounts(account_id),
    card_network     VARCHAR,
    card_last4       VARCHAR,  -- text, so 0042 doesn't turn into 42
    issuing_country  VARCHAR,
    created_at       TIMESTAMP NOT NULL
);