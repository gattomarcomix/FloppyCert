import unittest
from fc_generation_record import validate_generation_record, compare_generation_records


class GenerationRecordTests(unittest.TestCase):
    def setUp(self):
        self.record = dict(schema_version=1, object_id="test.object",
                           generation=42, blob="a"*40)

    def test_snapshot(self):
        result = validate_generation_record(self.record, "test.object")
        self.assertEqual(result, self.record)
        result["generation"] = 0
        self.assertEqual(self.record["generation"], 42)

    def test_schema(self):
        for key in self.record:
            record = dict(self.record)
            del record[key]
            with self.assertRaises(ValueError):
                validate_generation_record(record, "test.object")
        for record in (None, [], dict(self.record, extra=True)):
            with self.assertRaises(ValueError):
                validate_generation_record(record, "test.object")
        for version in (True, 0, 2, "1", 1.0):
            with self.assertRaises(ValueError):
                validate_generation_record(dict(self.record, schema_version=version), "test.object")

    def test_identity(self):
        for value in ("other", "", "../object", True, None):
            with self.assertRaises(ValueError):
                validate_generation_record(dict(self.record, object_id=value), "test.object")
            with self.assertRaises(ValueError):
                validate_generation_record(self.record, value)

    def test_generation_and_blob(self):
        for value in (-1, True, 1.0, "42", None):
            with self.assertRaises(ValueError):
                validate_generation_record(dict(self.record, generation=value), "test.object")
        for value in ("a"*39, "a"*41, "A"*40, "g"*40, None, 42):
            with self.assertRaises(ValueError):
                validate_generation_record(dict(self.record, blob=value), "test.object")
        for value in (0, 2**64, 2**256):
            self.assertEqual(validate_generation_record(
                dict(self.record, generation=value), "test.object")["generation"], value)

    def test_decisions(self):
        for generation, same, expected in (
                (41, True, "ROLLBACK"), (41, False, "ROLLBACK"),
                (42, True, "UNCHANGED"), (42, False, "CONFLICT"),
                (43, True, "ADVANCE"), (43, False, "ADVANCE"),
                (2**256, True, "ADVANCE"), (2**256, False, "ADVANCE")):
            candidate = dict(self.record, generation=generation,
                             blob="a"*40 if same else "b"*40)
            self.assertEqual(compare_generation_records(
                self.record, candidate, "test.object"), expected)
        for previous, candidate in (({}, self.record), (self.record, {})):
            with self.assertRaises(ValueError):
                compare_generation_records(previous, candidate, "test.object")


if __name__ == "__main__":
    unittest.main()
