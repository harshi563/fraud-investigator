import random
from datetime import datetime, timedelta

import pandas as pd

from src.db import build_database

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

def make_normal_transactions(accounts_df, cards_df, devices_df, ips_df, merchants_df, count=4850):
    spend = dict(zip(accounts_df["account_id"], accounts_df["avg_monthly_spend"]))

    # give every account its own usual device
    picked = random.sample(list(devices_df["device_id"]), len(accounts_df))
    own_device = dict(zip(accounts_df["account_id"], picked))

    # families share a computer, so two accounts can have the same device
    family = random.sample(list(accounts_df["account_id"]), 80)
    for first, second in zip(family[:40], family[40:]):
        own_device[second] = own_device[first]

    # some people get a new device, so a new device alone doesn't mean fraud
    spare = list(devices_df[~devices_df["device_id"].isin(picked)]["device_id"])
    switchers = random.sample(list(accounts_df["account_id"]), 60)
    new_device = dict(zip(switchers, random.sample(spare, 60)))
    switch_date = {a: datetime(2026, 4, 1) + timedelta(days=random.randint(0, 182)) for a in switchers}

    ips_by_type = ips_df.groupby("network_type")["ip_address"].apply(list).to_dict()
    usual_ip = {}
    for account_id in accounts_df["account_id"]:
        network = random.choices(["residential", "mobile", "university_wifi"], weights=[65, 25, 10])[0]
        usual_ip[account_id] = random.choice(ips_by_type[network])

    cards = list(cards_df.itertuples())
    merchant_ids = list(merchants_df["merchant_id"])

    payments = []
    for _ in range(count):
        card = random.choice(cards)
        ip = usual_ip[card.account_id]
        # some honest people use a VPN too
        if random.random() < 0.03:
            ip = random.choice(ips_by_type["datacenter"])

        # starts in April 2026, after every account and card exists
        when = datetime(2026, 4, 1) + timedelta(seconds=random.randint(0, 183 * 86400))
        device_id = own_device[card.account_id]
        if card.account_id in new_device and when >= switch_date[card.account_id]:
            device_id = new_device[card.account_id]

        payments.append({
            "account_id": card.account_id,
            "card_id": card.card_id,
            "device_id": device_id,
            "ip_address": ip,
            "merchant_id": random.choice(merchant_ids),
            # mostly small amounts, sometimes a big one
            "amount_usd": round(spend[card.account_id] / 20 * random.lognormvariate(0, 0.6), 2),
            "currency": "USD",
            "txn_timestamp": when,
            "status": "approved",
            "is_fraud": False,
            "fraud_type": None,
        })
    return pd.DataFrame(payments)

def make_payment(card, device_id, ip, merchant_id, amount, when, fraud_type):
    return {
        "account_id": card.account_id,
        "card_id": card.card_id,
        "device_id": device_id,
        "ip_address": ip,
        "merchant_id": merchant_id,
        "amount_usd": round(amount, 2),
        "currency": "USD",
        "txn_timestamp": when,
        "status": "approved",
        "is_fraud": True,
        "fraud_type": fraud_type,
    }


def make_fraud_transactions(normal_df, accounts_df, cards_df, devices_df, ips_df, merchants_df):
    spend = dict(zip(accounts_df["account_id"], accounts_df["avg_monthly_spend"]))
    cards = list(cards_df.itertuples())
    merchant_ids = list(merchants_df["merchant_id"])
    home_ips = list(ips_df[ips_df["network_type"].isin(["residential", "mobile"])]["ip_address"])
    # devices that no honest payment has used
    new_devices = list(devices_df[~devices_df["device_id"].isin(normal_df["device_id"])]["device_id"])

    payments = []

    # spread the cases over the six months, so early and late data both have fraud
    for ring in range(10):
        start = datetime(2026, 4, 1) + timedelta(days=ring * 18 + random.randint(0, 10))
        device_id = random.choice(new_devices)
        ip = random.choice(home_ips)
        members = random.sample(cards, 4)
        for i in range(8):
            when = start + timedelta(minutes=random.randint(0, 3 * 24 * 60))
            payments.append(make_payment(members[i % 4], device_id, ip, random.choice(merchant_ids),
                                         random.uniform(20, 300), when, "fraud_ring"))

    for case in range(14):
        start = datetime(2026, 4, 1) + timedelta(days=case * 13 + random.randint(0, 8),
                                                 hours=random.randint(0, 23))
        card = random.choice(cards)
        device_id = random.choice(new_devices)
        ip = random.choice(home_ips)
        for i in range(5):
            amount = spend[card.account_id] / 20 * random.uniform(2, 8)
            when = start + timedelta(minutes=i * random.randint(2, 10))
            payments.append(make_payment(card, device_id, ip, random.choice(merchant_ids),
                                         amount, when, "account_takeover"))

    return pd.DataFrame(payments)


def combine_payments(normal_df, fraud_df):
    all_df = pd.concat([normal_df, fraud_df]).sort_values("txn_timestamp").reset_index(drop=True)
    # number them after sorting, so the ID doesn't give away which ones are fraud
    all_df.insert(0, "txn_id", [f"T{i:05d}" for i in range(1, len(all_df) + 1)])
    return all_df

def save_to_database(tables):
    con = build_database()
    # order matters: a row can only point to rows that are already saved
    for name, df in tables.items():
        con.execute(f"INSERT INTO {name} BY NAME SELECT * FROM df")
        count = con.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        print(name, count)
    con.close()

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

    normal_df = make_normal_transactions(accounts_df, cards_df, devices_df, ips_df, merchants_df)
    print(normal_df.head())
    print(len(normal_df), "normal payments")

    fraud_df = make_fraud_transactions(normal_df, accounts_df, cards_df, devices_df, ips_df, merchants_df)
    transactions_df = combine_payments(normal_df, fraud_df)
    print(len(transactions_df), "payments in total")
    print(transactions_df["fraud_type"].value_counts())

    save_to_database({
        "users": users_df,
        "accounts": accounts_df,
        "cards": cards_df,
        "devices": devices_df,
        "ips": ips_df,
        "merchants": merchants_df,
        "transactions": transactions_df,
    })