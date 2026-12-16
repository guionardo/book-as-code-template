import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parent
VALIDATOR = ROOT.parent / "validate_tables.rb"
FIXTURES = ROOT / "fixtures/tables"


class TableValidatorTests(unittest.TestCase):
    def run_validator(self, document):
        return subprocess.run(
            ["bundle", "exec", "ruby", str(VALIDATOR), "--document", str(document)],
            cwd=ROOT.parent.parent,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def test_valid_tables_include_implicit_merged_and_code_examples(self):
        result = self.run_validator(FIXTURES / "valid.adoc")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("table validation: OK", result.stdout)

    def test_invalid_explicit_implicit_and_included_tables_report_locations(self):
        result = self.run_validator(FIXTURES / "invalid.adoc")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid.adoc:", result.stderr)
        self.assertIn("invalid-included.adoc:", result.stderr)
        self.assertIn("4 colunas efetivas", result.stderr)
        self.assertIn("3 violação(ões)", result.stderr)
