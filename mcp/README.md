# stardrive-ship-lab MCP

A tiny, zero-dependency MCP (Model Context Protocol) server that serves the
StarDrive ship-lab skill **live from disk**. It is transport, not a copy of the
skill: `skill/` and `skill/references/` remain canonical, and the server reads
them on every request.

## What it exposes

| tool | purpose |
|---|---|
| `shiplab_search` | keyword search over the catalog (path/title/kind/topic/mechanism/triggers). Call before building. |
| `shiplab_read` | read a file by path relative to the skill root (`offset`/`limit` for big files). |
| `shiplab_status` | sentinel + catalog hash + file count; the compaction-reload signal. |

It also lists `shiplab://<path>` resources (one per `.md` file) so clients that
browse resources can discover them.

**Sentinel:** every response carries `SHIPLAB-MCP-v1`. If that string is no
longer present in your context, the context was compacted — reload the
`llm-ship-construction` skill and call `shiplab_status` again.

## Install (one config per client, no symlink farm)

The server is a single Node script with **no npm dependencies** (Node >= 18).

Local (this repo checked out):

```json
{
  "mcpServers": {
    "stardrive-ship-lab": {
      "command": "node",
      "args": ["/home/danny/Code/stardrive-ship-lab/mcp/server.js"]
    }
  }
}
```

**Clients:** Copilot CLI at work and Freebuff at home both read this shape.
Freebuff looks in `.agents/mcp.json` (project), `../.agents/mcp.json`, then
`~/.agents/mcp.json` (global, every project — merge order, later wins as
shown in the Codebuff docs). Put it in `~/.agents/mcp.json` at home so every
project gets it, or in the ship-lab `.agents/mcp.json` for this repo only.
Dev loop restart = restart the Freebuff session/server process; content
edits under `skill/` are still live without that (see below).

After it is published to npm (the intended end state):

```json
{
  "mcpServers": {
    "stardrive-ship-lab": {
      "command": "npx",
      "args": ["-y", "stardrive-ship-lab-mcp"]
    }
  }
}
```

`SHIPLAB_SKILL_ROOT` env var overrides the skill directory (defaults to the
`skill/` sibling of `mcp/`). Useful when pointing the server at a different
checkout without editing config.

## The development process (the important part)

The restart problem: Copilot/most MCP clients start the server process once and
keep it running for the session. Restarting the *client/model session* is what
picks up a changed server. That is annoying **only if you bundle content into
the server**. So we don't.

### Two kinds of change, two loops

| you changed… | picked up when | what to do |
|---|---|---|
| **Content** — any file under `skill/` or `skill/references/` (m4 damage map, SKILL.md, a cluster doc, evolution JSON) | **immediately, no restart** | nothing. The server re-scans and re-reads from disk on every `search`/`read`/`status` call. Edit, then ask the agent to read it again. |
| **Server code** — `server.js`, `catalog.js` | **next server start** | restart the MCP server process (restart the Copilot session / reload the window), *after* the smoke test passes. |

This is the whole trick: keep `server.js`/`catalog.js` boring and stable (they
are just a file reader + a header parser), and do all the real work in the
markdown/JSON resource files, which are live.

### Content loop (the one you'll use 99% of the time)

1. Edit a resource file, e.g. `skill/references/movement/m4-damage-map.md`.
2. In the same session, ask the agent to `shiplab_read` that path (or search
   again). It reads from disk now — you see the edit.
3. No restart, no reinstall.

You can confirm this yourself without a client:

```bash
# terminal 1: run the smoke test, which includes a live-edit proof
node mcp/test-client.js
```

The test appends a marker to `m4-damage-map.md`, reads it back over the **same
running server process**, asserts the marker is visible, then restores the
file. That is the guarantee.

### Server-code loop (rare)

1. Edit `server.js` or `catalog.js`.
2. Run the smoke test (spawns a fresh server, no client restart needed):
   ```bash
   node mcp/test-client.js
   ```
3. Manually poke it over stdio if you want to watch the raw protocol:
   ```bash
   node mcp/server.js
   # then paste JSON-RPC lines, one per line:
   {"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"dev","version":"0"}}}
   {"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"shiplab_search","arguments":{"query":"damage map"}}}
   ```
4. Only after the test passes: restart the MCP client/session so it spawns the
   new server process.

Because step 2 spawns its own server, you never need to restart Copilot just to
find out you broke the server — you find out locally first.

### Adding a new resource file

Just drop the `.md`/`.json` file under `skill/references/`. No registration, no
catalog rebuild, no restart. Give it a small header (`kind`, `topic` or
`mechanism`, `status`, `scope`) so `shiplab_search` can rank it well; the
builder is tolerant of the existing header styles.

To refresh the human-readable catalog snapshot (optional, for review only):

```bash
npm run catalog --prefix mcp          # print
node mcp/build-catalog.js --write      # write mcp/catalog.json
```

`catalog.json` is **not** read by the server. It is a generated inspection
artifact.

## Design rules (keep these, or you re-create the restart problem)

- **No content copied into code.** The server reads files; it never embeds them.
- **No in-memory cache across requests.** `buildCatalog()` runs per call. The
  tree is ~80 files / <1 MB — scanning it is cheaper than a stale-cache bug.
- **Server stays dumb.** Parsing = tolerant header scrape. Ranking = substring
  score. If you want smarter retrieval, add it behind the same tool interface,
  don't move content into the server.
- **One sentinel, everywhere.** `SHIPLAB-MCP-v1` in instructions, in every tool
  result, and in the skill's compaction anchor. One string to grep for.

## Layout

```
mcp/
  server.js         # stdio JSON-RPC MCP server (transport only)
  catalog.js        # live scan + header parse + search (no cache)
  build-catalog.js  # optional: print/write catalog.json snapshot
  test-client.js    # smoke test + live-edit-without-restart proof
  package.json
  README.md
skill/              # canonical content (the server reads this)
  SKILL.md
  references/...
```