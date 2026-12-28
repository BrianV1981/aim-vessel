"""Seat scaffolder for J.O.S.H.U.A. Vessel workspaces."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Dict

from .baton import BatonRelayStore
from .config import VesselConfig
from .memory import VesselMemory

REPO_ROOT = Path(__file__).resolve().parents[1]
TEMPLATES_DIR = REPO_ROOT / "templates"
VALID_TEMPLATES = ("personal", "concierge", "analyst")

LOCAL_ONLY_PRE_PUSH_HOOK = """#!/usr/bin/env bash
echo "[BLOCKED] This J.O.S.H.U.A. Vessel seat is configured as LOCAL-ONLY. git push is disabled." >&2
exit 1
"""


def _load_template_file(template: str, filename: str) -> str:
    tdir = TEMPLATES_DIR / template
    candidate = tdir / filename
    if candidate.is_file():
        return candidate.read_text(encoding="utf-8")
    fallback = TEMPLATES_DIR / "personal" / filename
    if fallback.is_file():
        return fallback.read_text(encoding="utf-8")
    raise FileNotFoundError(f"Missing template file {filename} for template '{template}'")


def scaffold_seat(
    target_dir: Path | str,
    *,
    vessel_name: str = "J.O.S.H.U.A. Vessel",
    template: str = "personal",
    operator_name: str = "",
    operator_email: str = "",
    local_git_ledger: bool = True,
) -> Dict[str, object]:
    """Creates a clean, standardized J.O.S.H.U.A. Vessel seat directory."""
    if template not in VALID_TEMPLATES:
        raise ValueError(f"Unknown template '{template}'. Choose from: {', '.join(VALID_TEMPLATES)}")

    seat = Path(target_dir).resolve()
    seat.mkdir(parents=True, exist_ok=True)

    for sub in ("config", "data", "exports", "memory-wiki/pages"):
        (seat / sub).mkdir(parents=True, exist_ok=True)

    replacements = {
        "{{VESSEL_NAME}}": vessel_name,
        "{{OPERATOR_NAME}}": operator_name or "[ASK OPERATOR FOR THEIR NAME ON TURN 1 AND SAVE VIA save_profile]",
        "{{OPERATOR_EMAIL}}": operator_email or "[ASK OPERATOR FOR THEIR EMAIL ON TURN 1 AND SAVE VIA save_profile]",
    }

    for fname in ("AGENTS.md", "VESSEL.md"):
        dest = seat / fname
        if not dest.exists():
            content = _load_template_file(template, fname)
            for k, v in replacements.items():
                content = content.replace(k, v)
            dest.write_text(content, encoding="utf-8")

    # Config
    cfg = VesselConfig(
        vessel_name=vessel_name,
        template=template,
        operator_name=operator_name,
        operator_email=operator_email,
        allowed_command_senders=[operator_email] if operator_email else [],
    )
    cfg_path = seat / "config" / "vessel.json"
    if not cfg_path.exists():
        cfg.save(cfg_path)

    # Profile + Memory Wiki
    mem = VesselMemory(seat)
    if not mem.profile_path.exists():
        mem.save_profile(
            operator_name=operator_name,
            operator_email=operator_email,
            focus=f"{template} assistant seat",
        )
    if not mem.index_path.exists():
        mem._rebuild_index()
    if not mem.log_path.exists():
        mem.log_path.write_text("# Memory Wiki Consolidation Log\n\n", encoding="utf-8")

    # Baton-Relay conversations.db + initial HANDOFF.md
    baton = BatonRelayStore(
        seat / "conversations.db",
        handoff_path=seat / "HANDOFF.md",
        context_window=cfg.model_context_window,
        warn_tokens=cfg.handoff_warn_tokens,
        cliff_tokens=cfg.handoff_cliff_tokens,
    )
    if not baton.handoff_path.exists():
        baton.handoff_path.write_text(
            f"# {vessel_name} — Active Working Memory (`HANDOFF.md`)\n\n"
            "> Auto-maintained by J.O.S.H.U.A. Vessel (300k graceful warn / 500k hard cliff).\n\n"
            "## Active Objectives\n- Seat initialized and ready for first conversation.\n",
            encoding="utf-8",
        )

    gitignore = seat / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text(
            ".env\n*.tmp\n__pycache__/\nmemory_lance/\ndata/sbox_home/\nconversations.db-wal\nconversations.db-shm\n",
            encoding="utf-8",
        )

    git_initialized = False
    if local_git_ledger and not (seat / ".git").exists():
        try:
            subprocess.run(["git", "init", "-q"], cwd=str(seat), check=True)
            hook_path = seat / ".git" / "hooks" / "pre-push"
            hook_path.write_text(LOCAL_ONLY_PRE_PUSH_HOOK, encoding="utf-8")
            hook_path.chmod(0o755)
            git_initialized = True
        except Exception:
            git_initialized = False

    return {
        "seat_dir": str(seat),
        "template": template,
        "vessel_name": vessel_name,
        "git_local_only": git_initialized,
        "active_generation": baton.get_active_generation()["generation_number"],
    }
