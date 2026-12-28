"""Single-stream Baton-Relay conversation store (GEN 1..N) with SQLite FTS5.

Mirrors the production Option 1A baton pattern:
- Users interact with ONE continuous conversation stream.
- At 300k tokens (default), a graceful handoff warning arms so the assistant
  finishes answering and calls `prepare_baton_handoff`.
- At 500k tokens (default), a hard cliff triggers automatic rollover.
- Sealed generations remain instantly searchable via SQLite FTS5.
"""

from __future__ import annotations

import datetime as dt
import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from .config import (
    DEFAULT_HANDOFF_CLIFF_TOKENS,
    DEFAULT_HANDOFF_WARN_TOKENS,
    DEFAULT_MODEL_CONTEXT_WINDOW,
)


def _utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def estimate_tokens(text: str) -> int:
    """Fast deterministic token estimator (~4 chars/token) when provider usage is absent."""
    if not text:
        return 0
    return max(1, (len(text) + 3) // 4)


@dataclass
class HandoffState:
    generation_number: int
    total_tokens: int
    warn_tokens: int
    cliff_tokens: int
    context_window: int
    status: str  # "ACTIVE" | "WARN" | "CLIFF"
    percent_of_window: float


class BatonRelayStore:
    """Manages `conversations.db` generations, turns, FTS5 search, and baton rollovers."""

    def __init__(
        self,
        db_path: Path | str,
        *,
        handoff_path: Optional[Path | str] = None,
        context_window: int = DEFAULT_MODEL_CONTEXT_WINDOW,
        warn_tokens: int = DEFAULT_HANDOFF_WARN_TOKENS,
        cliff_tokens: int = DEFAULT_HANDOFF_CLIFF_TOKENS,
    ) -> None:
        self.db_path = Path(db_path)
        self.handoff_path = Path(handoff_path) if handoff_path else self.db_path.parent / "HANDOFF.md"
        self.context_window = context_window
        self.warn_tokens = warn_tokens
        self.cliff_tokens = cliff_tokens
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS generations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    generation_number INTEGER NOT NULL UNIQUE,
                    status TEXT NOT NULL DEFAULT 'ACTIVE',
                    total_tokens INTEGER NOT NULL DEFAULT 0,
                    handoff_summary TEXT NOT NULL DEFAULT '',
                    carryover_reply TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    sealed_at TEXT
                );

                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    generation_number INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    channel TEXT NOT NULL DEFAULT 'chat',
                    content TEXT NOT NULL,
                    token_count INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (generation_number) REFERENCES generations(generation_number)
                );

                CREATE VIRTUAL TABLE IF NOT EXISTS messages_fts USING fts5(
                    content,
                    role UNINDEXED,
                    channel UNINDEXED,
                    generation_number UNINDEXED,
                    content='messages',
                    content_rowid='id'
                );

                CREATE TRIGGER IF NOT EXISTS messages_ai AFTER INSERT ON messages BEGIN
                    INSERT INTO messages_fts(rowid, content, role, channel, generation_number)
                    VALUES (new.id, new.content, new.role, new.channel, new.generation_number);
                END;

                CREATE TRIGGER IF NOT EXISTS messages_ad AFTER DELETE ON messages BEGIN
                    INSERT INTO messages_fts(messages_fts, rowid, content, role, channel, generation_number)
                    VALUES ('delete', old.id, old.content, old.role, old.channel, old.generation_number);
                END;
                """
            )
            row = conn.execute(
                "SELECT generation_number FROM generations WHERE status = 'ACTIVE' ORDER BY generation_number DESC LIMIT 1"
            ).fetchone()
            if row is None:
                conn.execute(
                    "INSERT INTO generations (generation_number, status, total_tokens, created_at) VALUES (1, 'ACTIVE', 0, ?)",
                    (_utc_now_iso(),),
                )

    def get_active_generation(self) -> Dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM generations WHERE status = 'ACTIVE' ORDER BY generation_number DESC LIMIT 1"
            ).fetchone()
            if row is None:
                raise RuntimeError("No ACTIVE generation found in conversations.db")
            return dict(row)

    def get_handoff_state(self) -> HandoffState:
        gen = self.get_active_generation()
        tokens = int(gen["total_tokens"])
        if tokens >= self.cliff_tokens:
            status = "CLIFF"
        elif tokens >= self.warn_tokens:
            status = "WARN"
        else:
            status = "ACTIVE"
        pct = round((tokens / max(1, self.context_window)) * 100.0, 2)
        return HandoffState(
            generation_number=int(gen["generation_number"]),
            total_tokens=tokens,
            warn_tokens=self.warn_tokens,
            cliff_tokens=self.cliff_tokens,
            context_window=self.context_window,
            status=status,
            percent_of_window=pct,
        )

    def record_message(
        self,
        role: str,
        content: str,
        *,
        channel: str = "chat",
        token_count: Optional[int] = None,
    ) -> HandoffState:
        tokens = estimate_tokens(content) if token_count is None else max(0, int(token_count))
        now = _utc_now_iso()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT generation_number FROM generations WHERE status = 'ACTIVE' ORDER BY generation_number DESC LIMIT 1"
            ).fetchone()
            gen_num = int(row["generation_number"])
            conn.execute(
                """
                INSERT INTO messages (generation_number, role, channel, content, token_count, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (gen_num, role, channel, content, tokens, now),
            )
            conn.execute(
                "UPDATE generations SET total_tokens = total_tokens + ? WHERE generation_number = ?",
                (tokens, gen_num),
            )
        return self.get_handoff_state()

    def prepare_baton_handoff(
        self,
        *,
        active_objectives: str,
        key_facts: str = "",
        insights_and_traps: str = "",
        next_steps: str = "",
        verbatim_last_reply: str = "",
    ) -> Dict[str, Any]:
        """Seals the current generation, writes HANDOFF.md, and opens GEN #(N+1)."""
        now = _utc_now_iso()
        with self._connect() as conn:
            current = conn.execute(
                "SELECT * FROM generations WHERE status = 'ACTIVE' ORDER BY generation_number DESC LIMIT 1"
            ).fetchone()
            cur_num = int(current["generation_number"])
            next_num = cur_num + 1

            if not verbatim_last_reply:
                last_msg = conn.execute(
                    "SELECT content FROM messages WHERE generation_number = ? AND role = 'assistant' ORDER BY id DESC LIMIT 1",
                    (cur_num,),
                ).fetchone()
                if last_msg:
                    verbatim_last_reply = str(last_msg["content"])

            handoff_md = (
                f"# Baton Handoff — GEN #{cur_num} -> GEN #{next_num}\n\n"
                f"> **Sealed:** `{now}` · **Sealed Tokens:** `{current['total_tokens']:,}`\n"
                f"> **Policy:** Warn at `{self.warn_tokens:,}` · Hard Cliff at `{self.cliff_tokens:,}`\n\n"
                f"## Active Objectives\n{active_objectives.strip() or '- None recorded.'}\n\n"
                f"## Key Facts & Entities\n{key_facts.strip() or '- None recorded.'}\n\n"
                f"## Insights & Guardrails\n{insights_and_traps.strip() or '- None recorded.'}\n\n"
                f"## Pending Next Steps\n{next_steps.strip() or '- Ready for next operator request.'}\n"
            )
            if verbatim_last_reply.strip():
                handoff_md += (
                    "\n## Prior Generation Final Reply (Verbatim Carry-Over)\n"
                    f"{verbatim_last_reply.strip()}\n"
                )

            conn.execute(
                """
                UPDATE generations
                SET status = 'SEALED', handoff_summary = ?, carryover_reply = ?, sealed_at = ?
                WHERE generation_number = ?
                """,
                (handoff_md, verbatim_last_reply, now, cur_num),
            )
            seed_tokens = estimate_tokens(handoff_md)
            conn.execute(
                """
                INSERT INTO generations (generation_number, status, total_tokens, handoff_summary, carryover_reply, created_at)
                VALUES (?, 'ACTIVE', ?, ?, ?, ?)
                """,
                (next_num, seed_tokens, handoff_md, verbatim_last_reply, now),
            )

        self.handoff_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.handoff_path.with_suffix(".md.tmp")
        tmp.write_text(handoff_md, encoding="utf-8")
        tmp.replace(self.handoff_path)

        return {
            "sealed_generation": cur_num,
            "active_generation": next_num,
            "handoff_path": str(self.handoff_path),
            "seed_tokens": seed_tokens,
        }

    def search_conversation_history(self, query: str, *, limit: int = 8) -> List[Dict[str, Any]]:
        """Full-text search across ALL sealed and active generations via FTS5."""
        cleaned = " ".join((query or "").strip().split())
        if not cleaned:
            return []
        # Quote individual terms safely for FTS5 MATCH syntax
        terms = [f'"{tok.replace(chr(34), "")}"' for tok in cleaned.split() if tok.replace('"', "")]
        if not terms:
            return []
        fts_query = " OR ".join(terms)
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT m.id, m.generation_number, m.role, m.channel, m.content, m.created_at,
                       bm25(messages_fts) AS rank
                FROM messages_fts
                JOIN messages m ON m.id = messages_fts.rowid
                WHERE messages_fts MATCH ?
                ORDER BY rank ASC, m.id DESC
                LIMIT ?
                """,
                (fts_query, max(1, min(int(limit), 50))),
            ).fetchall()
            return [dict(r) for r in rows]

    def telemetry(self) -> Dict[str, Any]:
        with self._connect() as conn:
            gens = conn.execute(
                "SELECT generation_number, status, total_tokens, created_at, sealed_at FROM generations ORDER BY generation_number ASC"
            ).fetchall()
            msg_count = conn.execute("SELECT COUNT(*) AS n FROM messages").fetchone()["n"]
        return {
            "active": self.get_handoff_state().__dict__,
            "generation_count": len(gens),
            "message_count": int(msg_count),
            "generations": [dict(g) for g in gens],
        }
