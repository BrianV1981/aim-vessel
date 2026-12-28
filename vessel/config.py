"""Configuration and autopilot guardrails for a J.O.S.H.U.A. Vessel seat."""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Dict, List

DEFAULT_MODEL_CONTEXT_WINDOW = 1_000_000
DEFAULT_HANDOFF_WARN_TOKENS = 300_000
DEFAULT_HANDOFF_CLIFF_TOKENS = 500_000


def _env_int(name: str, default: int, minimum: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return max(minimum, int(raw.strip()))
    except ValueError:
        return default


@dataclass
class VesselConfig:
    """Seat-level configuration persisted in `config/vessel.json`."""

    vessel_name: str = "J.O.S.H.U.A. Vessel"
    template: str = "personal"
    operator_name: str = ""
    operator_email: str = ""
    model_context_window: int = field(
        default_factory=lambda: _env_int(
            "AIM_VESSEL_CONTEXT_WINDOW_TOKENS", DEFAULT_MODEL_CONTEXT_WINDOW, 4_000
        )
    )
    handoff_warn_tokens: int = field(
        default_factory=lambda: _env_int(
            "AIM_VESSEL_HANDOFF_WARN_TOKENS", DEFAULT_HANDOFF_WARN_TOKENS, 500
        )
    )
    handoff_cliff_tokens: int = field(
        default_factory=lambda: _env_int(
            "AIM_VESSEL_HANDOFF_CLIFF_TOKENS", DEFAULT_HANDOFF_CLIFF_TOKENS, 1_000
        )
    )
    two_tier_autonomy: bool = True
    inbound_email_enabled: bool = False
    inbound_email_max_hops: int = 1
    allowed_command_senders: List[str] = field(default_factory=list)
    allowed_sources: List[str] = field(default_factory=list)
    forbidden_sources: List[str] = field(default_factory=list)
    toolpacks: List[str] = field(default_factory=lambda: ["core_memory"])

    def save(self, path: Path | str) -> Path:
        dest = Path(path)
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(dest.suffix + ".tmp")
        tmp.write_text(json.dumps(asdict(self), indent=2) + "\n", encoding="utf-8")
        tmp.replace(dest)
        return dest

    @classmethod
    def load(cls, path: Path | str) -> "VesselConfig":
        src = Path(path)
        if not src.is_file():
            return cls()
        data: Dict[str, Any] = json.loads(src.read_text(encoding="utf-8"))
        valid_fields = set(cls.__dataclass_fields__.keys())
        filtered = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered)
