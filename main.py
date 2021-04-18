import mysql.connector
import pickle
import json

env = "HOME"

def connect_to_db(db_config):
    cnx = mysql.connector.connect(**db_config)
    return cnx

def get_phone_data(cnx):
    q = """select 
                PatNum, 
                HmPhone, 
                WkPhone, 
                WirelessPhone,
                DateTStamp
        from patient
        order by DateTStamp
        desc
    """

def get_address_data(cnx):
    return # FIXME: Not done yet

if __name__ == '__main__':
    db_config = None
    try:
        with open('last_run.json', 'r') as infile:
            config = json.load(infile)
    except FileNotFoundError:
        config = {'last_run': '2000-01-01'}

    if db_config is not None:
        pickle.dump(db_config, open("db_config.pkl", "wb"))
    else:
        db_config = pickle.load(open("db_config.pkl", "rb"))
    if env == "PROD":
        db_config['host'] = '192.168.192.30'
    else:
        db_config['host'] = '192.168.86.37'
    cnx = connect_to_db(db_config)
    get_phone_data(cnx)
    with open('last_run.json', 'w') as outfile:
        config = json.dump(config, outfile)
