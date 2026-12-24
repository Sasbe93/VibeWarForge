# WC3 Scene Catalogue: 100 Environmental Stories

Rawcodes verified against stock WC3 data (`doodads.slk`, `destructabledata.slk`, `unitdata.slk`, `terrain.slk`).

## Layout Types (derived from WC3 map analysis)

Analysis of 35 Blizzard campaign and melee maps (464 prop-scene clusters of 3-24 props) shows that closed circular rings are rare (~0.2 %). Real scenes use varied geometric arrangements matched to their story:

| `layout_type` | Blizzard Share | Catalogue Count | Best For |
|---|---:|---:|---|
| `line_along_path` | 48.7 % | 21 | Roads, shores, bridgeheads, cliff rims, caravans, border walls, lookout strips |
| `against_backdrop` | 22.8 % | 18 | Caves, cliff mines, grottoes, tree-backed camps, wall shrines, overhangs |
| `pile` | 12.9 % | 13 | Hoards, supply stashes, bone heaps, wreckage, clutches, quarry rubble |
| `scattered_cluster` | 5.2 % | 15 | Nests, wild groves, mushroom patches, fire scars, plague pits, beaches |
| `rows_grid` | 4.5 % | 10 | Graveyards, crypts, crop fields, pillar avenues, market lanes, throne halls |
| `enclosure` | 2.8 % | 7 | Pens, barricaded towers, farmyards, courtyards, fortified camps |
| `arc` | 2.8 % | 9 | Open semicircular framing for shrines, statues, fountains, ruined plazas |
| `ring` | 0.2 % | 7 | **Restricted** to `ritual`, `small_camp`, `festival`, and `arena` scenes only |

Basic rules for each scene: unique unit in the middle with back to a blocker, identical flanking units on left/right, open side facing the approach route (`guard_placement`/`camp_formation`). Ranked: graves only as a cemetery on dug-up earth at the edge (`edge_props`), no isolated stray props (`contextual_props`), blocking doodads symmetric (`symmetric_blockers`), nothing blocking mine/lumber paths (`natural_choke`).

## S001 Wolf Graveyard
*Wolves have stirred up graves at the edge of the forest and gnaw at the bones.*

- **Tileset / ground:** Lordaeron Summer / `Ldro`
- **Creeps:** Center `nwld`, flanks `nwlt`, `nwlt`
- **Doodads/Destructables:** `LOgr`, `LOpg`, `LOrb`, `LOsk`, `AOhs`
- **Layout type:** `rows_grid`
- **Layout:** Center: nwld (back to LTlt); flanks left/right: nwlt, nwlt; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (LOgr, LOpg, LOrb, LOsk, AOhs) (guard_placement/camp_formation).
- **Variations:** Pups (nwlt) instead of a pack · Winter variant NOgv+NObo on Ndrd · Alpha wolf nwlg instead of nwld
- **Use:** Ranked + Campaign
- **Rule:** Ranked: Graves only on dug-up ground (Fdro/Ldro patch) at the edge of the forest, cliff or map, never on grass (edge_props).
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S002 Gnoll Poachers
*Gnolls keep a poaching camp with hides and cages at the edge of the forest.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `ngns`, flanks `ngno`, `ngnb`
- **Doodads/Destructables:** `LOce`, `LOct`, `LOwp`, `LOfl`, `LObr`
- **Layout type:** `against_backdrop`
- **Layout:** Center: ngns (back to LTlt); flanks left/right: ngno, ngnb; layout=against_backdrop: props tucked in a shallow band against the LTlt backdrop (LOce, LOct, LOwp, LOfl, LObr), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Cage with critter ner next to it · Cage set with FTtw · Brute pair instead of gnolls
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S003 Kobold Mine
*Kobolds dig for gold against the cliff while mine carts stand around.*

- **Tileset / ground:** Lordaeron Summer / `Lrok`
- **Creeps:** Center `nkol`, flanks `nkob`, `nkog`
- **Doodads/Destructables:** `DOmc`, `DOme`, `DOjp`, `LTrc`, `LObz`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nkol (back to cliff); flanks left/right: nkob, nkog; layout=against_backdrop: props tucked in a shallow band against the cliff backdrop (DOmc, DOme, DOjp, LTrc, LObz), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** empty lore overturned · Tunneler nkot in the center · Dungeon cave entrance LCc0
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S004 Burned Farm
*Bandits burned down a farm and looted the barn.*

- **Tileset / ground:** Lordaeron Summer / `Ldrg`
- **Creeps:** Center `nbld`, flanks `nbrg`, `nrog`
- **Doodads/Destructables:** `LSsb`, `LSsf`, `LPcw`, `LOcb`, `LOsm`, `LOtr`
- **Layout type:** `enclosure`
- **Layout:** Center: nbld (back to LSsb); flanks left/right: nbrg, nrog; layout=enclosure: props forming a U-shaped 3-sided enclosure (LSsb, LSsf, LPcw, LOcb, LOsm, LOtr) with the entrance open toward the approach route (guard_placement/camp_formation).
- **Variations:** Granary LSgs instead of a barn · only smoke without fire · Assassin nass as guard
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S005 Ogre Kitchen
*Ogres boil heads in a cauldron in front of their cave.*

- **Tileset / ground:** Lordaeron Fall / `Fdro`
- **Creeps:** Center `nogl`, flanks `nogr`, `nogm`
- **Doodads/Destructables:** `LOca`, `LOsh`, `LOrb`, `LOsk`, `NOfp`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nogl (back to cliff); flanks left/right: nogr, nogm; layout=against_backdrop: props tucked in a shallow band against the cliff backdrop (LOca, LOsh, LOrb, LOsk, NOfp), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Fire place with pig NOfg · Ogre magi nomg in the center · Barrens version on Bdrr
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S006 Murloc Cove
*Murlocs have collected fish and stranded boats at seawater.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `nmrm`, flanks `nmrl`, `nmrr`
- **Doodads/Destructables:** `NWrd`, `LPrs`, `COdf`, `ZOsh`, `LPlp`
- **Layout type:** `line_along_path`
- **Layout:** Center: nmrm (back to water edge); flanks left/right: nmrl, nmrr; layout=line_along_path: props aligned in a line along the path, rim or shore (NWrd, LPrs, COdf, ZOsh, LPlp), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Flesheater nmfs feeding circle · Plaguebearer disease with LOfl · Pier ASpt
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S007 Spider Nest
*Giant spiders have wrapped travellers in cocoons against the rocks.*

- **Tileset / ground:** Lordaeron Fall / `Fdrt`
- **Creeps:** Center `nsgt`, flanks `nspr`, `nspr`
- **Doodads/Destructables:** `NRwr`, `DTes`, `LOsc`, `LOrb`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nsgt (back to rocks); flanks left/right: nspr, nspr; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (NRwr, DTes, LOsc, LOrb) (guard_placement/camp_formation).
- **Variations:** Northrend NRwr+Nsnw · Spitting Spider nssp · Egg sacks as margin
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S008 Troll Shrine
*Forest trolls pray at a shrine with totem and coal basins.*

- **Tileset / ground:** Lordaeron Summer / `Lgrd`
- **Creeps:** Center `nftk`, flanks `nftr`, `nfsp`
- **Doodads/Destructables:** `AOnt`, `LObz`, `LOss`, `LOsk`
- **Layout type:** `arc`
- **Layout:** Center: nftk (back to LTlt); flanks left/right: nftr, nfsp; layout=arc: props arranged in an open semicircular arc framing the focal spot (AOnt, LObz, LOss, LOsk), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Berserker guard nftb · Dark trolls on Fdrt · Totem replaced by AOob
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S009 Satyr Grove
*Satyrs corrupt a grove with demonic runes.*

- **Tileset / ground:** Ashenvale / `Adrd`
- **Creeps:** Center `nsth`, flanks `nsty`, `nsat`
- **Doodads/Destructables:** `CObl`, `APtv`, `ZZgr`, `AOsr`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nsth (back to ATtr); flanks left/right: nsty, nsat; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (CObl, APtv, ZZgr, AOsr) (guard_placement/camp_formation).
- **Variations:** Felwood version CTtr · Soulstealer nstl · Leave out runes for Ranked
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S010 Furbolg Den
*Furbolgs live in a hollow giant stump with supplies.*

- **Tileset / ground:** Ashenvale / `Agrd`
- **Creeps:** Center `nfre`, flanks `nfrl`, `nfrs`
- **Doodads/Destructables:** `AOhs`, `AOlg`, `AOla`, `LOhb`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nfre (back to ATtr); flanks left/right: nfrl, nfrs; layout=against_backdrop: props tucked in a shallow band against the ATtr backdrop (AOhs, AOlg, AOla, LOhb), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Champion nfrg · Polar furbolgs nfpe on Nsnw · Trackers nfrb on the flanks
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S011 Harpy Roost
*Harpies nest on a rocky spire littered with bones.*

- **Tileset / ground:** Barrens / `Bdrr`
- **Creeps:** Center `nhrq`, flanks `nhar`, `nhrw`
- **Doodads/Destructables:** `BRrs`, `BObo`, `BRrk`
- **Layout type:** `pile`
- **Layout:** Center: nhrq (back to BRsp); flanks left/right: nhar, nhrw; layout=pile: props heaped into one tight compact pile (BRrs, BObo, BRrk) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Storm Hag nhrh · Rogue pack nhrr · Felwood with CRrs
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S012 Centaur Camp
*Centaurs race on a totem in the steppe.*

- **Tileset / ground:** Barrens / `Bdrh`
- **Creeps:** Center `ncnk`, flanks `ncea`, `ncer`
- **Doodads/Destructables:** `BOct`, `BObo`, `LOss`, `BRrk`
- **Layout type:** `against_backdrop`
- **Layout:** Center: ncnk (back to BRrp); flanks left/right: ncea, ncer; layout=against_backdrop: props tucked in a shallow band against the BRrp backdrop (BOct, BObo, LOss, BRrk), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Sorcerer ncks · only Drudge group · with cactus BPca at the edge
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S013 Quillboar Pen
*Quillboars defend their thorny mound pen.*

- **Tileset / ground:** Barrens / `Bgrr`
- **Creeps:** Center `nrzm`, flanks `nqb1`, `nrzs`
- **Doodads/Destructables:** `APtv`, `BObo`, `BOtt`, `BRrk`
- **Layout type:** `enclosure`
- **Layout:** Center: nrzm (back to BRrs); flanks left/right: nqb1, nrzs; layout=enclosure: props forming a U-shaped 3-sided enclosure (APtv, BObo, BOtt, BRrk) with the entrance open toward the approach route (guard_placement/camp_formation).
- **Variations:** Brute nrzb · Geomancer nrzg · Ashenvale thorns
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S014 Crater Worm
*A thunder lizard lies inside a bone-strewn crater.*

- **Tileset / ground:** Barrens / `Bdsd`
- **Creeps:** Center `nthl`, flanks `nstw`, `nstw`
- **Doodads/Destructables:** `BRcr`, `BObo`, `BRrk`
- **Layout type:** `pile`
- **Layout:** Center: nthl (back to BRcr); flanks left/right: nstw, nstw; layout=pile: props heaped into one tight compact pile (BRcr, BObo, BRrk) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Lightning Lizard nltc · Geyser BRgs beside it · only desert edge
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S015 Mud Bath
*Mud golems rise from a pond at the cliff foot.*

- **Tileset / ground:** Lordaeron Fall / `Fdrg`
- **Creeps:** Center `ngst`, flanks `ngrk`, `ngrk`
- **Doodads/Destructables:** `LPrs`, `LRrk`, `LTrc`
- **Layout type:** `against_backdrop`
- **Layout:** Center: ngst (back to cliff); flanks left/right: ngrk, ngrk; layout=against_backdrop: props tucked in a shallow band against the cliff backdrop (LPrs, LRrk, LTrc), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Granite golem nggr · Felwood Cpos · With water lilies
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S016 Undead Churchyard
*Skeletons rise from a cemetery at the corner of the map.*

- **Tileset / ground:** Lordaeron Fall / `Fdro`
- **Creeps:** Center `nskg`, flanks `nske`, `nskm`
- **Doodads/Destructables:** `LOgr`, `LOpg`, `YOgr`, `LOrb`, `LOsk`, `NOtb`
- **Layout type:** `rows_grid`
- **Layout:** Center: nskg (back to map edge); flanks left/right: nske, nskm; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (LOgr, LOpg, YOgr, LOrb, LOsk, NOtb) (guard_placement/camp_formation).
- **Variations:** Zombies nzom instead of skeletons · Northrend NSct Krypta · Ghosts ngh1
- **Use:** Ranked + Campaign
- **Rule:** Ranked: Graves only on dug-up ground (Fdro/Ldro patch) at the edge of the forest, cliff or map, never on grass (edge_props).
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S017 Fallen Knight
*A Wraith watches over a knight's body at a chapel ruin.*

- **Tileset / ground:** Dalaran Ruins / `Xdtr`
- **Creeps:** Center `ngh2`, flanks `ngh1`, `ngh1`
- **Doodads/Destructables:** `YOks`, `ZOsb`, `LOsc`, `LOwp`
- **Layout type:** `against_backdrop`
- **Layout:** Center: ngh2 (back to ZSrb); flanks left/right: ngh1, ngh1; layout=against_backdrop: props tucked in a shallow band against the ZSrb backdrop (YOks, ZOsb, LOsc, LOwp), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Statue overturned · Fall version · without ruin only Campaign
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S018 Gnoll Watchtower
*Gnolls occupy a ruined watchtower.*

- **Tileset / ground:** Lordaeron Summer / `Ldro`
- **Creeps:** Center `ngnw`, flanks `ngno`, `ngno`
- **Doodads/Destructables:** `LSst`, `LOh1`, `LOwp`, `LTba`
- **Layout type:** `enclosure`
- **Layout:** Center: ngnw (back to LSst); flanks left/right: ngno, ngno; layout=enclosure: props forming a U-shaped 3-sided enclosure (LSst, LOh1, LOwp, LTba) with the entrance open toward the approach route (guard_placement/camp_formation).
- **Variations:** Overseer ngns · Tower ruin ZOdt · with barricades LTba
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S019 Burning Mill
*A mill burns, bandits flee with sacks.*

- **Tileset / ground:** Lordaeron Summer / `Ldrg`
- **Creeps:** Center `nenf`, flanks `nban`, `nban`
- **Doodads/Destructables:** `LSwb`, `LPcw`, `LOhb`, `LOwr`, `YOtf`
- **Layout type:** `enclosure`
- **Layout:** Center: nenf (back to LSwb); flanks left/right: nban, nban; layout=enclosure: props forming a U-shaped 3-sided enclosure (LSwb, LPcw, LOhb, LOwr, YOtf) with the entrance open toward the approach route (guard_placement/camp_formation).
- **Variations:** without fire emitter · Wheat field LPwh · Assassin nass
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S020 Elven Spring
*Wildkin bathe at a decaying elven spring.*

- **Tileset / ground:** Ashenvale / `Agrs`
- **Creeps:** Center `nowk`, flanks `nowb`, `nowb`
- **Doodads/Destructables:** `ZOfo`, `AOob`, `AWfl`, `APct`
- **Layout type:** `arc`
- **Layout:** Center: nowk (back to ATtr); flanks left/right: nowb, nowb; layout=arc: props arranged in an open semicircular arc framing the focal spot (ZOfo, AOob, AWfl, APct), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Moonkin nowe · Ruins version ZOfo on Zgrs · without source only water lilies
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S021 Dragon Hoard
*A black dragon rests on a treasure trove in the cave.*

- **Tileset / ground:** Lordaeron Fall / `Frok`
- **Creeps:** Center `nbwm`, flanks `nbdk`, `nbdr`
- **Doodads/Destructables:** `DOtp`, `LOsk`, `LOrb`, `LCc0`
- **Layout type:** `pile`
- **Layout:** Center: nbwm (back to cliff); flanks left/right: nbdk, nbdr; layout=pile: props heaped into one tight compact pile (DOtp, LOsk, LOrb, LCc0) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Green Dragon ngrd · Blue nadr in Northrend · Pup group
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S022 Whelp Clutch
*Dragon whelps nest among eggs between the rocks.*

- **Tileset / ground:** Barrens / `Bdrr`
- **Creeps:** Center `nbdk`, flanks `nbdr`, `nbdr`
- **Doodads/Destructables:** `DTes`, `BRrk`, `BObo`
- **Layout type:** `pile`
- **Layout:** Center: nbdk (back to BRrs); flanks left/right: nbdr, nbdr; layout=pile: props heaped into one tight compact pile (DTes, BRrk, BObo) beside the focal spot (guard_placement/camp_formation).
- **Variations:** green puppies ngdk · Ice variant nadk · Clutch without dragon
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S023 Wendigo Cave
*Wendigos lurk in an ice cave with bones.*

- **Tileset / ground:** Northrend / `Nsnr`
- **Creeps:** Center `nwna`, flanks `nwen`, `nwns`
- **Doodads/Destructables:** `NObo`, `NRic`, `IRrk`, `LCc0`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nwna (back to cliff); flanks left/right: nwen, nwns; layout=against_backdrop: props tucked in a shallow band against the cliff backdrop (NObo, NRic, IRrk, LCc0), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Elder nwnr · without cave only ice blocks · Sasquatch note
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S024 Ice Troll Camp
*Ice trolls roast a pig around a small campfire.*

- **Tileset / ground:** Northrend / `Ndrd`
- **Creeps:** Center `nitw`, flanks `nitr`, `nith`
- **Doodads/Destructables:** `NOfg`, `NOfp`, `NObo`, `NOal`
- **Layout type:** `ring`
- **Layout:** Center: nitw (back to NTtw); flanks left/right: nitr, nith; layout=ring: props placed in a closed circular ring around the focal centre (NOfg, NOfp, NObo, NOal) — allowed only for ritual, small_camp, festival or arena scenes (guard_placement/camp_formation).
- **Variations:** Trapper nitt · two fires · Igloo ITig for campaign
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S025 Mammoth Trail
*Magnataur drives a mammoth past ice floes.*

- **Tileset / ground:** Northrend / `Nsnw`
- **Creeps:** Center `nmgd`, flanks `nmgw`, `nmgr`
- **Doodads/Destructables:** `NWf1`, `NRic`, `NObo`
- **Layout type:** `line_along_path`
- **Layout:** Center: nmgd (back to IRgc); flanks left/right: nmgw, nmgr; layout=line_along_path: props aligned in a line along the path, rim or shore (NWf1, NRic, NObo), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Mammoth nmam instead of warriors · Reaver pair · Glacier at the edge
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S026 Tuskarr Fishery
*Tuskarr fishing on a jetty with rowing boats.*

- **Tileset / ground:** Northrend / `Nice`
- **Creeps:** Center `ntkc`, flanks `ntka`, `ntkf`
- **Doodads/Destructables:** `NWrw`, `NWfb`, `NWfp`, `ASpr`
- **Layout type:** `line_along_path`
- **Layout:** Center: ntkc (back to water edge); flanks left/right: ntka, ntkf; layout=line_along_path: props aligned in a line along the path, rim or shore (NWrw, NWfb, NWfp, ASpr), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Healer ntkh · Wreck NWrd · Seals nsea as critters
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S027 Nerubian Burrow
*Nerubians have undermined a tomb and filled it with egg sacs.*

- **Tileset / ground:** Northrend / `Ndrd`
- **Creeps:** Center `nnwq`, flanks `nnwl`, `nnws`
- **Doodads/Destructables:** `NSct`, `DTes`, `NRwr`, `NObo`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nnwq (back to NSct); flanks left/right: nnwl, nnws; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (NSct, DTes, NRwr, NObo) (guard_placement/camp_formation).
- **Variations:** Ravager nnwr · Arachnathids nanb · Spider statues IOss
- **Use:** Ranked + Campaign
- **Rule:** Ranked: Graves only on dug-up ground (Ndrd patch) at the edge of the forest, cliff or map, never on grass (edge_props).
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S028 Stranded Ship
*A wrecked ship lies stranded on the coast while makrura loot it.*

- **Tileset / ground:** Northrend / `Ndrt`
- **Creeps:** Center `nlds`, flanks `nlpr`, `nltl`
- **Doodads/Destructables:** `NWsd`, `NWfb`, `NWfp`, `ZOsh`
- **Layout type:** `line_along_path`
- **Layout:** Center: nlds (back to NWsd); flanks left/right: nlpr, nltl; layout=line_along_path: props aligned in a line along the path, rim or shore (NWsd, NWfb, NWfp, ZOsh), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Murgul nmcf · Summer coast · Planks only
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S029 Naga Ritual Circle
*Naga conjure a spell inside a ritual circle by the water.*

- **Tileset / ground:** Dalaran Ruins / `Zdrt`
- **Creeps:** Center `nnrg`, flanks `nnmg`, `nnsw`
- **Doodads/Destructables:** `ZTnc`, `ZOrp`, `ZWcl`, `ZPlp`
- **Layout type:** `ring`
- **Layout:** Center: nnrg (back to ZTtw); flanks left/right: nnmg, nnsw; layout=ring: props placed in a closed circular ring around the focal centre (ZTnc, ZOrp, ZWcl, ZPlp) — allowed only for ritual, small_camp, festival or arena scenes (guard_placement/camp_formation).
- **Variations:** Siren pair · Corals ZWca · without circle only pillars
- **Use:** Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S030 Dalaran Library
*Arcane guardians watch over scattered books inside a ruin.*

- **Tileset / ground:** Dalaran Ruins / `Xblm`
- **Creeps:** Center `nwzr`, flanks `nwiz`, `nwiz`
- **Doodads/Destructables:** `ZOls`, `ZOrc`, `DObk`, `XOmr`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nwzr (back to ZOdt); flanks left/right: nwiz, nwiz; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (ZOls, ZOrc, DObk, XOmr) (guard_placement/camp_formation).
- **Variations:** Revenants · Crystals in the centre · Bookshelves overturned
- **Use:** Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S031 Cursed Tower
*Rogue mages defend a ruined Dalaran tower against intruders.*

- **Tileset / ground:** Dalaran Ruins / `Xdtr`
- **Creeps:** Center `nwzd`, flanks `nwzr`, `nwzg`
- **Doodads/Destructables:** `ZOdt`, `ZOd2`, `XOcl`, `XOmr`
- **Layout type:** `enclosure`
- **Layout:** Center: nwzd (back to ZOdt); flanks left/right: nwzr, nwzg; layout=enclosure: props forming a U-shaped 3-sided enclosure (ZOdt, ZOd2, XOcl, XOmr) with the entrance open toward the approach route (guard_placement/camp_formation).
- **Variations:** Dark Wizard nwzd with Apprentices nwiz · Tower base ZOrb · Rune circle
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S032 Arcane Crystals
*Crystal golems grow from a crystal field.*

- **Tileset / ground:** Dalaran Ruins / `Xgsb`
- **Creeps:** Center `nggr`, flanks `ngrk`, `ngst`
- **Doodads/Destructables:** `ZOrc`, `IRcy`, `ZRrk`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nggr (back to ZRrs); flanks left/right: ngrk, ngst; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (ZOrc, IRcy, ZRrk) (guard_placement/camp_formation).
- **Variations:** Ice crystals IRcy · Rocks instead of crystals · Elemental ngrk
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S033 Bear Cave
*A bear sleeps in front of its cave surrounded by fish remains.*

- **Tileset / ground:** Ashenvale / `Adrt`
- **Creeps:** Center `nfrg`, flanks `nfrb`, `nfrb`
- **Doodads/Destructables:** `COdf`, `AOhs`, `LCc2`, `ARrk`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nfrg (back to cliff); flanks left/right: nfrb, nfrb; layout=against_backdrop: props tucked in a shallow band against the cliff backdrop (COdf, AOhs, LCc2, ARrk), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Polar furbolg nfpc · Pups as critters · Fall version
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S034 Troll Stone Bridge
*Trolls demand tolls at an old bridge.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `nftb`, flanks `nftr`, `nftt`
- **Doodads/Destructables:** `LOss`, `LObz`, `LT04`
- **Layout type:** `line_along_path`
- **Layout:** Center: nftb (back to Bridgehead); flanks left/right: nftr, nftt; layout=line_along_path: props aligned in a line along the path, rim or shore (LOss, LObz, LT04), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Dark trolls · LT00 wooden bridge · without toll torches
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S035 Cultist Altar
*Cultists perform a sacrifice at a blood-stained altar in the forest.*

- **Tileset / ground:** Lordaeron Fall / `Fdrt`
- **Creeps:** Center `nwzd`, flanks `nwzg`, `nwzg`
- **Doodads/Destructables:** `ZOba`, `LOtz`, `LOsk`, `LOic`
- **Layout type:** `ring`
- **Layout:** Center: nwzd (back to FTtw); flanks left/right: nwzg, nwzg; layout=ring: props placed in a closed circular ring around the focal centre (ZOba, LOtz, LOsk, LOic) — allowed only for ritual, small_camp, festival or arena scenes (guard_placement/camp_formation).
- **Variations:** Rogue Wizard nwzr · Altar OOal · Pillars LOSSS
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S036 Plague Field
*A disease-treant poisons a cornfield next to the farm.*

- **Tileset / ground:** Lordaeron Summer / `Ldrg`
- **Creeps:** Center `nepl`, flanks `nenp`, `nenp`
- **Doodads/Destructables:** `LPcw`, `LOfl`, `LSsf`, `LOrh`
- **Layout type:** `rows_grid`
- **Layout:** Center: nepl (back to LSsf); flanks left/right: nenp, nenp; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (LPcw, LOfl, LSsf, LOrh) (guard_placement/camp_formation).
- **Variations:** Corrupted Treant nenc · Fly swarm · Fall
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S037 Treant Grove
*Awakened trees form a protective circle around an ancient stump.*

- **Tileset / ground:** Ashenvale / `Agrd`
- **Creeps:** Center `nenc`, flanks `nenp`, `nenp`
- **Doodads/Destructables:** `AOhs`, `AOlg`, `APbs`
- **Layout type:** `ring`
- **Layout:** Center: nenc (back to ATtr); flanks left/right: nenp, nenp; layout=ring: props placed in a closed circular ring around the focal centre (AOhs, AOlg, APbs) — allowed only for ritual, small_camp, festival or arena scenes (guard_placement/camp_formation).
- **Variations:** Felwood treants · Ruins variant · Shrines AOob
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S038 Hellhound Pit
*Fel hounds dig around a demonic crater.*

- **Tileset / ground:** Felwood / `Cdrd`
- **Creeps:** Center `nfgu`, flanks `nfel`, `nfel`
- **Doodads/Destructables:** `DRfc`, `DOlc`, `CObl`, `OOsk`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nfgu (back to CRrs); flanks left/right: nfel, nfel; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (DRfc, DOlc, CObl, OOsk) (guard_placement/camp_formation).
- **Variations:** Doom Guard nbal · Infernal ninf · Lava cracks
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S039 Infernal Impact
*An infernal is struck, the crater glows.*

- **Tileset / ground:** Barrens / `Bdsd`
- **Creeps:** Center `ninf`, flanks `nfel`, `nfel`
- **Doodads/Destructables:** `BRcr`, `DOlc`, `YOfs`, `LOsm`
- **Layout type:** `pile`
- **Layout:** Center: ninf (back to BRcr); flanks left/right: nfel, nfel; layout=pile: props heaped into one tight compact pile (BRcr, DOlc, YOfs, LOsm) beside the focal spot (guard_placement/camp_formation).
- **Variations:** without fel beasts · Winter impact · Felwood
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S040 Void Rift
*Voidwalkers step out of a shimmering portal.*

- **Tileset / ground:** Dalaran Ruins / `Xrtl`
- **Creeps:** Center `nvde`, flanks `nvdl`, `nvdl`
- **Doodads/Destructables:** `OZsp`, `XOmr`, `ZOrc`
- **Layout type:** `arc`
- **Layout:** Center: nvde (back to ZOdt); flanks left/right: nvdl, nvdl; layout=arc: props arranged in an open semicircular arc framing the focal spot (OZsp, XOmr, ZOrc), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Greater Voidwalker nvdg · Runes instead of a portal · Outland note
- **Use:** Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S041 Salamander Nest
*Salamanders warm up to lava cracks.*

- **Tileset / ground:** Barrens / `Bdrr`
- **Creeps:** Center `nsll`, flanks `nslh`, `nslh`
- **Doodads/Destructables:** `DOlc`, `DRfc`, `BRrk`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nsll (back to BRrs); flanks left/right: nslh, nslh; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (DOlc, DRfc, BRrk) (guard_placement/camp_formation).
- **Variations:** Vizier nslv · Dungeon tile Dlav · Leave out lava
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S042 Turtle Beach
*Giant turtles lie on the sandy beach between shells.*

- **Tileset / ground:** Dalaran Ruins / `Zsan`
- **Creeps:** Center `ntrg`, flanks `ntrs`, `ntrs`
- **Doodads/Destructables:** `ZOsh`, `ZWcl`, `ZPru`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: ntrg (back to water edge); flanks left/right: ntrs, ntrs; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (ZOsh, ZWcl, ZPru) (guard_placement/camp_formation).
- **Variations:** Dragon Turtle ntrd · Barrens sand Bdsd · Hatchlings ntrh
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S043 Hydra Swamp
*A hydra lurks in murky water between the reeds.*

- **Tileset / ground:** Felwood / `Cpos`
- **Creeps:** Center `nhyd`, flanks `nhyh`, `nhyh`
- **Doodads/Destructables:** `CPct`, `CPlp`, `COdf`, `CPms`
- **Layout type:** `line_along_path`
- **Layout:** Center: nhyd (back to water edge); flanks left/right: nhyh, nhyh; layout=line_along_path: props aligned in a line along the path, rim or shore (CPct, CPlp, COdf, CPms), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Ancient nahy · Ashenvale swamp · Elder nehy
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S044 Storm Witch Peak
*Harpies circle a cliff peak piled with hay nests.*

- **Tileset / ground:** Lordaeron Fall / `Frok`
- **Creeps:** Center `nhrh`, flanks `nhrw`, `nhrr`
- **Doodads/Destructables:** `LOhc`, `LOrb`, `LRrk`
- **Layout type:** `pile`
- **Layout:** Center: nhrh (back to cliff); flanks left/right: nhrw, nhrr; layout=pile: props heaped into one tight compact pile (LOhc, LOrb, LRrk) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Barrens · Queen · without hay
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S045 Stone Circle
*Stone golems stand inside an ancient obelisk circle.*

- **Tileset / ground:** Lordaeron Summer / `Lgrd`
- **Creeps:** Center `nggr`, flanks `ngst`, `ngst`
- **Doodads/Destructables:** `AOob`, `AObo`, `LRrk`
- **Layout type:** `ring`
- **Layout:** Center: nggr (back to LTlt); flanks left/right: ngst, ngst; layout=ring: props placed in a closed circular ring around the focal centre (AOob, AObo, LRrk) — allowed only for ritual, small_camp, festival or arena scenes (guard_placement/camp_formation).
- **Variations:** Northrend NOok · broken obelisks · Barrens BRrp
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S046 Woodcutter Stores
*Gnolls have raided a lumberjack camp.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `ngnb`, flanks `ngno`, `ngna`
- **Doodads/Destructables:** `AOlg`, `AOla`, `LOwb`, `LTcr`, `LObr`
- **Layout type:** `pile`
- **Layout:** Center: ngnb (back to LTlt); flanks left/right: ngno, ngna; layout=pile: props heaped into one tight compact pile (AOlg, AOla, LOwb, LTcr, LObr) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Bandits instead of gnolls · Fall · Boxes destroyed
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S047 Crossroads Gallows
*A bandit leader hangs victims at the signpost.*

- **Tileset / ground:** Lordaeron Fall / `Fdro`
- **Creeps:** Center `nbld`, flanks `nban`, `nass`
- **Doodads/Destructables:** `LOsp`, `LOic`, `LOss`, `LOlp`
- **Layout type:** `line_along_path`
- **Layout:** Center: nbld (back to FTtw); flanks left/right: nban, nass; layout=line_along_path: props aligned in a line along the path, rim or shore (LOsp, LOic, LOss, LOlp), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Only signposts · Rogue nrog · lantern off
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S048 Ice Mage Tower
*Frost-revenants guard an icy tower ruin.*

- **Tileset / ground:** Northrend / `Nice`
- **Creeps:** Center `nrvi`, flanks `nrvs`, `nrvs`
- **Doodads/Destructables:** `ISrb`, `IRrk`, `IOst`, `ZOdt`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nrvi (back to IRgc); flanks left/right: nrvs, nrvs; layout=against_backdrop: props tucked in a shallow band against the IRgc backdrop (ISrb, IRrk, IOst, ZOdt), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Lightning-Revenant nrvl · Blocks of ice · Icecrown tiles Iice
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S049 Fire Revenants
*Fire spirits orbit a melted blacksmith.*

- **Tileset / ground:** Barrens / `Bflr`
- **Creeps:** Center `nrvf`, flanks `nrvl`, `nrvl`
- **Doodads/Destructables:** `DOlc`, `YOfs`, `LObz`
- **Layout type:** `ring`
- **Layout:** Center: nrvf (back to BRrp); flanks left/right: nrvl, nrvl; layout=ring: props placed in a closed circular ring around the focal centre (DOlc, YOfs, LObz) — allowed only for ritual, small_camp, festival or arena scenes (guard_placement/camp_formation).
- **Variations:** Dungeon · Lava puddles · Death-Revenant nrvd
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S050 Penguin Colony
*Critter penguins escape from a polar bear-furbolg group.*

- **Tileset / ground:** Northrend / `Nsnw`
- **Creeps:** Center `nfpe`, flanks `nfpl`, `nfpt`
- **Doodads/Destructables:** `NWf2`, `NRrk`, `NObo`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nfpe (back to NTtw); flanks left/right: nfpl, nfpt; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (NWf2, NRrk, NObo) (guard_placement/camp_formation).
- **Variations:** Penguins npng as story · Seals · Tuskarr hunter
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S051 Goblin Shipyard
*Murlocs have taken over a wrecked goblin shipyard.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `nmmu`, flanks `nmrl`, `nmrr`
- **Doodads/Destructables:** `LSrg`, `NWfb`, `LTbr`, `LTex`
- **Layout type:** `line_along_path`
- **Layout:** Center: nmmu (back to LSrg); flanks left/right: nmrl, nmrr; layout=line_along_path: props aligned in a line along the path, rim or shore (LSrg, NWfb, LTbr, LTex), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** with TNT barrel · Bandits · Ruin coast
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S052 Broken Caravan
*Centaurs have attacked a caravan in the desert.*

- **Tileset / ground:** Barrens / `Bdsr`
- **Creeps:** Center `ncim`, flanks `ncea`, `ncen`
- **Doodads/Destructables:** `LOcb`, `LTcr`, `LTbr`, `BObo`, `LOsc`
- **Layout type:** `line_along_path`
- **Layout:** Center: ncim (back to BRrk); flanks left/right: ncea, ncen; layout=line_along_path: props aligned in a line along the path, rim or shore (LOcb, LTcr, LTbr, BObo, LOsc), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Quillboar · Bandits · only boxes
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S053 Tomb Robbers
*Bandits dig up a nobility cemetery, piles of shovels next to it.*

- **Tileset / ground:** Lordaeron Fall / `Fdro`
- **Creeps:** Center `nrog`, flanks `nban`, `nban`
- **Doodads/Destructables:** `YOgr`, `LOgr`, `LOwb`, `LTcr`, `LOlp`
- **Layout type:** `rows_grid`
- **Layout:** Center: nrog (back to map edge); flanks left/right: nban, nban; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (YOgr, LOgr, LOwb, LTcr, LOlp) (guard_placement/camp_formation).
- **Variations:** Ghouls disturb them · Dalaran YOgr · Northrend NOgv
- **Use:** Ranked + Campaign
- **Rule:** Ranked: Graves only on dug-up ground (Fdro/Ldro patch) at the edge of the forest, cliff or map, never on grass (edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S054 Ghoul Feast
*Ghouls eat bodies on a devastated battlefield.*

- **Tileset / ground:** Lordaeron Fall / `Fdrt`
- **Creeps:** Center `nzom`, flanks `nzom`, `nzom`
- **Doodads/Destructables:** `LOsc`, `LOwp`, `LOrb`, `LOh1`, `LOo1`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nzom (back to LSst); flanks left/right: nzom, nzom; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (LOsc, LOwp, LOrb, LOh1, LOo1) (guard_placement/camp_formation).
- **Variations:** only zombies · Banner snapped · Flies LOfl
- **Use:** Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S055 Battlefield Banner
*Orc and human banners over an old battlefield, skeletons resting.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `nsko`, flanks `nske`, `nske`
- **Doodads/Destructables:** `LOh1`, `LOo1`, `LOwp`, `LOrb`
- **Layout type:** `line_along_path`
- **Layout:** Center: nsko (back to LTba); flanks left/right: nske, nske; layout=line_along_path: props aligned in a line along the path, rim or shore (LOh1, LOo1, LOwp, LOrb), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** orcish skeletons · only weapons · Fall
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S056 Witch Cabin
*A warlock brews in a cauldron near a hut.*

- **Tileset / ground:** Lordaeron Fall / `Fdrg`
- **Creeps:** Center `nwzr`, flanks `nwiz`, `nwiz`
- **Doodads/Destructables:** `LOca`, `VSvb`, `LOfl`, `LObr`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nwzr (back to FTtw); flanks left/right: nwiz, nwiz; layout=against_backdrop: props tucked in a shallow band against the FTtw backdrop (LOca, VSvb, LOfl, LObr), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Cultist · Ogre magi · Felwood
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S057 Mushroom Grove
*Giant mushrooms, toads and satyrs gather in the Felwood mist.*

- **Tileset / ground:** Felwood / `Cvin`
- **Creeps:** Center `nsts`, flanks `nsty`, `nsty`
- **Doodads/Destructables:** `CPms`, `DTsh`, `CObl`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nsts (back to CTtr); flanks left/right: nsty, nsty; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (CPms, DTsh, CObl) (guard_placement/camp_formation).
- **Variations:** Ashenvale mushrooms · Treants · Sludges nslm
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S058 Plague Pit
*Mucilage springs from a rotten pond.*

- **Tileset / ground:** Felwood / `Cpos`
- **Creeps:** Center `nslf`, flanks `nslm`, `nslm`
- **Doodads/Destructables:** `COdf`, `CPct`, `CObl`, `LOfl`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nslf (back to water edge); flanks left/right: nslm, nslm; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (COdf, CPct, CObl, LOfl) (guard_placement/camp_formation).
- **Variations:** Larger mucus nslf · Summer pond · Murloc mutants
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S059 Rock Eagles
*Wildkin nest on a high rocky arch.*

- **Tileset / ground:** Ashenvale / `Arck`
- **Creeps:** Center `nowe`, flanks `nowb`, `nowb`
- **Doodads/Destructables:** `ASra`, `ARrk`, `AObd`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nowe (back to ASra); flanks left/right: nowb, nowb; layout=against_backdrop: props tucked in a shallow band against the ASra backdrop (ASra, ARrk, AObd), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Barrens BSra · Northrend NSra · Birds Aobd
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S060 Wood Elf Watch
*An abandoned Sentinel statue; furbolgs use it as a resting place.*

- **Tileset / ground:** Ashenvale / `Agrd`
- **Creeps:** Center `nfrs`, flanks `nfrl`, `nfrl`
- **Doodads/Destructables:** `AOgs`, `AOks`, `AObr`, `AOlg`
- **Layout type:** `arc`
- **Layout:** Center: nfrs (back to ATtr); flanks left/right: nfrl, nfrl; layout=arc: props arranged in an open semicircular arc framing the focal spot (AOgs, AOks, AObr, AOlg), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Keeper statue AOks · Satyrs · Felwood
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S061 World Tree Shrine
*Satyrs desecrate elven ruins with a broken column.*

- **Tileset / ground:** Ashenvale / `Adrg`
- **Creeps:** Center `nsat`, flanks `nsty`, `nsty`
- **Doodads/Destructables:** `ASbc`, `ASHB`, `ASbr`, `AObo`
- **Layout type:** `arc`
- **Layout:** Center: nsat (back to ASbc); flanks left/right: nsty, nsty; layout=arc: props arranged in an open semicircular arc framing the focal spot (ASbc, ASHB, ASbr, AObo), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Felwood CSbc · Furbolgs · Without pillar
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S062 Icicle Crypt
*Skeletons break out of a frozen crypt.*

- **Tileset / ground:** Northrend / `Nsnw`
- **Creeps:** Center `nskg`, flanks `nske`, `nskm`
- **Doodads/Destructables:** `NSct`, `NOtb`, `NOgv`, `NObo`
- **Layout type:** `rows_grid`
- **Layout:** Center: nskg (back to map edge); flanks left/right: nske, nskm; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (NSct, NOtb, NOgv, NObo) (guard_placement/camp_formation).
- **Variations:** Revenants · Ghouls · Icecrown tiles
- **Use:** Ranked + Campaign
- **Rule:** Ranked: Graves only on dug-up ground (Ndrd patch) at the edge of the forest, cliff or map, never on grass (edge_props).
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S063 Quarry
*Stone golems and goblins work a cliffside quarry.*

- **Tileset / ground:** Lordaeron Summer / `Lrok`
- **Creeps:** Center `ngst`, flanks `nkob`, `nkob`
- **Doodads/Destructables:** `LTrc`, `DOmc`, `LRrk`, `DRst`
- **Layout type:** `line_along_path`
- **Layout:** Center: ngst (back to cliff); flanks left/right: nkob, nkob; layout=line_along_path: props aligned in a line along the path, rim or shore (LTrc, DOmc, LRrk, DRst), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** only Golems · Barrens · Lore empty
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S064 Waterfall Grotto
*Murlocs live behind a waterfall in a cliff cave.*

- **Tileset / ground:** Lordaeron Summer / `Lrok`
- **Creeps:** Center `nmrm`, flanks `nmrl`, `nmrl`
- **Doodads/Destructables:** `LWw0`, `LCc0`, `LPrs`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nmrm (back to cliff); flanks left/right: nmrl, nmrl; layout=against_backdrop: props tucked in a shallow band against the cliff backdrop (LWw0, LCc0, LPrs), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Naga · Ice waterfall IWw0 · without cave
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S065 Forest Spirit Glade
*A treant watches over a clearing with flowers and wildlife.*

- **Tileset / ground:** Lordaeron Summer / `Lgrs`
- **Creeps:** Center `nenc`, flanks `nenp`, `nenp`
- **Doodads/Destructables:** `ZPfw`, `APbs`, `LRrk`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nenc (back to LTlt); flanks left/right: nenp, nenp; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (ZPfw, APbs, LRrk) (guard_placement/camp_formation).
- **Variations:** Deer nder · Ashenvale · only flowers
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S066 Waykeeper Bridge
*Bandits lurk at a wooden bridge with barricade.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `nenf`, flanks `nban`, `nrog`
- **Doodads/Destructables:** `LTba`, `LTcr`, `LOtz`
- **Layout type:** `line_along_path`
- **Layout:** Center: nenf (back to Bridgehead); flanks left/right: nban, nrog; layout=line_along_path: props aligned in a line along the path, rim or shore (LTba, LTcr, LOtz), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Gnolls · Stone bridge YT00 · Trolls
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S067 Forest Fire Scar
*A charred strip of forest where fire elementals rage.*

- **Tileset / ground:** Lordaeron Fall / `Fdrt`
- **Creeps:** Center `nrvf`, flanks `nrvf`, `nrvf`
- **Doodads/Destructables:** `AOsr`, `LOsm`, `LPcw`
- **Layout type:** `line_along_path`
- **Layout:** Center: nrvf (back to FTtw); flanks left/right: nrvf, nrvf; layout=line_along_path: props aligned in a line along the path, rim or shore (AOsr, LOsm, LPcw), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** only smoke · Barrens · Infernal
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S068 Spike Pit
*Quillboars have ringed their camp with sharpened stakes.*

- **Tileset / ground:** Barrens / `Bdrg`
- **Creeps:** Center `nrzg`, flanks `nqb2`, `nrzs`
- **Doodads/Destructables:** `LOss`, `BObo`, `BOtt`, `APtv`
- **Layout type:** `enclosure`
- **Layout:** Center: nrzg (back to BRrs); flanks left/right: nqb2, nrzs; layout=enclosure: props forming a U-shaped 3-sided enclosure (LOss, BObo, BOtt, APtv) with the entrance open toward the approach route (guard_placement/camp_formation).
- **Variations:** Medicine Man · more bones · Centaurs
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S069 Murloc Spawning Ground
*Murloc eggs between shells on the lakeshore.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `nmpg`, flanks `nmrl`, `nmrl`
- **Doodads/Destructables:** `DTes`, `ZOsh`, `LPrs`, `LPfp`
- **Layout type:** `line_along_path`
- **Layout:** Center: nmpg (back to water edge); flanks left/right: nmrl, nmrl; layout=line_along_path: props aligned in a line along the path, rim or shore (DTes, ZOsh, LPrs, LPfp), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Ruins beach · Flesheater · Mutants
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S070 Tauren Ancestor Grave
*A tauren-death over old graves, ghosts watch.*

- **Tileset / ground:** Barrens / `Bdrh`
- **Creeps:** Center `ngh2`, flanks `ngh1`, `ngh1`
- **Doodads/Destructables:** `BOtt`, `BObo`, `LOgr`, `LOrb`
- **Layout type:** `rows_grid`
- **Layout:** Center: ngh2 (back to BRrp); flanks left/right: ngh1, ngh1; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (BOtt, BObo, LOgr, LOrb) (guard_placement/camp_formation).
- **Variations:** Centaur revenants · without totem · Winter
- **Use:** Ranked + Campaign
- **Rule:** Ranked: Graves only on dug-up ground (Fdro/Ldro patch) at the edge of the forest, cliff or map, never on grass (edge_props).
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S071 Harpy Looting
*Harpies have looted a caravan on a rocky hill.*

- **Tileset / ground:** Barrens / `Bdrr`
- **Creeps:** Center `nhrq`, flanks `nhrr`, `nhrr`
- **Doodads/Destructables:** `LOcb`, `LTbx`, `BObo`
- **Layout type:** `pile`
- **Layout:** Center: nhrq (back to BRsp); flanks left/right: nhrr, nhrr; layout=pile: props heaped into one tight compact pile (LOcb, LTbx, BObo) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Centaurs · Bandits · Ashenvale
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S072 Goblin Candle Cave
*Goblins with candles in a narrow rock niche.*

- **Tileset / ground:** Lordaeron Summer / `Lrok`
- **Creeps:** Center `nkot`, flanks `nkob`, `nkog`
- **Doodads/Destructables:** `LCc2`, `LObz`, `DOjp`, `LTrc`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nkot (back to cliff); flanks left/right: nkob, nkog; layout=against_backdrop: props tucked in a shallow band against the cliff backdrop (LCc2, LObz, DOjp, LTrc), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Fall · Northrend · Lore
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S073 Ruined Fountains
*A Naga guard on a sunken fountain.*

- **Tileset / ground:** Dalaran Ruins / `Ztil`
- **Creeps:** Center `nnmg`, flanks `nnsw`, `nnsw`
- **Doodads/Destructables:** `ZOfo`, `ZOrp`, `ZPlp`, `ZWsw`
- **Layout type:** `arc`
- **Layout:** Center: nnmg (back to ZOrp); flanks left/right: nnsw, nnsw; layout=arc: props arranged in an open semicircular arc framing the focal spot (ZOfo, ZOrp, ZPlp, ZWsw), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Murgul · Corals · Ruins grass
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S074 Forgotten Throne
*A revenant sits on a destroyed throne in the Ruin Court.*

- **Tileset / ground:** Dalaran Ruins / `Xbtl`
- **Creeps:** Center `nrvd`, flanks `nskm`, `nskm`
- **Doodads/Destructables:** `ZOrt`, `ZOsb`, `ZObz`, `ZOrp`
- **Layout type:** `rows_grid`
- **Layout:** Center: nrvd (back to ZOrt); flanks left/right: nskm, nskm; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (ZOrt, ZOsb, ZObz, ZOrp) (guard_placement/camp_formation).
- **Variations:** Wraith · Skeletons · Statue intact
- **Use:** Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S075 Boundary Stone Watch
*Gnolls mark an old boundary obelisk with torn banners.*

- **Tileset / ground:** Lordaeron Summer / `Lgrd`
- **Creeps:** Center `ngns`, flanks `ngno`, `ngnb`
- **Doodads/Destructables:** `AObo`, `LOo1`, `LObz`
- **Layout type:** `line_along_path`
- **Layout:** Center: ngns (back to LTlt); flanks left/right: ngno, ngnb; layout=line_along_path: props aligned in a line along the path, rim or shore (AObo, LOo1, LObz), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Kobolds · Trolls · Fall
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S076 Elven Ruin Fountain
*A crumbling fountain where wolf packs drink.*

- **Tileset / ground:** Lordaeron Summer / `Ldrg`
- **Creeps:** Center `nwlg`, flanks `nwlt`, `nwlt`
- **Doodads/Destructables:** `LSwl`, `LOtr`, `LOrb`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nwlg (back to LTlt); flanks left/right: nwlt, nwlt; layout=against_backdrop: props tucked in a shallow band against the LTlt backdrop (LSwl, LOtr, LOrb), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Bears · Ghouls · Fall
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S077 Frozen Lake
*Tuskarr fisherman fishing through ice holes on a frozen pond.*

- **Tileset / ground:** Northrend / `Nice`
- **Creeps:** Center `ntkw`, flanks `ntka`, `ntka`
- **Doodads/Destructables:** `NWf3`, `IRrk`, `NWrw`
- **Layout type:** `line_along_path`
- **Layout:** Center: ntkw (back to water edge); flanks left/right: ntka, ntka; layout=line_along_path: props aligned in a line along the path, rim or shore (NWf3, IRrk, NWrw), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Seal hunters instead of fishermen · Wendigo attack on the fishing camp · Polar bear (nfra) as prey at the ice hole
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S078 Dragon Bones
*A giant dragon skeleton, vulture and skeletons in between.*

- **Tileset / ground:** Barrens / `Bdsd`
- **Creeps:** Center `nskg`, flanks `nske`, `nske`
- **Doodads/Destructables:** `BObo`, `NObo`, `LOrb`, `BRrk`
- **Layout type:** `pile`
- **Layout:** Center: nskg (back to BRrs); flanks left/right: nske, nske; layout=pile: props heaped into one tight compact pile (BObo, NObo, LOrb, BRrk) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Northrend · Ghouls · Bones only
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S079 Abandoned Workshop
*Goblin barrels and TNT, a gnoll pile stole them.*

- **Tileset / ground:** Lordaeron Summer / `Ldrt`
- **Creeps:** Center `ngnb`, flanks `ngno`, `ngno`
- **Doodads/Destructables:** `LTbr`, `LTbs`, `LTex`, `LTcr`
- **Layout type:** `pile`
- **Layout:** Center: ngnb (back to LTba); flanks left/right: ngno, ngno; layout=pile: props heaped into one tight compact pile (LTbr, LTbs, LTex, LTcr) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Kobolds · Barrens · without TNT
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S080 Small Arena
*Ogres force prisoners to fight inside a stone ring.*

- **Tileset / ground:** Lordaeron Fall / `Frok`
- **Creeps:** Center `nogl`, flanks `nogr`, `nogr`
- **Doodads/Destructables:** `LTw0`, `LOcg`, `LOwp`, `LObz`
- **Layout type:** `ring`
- **Layout:** Center: nogl (back to LTw0); flanks left/right: nogr, nogr; layout=ring: props placed in a closed circular ring around the focal centre (LTw0, LOcg, LOwp, LObz) — allowed only for ritual, small_camp, festival or arena scenes (guard_placement/camp_formation).
- **Variations:** Centaurs · Gnolls · Cage empty
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S081 Swamp Witch
*Murgul shamans summon in the Felwood swamp.*

- **Tileset / ground:** Felwood / `Cpos`
- **Creeps:** Center `nmsc`, flanks `nmbg`, `nmcf`
- **Doodads/Destructables:** `CPct`, `CPms`, `AOnt`, `CObl`
- **Layout type:** `arc`
- **Layout:** Center: nmsc (back to CTtr); flanks left/right: nmbg, nmcf; layout=arc: props arranged in an open semicircular arc framing the focal spot (CPct, CPms, AOnt, CObl), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Ashenvale · Naga · Trolls
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S082 Pillar Avenue
*A pair of golems flanks a column avenue leading to treasure.*

- **Tileset / ground:** Dalaran Ruins / `Xsqd`
- **Creeps:** Center `nggr`, flanks `ngst`, `ngst`
- **Doodads/Destructables:** `YSco`, `ZOrp`, `DOtp`
- **Layout type:** `rows_grid`
- **Layout:** Center: nggr (back to YScd); flanks left/right: ngst, ngst; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (YSco, ZOrp, DOtp) (guard_placement/camp_formation).
- **Variations:** Statues instead of golems · Revenants · Ruins
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S083 Trapper Camp
*Trollhunters have set traps and skins.*

- **Tileset / ground:** Lordaeron Fall / `Fdro`
- **Creeps:** Center `nftt`, flanks `nftr`, `nftr`
- **Doodads/Destructables:** `LOce`, `LOwp`, `LOhb`, `LObr`
- **Layout type:** `line_along_path`
- **Layout:** Center: nftt (back to FTtw); flanks left/right: nftr, nftr; layout=line_along_path: props aligned in a line along the path, rim or shore (LOce, LOwp, LOhb, LObr), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Ice troll trapper nitt · Dark trolls ndtt · Gnolls
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S084 Poisoned Well
*Rogue mages poison a village well while flies swarm above it.*

- **Tileset / ground:** Lordaeron Summer / `Ldrg`
- **Creeps:** Center `nwzd`, flanks `nwiz`, `nwiz`
- **Doodads/Destructables:** `LSwl`, `LOfl`, `LOca`, `LOtr`
- **Layout type:** `enclosure`
- **Layout:** Center: nwzd (back to LSwl); flanks left/right: nwiz, nwiz; layout=enclosure: props forming a U-shaped 3-sided enclosure (LSwl, LOfl, LOca, LOtr) with the entrance open toward the approach route (guard_placement/camp_formation).
- **Variations:** Plague treant · Ghouls · Fall
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S085 Cliff Lookout
*Bandits have a look with torches on the cliff.*

- **Tileset / ground:** Lordaeron Summer / `Lrok`
- **Creeps:** Center `nass`, flanks `nbrg`, `nbrg`
- **Doodads/Destructables:** `LOtz`, `LOsp`, `LTcr`
- **Layout type:** `line_along_path`
- **Layout:** Center: nass (back to cliff); flanks left/right: nbrg, nbrg; layout=line_along_path: props aligned in a line along the path, rim or shore (LOtz, LOsp, LTcr), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Gnolls · Trolls · Lantern
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S086 Beacon Ruin
*A lantern still burns at an abandoned outpost, ghosts move.*

- **Tileset / ground:** Lordaeron Fall / `Fdrt`
- **Creeps:** Center `ngh2`, flanks `ngh1`, `ngh1`
- **Doodads/Destructables:** `LOlp`, `LTba`, `LOwp`, `LOsc`
- **Layout type:** `against_backdrop`
- **Layout:** Center: ngh2 (back to LTba); flanks left/right: ngh1, ngh1; layout=against_backdrop: props tucked in a shallow band against the LTba backdrop (LOlp, LTba, LOwp, LOsc), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** without light · Bandits · Winter
- **Use:** Ranked + Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S087 Wild Garden
*Furbolgs harvest a feral crop field.*

- **Tileset / ground:** Lordaeron Summer / `Lgrs`
- **Creeps:** Center `nfrs`, flanks `nfrl`, `nfrl`
- **Doodads/Destructables:** `LPwh`, `LPwb`, `LPcr`, `LOhb`
- **Layout type:** `rows_grid`
- **Layout:** Center: nfrs (back to fence edge); flanks left/right: nfrl, nfrl; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (LPwh, LPwb, LPcr, LOhb) (guard_placement/camp_formation).
- **Variations:** Pigs npig · Gnolls · Fall
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S088 Rock Throne
*A giant ogre sits on Hellscream's old throne in the wasteland.*

- **Tileset / ground:** Barrens / `Bflr`
- **Creeps:** Center `nogl`, flanks `nogm`, `nogm`
- **Doodads/Destructables:** `BOth`, `BObo`, `LOss`
- **Layout type:** `arc`
- **Layout:** Center: nogl (back to BRrp); flanks left/right: nogm, nogm; layout=arc: props arranged in an open semicircular arc framing the focal spot (BOth, BObo, LOss), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Centaur Khan · Quillboar · without throne
- **Use:** Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S089 Crystal Lake
*Water elements from a crystal lake in the ruins.*

- **Tileset / ground:** Dalaran Ruins / `Xwmb`
- **Creeps:** Center `nsel`, flanks `nsel`, `nsel`
- **Doodads/Destructables:** `ZOrc`, `ZPlp`, `ZWsw`
- **Layout type:** `against_backdrop`
- **Layout:** Center: nsel (back to water edge); flanks left/right: nsel, nsel; layout=against_backdrop: props tucked in a shallow band against the water edge backdrop (ZOrc, ZPlp, ZWsw), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Revenants · Naga · Ice
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S090 Bee Grove
*Wild animals and furbolgs around a hollow tree with honey.*

- **Tileset / ground:** Ashenvale / `Agrs`
- **Creeps:** Center `nfrg`, flanks `nfrb`, `nfrb`
- **Doodads/Destructables:** `AOhs`, `APbs`, `AObd`
- **Layout type:** `pile`
- **Layout:** Center: nfrg (back to ATtr); flanks left/right: nfrb, nfrb; layout=pile: props heaped into one tight compact pile (AOhs, APbs, AObd) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Bears · Wildkin · Summer
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S091 Cave Troll Shelter
*Dark trolls shelter under a cliff overhang beside a hearth.*

- **Tileset / ground:** Lordaeron Fall / `Frok`
- **Creeps:** Center `ndtw`, flanks `ndtr`, `ndtp`
- **Doodads/Destructables:** `LCc0`, `NOft`, `LOrb`, `LObz`
- **Layout type:** `against_backdrop`
- **Layout:** Center: ndtw (back to cliff); flanks left/right: ndtr, ndtp; layout=against_backdrop: props tucked in a shallow band against the cliff backdrop (LCc0, NOft, LOrb, LObz), open side toward the approach route (guard_placement/camp_formation).
- **Variations:** Forest trolls · Northrend · without fire
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S092 Steppe Pack
*Steppe wolves feed around a fallen kodo carcass.*

- **Tileset / ground:** Barrens / `Bdrt`
- **Creeps:** Center `nwld`, flanks `nwlt`, `nwlt`
- **Doodads/Destructables:** `BObo`, `LOrb`, `LOfl`
- **Layout type:** `pile`
- **Layout:** Center: nwld (back to BRrk); flanks left/right: nwlt, nwlt; layout=pile: props heaped into one tight compact pile (BObo, LOrb, LOfl) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Hyena note · Winter · Vultures
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S093 Arachnathid Rock
*Arachnathids burrow out of crystal-studded rocks.*

- **Tileset / ground:** Northrend / `Nrck`
- **Creeps:** Center `nanc`, flanks `nanb`, `nanb`
- **Doodads/Destructables:** `NRwr`, `IRcy`, `NObo`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nanc (back to NRrk); flanks left/right: nanb, nanb; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (NRwr, IRcy, NObo) (guard_placement/camp_formation).
- **Variations:** Nerubians · Spiders · Barrens
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S094 Abandoned Market
*A disintegrated marketplace, rats and bandits are fighting over remains.*

- **Tileset / ground:** Dalaran Ruins / `Xsqd`
- **Creeps:** Center `nbld`, flanks `nban`, `nbrg`
- **Doodads/Destructables:** `YOm1`, `YOm4`, `YOec`, `LTcr`
- **Layout type:** `rows_grid`
- **Layout:** Center: nbld (back to YSr0); flanks left/right: nban, nbrg; layout=rows_grid: props arranged in ordered parallel rows / symmetric grid with uniform facing (YOm1, YOm4, YOec, LTcr) (guard_placement/camp_formation).
- **Variations:** only with item offer · Gnolls · Fall
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S095 Border Wall
*Golems guard a stretch of broken city wall.*

- **Tileset / ground:** Dalaran Ruins / `Xdtr`
- **Creeps:** Center `nggr`, flanks `ngst`, `ngst`
- **Doodads/Destructables:** `LTw0`, `ZTw0`, `ZSab`, `ZRbs`
- **Layout type:** `line_along_path`
- **Layout:** Center: nggr (back to ZTw0); flanks left/right: ngst, ngst; layout=line_along_path: props aligned in a line along the path, rim or shore (LTw0, ZTw0, ZSab, ZRbs), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Lordaeron stone wall · Revenants · Ruined gate
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S096 Plague Carts
*A cart full of corpses with zombies stumbling around it.*

- **Tileset / ground:** Lordaeron Fall / `Fdrt`
- **Creeps:** Center `nzom`, flanks `nzom`, `nzom`
- **Doodads/Destructables:** `LOrc`, `LOxx`, `LOfl`, `LOsc`
- **Layout type:** `line_along_path`
- **Layout:** Center: nzom (back to LTba); flanks left/right: nzom, nzom; layout=line_along_path: props aligned in a line along the path, rim or shore (LOrc, LOxx, LOfl, LOsc), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Ghouls · Cultists · Summer
- **Use:** Campaign
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S097 Druid Stone
*A Moonkin meditates on a rocky arch above a pond.*

- **Tileset / ground:** Ashenvale / `Agrs`
- **Creeps:** Center `nowk`, flanks `nowb`, `nowe`
- **Doodads/Destructables:** `ASr1`, `AWfl`, `AWlp`, `APct`
- **Layout type:** `arc`
- **Layout:** Center: nowk (back to ASr1); flanks left/right: nowb, nowe; layout=arc: props arranged in an open semicircular arc framing the focal spot (ASr1, AWfl, AWlp, APct), open front facing the approach route (guard_placement/camp_formation).
- **Variations:** Felwood · Furbolgs · without pond
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S098 Ice Giant Grave
*A fallen ice giant lies next to ice claws, Wendigos looting.*

- **Tileset / ground:** Northrend / `Nsnr`
- **Creeps:** Center `nwna`, flanks `nwen`, `nwns`
- **Doodads/Destructables:** `NRic`, `NObo`, `IRrk`, `NOtb`
- **Layout type:** `pile`
- **Layout:** Center: nwna (back to IRgc); flanks left/right: nwen, nwns; layout=pile: props heaped into one tight compact pile (NRic, NObo, IRrk, NOtb) beside the focal spot (guard_placement/camp_formation).
- **Variations:** Magnataur · Trolls · Igloo
- **Use:** Ranked + Campaign
- **Rule:** Ranked: Graves only on dug-up ground (Ndrd patch) at the edge of the forest, cliff or map, never on grass (edge_props).
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S099 Cloud Watch
*Harpies roost along a plateau edge lined with torn banners.*

- **Tileset / ground:** Lordaeron Summer / `Lrok`
- **Creeps:** Center `nhrw`, flanks `nhar`, `nhar`
- **Doodads/Destructables:** `LOh1`, `LOrb`, `LRrk`
- **Layout type:** `line_along_path`
- **Layout:** Center: nhrw (back to cliff); flanks left/right: nhar, nhar; layout=line_along_path: props aligned in a line along the path, rim or shore (LOh1, LOrb, LRrk), open side to the approach route free (guard_placement/camp_formation).
- **Variations:** Barrens · Ashenvale · without banner
- **Use:** Ranked + Campaign
- **Rule:** Bones only directly at the camp or cemetery (contextual_props/edge_props).
- **Rule:** Artificial props only at the edge/camp, not free in the field (edge_props).
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).

## S100 Sulphur Spring
*Salamanders and revenants haunt a steaming sulphur geyser.*

- **Tileset / ground:** Barrens / `Bdsd`
- **Creeps:** Center `nslv`, flanks `nslh`, `nslh`
- **Doodads/Destructables:** `BRgs`, `BRfs`, `BRrk`
- **Layout type:** `scattered_cluster`
- **Layout:** Center: nslv (back to BRrs); flanks left/right: nslh, nslh; layout=scattered_cluster: props scattered organically with irregular spacing and varied angles (BRgs, BRfs, BRrk) (guard_placement/camp_formation).
- **Variations:** Northrend IWbg · Felwood · Lava
- **Use:** Ranked + Campaign
- **Rule:** Ranked: blocking doodads mirror-symmetric in the occupied cells, may use other ids per side (symmetric_blockers); nothing blocking on mine/wood path (natural_choke).
