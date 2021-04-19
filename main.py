import re

import mysql.connector
import pickle
from datetime import datetime

env = "PROD"


def connect_to_db(db_config):
    connection = mysql.connector.connect(**db_config)
    return connection


def clean_phone(s):
    """"This is where we actually check and clean the phone numbers"""
    # Patterns
    # 7 digits, no leading 0 - add +649
    # 9 or so digits, leaning 0, replace the leading zero with +64
    fixed = s
    max_length = 12
    if re.search("[a-zA-Z]", s):
        print(f"Not fixing {s} because it contains letters")
        return s

    s = s.translate({ord(i): None for i in "()- "})

    if s == "083210":  # Voicemail
        return s

    if s.startswith("+64"):  # Already good
        fixed = s
        return fixed

    if s.startswith("64"):  # Just forgot the plus
        s = "+" + s
    if s.startswith("44") and len(s) > 10:
        s = "+" + s

    if s.startswith("21"):
        s = "+6421" + s

    if len(s) <= 5 or len(s) >= max_length:
        print(f"Not fixing {s} because it is the wrong length")
        return s

    if 5 < len(s) < max_length:
        if not s.startswith("+64"):
            if len(s) == 7:
                fixed = "+649" + s
            if s.startswith("0"):
                fixed = "+64" + s[1:]
    return fixed


def get_phone_data(connection, data_config):
    last_run = datetime.strptime(data_config["last_run_phone"], "%Y-%m-%d %H:%M:%S")
    max_timestamp = last_run
    q = f"""select
                PatNum,
                HmPhone,
                WkPhone,
                WirelessPhone,
                DateTStamp
        from patient
        where DateTStamp > '{last_run}'
        order by DateTStamp
        desc
    """
    cursor = connection.cursor(dictionary=True)
    cursor.execute(q)
    records = cursor.fetchall()
    print("Total number of patients to check: ", cursor.rowcount)
    for row in records:
        if row["DateTStamp"] > max_timestamp:
            max_timestamp = row["DateTStamp"]
        for task in ["HmPhone", "WkPhone", "WirelessPhone"]:
            original_phone = row[task]
            if original_phone != "":
                cleaned_phone = clean_phone(original_phone)
                if cleaned_phone != row[task]:
                    #                    print(f"Want to change {row[task]} to {cleaned_phone}")
                    q = f"""update patient set {task} = '{cleaned_phone}', DateTStamp = CURRENT_TIMESTAMP() where PatNum = {row['PatNum']} and {task} = '{original_phone}'"""
                    print(q)
                    cursor.execute(q)
    connection.commit()
    print(f"Max timestamp: {max_timestamp}")
    return max_timestamp


def get_address_data(connection, data_config):
    last_run = datetime.strptime(data_config["last_run_address"], "%Y-%m-%d %H:%M:%S")
    max_timestamp = last_run
    q = f"""select
                PatNum,
                HmPhone,
                WkPhone,
                WirelessPhone,
                DateTStamp
        from patient
        where DateTStamp > '{last_run}'
        order by DateTStamp
        desc
    """
    cursor = connection.cursor(dictionary=True)
    cursor.execute(q)

    # Look for any addresses that are not yet in the table address.
    # Then process them all (geocode)

    return  # FIXME: Not done yet


# db_config = {
#     "user" : "data_cleaner",
#     "password" : "PUT PASSWORD HERE",
#     "host" : "127.0.0.1",
#     "database": "opendental",
#     "raise_on_warnings": True,
#     "last_run_phone": "2000-01-01"
# }

# data_config = {
#   "last_run_phone": "2000-01-01 00:00:00"
# }

if __name__ == "__main__":
    db_config = None
    data_config = None

    if db_config is not None:  # Use this to set up the config if the file is lost
        pickle.dump(db_config, open("db_config.pkl", "wb"))
    else:
        db_config = pickle.load(open("db_config.pkl", "rb"))
    try:
        data_config = pickle.load(open("data_config.pkl", "rb"))
    except FileNotFoundError:
        data_config = {}

    if "last_run_phone" not in data_config:
        data_config["last_run_phone"] = "2000-01-01 00:00:00"

    if "last_run_address" not in data_config:
        data_config["last_run_address"] = "2000-01-01 00:00:00"

    if env == "PROD":
        db_config["host"] = "192.168.192.30"
    else:
        db_config["host"] = "192.168.86.37"

    connection = connect_to_db(db_config)
    cursor = connection.cursor()
    new_max_phone = get_phone_data(connection=connection, data_config=data_config)
    data_config["last_run_phone"] = new_max_phone.strftime("%Y-%m-%d %H:%M:%S")

    pickle.dump(data_config, open("data_config.pkl", "wb"))

    if connection.is_connected():
        connection.close()
        cursor.close()
        print("MySQL connection is closed")
