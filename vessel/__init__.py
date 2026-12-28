"""J.O.S.H.U.A. Vessel — Autopilot Agent Runtime & Seat Framework."""

__version__ = "0.1.0"

from .baton import BatonRelayStore, HandoffState
from .config import (
    DEFAULT_HANDOFF_CLIFF_TOKENS,
    DEFAULT_HANDOFF_WARN_TOKENS,
    DEFAULT_MODEL_CONTEXT_WINDOW,
    VesselConfig,
)
from .memory import VesselMemory
from .scaffold import scaffold_seat
from .toolpacks import CoreMemoryToolpack, ToolRegistry, ToolSpec

__all__ = [
    "__version__",
    "BatonRelayStore",
    "CoreMemoryToolpack",
    "DEFAULT_HANDOFF_CLIFF_TOKENS",
    "DEFAULT_HANDOFF_WARN_TOKENS",
    "DEFAULT_MODEL_CONTEXT_WINDOW",
    "HandoffState",
    "ToolRegistry",
    "ToolSpec",
    "VesselConfig",
    "VesselMemory",
    "scaffold_seat",
]
