import csv
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "qa_database.db"
CSV_PATH = Path(__file__).resolve().parent.parent / "data" / "production_orders.csv"


def initialize_database(db_path: Path = DB_PATH) -> sqlite3.Connection:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS orders;")
    cursor.execute("""
        CREATE TABLE orders (
            row_id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            customer_name TEXT,
            part_number TEXT,
            quantity INTEGER,
            unit_price REAL,
            status TEXT
        );
     """)
    conn.commit()
    return conn


def load_csv_to_db(conn: sqlite3.Connection, csv_path: Path = CSV_PATH) -> int:
    cursor = conn.cursor()
    rows_inserted = 0

    with open(csv_path, mode='r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        for row in reader:
            cursor.execute(
                """
                INSERT INTO orders (order_id, customer_name, part_number, quantity, unit_price, status)
                VALUES (?, ?, ?, ?, ?, ?);
                """, 
                (
                    int(row['order_id']),
                    row['customer_name'].strip() or None,
                    row['part_number'].strip(), 
                    int(row['quantity']),
                    float(row['unit_price']),
                    row['status'].strip(),
                ),
            )
            rows_inserted += 1

    conn.commit()
    return rows_inserted

if __name__ == "__main__":
    connection = initialize_database()
    count = load_csv_to_db(connection)
    print(f"Loaded {count} records into {DB_PATH.name}.")
    connection.close()