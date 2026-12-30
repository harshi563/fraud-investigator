-- how many times was this card used in the 24 hours before this payment?
SELECT
    txn_id,
    card_id,
    txn_timestamp,
    COUNT(*) OVER (
        PARTITION BY card_id
        ORDER BY txn_timestamp
        -- stop just before now, so a payment never counts itself
        RANGE BETWEEN INTERVAL 24 HOURS PRECEDING
              AND INTERVAL 1 MICROSECOND PRECEDING
    ) AS card_txns_24h
FROM transactions
ORDER BY txn_timestamp, txn_id