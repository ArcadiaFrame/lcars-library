# ASTRA: checkpoint 0.14 instructions (addendum)

*Owner's additions to the 0.13 review, compiled Nov 25, 2026. Read together with `sta-cartography-classification-brief.md`. Page numbers are printed pages; the PDF page is printed + 4 for Core and the Exploration Guide.*

---

## A. Verify the live system animations

Make every check below an automated test where it can be one, and report the results in the validation file.

### A1. Orbits

- **Use Kepler's third law** for every orbit: P² = a³ ÷ M, with P in years, a in AU and M in solar masses. Never use a fixed animation speed per planet.
- **Sol test values (sidereal periods):**

| Body | Period |
|---|---|
| Mercury | 87.97 d |
| Venus | 224.70 d |
| Earth | 365.256 d |
| Mars | 686.98 d |
| Jupiter | 11.862 yr |
| Saturn | 29.457 yr |
| Uranus | 84.02 yr |
| Neptune | 164.8 yr |
| Luna around Earth | 27.32 d |

- **Positions by date:**
  - Sol's planets should match real ephemerides at a given date (e.g., J2000 mean longitudes) to within a few degrees.
  - Every other system uses its stored orbital elements, or STA-generated elements tagged as generated.
- **Direction and plane:**
  - All planets in a system orbit in the same direction unless a record says otherwise.
  - Inclination and eccentricity come from the record, not a default.
- **Time controls:**
  - pause, 1×, and accelerated campaign time
  - changing speed must not make bodies jump
  - animation must not depend on frame rate
- **Moons** orbit their planet, and the planet orbits the star.
- **Binary and multiple stars** orbit their common center of mass. Wide binaries (about 20+ AU) can each carry their own planets (Expl pp.34–35).

### A2. Stars

- **Colour by spectral type** and **size by luminosity class**, with a toggle between true scale and readable schematic scale.
- **No luminosity class** for white dwarfs and brown dwarfs.
- Variable and T-Tauri stars flicker. Flare stars show flare events when a stellar-flare phenomenon is active.

### A3. Planets, belts and debris

- **Planets:**
  - Each planet renders by its STA class letter (brief §4). Example: Class-J banded gas giant, Class-M with clouds and oceans, Class-Y dark and stormy.
  - Each shows its class, mass, radius and source tag on selection.
- **Asteroid belts and debris fields** render as particle rings at their recorded AU band. Sol test: main belt about 2.2–3.2 AU, Kuiper belt about 30–50 AU.
- **Rings and comets** are separate object types. Comets follow eccentric orbits.

### A4. Phenomena

- **Each phenomenon has** an extent (radius or volume), a class or type, the affected ship systems (brief §5), and a motion model.
- **Motion tests:**
  - A **radiation storm front moves at light speed**: 1 ly per year of campaign time (Expl p.26). It's 1 light-day to several light-weeks thick.
  - **Ion storms** trail behind radiation fronts and drift.
  - **Pulsar beams** sweep.
  - **Nebulae** are static volumes unless a record gives motion.
  - **Space-dwelling life** follows a recorded or GM-set trajectory, with a sighting history.
- **Ships entering a phenomenon** get its STA modifiers shown in the course analysis and the system view.

## B. Sensor contacts and enemy detections (new feature)

The GM needs to drop contacts in at any time, on the galactic map or inside a system.

**Contact record fields:**
- **Position:** galactic or system-local, with an optional heading and speed.
- **Type:** vessel, station, signal, energy signature, life signs, debris, unknown.
- **Identification state:** unknown → probable → identified (e.g., "Klingon D7, House unknown").
- **Faction / allegiance:** unknown, friendly, neutral or hostile. Colour and icon follow the fleet icon set.
- **Detection:**
  - who detected it, and when (campaign time)
  - by what (long-range sensors, short-range, visual, comm intercept)
  - confidence
- **Visibility:**
  - **GM-only** (fog of war): only you see it.
  - **Crew-known:** it shows on the crew's display.
  - Reveal it with one click.
- **STA link:**
  - Identifying a contact is a Sensors task (Science or Conn plus Sensors).
  - Store the Difficulty and the result.
  - Ranges use STA's starship zones and sensor distances (Core pp.295–297).
  - Phenomena modifiers apply (brief §5).
- **Lifecycle:** active, lost contact, resolved, destroyed, with a history log. Nothing is deleted.
- **Timeline:** contacts belong to a campaign timeline branch, as voyages do.
- **Foundry export:** a contact can be sent to Foundry as a token or scene note when the adapter exists.

**Tools:**
- a "drop contact" button
- right-click on the map or system view → add contact here
- quick templates (Klingon raider, Orion trader, unknown signal, distress beacon)
- a contacts list with filters by state and faction

## C. Geography accuracy

### C1. Source priority (highest first)

1. **On-screen canon.** Use Memory Alpha as the index: cite the article and the episode it quotes.
2. **STA maps:** the STA Quadrant map (Modiphius) and the Exploration Guide poster maps.
3. **STA text** (book and page), e.g., Exploration Guide pp.32–34 for which real star a world orbits.
4. **Licensed material:** use Memory Beta as the index (novels, *Star Charts*, games). Cite the article and its source work.
5. **Mod datasets** (STNH, STNC), in their own removable layer.
6. **Campaign or GM-defined.**

### C2. Rules

- Every system record carries:
  - its name or names
  - its real-star identifier, if any
  - its position, with a source tag
  - a **conflict log** when sources disagree, for example a real star's catalogue distance against a canon statement against the map's projected position
- **Real stars get real 3D coordinates** from HYG or Gaia. Canon or map assignments decide which star a world belongs to, not where that star is.
- **Projected map positions are kept** as "STA chart (projected)," even when a real-coordinate position also exists.

### C3. Checklist: worlds the STA Quadrant map ties to real stars

*Read from the map by OCR and cleaned up by hand. Verify each against the map before importing. "?" marks a name or star I couldn't read cleanly.*

| World or system | Star on the map |
|---|---|
| Vulcan | 40 Eridani |
| Tellar | 61 Cygni |
| Andoria | Procyon (Alpha Canis Minoris) |
| Terra Nova | Eta Cassiopeiae |
| Axanar | Epsilon Eridani |
| Babel | Wolf 424 |
| Risa | Epsilon Ceti |
| Kaferia | Tau Ceti |
| Alpha Centauri | Proxima |
| Coridan | Chi-1 Orionis |
| Benzar | Delta Pavonis |
| Deneva | Kappa Fornacis |
| Barolia | Wazn (Beta Columbae) |
| Borka | Beta Hydri |
| Caldos | Beta Octantis |
| Cebalrai | Beta Ophiuchi |
| Cheron | Omicron Gruis (a second "Cheron" label reads 83 Leonis; check) |
| Dopteria | Kappa Coronae Borealis |
| Edasich | Iota Draconis |
| Fellebia | 94 Aquarii |
| Garadius | Delta Muscae |
| Gemma | Alpha Coronae Borealis |
| Gorath | Theta Hydrae |
| Loracus | 61 Ursae Majoris |
| Heze | Zeta Virginis |
| Inferna | Zeta Herculis |
| Kantare | 37 Geminorum |
| K'Mormia | Psi Tauri |
| Maluria | Epsilon Fornacis |
| Menkent | Theta Centauri |
| Niburon | Mu Ceti |
| Norkan | Pi Hydrae |
| No'Mat | Omicron Leonis |
| Ophicus | 36 Ophiuchi |
| Orion | Pi-3 Orionis |
| Pyrellia | Psi Aurigae |
| Brestant | Delta Leporis |
| Ugus | Gamma Equulei |
| Unukalhai | Alpha Serpentis |
| Xarantine | Zeta Leporis |
| Zaran | Mu Capricorni |
| Zibal | Zeta Eridani |
| Celes | Tau Hydrae |
| Pollux | Beta Geminorum |
| Merak | Beta Ursae Majoris |
| Bajor | labeled "Prophet's Landing (Bajor)" |
| Elas and Troyius | labeled "Tellun (Elas, Troyius)" |
| Named real stars also on the map | Achernar, Aldebaran, Altair, Arcturus, Regulus, Sirius, Alrescha, Deneb Kaitos, Rasalas (Mu Leonis), Wolf 359, Sigma Draconis |
| Unsure readings (check) | Kaleb (Chi Eridani?), Talzirr (Xi Geminorum?), Neethia (Xi Pegasi?), Eenos (Rho Geminorum?), Kon (39 Tauri?), Ingel (Al Nair / Alpha Gruis?) |

**Other labels to import as places, without a star assignment unless sourced:**
- **Powers and their worlds:** Qo'noS, Khitomer, Rura Penthe, Romulus, Cardassia.
- **Science and archive sites:** the Talos Star Group, Memory Alpha (the archive planet), the Suliban Helix, the Shackleton Expanse.
- **Starbases, Deep Space stations and outposts:** as labeled on the map.
- **Historical markers:**
  - USS Stargazer lost (2355)
  - USS Odin lost (2357)
  - USS Pegasus lost (2358)
  - USS Voyager lost (2371)
  - site of the Enterprise incident (2268)
  - These are events tied to a date. Hide them before their year.

### C4. Coverage target for 0.14

- **Alpha and Beta Quadrant core worlds:**
  - Federation founders and members.
  - Klingon, Romulan, Cardassian, Tholian, Gorn, Orion, Ferengi, Breen, Tzenkethi and Sheliak space.
- **Everything in the C3 checklist.**
- **The campaign layer:** brief §8.
- **Report each record's source tag, and how many records each source contributed.**
