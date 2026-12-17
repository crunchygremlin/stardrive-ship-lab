# Ship-lab Mosan copy

This folder is a copy of main Mosan, version 0.19.0, copied 2026-12-15.

Files: `store.js`, `store_json.js`, `server.js`, `graphify.js`, `nodify.js`, `plans/c1-cordrazine.graph.json`.

Database: `MOSAN_ROOT` wins if set. Default is `<ship-lab repo>/.mosan/mosan.db`.
The default change is only in this copy of `store.js` (`dataRoot()`).

Rule: do not edit code here. To update, copy new files from `~/Code/mosan/mcp/` over this folder, then re-apply the one `dataRoot()` change if upstream changed it. The database file and data can change freely. Code text does not change here.

Ship-lab tools read this database through `../shiplab-nodes.js` and `../server.js` (`shiplab_query`, stub-follow in `shiplab_read`).
