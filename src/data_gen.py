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


if __name__ == "__main__":
    users_df = make_users()
    print(users_df.head())
    print(len(users_df), "users")