
from pathlib import Path

from src.database.connection import get_engine


BASE_DIR = Path(__file__).resolve().parents[2]

SQL_DIR = BASE_DIR / "sql" / "incremental"


SQL_FILES = [

    "01_create_schema.sql",

    "02_create_tables.sql",

    "03_create_indexes.sql",

    "04_create_views.sql"

]


def initialize_incremental():

    engine = get_engine()

    print("\nInitializing incremental database...\n")

    try:

        with engine.begin() as connection:

            for filename in SQL_FILES:

                file_path = SQL_DIR / filename

                sql_script = file_path.read_text(
                    encoding="utf-8"
                )

                if not sql_script.strip():

                    raise ValueError(
                        f"Empty SQL file: {filename}"
                    )

                connection.exec_driver_sql(
                    sql_script
                )

                print(f"[SUCCESS] {filename}")

        print(
            "\nIncremental initialization completed!"
        )

    finally:

        engine.dispose()


if __name__ == "__main__":

    initialize_incremental()
