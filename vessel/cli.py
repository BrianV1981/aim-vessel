"""Command-line interface for J.O.S.H.U.A. Vessel."""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path
from typing import List, Optional

from . import __version__
from .baton import BatonRelayStore
from .config import VesselConfig
from .memory import VesselMemory
from .scaffold import VALID_TEMPLATES, scaffold_seat


def _cmd_init(args: argparse.Namespace) -> int:
    result = scaffold_seat(
        args.path,
        vessel_name=args.name,
        template=args.template,
        operator_name=args.operator_name,
        operator_email=args.operator_email,
        local_git_ledger=not args.no_git,
    )
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Scaffolded J.O.S.H.U.A. Vessel seat ({result['template']}) at {result['seat_dir']}")
        print(f"  Active Generation: GEN #{result['active_generation']}")
        print(f"  Local-only Git ledger: {result['git_local_only']}")
    return 0


def _cmd_status(args: argparse.Namespace) -> int:
    seat = Path(args.path).resolve()
    cfg = VesselConfig.load(seat / "config" / "vessel.json")
    baton = BatonRelayStore(
        seat / "conversations.db",
        handoff_path=seat / "HANDOFF.md",
        context_window=cfg.model_context_window,
        warn_tokens=cfg.handoff_warn_tokens,
        cliff_tokens=cfg.handoff_cliff_tokens,
    )
    mem = VesselMemory(seat)
    payload = {
        "vessel_version": __version__,
        "seat_dir": str(seat),
        "vessel_name": cfg.vessel_name,
        "template": cfg.template,
        "handoff": baton.get_handoff_state().__dict__,
        "wiki_pages": mem.list_pages(),
        "has_profile": mem.profile_path.is_file(),
        "has_handoff_md": baton.handoff_path.is_file(),
    }
    if args.as_json:
        print(json.dumps(payload, indent=2))
    else:
        h = payload["handoff"]
        print(f"Vessel: {cfg.vessel_name} ({cfg.template}) — {seat}")
        print(
            f"Stream: GEN #{h['generation_number']} | {h['total_tokens']:,} tokens "
            f"(warn {h['warn_tokens']:,} / cliff {h['cliff_tokens']:,}) | status={h['status']}"
        )
        print(f"Memory: profile.md={'OK' if payload['has_profile'] else 'MISSING'} | wiki pages={len(payload['wiki_pages'])}")
    return 0


def _cmd_doctor(args: argparse.Namespace) -> int:
    seat = Path(args.path).resolve()
    required = [
        "AGENTS.md",
        "VESSEL.md",
        "profile.md",
        "HANDOFF.md",
        "config/vessel.json",
        "memory-wiki/index.md",
        "memory-wiki/log.md",
        "conversations.db",
    ]
    missing = [rel for rel in required if not (seat / rel).exists()]
    checks = {
        "seat_dir": str(seat),
        "missing_files": missing,
        "bwrap_available": shutil.which("bwrap") is not None,
        "lancedb_installed": importlib.util.find_spec("lancedb") is not None,
        "aim_joshua_installed": importlib.util.find_spec("aim_joshua") is not None,
        "ok": len(missing) == 0,
    }
    if args.as_json:
        print(json.dumps(checks, indent=2))
    else:
        print(f"--- J.O.S.H.U.A. VESSEL DOCTOR (v{__version__}) ---")
        print(f"Seat: {seat}")
        print(f"[{'OK' if not missing else 'FAIL'}] Seat contract files" + (f" (missing: {', '.join(missing)})" if missing else ""))
        print(f"[{'OK' if checks['bwrap_available'] else 'INFO'}] Linux bwrap sandbox available: {checks['bwrap_available']}")
        print(f"[{'OK' if checks['lancedb_installed'] else 'INFO'}] LanceDB RAG engine installed: {checks['lancedb_installed']}")
    return 0 if checks["ok"] else 1


def _cmd_search(args: argparse.Namespace) -> int:
    seat = Path(args.path).resolve()
    cfg = VesselConfig.load(seat / "config" / "vessel.json")
    mem = VesselMemory(seat)
    baton = BatonRelayStore(
        seat / "conversations.db",
        handoff_path=seat / "HANDOFF.md",
        context_window=cfg.model_context_window,
        warn_tokens=cfg.handoff_warn_tokens,
        cliff_tokens=cfg.handoff_cliff_tokens,
    )
    payload = {
        "query": args.query,
        "wiki_hits": mem.search_memory_wiki(args.query, limit=args.limit),
        "conversation_hits": baton.search_conversation_history(args.query, limit=args.limit),
    }
    if args.as_json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Search: {args.query!r}")
        print(f"  Wiki hits: {len(payload['wiki_hits'])}")
        for h in payload["wiki_hits"]:
            print(f"    - {h['path']} (score={h['score']})")
        print(f"  Conversation hits: {len(payload['conversation_hits'])}")
        for h in payload["conversation_hits"]:
            print(f"    - GEN #{h['generation_number']} [{h['role']}]: {h['content'][:100]}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aim-vessel",
        description="J.O.S.H.U.A. Vessel — Autopilot Agent Seat Scaffolder & Runtime CLI.",
    )
    parser.add_argument("--version", action="version", version=f"aim-vessel {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Scaffold a new J.O.S.H.U.A. Vessel seat workspace.")
    p_init.add_argument("path", help="Target directory for the new seat.")
    p_init.add_argument("--name", default="J.O.S.H.U.A. Vessel", help="Friendly assistant persona name.")
    p_init.add_argument("--template", choices=VALID_TEMPLATES, default="personal")
    p_init.add_argument("--operator-name", default="")
    p_init.add_argument("--operator-email", default="")
    p_init.add_argument("--no-git", action="store_true", help="Skip initializing a local-only git ledger.")
    p_init.add_argument("--json", action="store_true", dest="as_json")
    p_init.set_defaults(func=_cmd_init)

    p_status = sub.add_parser("status", help="Inspect Baton-Relay generation, token budget, and memory health.")
    p_status.add_argument("path", nargs="?", default=".")
    p_status.add_argument("--json", action="store_true", dest="as_json")
    p_status.set_defaults(func=_cmd_status)

    p_doc = sub.add_parser("doctor", help="Validate Vessel seat files and optional sandbox/RAG dependencies.")
    p_doc.add_argument("path", nargs="?", default=".")
    p_doc.add_argument("--json", action="store_true", dest="as_json")
    p_doc.set_defaults(func=_cmd_doctor)

    p_search = sub.add_parser("search", help="Search memory-wiki/ and conversations.db FTS5 across all generations.")
    p_search.add_argument("path")
    p_search.add_argument("query")
    p_search.add_argument("--limit", type=int, default=6)
    p_search.add_argument("--json", action="store_true", dest="as_json")
    p_search.set_defaults(func=_cmd_search)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
