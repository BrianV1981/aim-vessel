"""Pluggable Domain Toolpack contract with Two-Tier Autonomy & Inbound Email Firewall."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Optional

from .baton import BatonRelayStore
from .memory import VesselMemory

TIER1_AUTONOMOUS = "tier1_autonomous"
TIER2_APPROVAL = "tier2_approval"


@dataclass
class ToolSpec:
    """Declarative specification for a Vessel tool."""

    name: str
    description: str
    handler: Callable[..., Any]
    tier: str = TIER1_AUTONOMOUS
    inbound_email_allowed: bool = False
    parameters: Optional[Dict[str, Any]] = None


class Toolpack:
    """Base class for pluggable domain toolpacks (Concierge, Analyst, Personal, etc.)."""

    name: str = "base"

    def tools(self) -> Iterable[ToolSpec]:
        return ()


class CoreMemoryToolpack(Toolpack):
    """Built-in autopilot memory & baton-handoff toolpack shared by every Vessel."""

    name = "core_memory"

    def __init__(self, memory: VesselMemory, baton: BatonRelayStore) -> None:
        self.memory = memory
        self.baton = baton

    def tools(self) -> List[ToolSpec]:
        return [
            ToolSpec(
                name="read_profile",
                description="Read the seat operator's profile.md preferences.",
                handler=lambda: {"profile": self.memory.read_profile()},
                tier=TIER1_AUTONOMOUS,
                inbound_email_allowed=True,
            ),
            ToolSpec(
                name="save_profile",
                description="Persist operator name, email, focus, preferences, and exclusions to profile.md.",
                handler=self.memory.save_profile,
                tier=TIER1_AUTONOMOUS,
                inbound_email_allowed=False,
            ),
            ToolSpec(
                name="search_memory_wiki",
                description="Search durable knowledge pages in memory-wiki/.",
                handler=self.memory.search_memory_wiki,
                tier=TIER1_AUTONOMOUS,
                inbound_email_allowed=True,
            ),
            ToolSpec(
                name="update_memory_wiki",
                description="Write or update a durable knowledge page in memory-wiki/pages/ and refresh index + log.",
                handler=self.memory.update_memory_wiki,
                tier=TIER1_AUTONOMOUS,
                inbound_email_allowed=False,
            ),
            ToolSpec(
                name="search_conversation_history",
                description="Full-text search across all sealed and active Baton-Relay generations (GEN 1..N).",
                handler=self.baton.search_conversation_history,
                tier=TIER1_AUTONOMOUS,
                inbound_email_allowed=True,
            ),
            ToolSpec(
                name="prepare_baton_handoff",
                description="Seal the active generation, write HANDOFF.md, and roll cleanly into GEN #(N+1).",
                handler=self.baton.prepare_baton_handoff,
                tier=TIER1_AUTONOMOUS,
                inbound_email_allowed=False,
            ),
        ]


class ToolRegistry:
    """Executes Vessel tools while enforcing Two-Tier Autonomy and channel allowlists."""

    def __init__(self, *, enforce_two_tier: bool = True) -> None:
        self.enforce_two_tier = enforce_two_tier
        self._tools: Dict[str, ToolSpec] = {}
        self._toolpacks: List[str] = []

    def register_toolpack(self, pack: Toolpack) -> None:
        self._toolpacks.append(pack.name)
        for spec in pack.tools():
            self._tools[spec.name] = spec

    def register_tool(self, spec: ToolSpec) -> None:
        self._tools[spec.name] = spec

    def list_tools(self, *, channel: str = "chat") -> List[Dict[str, Any]]:
        out: List[Dict[str, Any]] = []
        for spec in self._tools.values():
            if channel == "inbound_email" and not spec.inbound_email_allowed:
                continue
            out.append(
                {
                    "name": spec.name,
                    "description": spec.description,
                    "tier": spec.tier,
                    "inbound_email_allowed": spec.inbound_email_allowed,
                }
            )
        return out

    def invoke(
        self,
        name: str,
        *,
        channel: str = "chat",
        operator_approved: bool = False,
        **kwargs: Any,
    ) -> Dict[str, Any]:
        spec = self._tools.get(name)
        if spec is None:
            return {"ok": False, "error": f"Unknown tool: {name}"}

        if channel == "inbound_email" and not spec.inbound_email_allowed:
            return {
                "ok": False,
                "blocked": True,
                "reason": "inbound_email_firewall",
                "error": f"Tool '{name}' is blocked on the inbound_email channel.",
            }

        if self.enforce_two_tier and spec.tier == TIER2_APPROVAL and not operator_approved:
            return {
                "ok": False,
                "requires_approval": True,
                "tier": TIER2_APPROVAL,
                "tool": name,
                "proposed_args": kwargs,
                "message": f"Action '{name}' requires explicit human approval (Tier 2).",
            }

        result = spec.handler(**kwargs)
        return {"ok": True, "tool": name, "result": result}
