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