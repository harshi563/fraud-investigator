import random
from datetime import datetime, timedelta

import pandas as pd

# same seed = same fake data on every run
random.seed(42)

FIRST_NAMES = ["Aarav", "Diya", "Kabir", "Meera", "Rohan", "Sara", "Vivaan", "Anaya"]
LAST_NAMES = ["Sharma", "Verma", "Iyer", "Khan", "Patel", "Das", "Reddy", "Singh"]


def make_users(count=500):
    users = []
    for i in range(1, count + 1):
        joined = datetime(2025, 1, 1) + timedelta(days=random.randint(0, 364))
        users.append({
            "user_id": f"U{i:04d}",
            "full_name": f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}",
            "email_domain": random.choice(["gmail.com", "yahoo.com", "outlook.com"]),
            "country": random.choice(["IN", "US", "GB", "SG"]),
            "is_verified": random.random() < 0.9,  # about 9 in 10
            "created_at": joined,
        })
    return pd.DataFrame(users)

def make_accounts(users_df):
    accounts = []
    for user in users_df.itertuples():
        # most people have one account, a few have two
        for _ in range(random.choices([1, 2], weights=[85, 15])[0]):
            accounts.append({
                "account_id": f"A{len(accounts) + 1:04d}",
                "user_id": user.user_id,
                "account_type": random.choice(["personal", "business"]),
                "status": "active",
                "avg_monthly_spend": round(random.uniform(50, 3000), 2),
                "created_at": user.created_at + timedelta(days=random.randint(0, 30)),
            })
    return pd.DataFrame(accounts)

def make_cards(accounts_df, users_df):
    home_country = dict(zip(users_df["user_id"], users_df["country"]))

    cards = []
    for account in accounts_df.itertuples():
        for _ in range(random.choice([1, 2])):
            cards.append({
                "card_id": f"C{len(cards) + 1:04d}",
                "account_id": account.account_id,
                "card_network": random.choice(["visa", "mastercard", "rupay"]),
                "card_last4": f"{random.randint(0, 9999):04d}",
                "issuing_country": home_country[account.user_id],
                "created_at": account.created_at + timedelta(days=random.randint(0, 30)),
            })
    return pd.DataFrame(cards)

if __name__ == "__main__":
    users_df = make_users()
    accounts_df = make_accounts(users_df)
    cards_df = make_cards(accounts_df, users_df)

    print(accounts_df.head())
    print(cards_df.head())
    print(len(users_df), "users,", len(accounts_df), "accounts,", len(cards_df), "cards")