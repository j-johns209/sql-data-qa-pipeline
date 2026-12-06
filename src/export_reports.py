import csv
import sqlite3
from pathlib import Path
from db_loader import DB_PATH, initialize_database, load_csv_to_db

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"
VALID_STATUSES = {"PENDING", "SHIPPED", "COMPLETED", "CANCELLED"}


def generate_qa_reports(conn: sqlite3.Connection) -> tuple[int, int]:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    cursor = conn.cursor()

    #1. Identify duplicate order_ids using SQL GROUP BY / HAVING
    cursor.execute("""
        SELECT order_id
        FROM orders
        GROUP BY order_id
        HAVING COUNT(*) > 1;
    """)
    duplicate_ids = {row[0] for row in cursor.fetchall()}

    #2. Fetch all staged records to evaluate against business rules
    cursor.execute("""
        SELECT row_id, order_id, customer_name, part_number, quantity, unit_price, status
        FROM orders
        ORDER BY row_id;
    """)
    rows = cursor.fetchall()

    clean_records = []
    quarantined_records = []

    for row in rows:
        row_id, order_id, customer_name, part_number, quantity, unit_price, status = row
        reasons = []

        if  order_id in duplicate_ids:
            reasons.append("Duplicate order_id")
        if not customer_name or not part_number:
            reasons.append("Missing required field")
        if quantity is None or quantity <= 0 or unit_price is None or unit_price < 0:
            reasons.append("Invalid quantity or unit_price")
        if status not in VALID_STATUSES:
            reasons.append("Invalid status code ({status})")

        record_dict = {
            "order_id": order_id,
            "customer_name": customer_name or "",
            "part_number": part_number or "",
            "quantity": quantity,
            "unit_price": unit_price,
            "status": status,
        }

        if reasons:
            record_dict["failure_reason"] = "; ".join(reasons)
            quarantined_records.append(record_dict)
        else:
            clean_records.append(record_dict)

    #3. Export clean orders ready for production
    clean_path = OUTPUT_DIR / "clean_orders.csv"
    clean_fields = ["order_id", "customer_name", "part_number", "quantity", "unit_price", "status"]
    with open(clean_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=clean_fields)
        writer.writeheader()
        writer.writerows(clean_records)

    #4. Export quarantined defects with root-cause reasons
    quarantine_path = OUTPUT_DIR / "quarantined_defects.csv"
    quarantine_fields = clean_fields + ["failure_reason"]
    with open(quarantine_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=quarantine_fields)
        writer.writeheader()
        writer.writerows(quarantined_records)

    return len(clean_records), len(quarantined_records)

if __name__ == "__main__":
    connection = initialize_database(DB_PATH)
    load_csv_to_db(connection)
    clean_count, defect_count = generate_qa_reports(connection)
    print(f"QA reports generated: {clean_count} clean records, {defect_count} quarantined records.")
    connection.close()
    print(f"Export complete: {clean_count} clean order -> output/clean_orders.csv")
    print(f"Export complete: {defect_count} quarantined rows -> output/quarantined_defects.csv")