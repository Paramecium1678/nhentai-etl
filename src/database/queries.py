from database.models import TableNames


class Queries:
    @staticmethod
    def get_all_from_original() -> str:
        return "SELECT * FROM nh_data"

    @staticmethod
    def get_new_from_original() -> str:
        return "SELECT * FROM nh_data WHERE ID > :last_id"

    @staticmethod
    def get_last_id_from_new() -> str:
        return f"SELECT MAX(nh_id) AS last_id FROM {TableNames.WORK}"

    @staticmethod
    def get_all_languages() -> str:
        return f"SELECT * FROM {TableNames.LANGUAGE}"

    @staticmethod
    def get_all_categories() -> str:
        return f"SELECT * FROM {TableNames.CATEGORY}"

    @staticmethod
    def get_all_original_series() -> str:
        return f"SELECT * FROM {TableNames.ORIGINAL_SERIE}"

    @staticmethod
    def get_all_tags() -> str:
        return f"SELECT * FROM {TableNames.TAG}"

    @staticmethod
    def get_all_characters() -> str:
        return f"SELECT * FROM {TableNames.CHARACTER}"

    @staticmethod
    def get_all_artists() -> str:
        return f"SELECT * FROM {TableNames.ARTIST}"

    @staticmethod
    def get_all_groups() -> str:
        return f"SELECT * FROM {TableNames.GROUP_TABLE}"
