
import sqlite3
from pathlib import Path

DATABASE_PATH = (
    Path(__file__).resolve().parent / "medichem.db"
)


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS compounds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_name TEXT NOT NULL,
                pubchem_cid INTEGER,
                molecular_formula TEXT,
                canonical_smiles TEXT,
                isomeric_smiles TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS reaction_research (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ingredient_a TEXT NOT NULL,
                ingredient_b TEXT NOT NULL,
                evidence_type TEXT,
                product_smiles TEXT,
                source TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()
