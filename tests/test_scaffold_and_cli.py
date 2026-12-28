"""Unit tests for seat scaffolding across all templates and CLI commands."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from vessel.cli import main as cli_main
from vessel.scaffold import VALID_TEMPLATES, scaffold_seat


class TestScaffoldAndCLI(unittest.TestCase):
    def test_scaffold_all_templates(self) -> None:
        for tmpl in VALID_TEMPLATES:
            with self.subTest(template=tmpl), tempfile.TemporaryDirectory() as td:
                seat = Path(td) / f"seat-{tmpl}"
                res = scaffold_seat(
                    seat,
                    vessel_name=f"Test {tmpl.title()}",
                    template=tmpl,
                    operator_name="Jordan Lee",
                    operator_email="jordan@example.com",
                )
                self.assertEqual(res["template"], tmpl)
                self.assertEqual(res["active_generation"], 1)
                self.assertTrue((seat / "AGENTS.md").is_file())
                self.assertTrue((seat / "VESSEL.md").is_file())
                self.assertTrue((seat / "profile.md").is_file())
                self.assertTrue((seat / "HANDOFF.md").is_file())
                self.assertTrue((seat / "conversations.db").is_file())
                self.assertTrue((seat / "memory-wiki" / "index.md").is_file())
                self.assertTrue((seat / "config" / "vessel.json").is_file())
                self.assertTrue((seat / ".git" / "hooks" / "pre-push").is_file())

    def test_cli_init_status_doctor_search(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            seat = Path(td) / "my-vessel"

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(
                    [
                        "init",
                        str(seat),
                        "--name",
                        "Nova",
                        "--template",
                        "concierge",
                        "--operator-name",
                        "Sam",
                        "--json",
                    ]
                )
            self.assertEqual(rc, 0)
            init_data = json.loads(buf.getvalue())
            self.assertEqual(init_data["template"], "concierge")

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(["doctor", str(seat), "--json"])
            self.assertEqual(rc, 0)
            doc_data = json.loads(buf.getvalue())
            self.assertTrue(doc_data["ok"])
            self.assertEqual(doc_data["missing_files"], [])

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(["status", str(seat), "--json"])
            self.assertEqual(rc, 0)
            status_data = json.loads(buf.getvalue())
            self.assertEqual(status_data["handoff"]["warn_tokens"], 300_000)
            self.assertEqual(status_data["handoff"]["cliff_tokens"], 500_000)

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(["search", str(seat), "concierge", "--json"])
            self.assertEqual(rc, 0)
            search_data = json.loads(buf.getvalue())
            self.assertIn("wiki_hits", search_data)
            self.assertIn("conversation_hits", search_data)


if __name__ == "__main__":
    unittest.main()
