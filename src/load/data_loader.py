from transform.data_transformer import TransformedData

from database.connector import DatabaseConnector
from database.models import TableNames


class DataLoader:
    def __init__(self, db_connector: DatabaseConnector):
        self.db_connector = db_connector

    def load_transformed_data(
        self,
        transformed_data: TransformedData,
    ):

        connection = self.db_connector.connection
        if connection is None:
            print("No database connection.")
            return
        with connection.connect() as conn:
            try:
                with conn.begin():
                    # Insert tags
                    transformed_data.tags_df.reset_index(drop=False).to_sql(
                        TableNames.TAG, conn, if_exists="append", index=False
                    )
                    # Insert characters
                    transformed_data.characters_df.reset_index(drop=False).to_sql(
                        TableNames.CHARACTER, conn, if_exists="append", index=False
                    )
                    # Insert languages
                    transformed_data.languages_df.reset_index(drop=False).to_sql(
                        TableNames.LANGUAGE, conn, if_exists="append", index=False
                    )
                    # Insert artists
                    transformed_data.artists_df.reset_index(drop=False).to_sql(
                        TableNames.ARTIST, conn, if_exists="append", index=False
                    )
                    # Insert groups
                    transformed_data.group_df.reset_index(drop=False).to_sql(
                        TableNames.GROUP_TABLE, conn, if_exists="append", index=False
                    )
                    # Insert categories
                    transformed_data.category_df.reset_index(drop=False).to_sql(
                        TableNames.CATEGORY, conn, if_exists="append", index=False
                    )
                    # Insert original series
                    transformed_data.original_series_df.reset_index(drop=False).to_sql(
                        TableNames.ORIGINAL_SERIE, conn, if_exists="append", index=False
                    )
                    # Insert works
                    transformed_data.works.reset_index(drop=False).to_sql(
                        TableNames.WORK, conn, if_exists="append", index=False
                    )
                    # Insert works_tags
                    transformed_data.works_tags.reset_index(drop=False).to_sql(
                        TableNames.WORK_TAG, conn, if_exists="append", index=False
                    )
                    # Insert works_characters
                    transformed_data.works_characters.reset_index(drop=False).to_sql(
                        TableNames.WORK_CHARACTER, conn, if_exists="append", index=False
                    )
                    # Insert works_languages
                    transformed_data.works_languages.reset_index(drop=False).to_sql(
                        TableNames.WORK_LANGUAGE, conn, if_exists="append", index=False
                    )
                    # Insert works_artists
                    transformed_data.works_artists.reset_index(drop=False).to_sql(
                        TableNames.WORK_ARTIST, conn, if_exists="append", index=False
                    )
                    # Insert works_groups
                    transformed_data.works_groups.reset_index(drop=False).to_sql(
                        TableNames.WORK_GROUP, conn, if_exists="append", index=False
                    )
                    # Insert works_categories
                    transformed_data.works_categories.reset_index(drop=False).to_sql(
                        TableNames.WORK_CATEGORY, conn, if_exists="append", index=False
                    )
                    # Insert works_original_series
                    transformed_data.works_original_series.reset_index(
                        drop=False
                    ).to_sql(
                        TableNames.WORK_ORIGINAL_SERIE,
                        conn,
                        if_exists="append",
                        index=False,
                    )
                    conn.commit()
            except Exception as e:
                print(f"Error inserting data: {e}")
                raise
        print(
            f"""
            Processed data has been saved to the database.
                -> {len(transformed_data.tags_df)} tags
                -> {len(transformed_data.characters_df)} characters
                -> {len(transformed_data.languages_df)} languages
                -> {len(transformed_data.artists_df)} artists
                -> {len(transformed_data.group_df)} groups
                -> {len(transformed_data.category_df)} categories
                -> {len(transformed_data.original_series_df)} original series
                ->{len(transformed_data.works)} works
                """.strip()
        )
