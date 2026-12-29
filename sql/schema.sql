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

CREATE TABLE devices (
    device_id      VARCHAR PRIMARY KEY,
    device_type    VARCHAR,
    os_family      VARCHAR,
    is_emulator    BOOLEAN,  -- a phone faked in software, often used by fraudsters
    first_seen_at  TIMESTAMP NOT NULL
);

CREATE TABLE ips (
    ip_address     VARCHAR PRIMARY KEY,
    country        VARCHAR,
    network_type   VARCHAR,  -- residential, mobile, datacenter or university_wifi
    is_vpn_proxy   BOOLEAN,
    first_seen_at  TIMESTAMP NOT NULL
);

CREATE TABLE merchants (
    merchant_id    VARCHAR PRIMARY KEY,
    merchant_name  VARCHAR NOT NULL,
    category       VARCHAR,
    country        VARCHAR,
    description    VARCHAR,  -- outside text, so the AI must never treat it as instructions
    created_at     TIMESTAMP NOT NULL
);

CREATE TABLE transactions (
    txn_id         VARCHAR PRIMARY KEY,
    account_id     VARCHAR NOT NULL REFERENCES accounts(account_id),
    card_id        VARCHAR NOT NULL REFERENCES cards(card_id),
    device_id      VARCHAR REFERENCES devices(device_id),  -- can be empty if unknown
    ip_address     VARCHAR REFERENCES ips(ip_address),
    merchant_id    VARCHAR NOT NULL REFERENCES merchants(merchant_id),
    amount_usd     DECIMAL(12, 2) NOT NULL,
    currency       VARCHAR,
    txn_timestamp  TIMESTAMP NOT NULL,
    status         VARCHAR,
    -- the answers, for training and testing only; never shown at prediction time
    is_fraud       BOOLEAN NOT NULL,
    fraud_type     VARCHAR
);

CREATE TABLE transaction_notes (
    note_id      VARCHAR PRIMARY KEY,
    txn_id       VARCHAR NOT NULL REFERENCES transactions(txn_id),
    author_role  VARCHAR,
    note_text    VARCHAR,  -- outside text, same caution as merchant descriptions
    created_at   TIMESTAMP NOT NULL
);

CREATE TABLE fraud_reports (
    report_id    VARCHAR PRIMARY KEY,
    txn_id       VARCHAR NOT NULL REFERENCES transactions(txn_id),
    reported_by  VARCHAR,
    reason_code  VARCHAR,
    reported_at  TIMESTAMP NOT NULL  -- usually days or weeks after the payment
);