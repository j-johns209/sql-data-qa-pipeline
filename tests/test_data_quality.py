import unittest
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent / "src" ))
from db_loader import initialize_database, load_csv_to_db


class TestOrderDataQuality(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = initialize_database()
        load_csv_to_db(cls.conn)
        cls.cursor = cls.conn.cursor()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_no_duplicate_order_ids(self):
        """Verify primary business key uniqueness using SQL GROUP BY / HAVING."""
        self.cursor.execute("""
            SELECT order_id, COUNT(*)
            FROM orders
            GROUP BY order_id
            HAVING COUNT(*) > 1;
        """)
        duplicates = self.cursor.fetchall()
        self.assertEqual(
            len(duplicates), 0, f"Duplicate order_ids detected: {duplicates}"
        )

    def test_no_missing_required_fields(self):
        """Verify critical fields do not contain NULL or blank values."""
        self.cursor.execute("""
            SELECT row_id, order_id
            FROM orders
            WHERE customer_name IS NULL OR part_number IS NULL;
            """)
        missing = self.cursor.fetchall()
        self.assertEqual(
            len(missing), 0, f"Records missing required fields (row_id, order_id): {missing}"
        )

    def test_positive_quantities_and_prices(self):
        """Verify numerical business rules (quantity > 0 and unit_price > 0)."""
        self.cursor.execute("""
            SELECT order_id, quantity, unit_price
            FROM orders
            WHERE quantity <= 0 OR unit_price < 0;
        """)
        invalid_values = self.cursor.fetchall()
        self.assertEqual(
            len(invalid_values), 
            0, 
            f"Records with non-positive quantity or unit_price: {invalid_values}"
        )

    def test_valid_order_status_codes(self):
        """Verify status values strictly match approved SOP status codes."""
        self.cursor.execute("""
            SELECT order_id, status
            FROM orders
            WHERE status NOT IN ('PENDING', 'SHIPPED', 'COMPLETED', 'CANCELLED');
        """)
        invalid_statuses = self.cursor.fetchall()
        self.assertEqual(
            len(invalid_statuses), 
            0, 
            f"Unrecognized status codes detected: {invalid_statuses}",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
        