from alembic import command
from alembic.config import Config
import dotenv

from database.connector import DatabaseConnector
from load.data_loader import DataLoader
from transform.data_transformer import DataTransformer
from extract.data_extractor import DataExtractor


def main():
    config = Config("alembic.ini")
    dotenv.load_dotenv()

    config_db = config.get_main_option("sqlalchemy.url")

    original_db_url = dotenv.get_key(".env", "ORIGINAL_DATABASE_URL")
    new_db_url = dotenv.get_key(".env", "NEW_DATABASE_URL") or config_db

    if not original_db_url:
        print("Original database URL not found in .env file.")
        return
    if not new_db_url:
        print("New database URL not found in .env file or alembic.ini.")
        return

    print(f"Migrating database schema using Alembic with URL: {config_db}")
    config.set_main_option("sqlalchemy.url", new_db_url)
    command.upgrade(config, "head")

    original_db_connector = DatabaseConnector(original_db_url)
    new_db_connector = DatabaseConnector(new_db_url)
    original_db_connector.connect()
    new_db_connector.connect()

    data_extractor = DataExtractor(original_db_connector, new_db_connector)
    data_transformer = DataTransformer(new_db_connector)
    data_loader = DataLoader(new_db_connector)

    print("Starting data extraction, transformation, and loading process...")
    extracted_data = data_extractor.load_new_data()
    if extracted_data is None or extracted_data.empty:
        print("No new data to process.")
        return

    transformed_data = data_transformer.transform(extracted_data)
    data_loader.load_transformed_data(transformed_data)

    print("Data transformation and loading completed successfully.")
    original_db_connector.disconnect()
    new_db_connector.disconnect()


if __name__ == "__main__":
    main()
