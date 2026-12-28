"""Unit tests for the Single-Stream Baton-Relay engine (300k warn / 500k cliff + FTS5)."""

import tempfile
import unittest
from pathlib import Path

from vessel.baton import BatonRelayStore
from vessel.config import DEFAULT_HANDOFF_CLIFF_TOKENS, DEFAULT_HANDOFF_WARN_TOKENS


class TestBatonRelayStore(unittest.TestCase):
    def test_defaults_are_300k_warn_and_500k_cliff(self) -> None:
        self.assertEqual(DEFAULT_HANDOFF_WARN_TOKENS, 300_000)
        self.assertEqual(DEFAULT_HANDOFF_CLIFF_TOKENS, 500_000)

    def test_warn_cliff_rollover_and_fts5_recall(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            seat = Path(td)
            store = BatonRelayStore(seat / "conversations.db", handoff_path=seat / "HANDOFF.md")

            st0 = store.get_handoff_state()
            self.assertEqual(st0.generation_number, 1)
            self.assertEqual(st0.status, "ACTIVE")

            # Record realistic turn with a unique searchable keyword
            st1 = store.record_message(
                "user",
                "Remember the Clearwater waterfront bi-weekly quote for next Thursday.",
                token_count=120_000,
            )
            self.assertEqual(st1.status, "ACTIVE")

            # Cross 300k graceful warning threshold
            st2 = store.record_message(
                "assistant",
                "Logged the Clearwater waterfront quote and Thursday follow-up.",
                token_count=190_000,
            )
            self.assertEqual(st2.total_tokens, 310_000)
            self.assertEqual(st2.status, "WARN")

            # Cross 500k hard cliff threshold
            st3 = store.record_message("user", "Add pool patio notes too.", token_count=200_000)
            self.assertEqual(st3.total_tokens, 510_000)
            self.assertEqual(st3.status, "CLIFF")

            # Rollover GEN 1 -> GEN 2
            roll = store.prepare_baton_handoff(
                active_objectives="Follow up on Clearwater waterfront quote",
                key_facts="Bi-weekly recurring exterior wash + pool patio",
                next_steps="Confirm Thursday walkthrough time",
            )
            self.assertEqual(roll["sealed_generation"], 1)
            self.assertEqual(roll["active_generation"], 2)
            self.assertTrue((seat / "HANDOFF.md").is_file())
            handoff_text = (seat / "HANDOFF.md").read_text(encoding="utf-8")
            self.assertIn("GEN #1 -> GEN #2", handoff_text)
            self.assertIn("Logged the Clearwater waterfront quote", handoff_text)

            # Active generation is now GEN 2 and reset well below warn
            st4 = store.get_handoff_state()
            self.assertEqual(st4.generation_number, 2)
            self.assertEqual(st4.status, "ACTIVE")

            # FTS5 recall still finds GEN #1 messages across the baton boundary
            hits = store.search_conversation_history("Clearwater waterfront")
            self.assertGreaterEqual(len(hits), 1)
            self.assertEqual(hits[0]["generation_number"], 1)


if __name__ == "__main__":
    unittest.main()
