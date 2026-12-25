from sqlalchemy import text
from riskplatform.db.connection import get_engine

engine = get_engine()
with engine.connect() as conn:
    print(conn.execute(text("SELECT version()")).scalar())
    print("Rows in assets:", conn.execute(text("SELECT count(*) FROM assets")).scalar())