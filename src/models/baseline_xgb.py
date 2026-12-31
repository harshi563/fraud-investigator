import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss
from itertools import product
import duckdb
from sklearn.metrics import average_precision_score, roc_auc_score
from xgboost import XGBClassifier
from sklearn.metrics import roc_curve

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

def recall_at(y, probs, max_false_alarms):
    false_alarm_rate, recall, _ = roc_curve(y, probs)
    return recall[false_alarm_rate <= max_false_alarms].max()


def calibration_error(y, probs):
    # ECE: in each score group, compare the average score with the real fraud rate
    groups = np.minimum((probs * 10).astype(int), 9)
    error = 0
    for group in range(10):
        rows = groups == group
        if rows.any():
            error += rows.mean() * abs(y[rows].mean() - probs[rows].mean())
    return error


def bootstrap_gain(y, without_graph, with_graph):
    # re-pick the test rows 1000 times to see how much the gain could move by luck
    rng = np.random.default_rng(42)
    gains = []
    for _ in range(1000):
        rows = rng.integers(0, len(y), len(y))
        gains.append(average_precision_score(y[rows], with_graph[rows])
                     - average_precision_score(y[rows], without_graph[rows]))
    return np.percentile(gains, [2.5, 97.5])

if __name__ == "__main__":
    train, val, test = split_by_time(load_data())
    y = test["is_fraud"].to_numpy().astype(int)
    test_probs = {}

    for name, columns in [("without graph", FEATURES), ("with graph", FEATURES + [GRAPH_FEATURE])]:
        model, _ = tune_model(train, val, columns)
        platt = calibrate(model, val, columns)
        raw = model.predict(test[columns], output_margin=True).reshape(-1, 1)
        probs = platt.predict_proba(raw)[:, 1]
        test_probs[name] = probs

        print(name)
        print("  test PR-AUC:", round(average_precision_score(y, probs), 3))
        print("  test ROC-AUC:", round(roc_auc_score(y, probs), 3))
        print("  recall at 1% false alarms:", round(recall_at(y, probs, 0.01), 3))
        print("  recall at 5% false alarms:", round(recall_at(y, probs, 0.05), 3))
        print("  Brier:", round(brier_score_loss(y, probs), 4))
        print("  ECE:", round(calibration_error(y, probs), 4))

    low, high = bootstrap_gain(y, test_probs["without graph"], test_probs["with graph"])
    print("PR-AUC gain from graph, 95% range:", round(low, 3), "to", round(high, 3))