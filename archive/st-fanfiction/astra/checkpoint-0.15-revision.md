# ASTRA: checkpoint 0.15 instructions (owner testing findings)

*Nov 25, 2026. From the owner's hands-on test of v0.14. Read with `sta-cartography-classification-brief.md`, `ASTRA-0.14-addendum.md` and the generator package. The issues below come before any new gameplay features.*

---

## 1. What testing found

1. **There's no real database behind the map.** Catalogued systems aren't linked to their information, stars or planets.
2. **Selecting a system shows only the star.** No planets, moons, belts, stations or phenomena appear.
3. **Undocumented systems should be generated** by the roll tables and randomization, and they aren't.
4. **The era maps are good references but too thin.** They need Stellaris-level detail per system and per region.
5. **The 10,000-system galaxy should be laid out on the 24th–25th-century (TNG-era) map.** That map is the base overlay and layout, extended to the whole galaxy, with all 10,000 systems placed across that full extent.

## 2. Database architecture (build this first)

**One catalogue, layered. Every record carries a source tag (brief §7).**

```
Galaxy
 └ Region / Quadrant → Starfleet sector address (brief §1)
    └ System  {id, names[], position{projected, physical?}, era ownership[], source}
       ├ Stars[]       {label e.g. K1V, type, luminosity, source}
       ├ Bodies[]      {name?, class letter, zone, orbit {a_AU, e, i, period}, moons[], mass, radius, gravity,
       │                biomes[], population/settlement by era, source}
       ├ Belts[], Stations[], Phenomena[] (with STA class + affected systems)
       └ Notes / survey log / contacts history
```

**Three record states:**

| State | What it means | How it's filled |
|---|---|---|
| **Documented** | On-screen canon, STA books or licensed material gives facts | Entered with citations (Memory Alpha first, then STA, then Memory Beta) |
| **Partly documented** | Some facts are known (e.g., Vulcan's star and Vulcan itself) | Known facts stay. **Empty slots are generated** around them |
| **Undocumented** | Nothing known (most of the 10,000) | **Generated** on first view |

**Generation must be deterministic:**
- Use the generator package's `systemFor(id, known)`.
- The same system id always gives the same system, so it's identical after every reload without being stored.
- The GM can **Lock** (save it as campaign data), **Edit**, or **Regenerate with a new seed**.
- Locked and edited results become `campaign:` records. They are never canon.

**Seed the documented layer from:**
- the ~250 STA chart records already in the app
- the STA Quadrant map checklist (addendum §C3)
- the canon worlds in Memory Alpha's lists of star systems and planets, with their known bodies:
  - Sol complete, with planets, Luna and the belts
  - Vulcan with T'Khut
  - Qo'noS with Praxis
  - Romulus and Remus
  - Bajor and its moons
  - Cardassia, Risa and Talos IV
  - Andoria as a moon (brief §3)
- STA book examples (Expl pp.40–46 give named Sol examples: Io, Pluto, Mars).

**Report coverage:** documented, partly documented and generated counts, plus the number of bodies per state.

## 3. System view must show the bodies

**Selecting any system opens the system view with all its bodies**, animated per addendum §A: Kepler orbits, moons, belts, phenomena, binary stars.

**Each body shows:**
- class letter and name
- zone, mass, radius and gravity
- moons
- biomes
- settlement by era
- a source tag on every field

**Hover and inspect panels work at the galaxy, sector and system levels.**

**Acceptance tests:**
1. **Select Sol:** 8 planets, Luna, the main belt and the Kuiper belt, with correct periods (addendum §A1). No generated bodies, since Sol is complete.
2. **Select Vulcan:** Vulcan (Class-M, canon) and T'Khut, plus any generated companions, each tagged.
3. **Select a synthetic system:** its generated bodies appear, and the same bodies appear after a page reload.
4. **Lock it, edit one planet, reload:** the edit persists.

## 4. The 10,000-system galaxy on the 24th-century map

1. **The base map is the 24th–25th-century STA Quadrant map** (TNG era; it shows markers through 2371).
2. **Register it to galactic coordinates:**
   - Fix Sol, plus at least 6 real-star anchors (brief §3, and the 7 physical anchors already in the app).
   - Fit the scale and rotation by least squares.
   - Report the residual error per anchor.
3. **Extend the layout to the whole galaxy.** The map's region keeps its documented positions. Outside it, the 10,000 systems spread across the full barred-spiral disc, weighted by STA density (Expl p.28): arms vs between arms, thin vs thick disc, bulge.
   - **The 10,000 stay as one catalogue.** Systems inside the map region are matched to map labels where they line up. Unmatched ones stay synthetic.
4. **Era overlays** (2259 chart, 2254 campaign, 24th-century map) **change borders, names, ownership and historical markers by year.** They never move stars.

## 5. Stellaris-level detail

**Zoom levels:** galaxy → quadrant → sector grid (Starfleet addresses) → sector → system → body.

**What shows at each level:**
- **Galaxy:** arms, bulge, the galactic barrier and the Great Barrier, territory shading by era, major powers' capitals, named regions (Expanse, Badlands, Neutral Zone).
- **Sector:** the grid, every system as a star dot coloured by spectral class, system names when zoomed in, territory, starbases, colonies, notable phenomena, and the network layers (lanes, corridors, conduits).
- **System tooltip** (Stellaris-style summary):
  - star class
  - planet count, and how many are habitable (Class-M, -L, -K, -O, -P)
  - owner by era
  - starbase or outpost
  - phenomena with their STA class
  - survey status: unsurveyed, surveyed or documented
  - source
- **Survey state:**
  - Unsurveyed systems show only the star until a survey (an STA Sensors task, or GM reveal) uncovers the bodies.
  - The fog of war is per campaign.
- **Labels change by zoom,** with collision avoidance.

## 6. Every outstanding item needs a plan and an acceptance test

Report each one as **Done (with test), In progress (with % and next step), or Blocked (with reason and what's needed from the owner).** None may be dropped.

| # | Outstanding item | Acceptance test |
|---|---|---|
| 1 | **Verified locations for Armens and Sheliak space** | Placement cited from Memory Alpha (start: TNG "The Ensigns of Command," Tau Cygna V and the Treaty of Armens). Any candidate real star logged as unverified. Sheliak border marked provisional until sourced. |
| 2 | **Independent 2254 political boundary geometry** | Its own polygons for Federation, Klingon, Romulan (Neutral Zone from 2160), Tholian and others. Each vertex cites its source or is tagged GM-defined. It no longer uses the 2259 chart as a proxy. |
| 3 | **Absolute STA sector address calibration** | Sol = Sector 001, which is canon. A second canon sector number placed and checked; Memory Alpha has several. The quadrant and subquadrant boundaries drawn as the brief §1 describes. Every system gets a computed address. |
| 4 | **Bulk HYG/Gaia and Stellaris mod acquisition** | **Owner action needed:** the app can't download, so list exactly which files you need. I will provide HYG (CSV) and the STNH/STNC mod files after checking their licenses. Import scripts and tests are ready before the files arrive. Mods go in their own removable layer. |
| 5 | **Complete historical stellar registration** | Every map-labeled system has a physical position (if it's a real star) or a projected one, plus a registration residual. A report lists systems that can't be registered. |
| 6 | **Persistent GPS breadcrumb histories** | Past positions are stored per vessel. Each trail survives a reload, can be replayed by campaign date, and has a retention setting. |
| 7 | **Cross-year fleet continuity and mid-voyage redirection** | A vessel keeps its record across years and eras. A redirect mid-voyage rewrites the remaining legs from the current position. Network closure while underway triggers a reroute prompt. |
| 8 | **Automatic hazard avoidance** | The route planner checks legs against phenomenon volumes and offers an avoid route showing the added time against the STA modifiers saved. Complication range is capped at 5 (Core p.258). |
| 9 | **System-local moving-object symbol upgrade** | Ships, shuttles, probes and contacts inside a system view use the same icon standard as the galaxy map: heading, status ring, label, trail. |
| 10 | **Relay network routing** | Messages route over relay buoys (Core p.78). Delay is computed per hop at a GM-defined speed. Gaps in coverage are shown. A route test between two ships passes. |
| 11 | **Native GPU verification** | **Owner action:** I'll open the app on a GPU machine and report back. Provide a one-page diagnostic screen showing the renderer in use, frame rate and WebGL capabilities. Three.js may be bundled if you want; I can supply the file. |
| 12 | **Foundry VTT synchronization** | Export and import of world state (ships, contacts, systems, hazards) as a Foundry-readable JSON or module, aimed at the STA 2e Foundry system. **Owner action:** I'll test it in my Foundry install. |

## 7. Order of work for 0.15

1. Database architecture (§2) and the system view with bodies (§3), with their acceptance tests.
2. The galaxy laid out on the 24th-century map (§4).
3. Outstanding items 1, 3, 5 and 2, in that order (geography).
4. Stellaris-level detail (§5).
5. Generator integration (package `systemFor`, `mission`, `anomaly`, `contact`).
6. Remaining outstanding items 6–12.

**Report against this list in your owner review, with test evidence.**
