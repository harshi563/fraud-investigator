-- past-only features: each one looks only at payments before the current one
SELECT
    txn_id,
    card_id,
    account_id,
    txn_timestamp,
    amount_usd,

    -- times this card was used in the previous 24 hours
    COUNT(*) OVER (
        PARTITION BY card_id
        ORDER BY txn_timestamp
        RANGE BETWEEN INTERVAL 24 HOURS PRECEDING
              AND INTERVAL 1 MICROSECOND PRECEDING
    ) AS card_txns_24h,

    -- this amount divided by the account's earlier average
    amount_usd / AVG(amount_usd) OVER (
        PARTITION BY account_id
        ORDER BY txn_timestamp
        RANGE BETWEEN UNBOUNDED PRECEDING
              AND INTERVAL 1 MICROSECOND PRECEDING
    ) AS amount_vs_usual,

    -- earlier payments by this account on this device, 0 means it is new
    COUNT(*) OVER (
        PARTITION BY account_id, device_id
        ORDER BY txn_timestamp
        RANGE BETWEEN UNBOUNDED PRECEDING
              AND INTERVAL 1 MICROSECOND PRECEDING
    ) AS times_device_used,

    -- graph link: other cards that used this device earlier
    (SELECT COUNT(DISTINCT p.card_id) FROM transactions p
     WHERE p.device_id = t.device_id
       AND p.card_id <> t.card_id
       AND p.txn_timestamp < t.txn_timestamp) AS other_cards_on_device
FROM transactions t
ORDER BY txn_timestamp, txn_id