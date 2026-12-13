# Mosan MCP: Compaction-Proof State & Post-Skill Analysis Architecture

## Problem
- LLM harnesses (like Freebuff) compact conversation history when token limits are reached, dropping in-chat rules, file pointers, and canary keywords.
- Tool schemas (`tools` array / MCP metadata) are sent outside the compacted message array on every API turn, making an MCP tool description an uncompactable anchor.

## Two-Tier Architecture
1. **Mosan MCP (Standalone State & Logging Controller)**
   - Exposes a single atomic heartbeat tool (`mosan_sync`) with a concise imperative description instructing the worker LLM to call it before acting and after completing each step.
   - Backed by a lightweight flat state file (`session_state.json`) and append-only `activity.log`.
   - Parses raw arena/flight files (`hits.csv`, `samples.csv`, `arena.json`) locally via script so raw telemetry never floods the worker's context window.
   - Feeds back only the active step, target brief, and relevant skill rules.

2. **Isolated Post-Skill Analysis LLM (Sidecar Call)**
   - Triggered by Mosan when a run finishes to perform heavy updates (7-line report formatting, `SKILL.md` §11 self-update, Learning Matrix updates, "Progress to the net" recalculation).
   - Runs in a fresh, stateless context window (e.g., via OpenRouter HTTP call or a separate non-interactive `freebuff` worker) containing only the parsed flight metrics and relevant skill sections.
   - Writes updates to disk and returns a concise summary to the main worker LLM.
