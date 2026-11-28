
from pathlib import Path

from src.database.connection import get_engine


BASE_DIR = Path(__file__).resolve().parents[2]

GOLD_SQL_DIR = BASE_DIR / "sql" / "gold"


SQL_FILES = [

    "01_create_gold_schema.sql",

    "02_create_gold_tables.sql",

    "10_create_reporting_views.sql"

]


def initialize_gold():

    engine = get_engine()

    print("\nInitializing BankFlow Gold layer...\n")

    try:

        with engine.begin() as connection:

            for filename in SQL_FILES:

                file_path = GOLD_SQL_DIR / filename

                if not file_path.exists():

                    raise FileNotFoundError(
                        f"SQL file not found: {file_path}"
                    )

                sql_script = file_path.read_text(
                    encoding="utf-8"
                )

                if not sql_script.strip():

                    raise ValueError(
                        f"SQL file is empty: {filename}"
                    )

                connection.exec_driver_sql(sql_script)

                print(f"[EXECUTED] {filename}")

        print(
            "\nGold layer initialization completed!"
        )

    except Exception:

        print(
            "\nGold initialization failed. "
            "Uncommitted changes were rolled back."
        )

        raise

    finally:

        engine.dispose()


if __name__ == "__main__":

    initialize_gold()
