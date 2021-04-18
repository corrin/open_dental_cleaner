import mysql.connector
import pickle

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
    if db_config is not None:
        pickle.dump(db_config, open("db_config.pkl", "wb"))
    else:
        db_config = pickle.load(open("db_config.pkl", "rb"))

    cnx = connect_to_db(db_config)
    get_phone_data(cnx)
