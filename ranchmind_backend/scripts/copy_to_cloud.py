"""
Copy all RanchMind data from the local MySQL database to the cloud one (Aiven).

Setup — add one line to ranchmind_backend/.env (never commit this file):

    CLOUD_DATABASE_URL=<Service URI copied from the Aiven console>

Run from the ranchmind_backend folder:

    venv\\Scripts\\python.exe scripts\\copy_to_cloud.py

What it does:
  1. Creates the RanchMind tables in the cloud database (if missing).
  2. Refuses to continue if the cloud tables already contain data.
  3. Copies every row from the local tables, keeping the same IDs.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import func, select  # noqa: E402

from app import models  # noqa: E402, F401  (registers the tables on Base)
from app.database import Base, build_engine, engine as local_engine  # noqa: E402


def mask(url) -> str:
    return url.render_as_string(hide_password=True)


def main() -> None:
    cloud_url = os.getenv("CLOUD_DATABASE_URL")

    if not cloud_url:
        sys.exit("CLOUD_DATABASE_URL is not set in ranchmind_backend/.env")

    cloud_engine = build_engine(cloud_url)

    print("From:", mask(local_engine.url))
    print("To:  ", mask(cloud_engine.url))

    if local_engine.url == cloud_engine.url:
        sys.exit("Source and target are the same database — nothing to do.")

    # 1. Create tables in the cloud database
    Base.metadata.create_all(bind=cloud_engine)

    tables = Base.metadata.sorted_tables  # parents before children (FK order)

    # 2. Make sure the cloud tables are empty
    with cloud_engine.connect() as cloud:
        for table in tables:
            count = cloud.execute(select(func.count()).select_from(table)).scalar_one()
            if count:
                sys.exit(
                    f"Cloud table '{table.name}' already has {count} rows. "
                    "Empty it first so data is not duplicated."
                )

    # 3. Copy the rows, all in one transaction
    with local_engine.connect() as local, cloud_engine.begin() as cloud:
        for table in tables:
            rows = [dict(r._mapping) for r in local.execute(select(table))]
            if rows:
                cloud.execute(table.insert(), rows)
            print(f"  {table.name:<16} {len(rows)} rows")

    print("Done.")


if __name__ == "__main__":
    main()
