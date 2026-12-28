"""Autopilot Seat Memory: `profile.md`, `memory-wiki/`, and optional LanceDB bridge."""

from __future__ import annotations

import datetime as dt
import re
from pathlib import Path
from typing import Any, Dict, List


def _utc_stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _slugify(name: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", (name or "").strip().lower()).strip("_")
    return slug or "note"


class VesselMemory:
    """Manages a Vessel seat's persistent `profile.md` and `memory-wiki/`."""

    def __init__(self, seat_dir: Path | str) -> None:
        self.seat_dir = Path(seat_dir).resolve()
        self.profile_path = self.seat_dir / "profile.md"
        self.wiki_dir = self.seat_dir / "memory-wiki"
        self.pages_dir = self.wiki_dir / "pages"
        self.index_path = self.wiki_dir / "index.md"
        self.log_path = self.wiki_dir / "log.md"

    def _ensure_within_seat(self, target: Path) -> Path:
        resolved = target.resolve()
        try:
            resolved.relative_to(self.seat_dir)
        except ValueError as exc:
            raise PermissionError(f"Path escapes vessel workspace: {target}") from exc
        return resolved

    def read_profile(self) -> str:
        if not self.profile_path.is_file():
            return ""
        return self.profile_path.read_text(encoding="utf-8")

    def save_profile(
        self,
        *,
        operator_name: str = "",
        operator_email: str = "",
        focus: str = "",
        preferences: str = "",
        exclusions: str = "",
    ) -> Dict[str, Any]:
        lines = [
            "# Operator Profile",
            "",
            f"> **Updated:** `{_utc_stamp()}`",
            "",
            f"- **Operator Name:** {operator_name.strip() or '(not set)'}",
            f"- **Operator Email:** {operator_email.strip() or '(not set)'}",
            f"- **Primary Focus / Domain:** {focus.strip() or '(not set)'}",
            f"- **Communication & Style Preferences:** {preferences.strip() or '(default concise)'}",
            f"- **Exclusions / Boundaries:** {exclusions.strip() or '(none specified)'}",
            "",
        ]
        self.profile_path.parent.mkdir(parents=True, exist_ok=True)
        self.profile_path.write_text("\n".join(lines), encoding="utf-8")
        return {"saved": True, "path": str(self.profile_path)}

    def update_memory_wiki(
        self,
        *,
        page_slug: str,
        title: str,
        content: str,
        summary: str = "",
    ) -> Dict[str, Any]:
        slug = _slugify(page_slug)
        self.pages_dir.mkdir(parents=True, exist_ok=True)
        page_path = self._ensure_within_seat(self.pages_dir / f"{slug}.md")

        body = (
            f"# {title.strip() or slug}\n\n"
            f"> **Updated:** `{_utc_stamp()}`\n\n"
            f"{content.strip()}\n"
        )
        page_path.write_text(body, encoding="utf-8")
        self._rebuild_index()

        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.log_path.is_file():
            self.log_path.write_text("# Memory Wiki Consolidation Log\n\n", encoding="utf-8")
        note = summary.strip() or f"Updated page `{slug}.md` ({title.strip() or slug})."
        with self.log_path.open("a", encoding="utf-8") as lf:
            lf.write(f"- **{_utc_stamp()} — `pages/{slug}.md`:** {note}\n")

        return {
            "page": f"pages/{slug}.md",
            "title": title.strip() or slug,
            "indexed": True,
        }

    def _rebuild_index(self) -> None:
        pages = sorted(self.pages_dir.glob("*.md")) if self.pages_dir.is_dir() else []
        lines = [
            "# Memory Wiki Index",
            "",
            f"> **Auto-maintained by J.O.S.H.U.A. Vessel** · Pages: `{len(pages)}`",
            "",
        ]
        if not pages:
            lines.append("- *(No durable pages yet — knowledge will compound here automatically.)*")
        else:
            for p in pages:
                first_heading = p.stem
                for raw_line in p.read_text(encoding="utf-8").splitlines():
                    if raw_line.startswith("# "):
                        first_heading = raw_line[2:].strip()
                        break
                lines.append(f"- [{first_heading}](pages/{p.name})")
        lines.append("")
        self.index_path.parent.mkdir(parents=True, exist_ok=True)
        self.index_path.write_text("\n".join(lines), encoding="utf-8")

    def search_memory_wiki(self, query: str, *, limit: int = 6) -> List[Dict[str, Any]]:
        """Lexical fallback search over `memory-wiki/` (supplements LanceDB RAG when offline)."""
        tokens = [t.lower() for t in re.findall(r"[a-zA-Z0-9_]+", query or "") if len(t) >= 2]
        if not tokens or not self.wiki_dir.is_dir():
            return []

        scored: List[tuple[int, Path, str]] = []
        for md in sorted(self.wiki_dir.rglob("*.md")):
            text = md.read_text(encoding="utf-8", errors="ignore")
            low = text.lower()
            score = sum(low.count(tok) for tok in tokens)
            if score > 0:
                scored.append((score, md, text))

        scored.sort(key=lambda item: (-item[0], str(item[1])))
        results: List[Dict[str, Any]] = []
        for score, path, text in scored[: max(1, min(int(limit), 20))]:
            rel = str(path.relative_to(self.seat_dir))
            results.append(
                {
                    "path": rel,
                    "score": score,
                    "excerpt": text[:1200],
                }
            )
        return results

    def list_pages(self) -> List[str]:
        if not self.pages_dir.is_dir():
            return []
        return [p.name for p in sorted(self.pages_dir.glob("*.md"))]
