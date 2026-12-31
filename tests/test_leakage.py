import duckdb

from src.models.baseline_xgb import FEATURES, load_data, split_by_time


def test_features_ignore_future_payments():
    query = open("sql/risk_queries.sql").read()
    con = duckdb.connect()
    con.execute("ATTACH 'data/processed/fraud.duckdb' AS real (READ_ONLY)")
    con.execute("CREATE TABLE transactions AS SELECT * FROM real.transactions")

    before = con.execute(query).df()
    cutoff = before["txn_timestamp"].quantile(0.5)

    # delete the future, then the past rows should get exactly the same features
    con.execute("DELETE FROM transactions WHERE txn_timestamp > ?", [cutoff])
    after = con.execute(query).df()

    expected = before[before["txn_timestamp"] <= cutoff].reset_index(drop=True)
    assert len(after) > 0
    assert after.equals(expected)


def test_split_is_in_time_order():
    train, val, test = split_by_time(load_data())
    assert train["txn_timestamp"].max() < val["txn_timestamp"].min()
    assert val["txn_timestamp"].max() < test["txn_timestamp"].min()


def test_answers_are_not_features():
    assert "is_fraud" not in FEATURES
    assert "fraud_type" not in FEATURES