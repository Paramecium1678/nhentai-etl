from dataclasses import dataclass
from alembic.config import Config

from sqlalchemy import (
    Column,
    String,
    Integer,
    Boolean,
    DateTime,
    ForeignKey,
    Index,
    create_engine,
)
from sqlalchemy.ext.declarative import declarative_base


@dataclass
class TableNames:
    ARTIST = "artist"
    TAG = "tag"
    CHARACTER = "character"
    GROUP_TABLE = "group_table"
    PARODY = "parody"
    LANGUAGE = "language"
    CATEGORY = "category"
    ORIGINAL_SERIE = "original_serie"
    WORK = "work"
    WORK_ARTIST = "work_artist"
    WORK_TAG = "work_tag"
    WORK_CHARACTER = "work_character"
    WORK_GROUP = "work_group"
    WORK_PARODY = "work_parody"
    WORK_LANGUAGE = "work_language"
    WORK_CATEGORY = "work_category"
    WORK_ORIGINAL_SERIE = "work_original_serie"


Base = declarative_base()


class Artist(Base):
    __tablename__ = TableNames.ARTIST
    id = Column(String, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False)


class Tag(Base):
    __tablename__ = TableNames.TAG
    id = Column(String, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False, unique=True)


class Character(Base):
    __tablename__ = TableNames.CHARACTER
    id = Column(String, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False)


class GroupTable(Base):
    __tablename__ = TableNames.GROUP_TABLE
    id = Column(String, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False)


class Parody(Base):
    __tablename__ = TableNames.PARODY
    id = Column(String, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False)


class Language(Base):
    __tablename__ = TableNames.LANGUAGE
    id = Column(String, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False, unique=True)


class Category(Base):
    __tablename__ = TableNames.CATEGORY
    id = Column(String, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False, unique=True)


class OriginalSerie(Base):
    __tablename__ = TableNames.ORIGINAL_SERIE
    id = Column(String, primary_key=True, nullable=False)
    name = Column(String(255), nullable=False)


class Work(Base):
    __tablename__ = TableNames.WORK
    id = Column(String, primary_key=True, nullable=False)
    en_title = Column(String, nullable=False, default="N/A")
    jp_title = Column(String, nullable=False, default="N/A")
    clean_title = Column(String, nullable=False, default="N/A")
    nh_id = Column(Integer, nullable=False, unique=True)
    is_translated = Column(Boolean, nullable=False)
    pages = Column(Integer, nullable=False)
    upload_date = Column(DateTime, nullable=False)
    scrape_date = Column(DateTime, nullable=False)

    __table_args__ = (Index("idx_work_nh_id", "nh_id"),)


class WorkArtist(Base):
    __tablename__ = TableNames.WORK_ARTIST
    work_id_fk = Column(
        String,
        ForeignKey(
            TableNames.WORK + ".id", ondelete="CASCADE", name="work_artist_work_id_fk"
        ),
        primary_key=True,
    )
    artist_id_fk = Column(
        String,
        ForeignKey(
            TableNames.ARTIST + ".id",
            ondelete="CASCADE",
            name="work_artist_artist_id_fk",
        ),
        primary_key=True,
    )

    __table_args__ = (Index("idx_work_artist_work_id", "work_id_fk"),)


class WorkTag(Base):
    __tablename__ = TableNames.WORK_TAG
    work_id_fk = Column(
        String,
        ForeignKey(
            TableNames.WORK + ".id", ondelete="CASCADE", name="work_tag_work_id_fk"
        ),
        primary_key=True,
    )
    tag_id_fk = Column(
        String,
        ForeignKey(
            TableNames.TAG + ".id", ondelete="CASCADE", name="work_tag_tag_id_fk"
        ),
        primary_key=True,
    )

    __table_args__ = (Index("idx_work_tag_work_id", "work_id_fk"),)


class WorkCharacter(Base):
    __tablename__ = TableNames.WORK_CHARACTER
    work_id_fk = Column(
        String,
        ForeignKey(
            TableNames.WORK + ".id",
            ondelete="CASCADE",
            name="work_character_work_id_fk",
        ),
        primary_key=True,
    )
    character_id_fk = Column(
        String,
        ForeignKey(
            TableNames.CHARACTER + ".id",
            ondelete="CASCADE",
            name="work_character_character_id_fk",
        ),
        primary_key=True,
    )

    __table_args__ = (Index("idx_work_character_work_id", "work_id_fk"),)


class WorkGroup(Base):
    __tablename__ = TableNames.WORK_GROUP
    work_id_fk = Column(
        String,
        ForeignKey(
            TableNames.WORK + ".id", ondelete="CASCADE", name="work_group_work_id_fk"
        ),
        primary_key=True,
    )
    group_id_fk = Column(
        String,
        ForeignKey(
            TableNames.GROUP_TABLE + ".id",
            ondelete="CASCADE",
            name="work_group_group_id_fk",
        ),
        primary_key=True,
    )

    __table_args__ = (Index("idx_work_group_work_id", "work_id_fk"),)


class WorkParody(Base):
    __tablename__ = TableNames.WORK_PARODY
    work_id_fk = Column(
        String,
        ForeignKey(
            TableNames.WORK + ".id", ondelete="CASCADE", name="work_parody_work_id_fk"
        ),
        primary_key=True,
    )
    parody_id_fk = Column(
        String,
        ForeignKey(
            TableNames.PARODY + ".id",
            ondelete="CASCADE",
            name="work_parody_parody_id_fk",
        ),
        primary_key=True,
    )

    __table_args__ = (Index("idx_work_parody_work_id", "work_id_fk"),)


class WorkLanguage(Base):
    __tablename__ = TableNames.WORK_LANGUAGE
    work_id_fk = Column(
        String,
        ForeignKey(
            TableNames.WORK + ".id", ondelete="CASCADE", name="work_language_work_id_fk"
        ),
        primary_key=True,
    )
    language_id_fk = Column(
        String,
        ForeignKey(
            TableNames.LANGUAGE + ".id",
            ondelete="CASCADE",
            name="work_language_language_id_fk",
        ),
        primary_key=True,
    )

    __table_args__ = (Index("idx_work_language_work_id", "work_id_fk"),)


class WorkCategory(Base):
    __tablename__ = TableNames.WORK_CATEGORY
    work_id_fk = Column(
        String,
        ForeignKey(
            TableNames.WORK + ".id", ondelete="CASCADE", name="work_category_work_id_fk"
        ),
        primary_key=True,
    )
    category_id_fk = Column(
        String,
        ForeignKey(
            TableNames.CATEGORY + ".id",
            ondelete="CASCADE",
            name="work_category_category_id_fk",
        ),
        primary_key=True,
    )

    __table_args__ = (Index("idx_work_category_work_id", "work_id_fk"),)


class WorkOriginalSerie(Base):
    __tablename__ = TableNames.WORK_ORIGINAL_SERIE
    work_id_fk = Column(
        String,
        ForeignKey(
            TableNames.WORK + ".id",
            ondelete="CASCADE",
            name="work_original_serie_work_id_fk",
        ),
        primary_key=True,
    )
    original_serie_id_fk = Column(
        String,
        ForeignKey(
            TableNames.ORIGINAL_SERIE + ".id",
            ondelete="CASCADE",
            name="work_original_serie_original_series_id_fk",
        ),
        primary_key=True,
    )

    __table_args__ = (Index("idx_work_original_serie_work_id", "work_id_fk"),)


config = Config("alembic.ini")
db_url = config.get_main_option("sqlalchemy.url")
if not db_url:
    raise ValueError("Database URL not found in alembic.ini configuration.")
engine = create_engine(db_url, echo=False)
Base.metadata.create_all(engine)
