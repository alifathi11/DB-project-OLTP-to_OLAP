import unittest 

from config import AUDIT_CONFIG
from postgres_db import read_audit_records

class TestPostgresAudit(unittest.TestCase):

    def test_read_audit_records(self): 
        records = read_audit_records(
            last_audit_id=0, 
            batch_size=500
        )

        self.assertGreater(len(records), 0)

        first_record = records[0]

        self.assertIn(AUDIT_CONFIG["id_column"], first_record)
        self.assertIn(AUDIT_CONFIG["source_table_column"], first_record)
        self.assertIn(AUDIT_CONFIG["operation_column"], first_record)
        self.assertIn(AUDIT_CONFIG["data_column"], first_record)



if __name__ == "__main__":
    unittest.main()

