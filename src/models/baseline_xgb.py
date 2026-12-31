import duckdb
from sklearn.metrics import average_precision_score, roc_auc_score
from xgboost import XGBClassifier

FEATURES = ["amount_usd", "card_txns_24h", "amount_vs_usual", "times_device_used"]
GRAPH_FEATURE = "other_cards_on_device"

def load_data():
    con = duckdb.connect("data/processed/fraud.duckdb", read_only=True)
    features = con.execute(open("sql/risk_queries.sql").read()).df()
    labels = con.execute("SELECT txn_id, is_fraud FROM transactions").df()
    con.close()
    # the label is joined here, so it can never slip into the feature query
    return features.merge(labels, on="txn_id").sort_values(["txn_timestamp", "txn_id"])


def split_by_time(df):
    # oldest 60% to train, next 20% to validate, newest 20% to test
    first_cut = df["txn_timestamp"].quantile(0.6)
    second_cut = df["txn_timestamp"].quantile(0.8)

    train = df[df["txn_timestamp"] <= first_cut]
    val = df[(df["txn_timestamp"] > first_cut) & (df["txn_timestamp"] <= second_cut)]
    test = df[df["txn_timestamp"] > second_cut]
    return train, val, test


if __name__ == "__main__":
    train, val, test = split_by_time(load_data())

    for name, part in [("train", train), ("val", val), ("test", test)]:
        print(name, len(part), "payments,", part["is_fraud"].sum(), "fraud")

        # same model with and without the graph feature, so the comparison is fair
    for name, columns in [("without graph", FEATURES), ("with graph", FEATURES + [GRAPH_FEATURE])]:
        model = XGBClassifier(n_estimators=100, max_depth=3, learning_rate=0.1, random_state=42)
        model.fit(train[columns], train["is_fraud"])

        # the test part stays untouched until we finish changing the model
        scores = model.predict_proba(val[columns])[:, 1]
        print(name)
        print("  val PR-AUC:", round(average_precision_score(val["is_fraud"], scores), 3))
        print("  val ROC-AUC:", round(roc_auc_score(val["is_fraud"], scores), 3))