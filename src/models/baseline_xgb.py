from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from itertools import product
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

def tune_model(train, val, columns):
    best_model, best_score = None, 0
    for depth, rate, weight in product([2, 3, 4], [0.03, 0.1], [1, 5]):
        # weight above 1 makes missing a fraud case cost more
        model = XGBClassifier(n_estimators=100, max_depth=depth, learning_rate=rate,
                              scale_pos_weight=weight, random_state=42)
        model.fit(train[columns], train["is_fraud"])
        score = average_precision_score(val["is_fraud"], model.predict_proba(val[columns])[:, 1])
        if score > best_score:
            best_model, best_score = model, score
    return best_model, best_score

def calibrate(model, val, columns):
    # Platt scaling: a small second model that turns raw scores into better probabilities
    raw = model.predict(val[columns], output_margin=True).reshape(-1, 1)
    return LogisticRegression().fit(raw, val["is_fraud"])

if __name__ == "__main__":
    train, val, test = split_by_time(load_data())

    for name, part in [("train", train), ("val", val), ("test", test)]:
        print(name, len(part), "payments,", part["is_fraud"].sum(), "fraud")

    # same settings are tried with and without the graph feature, so the comparison is fair
    for name, columns in [("without graph", FEATURES), ("with graph", FEATURES + [GRAPH_FEATURE])]:
        # the test part stays untouched until we finish changing the model
        model, score = tune_model(train, val, columns)
        scores = model.predict_proba(val[columns])[:, 1]

        print(name)
        print("  val PR-AUC:", round(score, 3))
        print("  val ROC-AUC:", round(roc_auc_score(val["is_fraud"], scores), 3))
        print("  depth:", model.get_params()["max_depth"],
              "rate:", model.get_params()["learning_rate"],
              "weight:", model.get_params()["scale_pos_weight"])
        
        platt = calibrate(model, val, columns)
        raw = model.predict(val[columns], output_margin=True).reshape(-1, 1)
        calibrated = platt.predict_proba(raw)[:, 1]
        print("  Brier before:", round(brier_score_loss(val["is_fraud"], scores), 4))
        print("  Brier after:", round(brier_score_loss(val["is_fraud"], calibrated), 4))