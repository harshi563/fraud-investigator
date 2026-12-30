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

def random_2025_date():
    return datetime(2025, 1, 1) + timedelta(days=random.randint(0, 364))


def make_devices(count=800):
    devices = []
    for i in range(1, count + 1):
        os_family = random.choice(["Android", "iOS", "Windows", "macOS"])
        devices.append({
            "device_id": f"D{i:04d}",
            "device_type": "mobile" if os_family in ["Android", "iOS"] else "desktop",
            "os_family": os_family,
            "is_emulator": random.random() < 0.02,
            "first_seen_at": random_2025_date(),
        })
    return pd.DataFrame(devices)


def make_ips():
    # very few university IPs, so lots of students will end up sharing each one
    counts = {"residential": 500, "mobile": 100, "datacenter": 40, "university_wifi": 5}

    ips = []
    for network_type, count in counts.items():
        for _ in range(count):
            number = len(ips)
            ips.append({
                "ip_address": f"10.0.{number // 250}.{number % 250 + 1}",
                "country": random.choice(["IN", "US", "GB", "SG"]),
                "network_type": network_type,
                "is_vpn_proxy": network_type == "datacenter" and random.random() < 0.7,
                "first_seen_at": random_2025_date(),
            })
    return pd.DataFrame(ips)

def make_merchants(count=100):
    merchants = []
    for i in range(1, count + 1):
        category = random.choice(["grocery", "electronics", "travel", "gaming", "gift_cards"])
        merchants.append({
            "merchant_id": f"M{i:03d}",
            "merchant_name": f"Shop {i}",
            "category": category,
            "country": random.choice(["IN", "US", "GB", "SG"]),
            "description": f"Online {category.replace('_', ' ')} store",
            "created_at": random_2025_date(),
        })
    return pd.DataFrame(merchants)

if __name__ == "__main__":
    users_df = make_users()
    accounts_df = make_accounts(users_df)
    cards_df = make_cards(accounts_df, users_df)

    print(accounts_df.head())
    print(cards_df.head())
    print(len(users_df), "users,", len(accounts_df), "accounts,", len(cards_df), "cards")
    
    devices_df = make_devices()
    ips_df = make_ips()
    merchants_df = make_merchants()
    print(len(devices_df), "devices,", len(ips_df), "ips,", len(merchants_df), "merchants")
    print(ips_df["network_type"].value_counts())