# Contributing to J.O.S.H.U.A. Vessel

Thank you for helping build the autopilot, novice-friendly tier of the A.I.M. Ecosystem!

## Design Rules
1. **Zero-Bloat Core:** Keep `vessel/` runnable on Python 3.10+ stdlib with optional extras for LanceDB (`aim-joshua`) and HTTP/SSE servers.
2. **Harness-Agnostic Always:** Never couple seat storage (`profile.md`, `memory-wiki/`, `HANDOFF.md`, `conversations.db`) to a single LLM vendor or proprietary CLI.
3. **Training-Wheels Safety:** Preserve Two-Tier Autonomy, strict seat-directory containment, read-only upstream data guarantees, and the `inbound_email` tool firewall.
4. **Test-Driven Development:** Every feature or bug fix must include unit tests under `tests/`.

## Running Tests Locally
```bash
python3 -u -m unittest discover -s tests -p "test_*.py"
```
