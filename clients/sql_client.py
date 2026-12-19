
import sqlite3
from pathlib import Path
from configs.settings import DATABASE_PATH


class SQLClient:

    def __init__(self, database_path=DATABASE_PATH):
        self.database_path = database_path

    def execute_query(self, sql):
        # check db path is set
        if not self.database_path:
            raise Exception(f"The database path is not set. Please set environment variable: DATABASE_PATH")

        # check db path is a valid file path
        database_file = Path(self.database_path)
        if not database_file.exists():
            raise FileNotFoundError(f"The database file provided does not exist. DB File: {self.database_path}")

        # Creates a brand new, isolated database in RAM for each test
        conn = sqlite3.connect(self.database_path)
        conn.row_factory = sqlite3.Row  # Allows accessing columns by name
        cursor = conn.cursor()
        cursor.execute(sql)
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        return [dict(row) for row in rows]

