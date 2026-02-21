# NHentai Data ETL

## Description
A small tool to execute an ETL (Extract, Transform, Load) process on scrapped data from nhentai.net, obtained from [van-geaux/unofficial-nhentai-api](https://github.com/van-geaux/unofficial-nhentai-api). The objective is to improve the search experience by allowing complex queries to be executed against a structured database.

## How to Run

> [!WARNING]
> This tool does **not** include the original data from [van-geaux/unofficial-nhentai-api](https://github.com/van-geaux/unofficial-nhentai-api). To use or modify this tool, you must obtain the original SQLite database and place it in the desired location.

> [!IMPORTANT]
> This project uses [uv](https://docs.astral.sh/uv/) as the package and virtual environment manager. Please install it before proceeding.

1. **Clone or download** this repository to your preferred location.
2. **Set up dependencies and virtual environment** with:
   ```
   uv install
   ```
3. **Copy** the contents of `.env.example` to a new file named `.env`.
    - Edit the variables in `.env` as needed for your case.
4. **Place the original database** in the correct directory.
    - By default, the tool expects the merged database (from van-geaux) to be in the `input` directory at the project root, named `original.sqlite` (i.e., `./input/original.sqlite`).
5. **Run the ETL process** from the project root:
   ```
   uv run src/main.py
   ```
    - The output database will be created in the `output` directory by default.

## How it Works

1. **Data Extraction:**  
   The tool loads the original SQLite database (URL defined in `.env`) and compares it with the existing output database. It collects all works where the `nh_id` (publication ID on nhentai) is greater than the current maximum in the output database.

2. **Data Transformation:**  
   The new data is processed and associated through the following steps:
   
   1. **Tag Extraction & Transformation:**
      - Tags are split, cleaned, normalized, and assigned unique IDs.
      - New tags are filtered against existing database entries.
   2. **Character Extraction & Transformation:**
      - Characters are split, cleaned, normalized, and assigned unique IDs.
      - New characters are filtered against existing database entries.
   3. **Language Extraction & Transformation:**
      - Languages are split, cleaned (removing trailing numbers/letters), normalized, and assigned unique IDs.
      - New languages are filtered against existing database entries.
   4. **Artist, Group, Category, and Original Series Extraction:**
      - Each is split, cleaned, normalized, and assigned unique IDs.
      - New entries are filtered against existing database entries.
   5. **Works Transformation:**
      - Work records are extracted and normalized.
      - Each work is assigned a unique ID and default values for missing fields.
   6. **Relationship Mapping:**
      - Relationships between works and tags, characters, languages, artists, groups, categories, and original series are established.
      - These are stored in dedicated mapping tables.
   7. **Data Cleaning:**
      - Null values are replaced with defaults.
      - Duplicates are removed.

3. **Data Loading:**  
   The transformed data is inserted into the output database, following a normalized schema that supports efficient and complex queries.

## Final Result

The final result is a structured SQLite database file that follows the schema illustrated below:

![Database Schema](./docs/database/schema.png)

This structure allows for advanced queries, such as:

```sql
SELECT w.clean_title AS title, w.nh_id
FROM work w
JOIN work_language wl ON wl.work_id_fk = w.id
JOIN language l ON wl.language_id_fk = l.id
WHERE l.name = 'English'
  AND EXISTS (
      SELECT 1
      FROM work_tag wt
      JOIN tag t ON wt.tag_id_fk = t.id
      WHERE wt.work_id_fk = w.id
        AND t.name = 'Milf'
  )
  AND EXISTS (
      SELECT 1
      FROM work_tag wt
      JOIN tag t ON wt.tag_id_fk = t.id
      WHERE wt.work_id_fk = w.id
        AND t.name = 'Big Breasts'
  )
  AND NOT EXISTS (
      SELECT 1
      FROM work_tag wt
      JOIN tag t ON wt.tag_id_fk = t.id
      WHERE wt.work_id_fk = w.id
        AND t.name IN ('Rape', 'Netorare')
  )
LIMIT 100;
```

---
**Enjoy exploring and querying your nhentai data!**