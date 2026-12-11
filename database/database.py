import sqlite3
from pathlib import Path
from contextlib import contextmanager


DATABASE_PATH = Path(__file__).resolve().parent / "medichem.db"


@contextmanager
def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def add_missing_columns(connection, table, columns):
    existing = {
        row["name"]
        for row in connection.execute(
            f"PRAGMA table_info({table})"
        ).fetchall()
    }

    for column_name, column_type in columns.items():
        if column_name not in existing:
            connection.execute(
                f"ALTER TABLE {table} "
                f"ADD COLUMN {column_name} {column_type}"
            )


def initialize_database():
    with get_connection() as connection:

        # Medication records
        connection.execute("""
            CREATE TABLE IF NOT EXISTS medications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_name TEXT NOT NULL,
                image_filename TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Ingredient records
        connection.execute("""
            CREATE TABLE IF NOT EXISTS ingredients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medication_id INTEGER NOT NULL,
                ingredient_name TEXT NOT NULL,
                ingredient_type TEXT NOT NULL
                    CHECK(ingredient_type IN ('active', 'inactive')),
                verified INTEGER DEFAULT 0,
                pubchem_cid TEXT,
                molecular_formula TEXT,
                canonical_smiles TEXT,
                FOREIGN KEY(medication_id)
                    REFERENCES medications(id)
                    ON DELETE CASCADE
            )
        """)

        # Medication metadata migrations
        add_missing_columns(connection, "medications", {
            "ndc": "TEXT",
            "manufacturer": "TEXT",
            "dosage_form": "TEXT",
            "dailymed_setid": "TEXT",
            "dailymed_title": "TEXT",
            "dailymed_published_date": "TEXT",
            "label_source": "TEXT",
            "product_match_status": "TEXT"
        })

        # Ingredient metadata migrations
        add_missing_columns(connection, "ingredients", {
            "strength": "TEXT",
            "unii": "TEXT",
            "source": "TEXT"
        })

        # Ingredient index
        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_ingredients_medication
            ON ingredients(medication_id)
        """)

        # Reaction pairs
        connection.execute("""
            CREATE TABLE IF NOT EXISTS reaction_pairs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                medication_a_id INTEGER NOT NULL,
                medication_b_id INTEGER NOT NULL,
                ingredient_a_id INTEGER NOT NULL,
                ingredient_b_id INTEGER NOT NULL,
                pair_category TEXT NOT NULL,
                search_status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                UNIQUE(
                    medication_a_id,
                    medication_b_id,
                    ingredient_a_id,
                    ingredient_b_id
                ),

                FOREIGN KEY(medication_a_id)
                    REFERENCES medications(id) ON DELETE CASCADE,

                FOREIGN KEY(medication_b_id)
                    REFERENCES medications(id) ON DELETE CASCADE,

                FOREIGN KEY(ingredient_a_id)
                    REFERENCES ingredients(id) ON DELETE CASCADE,

                FOREIGN KEY(ingredient_b_id)
                    REFERENCES ingredients(id) ON DELETE CASCADE
            )
        """)

        # Research sources
        connection.execute("""
            CREATE TABLE IF NOT EXISTS research_sources (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reaction_pair_id INTEGER NOT NULL,
                title TEXT,
                authors TEXT,
                journal TEXT,
                publication_year TEXT,
                doi TEXT,
                pmid TEXT,
                pmcid TEXT,
                source_url TEXT,
                abstract TEXT,
                evidence_status TEXT DEFAULT 'requires_review',
                reaction_confirmed INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY(reaction_pair_id)
                    REFERENCES reaction_pairs(id)
                    ON DELETE CASCADE
            )
        """)

        # Uploaded image tracking
        connection.execute("""
            CREATE TABLE IF NOT EXISTS uploaded_images (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL UNIQUE,
                uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def normalize_ingredient(item):
    if isinstance(item, str):
        return {
            "name": item,
            "strength": "",
            "unii": "",
            "source": "OCR",
            "verified": False
        }

    return {
        "name": item.get("name", "").strip(),
        "strength": item.get("strength", ""),
        "unii": item.get("unii", ""),
        "source": item.get("source", ""),
        "verified": bool(item.get("verified", False))
    }


def save_medication(
    product_name,
    image_filename,
    extraction_result,
    metadata=None
):
    metadata = metadata or {}

    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO medications (
                product_name,
                image_filename,
                ndc,
                manufacturer,
                dosage_form,
                dailymed_setid,
                dailymed_title,
                dailymed_published_date,
                label_source,
                product_match_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            product_name,
            image_filename,
            metadata.get("ndc"),
            metadata.get("manufacturer"),
            metadata.get("dosage_form"),
            metadata.get("dailymed_setid"),
            metadata.get("dailymed_title"),
            metadata.get("dailymed_published_date"),
            extraction_result.get("source"),
            metadata.get(
                "product_match_status",
                "requires_confirmation"
            )
        ))

        medication_id = cursor.lastrowid

        for ingredient_type in ("active", "inactive"):
            key = f"{ingredient_type}_ingredients"

            for raw_item in extraction_result.get(key, []):
                item = normalize_ingredient(raw_item)

                if not item["name"]:
                    continue

                connection.execute("""
                    INSERT INTO ingredients (
                        medication_id,
                        ingredient_name,
                        ingredient_type,
                        verified,
                        strength,
                        unii,
                        source
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    medication_id,
                    item["name"],
                    ingredient_type,
                    int(item["verified"]),
                    item["strength"],
                    item["unii"],
                    item["source"]
                ))

        return medication_id


def get_medication_ingredients(medication_id):
    with get_connection() as connection:
        medication = connection.execute("""
            SELECT *
            FROM medications
            WHERE id = ?
        """, (medication_id,)).fetchone()

        if medication is None:
            return None

        rows = connection.execute("""
            SELECT *
            FROM ingredients
            WHERE medication_id = ?
            ORDER BY ingredient_type, ingredient_name
        """, (medication_id,)).fetchall()

        active = []
        inactive = []

        for row in rows:
            item = dict(row)

            if item["ingredient_type"] == "active":
                active.append(item)
            else:
                inactive.append(item)

        return {
            "medication": dict(medication),
            "active_ingredients": active,
            "inactive_ingredients": inactive
        }


def verify_ingredient(ingredient_id):
    with get_connection() as connection:
        cursor = connection.execute("""
            UPDATE ingredients
            SET verified = 1
            WHERE id = ?
        """, (ingredient_id,))

        return cursor.rowcount > 0


def save_reaction_pair(
    medication_a_id,
    medication_b_id,
    ingredient_a_id,
    ingredient_b_id,
    pair_category
):
    with get_connection() as connection:
        connection.execute("""
            INSERT OR IGNORE INTO reaction_pairs (
                medication_a_id,
                medication_b_id,
                ingredient_a_id,
                ingredient_b_id,
                pair_category
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            medication_a_id,
            medication_b_id,
            ingredient_a_id,
            ingredient_b_id,
            pair_category
        ))

        row = connection.execute("""
            SELECT id
            FROM reaction_pairs
            WHERE medication_a_id = ?
              AND medication_b_id = ?
              AND ingredient_a_id = ?
              AND ingredient_b_id = ?
        """, (
            medication_a_id,
            medication_b_id,
            ingredient_a_id,
            ingredient_b_id
        )).fetchone()

        return row["id"]


def save_research_sources(pair_id, sources, search_status):
    with get_connection() as connection:
        connection.execute("""
            UPDATE reaction_pairs
            SET search_status = ?
            WHERE id = ?
        """, (search_status, pair_id))

        for source in sources:
            connection.execute("""
                INSERT INTO research_sources (
                    reaction_pair_id,
                    title,
                    authors,
                    journal,
                    publication_year,
                    doi,
                    pmid,
                    pmcid,
                    source_url,
                    abstract,
                    evidence_status,
                    reaction_confirmed
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                pair_id,
                source.get("title"),
                source.get("authors"),
                source.get("journal"),
                source.get("publication_year"),
                source.get("doi"),
                source.get("pmid"),
                source.get("pmcid"),
                source.get("source_url"),
                source.get("abstract"),
                source.get("evidence_status", "requires_review"),
                int(source.get("reaction_confirmed", False))
            ))


def get_reaction_research(pair_id):
    with get_connection() as connection:
        pair = connection.execute("""
            SELECT *
            FROM reaction_pairs
            WHERE id = ?
        """, (pair_id,)).fetchone()

        if pair is None:
            return None

        sources = connection.execute("""
            SELECT *
            FROM research_sources
            WHERE reaction_pair_id = ?
        """, (pair_id,)).fetchall()

        return {
            "pair": dict(pair),
            "sources": [dict(source) for source in sources]
        }


# --------------------------------------------------
# UPLOADED IMAGE MANAGEMENT
# --------------------------------------------------

def register_uploaded_image(filename):
    """
    Registers an uploaded image in the database.
    """

    with get_connection() as connection:
        connection.execute("""
            INSERT OR IGNORE INTO uploaded_images (filename)
            VALUES (?)
        """, (filename,))


def get_expired_uploaded_images():
    """
    Retrieves uploaded images that are at least
    10 minutes old.
    """

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT id, filename
            FROM uploaded_images
            WHERE uploaded_at <= datetime('now', '-10 minutes')
        """).fetchall()

        return [dict(row) for row in rows]


def delete_uploaded_image_record(image_id):
    """
    Removes an uploaded image tracking record
    after its image file has been deleted.
    """

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM uploaded_images
            WHERE id = ?
        """, (image_id,))