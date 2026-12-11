#!/usr/bin/env node
// build-catalog.js — print the catalog (or write catalog.json with --write).
// The server does not need this file: it re-scans live. Generated only for
// inspection / distribution, never hand-edited.
const fs = require("fs");
const path = require("path");
const { buildCatalog, SENTINEL } = require("./catalog");

const cat = buildCatalog();
if (process.argv.includes("--write")) {
  const out = path.join(__dirname, "catalog.json");
  fs.writeFileSync(out, JSON.stringify({ sentinel: SENTINEL, ...cat }, null, 2) + "\n");
  console.log(`wrote ${out} (${cat.count} files, hash ${cat.hash})`);
} else {
  console.log(`${SENTINEL} hash=${cat.hash} files=${cat.count} root=${cat.root}`);
  for (const e of cat.entries) {
    console.log(`${e.path}\t${e.kind || "-"}\t${e.mechanism || "-"}\t${e.title || ""}`);
  }
}
