import pandas as pd
import uuid
import time
import re

from database.connector import DatabaseConnector
from database.queries import Queries


class TransformedData:
    def __init__(
        self,
        tags_df: pd.DataFrame,
        characters_df: pd.DataFrame,
        languages_df: pd.DataFrame,
        artists_df: pd.DataFrame,
        group_df: pd.DataFrame,
        category_df: pd.DataFrame,
        original_series_df: pd.DataFrame,
        works: pd.DataFrame,
        works_tags: pd.DataFrame,
        works_characters: pd.DataFrame,
        works_languages: pd.DataFrame,
        works_artists: pd.DataFrame,
        works_groups: pd.DataFrame,
        works_categories: pd.DataFrame,
        works_original_series: pd.DataFrame,
    ):
        self.tags_df = tags_df
        self.characters_df = characters_df
        self.languages_df = languages_df
        self.artists_df = artists_df
        self.group_df = group_df
        self.category_df = category_df
        self.original_series_df = original_series_df
        self.works = works
        self.works_tags = works_tags
        self.works_characters = works_characters
        self.works_languages = works_languages
        self.works_artists = works_artists
        self.works_groups = works_groups
        self.works_categories = works_categories
        self.works_original_series = works_original_series


class DataTransformer:
    def __init__(self, db_connector: DatabaseConnector):
        self.db_connector = db_connector

    def transform(self, df: pd.DataFrame) -> TransformedData:
        print("Transforming data...")

        tags_df, all_tags_df = self._transform_tags(df)
        characters_df, all_characters_df = self._transform_characters(df)
        languages_df, all_languages_df = self._transform_languages(df)
        artists_df, all_artists_df = self._transform_artists(df)
        group_df, all_groups_df = self._transform_groups(df)
        category_df, all_categories_df = self._transform_categories(df)
        original_series_df, all_original_series_df = self._transform_original_series(df)
        works = self._transform_works(df)

        # Build lookup dictionaries for fast ID lookup
        tag_lookup = all_tags_df["name"].to_dict()
        tag_name_to_id = {v: k for k, v in tag_lookup.items()}
        character_lookup = all_characters_df["name"].to_dict()
        character_name_to_id = {v: k for k, v in character_lookup.items()}
        language_lookup = all_languages_df["name"].to_dict()
        language_name_to_id = {v: k for k, v in language_lookup.items()}
        artist_lookup = all_artists_df["name"].to_dict()
        artist_name_to_id = {v: k for k, v in artist_lookup.items()}
        group_lookup = all_groups_df["name"].to_dict()
        group_name_to_id = {v: k for k, v in group_lookup.items()}
        category_lookup = all_categories_df["name"].to_dict()
        category_name_to_id = {v: k for k, v in category_lookup.items()}
        original_series_lookup = all_original_series_df["name"].to_dict()
        original_series_name_to_id = {v: k for k, v in original_series_lookup.items()}

        # Prepare lists to collect relationships
        works_tags = []
        works_characters = []
        works_languages = []
        works_artists = []
        works_groups = []
        works_categories = []
        works_original_series = []

        processing = 0
        total = len(df)
        for _, row in df.iterrows():
            processing += 1
            print(f"Processing row {processing}/{total}", end="\r")
            work_id_series = works[works["nh_id"] == row["ID"]]
            if work_id_series.empty:
                continue
            work_id = work_id_series.index[0]

            for tag in str(row["TAGS"] or "").split(","):
                tag_name = self._treat_tag_info(tag)
                tag_id = tag_name_to_id.get(tag_name)
                if tag_id:
                    works_tags.append({"work_id_fk": work_id, "tag_id_fk": tag_id})

            for character in str(row["CHARACTER"] or "").split(","):
                character_name = self._treat_character_info(character)
                character_id = character_name_to_id.get(character_name)
                if character_id:
                    works_characters.append(
                        {"work_id_fk": work_id, "character_id_fk": character_id}
                    )

            for language in str(row["LANGUAGE"] or "").split(","):
                language_name = self._treat_language_info(language)
                if language_name == "Translated":
                    works.at[work_id, "is_translated"] = True
                    continue
                language_id = language_name_to_id.get(language_name)
                if language_id:
                    works_languages.append(
                        {"work_id_fk": work_id, "language_id_fk": language_id}
                    )

            for artist in str(row["ARTIST"] or "").split(","):
                artist_name = self._treat_artist_info(artist)
                artist_id = artist_name_to_id.get(artist_name)
                if artist_id:
                    works_artists.append(
                        {"work_id_fk": work_id, "artist_id_fk": artist_id}
                    )

            for group in str(row["GROUP_NAME"] or "").split(","):
                group_name = self._treat_group_info(group)
                group_id = group_name_to_id.get(group_name)
                if group_id:
                    works_groups.append(
                        {"work_id_fk": work_id, "group_id_fk": group_id}
                    )

            for category in str(row["CATEGORY"] or "").split(","):
                category_name = self._treat_category_info(category)
                category_id = category_name_to_id.get(category_name)
                if category_id:
                    works_categories.append(
                        {"work_id_fk": work_id, "category_id_fk": category_id}
                    )

            for original_serie in str(row["PARODY"] or "").split(","):
                original_serie_name = self._treat_original_series_info(original_serie)
                original_serie_id = original_series_name_to_id.get(original_serie_name)
                if original_serie_id:
                    works_original_series.append(
                        {
                            "work_id_fk": work_id,
                            "original_serie_id_fk": original_serie_id,
                        }
                    )
        print("\nFinished processing relationships.")
        print("Cleaning up data...")
        # Convert lists to DataFrames
        works_tags = pd.DataFrame(works_tags).drop_duplicates().dropna()
        works_characters = pd.DataFrame(works_characters).drop_duplicates().dropna()
        works_languages = pd.DataFrame(works_languages).drop_duplicates().dropna()
        works_artists = pd.DataFrame(works_artists).drop_duplicates().dropna()
        works_groups = pd.DataFrame(works_groups).drop_duplicates().dropna()
        works_categories = pd.DataFrame(works_categories).drop_duplicates().dropna()
        works_original_series = (
            pd.DataFrame(works_original_series).drop_duplicates().dropna()
        )

        works_tags.dropna(inplace=True)
        works_tags.drop_duplicates(inplace=True)
        works_tags.reset_index(drop=True, inplace=True)
        works_tags.set_index(["tag_id_fk", "work_id_fk"], inplace=True)

        works_characters.dropna(inplace=True)
        works_characters.drop_duplicates(inplace=True)
        works_characters.reset_index(drop=True, inplace=True)
        works_characters.set_index(["character_id_fk", "work_id_fk"], inplace=True)

        works_languages.dropna(inplace=True)
        works_languages.drop_duplicates(inplace=True)
        works_languages.reset_index(drop=True, inplace=True)
        works_languages.set_index(["language_id_fk", "work_id_fk"], inplace=True)

        works_artists.dropna(inplace=True)
        works_artists.drop_duplicates(inplace=True)
        works_artists.reset_index(drop=True, inplace=True)
        works_artists.set_index(["artist_id_fk", "work_id_fk"], inplace=True)

        works_groups.dropna(inplace=True)
        works_groups.drop_duplicates(inplace=True)
        works_groups.reset_index(drop=True, inplace=True)
        works_groups.set_index(["group_id_fk", "work_id_fk"], inplace=True)

        works_categories.dropna(inplace=True)
        works_categories.drop_duplicates(inplace=True)
        works_categories.reset_index(drop=True, inplace=True)
        works_categories.set_index(["category_id_fk", "work_id_fk"], inplace=True)

        works_original_series.dropna(inplace=True)
        works_original_series.drop_duplicates(inplace=True)
        works_original_series.reset_index(drop=True, inplace=True)
        works_original_series.set_index(
            ["original_serie_id_fk", "work_id_fk"], inplace=True
        )

        # Replace null values in works with "N/A"
        works["en_title"] = works["en_title"].fillna("N/A")
        works["jp_title"] = works["jp_title"].fillna("N/A")
        works["clean_title"] = works["clean_title"].fillna("N/A")
        works["pages"] = works["pages"].fillna(0)
        works["upload_date"] = works["upload_date"].fillna(
            time.strftime("%Y-%m-%d %H:%M:%S")
        )
        works["scrape_date"] = works["scrape_date"].fillna(
            time.strftime("%Y-%m-%d %H:%M:%S")
        )

        print("Data cleaned and ready for loading.")
        return TransformedData(
            tags_df,
            characters_df,
            languages_df,
            artists_df,
            group_df,
            category_df,
            original_series_df,
            works,
            works_tags,
            works_characters,
            works_languages,
            works_artists,
            works_groups,
            works_categories,
            works_original_series,
        )

    def _treat_tag_info(self, info: str):
        if pd.isna(info) or info.strip() == "":
            return "N/A"
        return info.strip().title()

    def _transform_tags(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        print("Extracting and transforming tags...")
        existing_tags_df = self.db_connector.execute_query(Queries.get_all_tags())
        tags = df["TAGS"].str.split(",").explode().str.strip().str.title().unique()
        tags_df = pd.DataFrame(tags, columns=["name"])
        tags_df["name"] = tags_df["name"].apply(self._treat_tag_info)
        tags_df = tags_df.dropna(subset=["name"]).drop_duplicates(subset=["name"])
        if existing_tags_df is not None and not existing_tags_df.empty:
            tags_df = tags_df[~tags_df["name"].isin(existing_tags_df["name"])]
        tags_df["id"] = [str(uuid.uuid4()) for _ in range(len(tags_df))]
        tags_df = tags_df[["id", "name"]]
        tags_df.set_index("id", inplace=True)
        all_tags_df = pd.concat([existing_tags_df, tags_df]).drop_duplicates(
            subset=["name"]
        )
        return tags_df, all_tags_df

    def _treat_character_info(self, info: str):
        if pd.isna(info) or info.strip() == "":
            return "N/A"
        return info.strip().title()

    def _transform_characters(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        print("Extracting and transforming characters...")
        existing_characters_df = self.db_connector.execute_query(
            Queries.get_all_characters()
        )
        characters = (
            df["CHARACTER"].str.split(",").explode().str.strip().str.title().unique()
        )
        characters_df = pd.DataFrame(characters, columns=["name"])
        characters_df["name"] = characters_df["name"].apply(self._treat_character_info)
        characters_df = characters_df.dropna(subset=["name"]).drop_duplicates(
            subset=["name"]
        )
        if existing_characters_df is not None and not existing_characters_df.empty:
            characters_df = characters_df[
                ~characters_df["name"].isin(existing_characters_df["name"])
            ]
        characters_df["id"] = [str(uuid.uuid4()) for _ in range(len(characters_df))]
        characters_df = characters_df[["id", "name"]]
        characters_df.set_index("id", inplace=True)
        all_characters_df = pd.concat(
            [existing_characters_df, characters_df]
        ).drop_duplicates(subset=["name"])
        return characters_df, all_characters_df

    def _treat_language_info(self, info: str):
        if pd.isna(info):
            return "N/A"

        info = re.sub(r"[0-9].*$", "", str(info).strip()).strip()
        if pd.isna(info) or info.strip() == "":
            return "N/A"

        return info.strip().title()

    def _transform_languages(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        print("Extracting and transforming languages...")
        existing_languages_df = self.db_connector.execute_query(
            Queries.get_all_languages()
        )
        languages = (
            df["LANGUAGE"].str.split(",").explode().str.strip().str.title().unique()
        )
        languages_df = pd.DataFrame(languages, columns=["name"])
        languages_df["name"] = languages_df["name"].apply(self._treat_language_info)
        languages_df = languages_df.dropna(subset=["name"]).drop_duplicates(
            subset=["name"]
        )
        languages_df = languages_df[~languages_df["name"].str.contains("Translated")]
        if existing_languages_df is not None and not existing_languages_df.empty:
            languages_df = languages_df[
                ~languages_df["name"].isin(existing_languages_df["name"])
            ]
        languages_df["id"] = [str(uuid.uuid4()) for _ in range(len(languages_df))]
        languages_df = languages_df[["id", "name"]]
        languages_df.set_index("id", inplace=True)
        all_languages_df = pd.concat(
            [existing_languages_df, languages_df]
        ).drop_duplicates(subset=["name"])
        return languages_df, all_languages_df

    def _treat_artist_info(self, info: str):
        if pd.isna(info) or info.strip() == "":
            return "N/A"
        return info.strip().title()

    def _transform_artists(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        print("Extracting and transforming artists...")
        existing_artists_df = self.db_connector.execute_query(Queries.get_all_artists())
        artists = df["ARTIST"].str.split(",").explode().str.strip().str.title().unique()
        artists_df = pd.DataFrame(artists, columns=["name"])
        artists_df["name"] = artists_df["name"].apply(self._treat_artist_info)
        artists_df = artists_df.dropna(subset=["name"]).drop_duplicates(subset=["name"])
        if existing_artists_df is not None and not existing_artists_df.empty:
            artists_df = artists_df[
                ~artists_df["name"].isin(existing_artists_df["name"])
            ]
        artists_df["id"] = [str(uuid.uuid4()) for _ in range(len(artists_df))]
        artists_df = artists_df[["id", "name"]]
        artists_df.set_index("id", inplace=True)
        all_artists_df = pd.concat([existing_artists_df, artists_df]).drop_duplicates(
            subset=["name"]
        )
        return artists_df, all_artists_df

    def _treat_group_info(self, info: str):
        if pd.isna(info) or info.strip() == "":
            return "N/A"
        return info.strip().title()

    def _transform_groups(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        print("Extracting and transforming groups...")
        existing_groups_df = self.db_connector.execute_query(Queries.get_all_groups())
        group = (
            df["GROUP_NAME"].str.split(",").explode().str.strip().str.title().unique()
        )
        group_df = pd.DataFrame(group, columns=["name"])
        group_df["name"] = group_df["name"].apply(self._treat_group_info)
        group_df = group_df.dropna(subset=["name"]).drop_duplicates(subset=["name"])
        if existing_groups_df is not None and not existing_groups_df.empty:
            group_df = group_df[~group_df["name"].isin(existing_groups_df["name"])]
        group_df["id"] = [str(uuid.uuid4()) for _ in range(len(group_df))]
        group_df = group_df[["id", "name"]]
        group_df.set_index("id", inplace=True)
        all_groups_df = pd.concat([existing_groups_df, group_df]).drop_duplicates(
            subset=["name"]
        )
        return group_df, all_groups_df

    def _treat_category_info(self, info: str):
        if pd.isna(info):
            return "N/A"

        info = re.sub(r"[0-9].*$", "", str(info).strip()).strip()
        if pd.isna(info) or info.strip() == "":
            return "N/A"

        return info.strip().title()

    def _transform_categories(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        print("Extracting and transforming categories...")
        existing_categories_df = self.db_connector.execute_query(
            Queries.get_all_categories()
        )
        category = (
            df["CATEGORY"].str.split(",").explode().str.strip().str.title().unique()
        )
        category_df = pd.DataFrame(category, columns=["name"])
        category_df["name"] = category_df["name"].apply(self._treat_category_info)
        category_df = category_df.dropna(subset=["name"]).drop_duplicates(
            subset=["name"]
        )
        if existing_categories_df is not None and not existing_categories_df.empty:
            category_df = category_df[
                ~category_df["name"].isin(existing_categories_df["name"])
            ]
        category_df["id"] = [str(uuid.uuid4()) for _ in range(len(category_df))]
        category_df = category_df[["id", "name"]]
        category_df.set_index("id", inplace=True)
        all_categories_df = pd.concat(
            [existing_categories_df, category_df]
        ).drop_duplicates(subset=["name"])
        return category_df, all_categories_df

    def _treat_original_series_info(self, info: str):
        if pd.isna(info) or info.strip() == "":
            return "N/A"
        return info.strip().title()

    def _transform_original_series(
        self, df: pd.DataFrame
    ) -> tuple[pd.DataFrame, pd.DataFrame]:
        print("Extracting and transforming original series...")
        existing_original_series_df = self.db_connector.execute_query(
            Queries.get_all_original_series()
        )
        original_series = (
            df["PARODY"].str.split(",").explode().str.strip().str.title().unique()
        )
        original_series_df = pd.DataFrame(original_series, columns=["name"])
        original_series_df["name"] = original_series_df["name"].apply(
            self._treat_original_series_info
        )
        original_series_df = original_series_df.dropna(subset=["name"]).drop_duplicates(
            subset=["name"]
        )
        if (
            existing_original_series_df is not None
            and not existing_original_series_df.empty
        ):
            original_series_df = original_series_df[
                ~original_series_df["name"].isin(existing_original_series_df["name"])
            ]
        original_series_df["id"] = [
            str(uuid.uuid4()) for _ in range(len(original_series_df))
        ]
        original_series_df = original_series_df[["id", "name"]]
        original_series_df.set_index("id", inplace=True)
        all_original_series_df = pd.concat(
            [existing_original_series_df, original_series_df]
        ).drop_duplicates(subset=["name"])
        return original_series_df, all_original_series_df

    def _transform_works(self, df: pd.DataFrame) -> pd.DataFrame:
        print("Extracting and transforming works...")
        works = df[
            [
                "EN_TITLE",
                "JP_TITLE",
                "CLEAN_TITLE",
                "ID",
                "PAGES",
                "UPLOAD_DATE",
                "SCRAPED_DATE",
            ]
        ]
        works.columns = [
            "en_title",
            "jp_title",
            "clean_title",
            "nh_id",
            "pages",
            "upload_date",
            "scrape_date",
        ]
        works["id"] = [str(uuid.uuid4()) for _ in range(len(works))]
        works["is_translated"] = False
        works = works[
            [
                "id",
                "en_title",
                "jp_title",
                "clean_title",
                "nh_id",
                "pages",
                "is_translated",
                "upload_date",
                "scrape_date",
            ]
        ]
        works.set_index("id", inplace=True)
        return works
