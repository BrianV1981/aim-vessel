# Changelog

All notable changes to **J.O.S.H.U.A. Vessel (`aim-vessel`)** are documented in this file.

## [0.1.0] — 2026-12-28
### Added
- Initial public scaffold of **J.O.S.H.U.A. Vessel** (`aim-vessel`), the lightweight, harness-agnostic autopilot edition of [J.O.S.H.U.A.](https://github.com/BrianV1981/aim-joshua).
- `vessel/baton.py`: Single-stream SQLite Baton-Relay store (`GEN 1..N`) with `300,000`-token graceful warning, `500,000`-token hard cliff, automatic `HANDOFF.md` generation with verbatim final-reply carry-over, and FTS5 cross-generation recall.
- `vessel/memory.py`: Autopilot `profile.md` + `memory-wiki/` manager with strict workspace containment and automatic `index.md` / `log.md` updates.
- `vessel/toolpacks.py`: Pluggable `Toolpack` & `ToolRegistry` enforcing Two-Tier Autonomy (`tier1_autonomous` vs `tier2_approval`) and an `inbound_email` prompt-injection firewall.
- `vessel/scaffold.py` & `vessel/cli.py`: Seat scaffolder and `aim-vessel` CLI (`init`, `status`, `doctor`, `search`) with `personal`, `concierge`, and `analyst` starter templates plus local-only `pre-push` protection.
- `scripts/launch_bwrap.sh`: Reusable Linux `bubblewrap` (`bwrap`) filesystem sandbox wrapper.
- `docs/VESSEL_OS.md` & `docs/TOOLPACK_CONTRACT.md`: Stripped-down Vessel OS handbook and Toolpack integration specification.
- Full stdlib unit test suite (`tests/`).
