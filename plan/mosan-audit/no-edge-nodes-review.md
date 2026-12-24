# No-Edge Nodes Review

These 18 nodes had no edges. 6 were deleted (duplicates/unneeded). 12 were linked with `about` edges to the skill file node (n_mxq4l3a2_35f10a). Review is complete.

## n_mxraowww_7cf4eb (decision) - graph visualiztion

**Text:** Graph wiring added (2026-12-17). shiplab_rule, shiplab_note, shiplab_check_log and design states now save about concept:* edges inferred from hull/race/module/design tags and names in the text. shiplab_module_info shows a GRAPH section and shiplab_query takes related_to + depth. mcp/graph-backfill.js links old notes to a fixed point (246 about edges; 134 note-like nodes scanned).

**Meta:** {}

**Created:** 2026-12-17T08:26:12.512Z 

---

## n_mxr9d4mk_6660e3 (note) graph visualiztion

**Text:** Mosan dashboard graph view added: mcp/dashboard.js now serves /api/graph (all shiplab nodes + tags, edges minus file: pseudo-targets) and a Graph tab with a canvas force layout: kind filter, search highlight, wheel zoom, pan, node drag, click details with neighbor list. No external libraries.

**Meta:** {}

**Created:** 2026-12-17T07:49:03.021Z

---

## n_mxq2r9ub_f70fab (rule) modname filter for hulls

**Text:** ModName header is a spawn filter. Under a mod with UseVanillaShips=false, ModName must equal the exact mod name. For vanilla (no mod), leave ModName empty or omit it.

**Meta:** {"subject":"ModName"}

**Created:** 2026-12-16T11:56:19.476Z

---

## n_mxq2r9qv_de6795 (rule) where to save designs

**Text:** Save design files to game/Content/ShipDesigns/<Race>/Military/<Cluster>/. File name must match Name= field exactly (no .design extension in Name).

**Meta:** {"subject":"save path"}

**Created:** 2026-12-16T11:56:19.351Z

---

## n_mxq2bwaw_22cb47 (rule) where to read hulls from

**Text:** To read a hull: open game/Content/Hulls/<Race>/<Type>.hull. The Slots section has one row per Y coordinate. Each cell is ___ (empty), O (outer), I (inner), IO (inner-outer), E (engine). Count O+I+IO+E to get total slots.

**Meta:** {"subject":"hull read"}

**Created:** 2026-12-16T11:44:22.088Z

---

## n_mxq1y2df_02fdd5 (rule) arena testing

**Text:** Gate 1 is the shipyard check (no flight). Run from StarDrive UnitTests/bin/Debug/_runner: printf 'Design Name\n' > /tmp/spec.txt && NOBUILD=1 bash run.sh check /tmp/spec.txt. Pass if completion >= 75, weapons >= 1, gunRange > 0, no Major/Critical issues, no NEVER-IN-RANGE. Fix any Critical or Major before flying.

**Meta:** {"subject":"gate 1"}

**Created:** 2026-12-16T11:33:36.772Z

---

## n_mxq1y2ac_430c3a (rule) design test

**Text:** Run yard check from StarDrive project: cd UnitTests/bin/Debug/_runner && printf 'Design Name\n' > /tmp/spec.txt && NOBUILD=1 bash run.sh check /tmp/spec.txt. The spec file contains one design name per line. Check for completion=100, no Critical, no NEVER-IN-RANGE, no PowerBudget SHORT.

**Meta:** {"subject":"yard check"}

**Created:** 2026-12-16T11:33:36.660Z

---

## n_mxq1y277_9cddbd (rule) hull loading

**Text:** Read the hull file at game/Content/Hulls/<Race>/<Type>.hull (under StarDrive project root). The Slots section lists cell coordinates (x,y;type). Count cells to know available space. Use GridCenter from the hull or half of Size.

**Meta:** {"subject":"hull file"}

**Created:** 2026-12-16T11:33:36.548Z

---

## n_mxq0iyqi_615856 (rule) duplicate of line 75

**Text:** Read the hull file at /mnt/fire/StarDrive/game/Content/Hulls/<Race>/<Type>.hull. The Slots section lists cell coordinates (x,y;type). Count cells to know available space. Use GridCenter from the hull or half of Size.

**Meta:** {"subject":"hull file"}

**Created:** 2026-12-16T10:53:52.602Z

---

## n_mxq0iynh_b2883f (rule) design step

**Text:** Use shiplab_step_check to see if Mosan knows a build step. If the result is MISSING, read the skill/reference for that step and save it with shiplab_rule so the next build can find it.

**Meta:** {"subject":"step check"}

**Created:** 2026-12-16T10:53:52.493Z

---

## n_mxq0iyki_dde012 (rule) ship design looks uneeded

**Text:** Before building: call shiplab_status, then shiplab_query kind=rule, then shiplab_module_info for the hull/module/cluster you will use. Read the rules before placing modules. This prevents repeat failures (wrong UID, bad conduit chain, missing power).

**Meta:** {"subject":"read before build"}

**Created:** 2026-12-16T10:53:52.386Z

---

## n_mxq0iyh6_796cd5 (rule) modules and weapons

**Text:** ModuleUIDs takes the module UID, not the weapon type. Example: LaserCannon is the module, PDLaser is a weapon type and yields SPAWN-FAILED. Always check the catalog for the correct module UID.

**Meta:** {"subject":"module uid"}

**Created:** 2026-12-16T10:53:52.266Z

---

## n_mxq0iyb6_05b907 (rule) path issue  script based design check

**Text:** Gate 1 is the shipyard check (no flight). Run: cd /mnt/fire/StarDrive/UnitTests/bin/Debug/_runner && printf 'Design Name\n' > /tmp/spec.txt && NOBUILD=1 bash run.sh check /tmp/spec.txt. Pass if completion >= 75, weapons >= 1, gunRange > 0, no Major/Critical issues, no NEVER-IN-RANGE. Fix any Critical or Major before flying.

**Meta:** {"subject":"gate 1"}

**Created:** 2026-12-16T10:53:52.050Z

---

## n_mxq0hq45_474fbb (rule) shiplab mosan rules. like can be deleted

**Text:** At the end of work, call mosan_closeout, then mosan_review, then mosan_propose (if needed), then mosan_state as the final call. The final state must name each proposal id and status, or 'none found'.

**Meta:** {"subject":"closeout"}

**Created:** 2026-12-16T10:52:54.773Z

---

## n_mxq0hq11_648e71 (rule) ship desogn checker

**Text:** After yard check, call shiplab_check_log with design, gate, hull, race, cluster, completion, weapons, critical, major, worst_issue. This is the evidence that the design was tested.

**Meta:** {"subject":"check log"}

**Created:** 2026-12-16T10:52:54.662Z

---

## n_mxq0hpy3_19698f (rule) skill step rules may not be needed

**Text:** After building, call shiplab_state with design arg to save per-design state. Include step, completion, weapons, issues. This lets the next session resume without repeating work.

**Meta:** {"subject":"state save"}

**Created:** 2026-12-16T10:52:54.555Z

---

## n_mxq0hpv2_e2dafb (rule) bad path ship test. migh tbe duplicate

**Text:** Run yard check with: cd /mnt/fire/StarDrive/UnitTests/bin/Debug/_runner && NOBUILD=1 bash run.sh check /tmp/spec.txt. The spec file contains one design name per line. Check for completion=100, no Critical, no NEVER-IN-RANGE, no PowerBudget SHORT.

**Meta:** {"subject":"yard check"}

**Created:** 2026-12-16T10:52:54.447Z

---

## n_mxq0hpiz_d7a672 (rule) where to save hulls. may be duplicate

**Text:** Read the hull file at game/Content/Hulls/<race>/<Type>.hull. The Slots section lists cell coordinates. Count cells by type (O, IO, etc.) to know available space. GridCenter is at the center of the grid.

**Meta:** {"subject":"cell layout"}

**Created:** 2026-12-16T10:52:54.012Z

---


(mosan: p_mxrdzp6s_dd2069)

(mosan: p_mxrg632f_8e809a)
