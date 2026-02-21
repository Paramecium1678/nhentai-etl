import sqlalchemy
import pandas as pd
from typing import Any


class DatabaseConnector:
    def __init__(self, db_url: str):
        self.db_url = db_url
        self.connection = None

    def connect(self):
        try:
            self.connection = sqlalchemy.create_engine(self.db_url)
        except Exception as e:
            print(f"Error connecting to database: {e}")
            raise

    def disconnect(self):
        if self.connection:
            self.connection.dispose()
        else:
            print("No active database connection to close.")

    def execute_query(
        self, query: str, params: dict[str, Any] | None = None
    ) -> pd.DataFrame | None:
        if not self.connection:
            raise ConnectionError(
                "No active database connection. Please connect first."
            )
        try:
            with self.connection.connect() as conn:
                if params:
                    result = conn.execute(sqlalchemy.text(query), params)
                else:
                    result = conn.execute(sqlalchemy.text(query))
                df = pd.DataFrame(result.fetchall(), columns=list(result.keys()))
                return df
        except Exception as e:
            print(f"Error executing query: {e}")
            raise

    def execute_non_query(
        self, query: str, params: dict[str, Any] | None = None
    ) -> None:
        if not self.connection:
            raise ConnectionError(
                "No active database connection. Please connect first."
            )
        try:
            with self.connection.connect() as conn:
                if params:
                    conn.execute(sqlalchemy.text(query), params)
                else:
                    conn.execute(sqlalchemy.text(query))
                print("Query executed successfully.")
        except Exception as e:
            print(f"Error executing non-query: {e}")
            raise
