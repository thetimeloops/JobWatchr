from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
import urllib.parse

def get_engine(db_type, host, port, user, password, db_name):
    encoded_user = urllib.parse.quote_plus(user)
    encoded_password = urllib.parse.quote_plus(password)
    
    if db_type == 'mysql':
        url = f"mysql+mysqlconnector://{encoded_user}:{encoded_password}@{host}:{port}/{db_name}"
    elif db_type == 'postgresql':
        url = f"postgresql://{encoded_user}:{encoded_password}@{host}:{port}/{db_name}"
    else:
        raise ValueError("Unsupported database type")
    
    return create_engine(url)

def get_tables(engine):
    inspector = inspect(engine)
    return inspector.get_table_names()

def get_columns(engine, table_name):
    inspector = inspect(engine)
    columns = inspector.get_columns(table_name)
    return [c['name'] for c in columns]

def test_connection(db_type, host, port, user, password, db_name):
    try:
        engine = get_engine(db_type, host, port, user, password, db_name)
        with engine.connect() as conn:
            return True, "Connection successful"
    except Exception as e:
        return False, str(e)
