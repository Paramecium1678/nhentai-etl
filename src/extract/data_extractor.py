import pandas as pd

from database.connector import DatabaseConnector
from database.queries import Queries


class DataExtractor:
    def __init__(
        self,
        original_db_connector: DatabaseConnector,
        new_db_connector: DatabaseConnector,
    ):
        self.db_connector = original_db_connector
        self.new_db_connector = new_db_connector

    def load_new_data(self) -> None | pd.DataFrame:

        try:
            last_id_query = Queries.get_last_id_from_new()
            last_id_df = self.new_db_connector.execute_query(last_id_query)
            last_id = (
                last_id_df["last_id"][0]
                if last_id_df is not None and not last_id_df.empty
                else 0
            )
            print(f"Last ID in new database: {last_id}")
            if last_id is not None and last_id > 0:
                query = Queries.get_new_from_original()
                params = {"last_id": int(last_id)}
            else:
                query = Queries.get_all_from_original()
                params = None

            df = self.db_connector.execute_query(query, params=params)
            if df is not None:
                print(f"Data loaded successfully. Number of new records: {len(df)}")
                return df
            else:
                print("No data returned from the query.")
                return None
        except Exception as e:
            print(f"Error loading data from original database: {e}")
            return None
