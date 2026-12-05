import os
import ssl

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import make_url
from sqlalchemy.orm import declarative_base, sessionmaker

load_dotenv()


def build_engine(database_url: str):
    """
    Create a SQLAlchemy engine from a MySQL URL.

    Accepts both a local URL (mysql+pymysql://root:pass@localhost:3306/ranchmind)
    and the Service URI copied straight from Aiven
    (mysql://avnadmin:pass@xxx.aivencloud.com:12345/defaultdb?ssl-mode=REQUIRED).
    Cloud databases (anything not on localhost) are connected over SSL.
    """
    url = make_url(database_url)

    # Aiven gives "mysql://" — use the PyMySQL driver we have installed
    if url.drivername == "mysql":
        url = url.set(drivername="mysql+pymysql")

    # PyMySQL does not understand "ssl-mode"; SSL is configured below instead
    query = dict(url.query)
    query.pop("ssl-mode", None)
    query.pop("ssl_mode", None)
    url = url.set(query=query)

    connect_args = {}

    if url.host not in (None, "localhost", "127.0.0.1"):
        ca_file = os.getenv("DB_SSL_CA")

        if ca_file and os.path.exists(ca_file):
            # Verify the server with the provider's CA certificate
            connect_args["ssl"] = {"ca": ca_file}
        else:
            # Encrypted connection without certificate verification
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE
            connect_args["ssl"] = context

    return create_engine(
        url,
        pool_pre_ping=True,
        pool_recycle=280,
        connect_args=connect_args,
    )


DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is not set in .env")

engine = build_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
