# Custom model size budget (Warcraft III)

Rule: `WC3-MODEL-SIZE-BUDGET` (`docs/rules/wc3-editor-and-delivery.md`). Check: `tools/wc3/check_size_budget.py`.
Applies whenever a map gets custom or imported models, portraits, textures, sounds or other imported assets.

> The limits below were researched on 2026-12-25 from public sources. Blizzard's patch notes do not document every
> change, so some values come from developer statements quoted by the community or from community tests. Re-check the
> sources when limits matter for a project, and never present a static size check as proof that hosting works.

## 1. Map file size limits by version

| Game version | Map file limit | Source and status |
|---|---|---|
| Before 1.24b | 4 MB | Patch 1.24b (25 August 2009) notes: "Increased max map file size from 4 MB to 8 MB" (Wowpedia) |
| 1.24b to before 1.27b | 8 MB | same; community map checker WC3 Map Doctor lists 8 MB for 1.26 |
| 1.27b (14 December 2016) | 128 MB | Liquipedia, Patch 1.27b: "Raised file size limit from 8 MB to 128 MB" |
| Later classic patches (by 2019) | 256 MB | Blizzard developer statement quoted on the Blizzard WC3 forum (August 2019): "It's been 256 for some time - we missed the change in our patch notes"; community tests about 270 MB |
| Reforged 1.32 (2020) | 256 MB | Blizzard WC3 forum thread "What are the custom asset limitations for 1.32?", February 2020 |
| Reforged 1.35 (early 2023) | 256 MB in practice; 512 MB was intended | Bug reports January/February 2023: lobbies broke above 256 MB; a reply says 512 MB was intended and overlooked |
| Reforged 1.36 PTR (April 2023) | about 512 MB | Same reporter tested a 478 MB map and reported the limit bug fixed (community test) |
| Reforged 2026 | about 500 MB | Bug report 19 January 2026: "here only 500 mb map limit size"; WC3 Map Doctor (2026) cites about 500 MB for Reforged and found no published Blizzard number |

Rule of thumb: maps for classic 1.26 or older must stay under 8 MB; maps for 1.27b-1.31 under 128 MB unless the
target is known to allow 256 MB; current Reforged maps about 500 MB. When the target version is not known, ask the user.

## 2. Lobby and download behaviour

- Players who join a hosted map and do not have the same file download it in the lobby. Large maps make joiners wait,
  and their download counters can stall; community advice is to put a large map into the local download folder under
  the same file name before joining.
- A macOS client bug report (28 October 2026, game version 3.0.1) says lobby downloads of custom maps are capped at
  about 200 KB/s on Apple silicon Macs: a 100 MB map would take about 8-9 minutes there.
- WC3 Map Doctor warns above 256 MB because Battle.net players download such maps slowly or not at all.
- Hosted maps are uploaded to Battle.net storage; maps above the limit cannot be hosted (reported as "undefined").
- Some large projects ship separate Full, SD and Lite builds, or ask players to install assets locally. Local installs
  only work for players who install them, so they are not a solution for open online play.

## 3. Models and imports

- Custom models are imported into the map archive (Import Manager, listed in `war3map.imp`), usually under
  `war3mapImported\`. Every player needs them, so for online play they must be inside the map file; the map size is
  the size of that archive.
- Classic (SD) models are `.mdx` (or `.mdl`) with `.blp` textures. Reforged HD models are also `.mdx` but use extra
  texture layers (for example diffuse, normal and ORM) stored as `.dds`/`.blp`, and HD replacements of stock assets live
  under `_HD.w3mod\`. A map that ships both SD and HD versions of custom art roughly doubles that part.
- HD models and textures can take several MB per model, and community posts mention HD models above 10 MB each.
- Classic custom models are much smaller: imported unit models of about 0.1-0.3 MB plus small icon textures were
  measured; a portrait model adds a fraction of the unit model.

## 4. Budget tips

- Use the texture resolution the game camera needs; compress textures (BLP or DDS with DXT compression) and avoid uncompressed formats.
- Share textures between models and variants; remove unused imports.
- Keep SD versions small when the map must also run in classic mode; ship HD extras only when the target needs them.
- Portraits: derive them from the unit model with shared textures; skip a separate portrait only if the design allows it (custom units normally need a 3D portrait).
- Audio: compressed formats (MP3, or OGG since patch 1.32 / 3.0) instead of WAV.
- Offer a lighter build for players with slow downloads when a project grows large.

## 5. Rule for the agent

1. **Before** the first custom or imported model is added, tell the user the map size limit of the target version
   (section 1), the estimated size per model including textures and portrait (measure real files when they exist,
   otherwise use section 3), how many such models fit, and the budget tips. Let the user decide the budget or trade-offs.
2. Record the budget in the design note: `SIZE_BUDGET: <MB> :: <target version> :: <reason>`.
3. Track the running size with `python3 tools/wc3/check_size_budget.py <map.w3x> [--target reforged|1.32|1.29|1.26] [--budget-mb N]`
   after adding models and before delivery.
4. Warn the user when the running size passes the warning threshold (default 50 % of the target version's limit) or the
   planned models no longer fit, and propose savings instead of silently exceeding the budget.
5. State the final map size and target version in the delivery notes. Static size checks do not prove hosting or downloading works.
