# J.O.S.H.U.A. Vessel — Pluggable Domain Toolpack Contract (v1)

Every Vessel seat shares one universal core (`CoreMemoryToolpack`) and mounts one or more **Domain Toolpacks** via `vessel.toolpacks.ToolRegistry`.

## 1. Anatomy of a `ToolSpec`

```python
from vessel.toolpacks import TIER1_AUTONOMOUS, TIER2_APPROVAL, ToolSpec, Toolpack

class CalendarConciergeToolpack(Toolpack):
    name = "aim_calendar_concierge"

    def tools(self):
        return [
            ToolSpec(
                name="search_exocortex",
                description="Search scoped business timeline and LanceDB memories.",
                handler=self.search_exocortex,
                tier=TIER1_AUTONOMOUS,
                inbound_email_allowed=True,
            ),
            ToolSpec(
                name="create_internal_reminder",
                description="Post an internal reminder on the team calendar.",
                handler=self.create_internal_reminder,
                tier=TIER1_AUTONOMOUS,
                inbound_email_allowed=False,
            ),
            ToolSpec(
                name="send_customer_email",
                description="Send an email directly to an external customer.",
                handler=self.send_customer_email,
                tier=TIER2_APPROVAL,          # Blocked until operator_approved=True
                inbound_email_allowed=False,  # Always blocked on untrusted inbound email
            ),
        ]
```

## 2. Security Invariants Enforced by `ToolRegistry`
1. **Channel Gate (`channel="inbound_email"`):** Any tool with `inbound_email_allowed=False` is rejected immediately with `reason="inbound_email_firewall"` — preventing prompt-injection attacks in third-party emails from mutating `profile.md`, poisoning `memory-wiki/`, or triggering external sends.
2. **Two-Tier Approval Gate (`tier=TIER2_APPROVAL`):** When `enforce_two_tier=True` (default), calling a Tier-2 tool without `operator_approved=True` returns `{ok: False, requires_approval: True, proposed_args: ...}` so the UI or chat loop can present a clean confirmation prompt to the human.
3. **Read-Only Data Rule:** Domain toolpacks querying SQLite mirrors must open connections read-only (`file:...?mode=ro` + `PRAGMA query_only = ON`) and allowlist exposed columns.

## 3. Reference Toolpack Blueprints

| Toolpack | Upstream Source | Tier-1 Autonomous Tools | Tier-2 Approval Tools |
|---|---|---|---|
| **Core Memory (Built-in)** | Local seat (`profile.md`, `memory-wiki/`, `conversations.db`) | `read_profile`, `save_profile`, `search_memory_wiki`, `update_memory_wiki`, `search_conversation_history`, `prepare_baton_handoff` | *(none)* |
| **Concierge (`aim-calendar`)** | Scoped `aim-calendar` API (`allowed_sources` only) | `search_exocortex`, `list_calendar_events`, `create_internal_reminder`, `draft_customer_email` | `send_customer_email`, `reschedule_booked_job` |
| **Territory Analyst** | Read-only SQLite mirror (`data/*.db`) + daily briefings | `describe_data_schema`, `search_records`, `query_sql_readonly`, `get_daily_briefing`, `export_table` | `send_external_outreach` |
