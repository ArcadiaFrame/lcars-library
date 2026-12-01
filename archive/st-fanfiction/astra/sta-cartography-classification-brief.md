# ASTRA: STA cartography and classification brief

*For ASTRA, checkpoint 0.6 review: approved with recommended changes. Compiled Nov 25, 2026 from the owner's STA library. Everything below is summarized in my own words, with page references. Page numbers are **printed** pages; the PDF page is printed + 4 (Core, Exploration Guide) or printed + 6 (Captain's Log).*

**Sources:**
- **Expl:** STA 2e Exploration Guide.
- **Core:** STA 2e Core Rulebook.
- **CL:** Captain's Log Solo RPG v1.41.
- **Poster:** Exploration Guide poster maps (the 2259 chart).

**Use this as the record schema.** Where STA gives a category, use STA's name for it. Where STA gives a range, keep the range. Where STA is silent, mark the field "unknown" or "GM-defined."

---

## 1. Starfleet's cartographic filing system (Expl p.29)

This is the address format every system record should carry, from largest unit to smallest:

| Level | Definition (summarized) |
|---|---|
| **Quadrant** | Quarter of the Galaxy. Going **spinward from Sol**: Alpha, Gamma, Delta, Beta. |
| **Subquadrant** | A **10° slice** of the Milky Way, labeled from Sol **1–9, then A–Z, then 0**, going spinward. |
| **Sector zone** | A **5,000 ly-wide ring** around the core. The core is zone 0, and the number rises by 1 every 5,000 ly outward. |
| **Sector grid** | The intersection of a subquadrant and a sector zone. |
| **Sector quad** | Each sector grid holds 100 sector quads, **5 wide × 5 deep × 4 high**. |
| **Sector block** | Each sector quad holds 990 blocks, each about **100 × 100 × 80 ly**. Each block holds 100 sectors. |
| **Sector** | About **20 × 20 × 20 ly**. Dimensions change toward the core or rim, like latitude lines on a globe. |

**Naming:**
- Sectors also carry descriptive names: after a well-known star, the first explorers, or a resident species. Examples: Mutara, Archanis, Sector Z-6.
- Store both the descriptive name and the alphanumeric address.

**Placing systems inside a sector (Expl p.29):**
- Each notable system gets x, y and z coordinates of **1–20 ly** inside its sector's box. Duplicates are rerolled.
- This is how STA itself handles unknown elevation: it's generated, not observed. Tag it "GM-defined (STA method)."

**Implementation notes:**
- **Store the hierarchy as labels plus a local position, and don't compute volumes from it.** The book's counts don't fully reconcile at the sector-quad level.
- **Anchor the first subquadrant boundary at Sol** and run the labels spinward.

## 2. Galactic structure and density (Expl pp.27–29)

**Disc thickness:**
- Thin disc: about **1,000 ly** thick.
- Thick disc: about **8,500 ly** thick.
- Stellar density falls off quickly outside the thin disc.

**Density by region:**
- Between the arms: **10–15 % lower** than in the arms.
- Arm cores: **10–15 % higher**, and higher still in nebulae, globular clusters and the galactic core.

**Notable-system modifiers by region (Expl p.28):**

| Region | Modifier |
|---|---|
| Moderate region (Federation core worlds) | 0 |
| Core of an arm | +1 |
| Loose stellar association | −3 to +2 |
| Stellar nursery | 0 to +4 |
| Between the arms | −1 |
| Relatively empty space | −2 |
| Outside the plane, or near the core | −3 to −10 |

**Stars per sector:**
- A normal sector has about **32 stars**.
- Adjust by the modifier × 3.
- Near the core and in dense clusters, total stars go up while notable systems go down: planets are stripped away, and complex life is rarer.

**Reference points:**
- Sol sits in the **Orion Spur**.
- The Scorpius–Centaurus association is about **350 ly coreward**.
- The Coalsack is used as an example region, about 590 ly coreward and antispinward (Expl p.29).

**Morphology:** barred spiral, as you proposed, rendered as an inclined disc. Use the density modifiers above to weight the synthetic population: arm versus inter-arm, thin versus thick disc, bulge.

## 3. Stellar classification (Expl pp.32–35; Core p.73)

**Record fields:**
- spectral type
- subdivision, 0–9 (0 most massive, 9 least)
- luminosity class
- multiplicity
- special type
- star traits

These should all be independent fields.

**Spectral types (relative frequency in STA's generator, Expl p.32):**

| Type | Weight |
|---|---|
| M | about 60 % |
| K | about 20 % |
| G | about 10 % |
| F | about 5 % |
| Special | about 5 % |

**Special types (Expl p.33):**
- A, B and O stars.
- **Brown dwarfs, types L, Y and T** (no luminosity class).
- **White dwarfs** (no subdivision, no luminosity class).
- **T-Tauri** variables (young; they do take a spectral type).
- Systems dominated by a notable spatial phenomenon (see section 5).

**Luminosity classes (Expl p.34):**

| Class | Meaning | Weight |
|---|---|---|
| VI | Subdwarf, low metallicity | about 10 % |
| V | Main sequence | about 70 % |
| IV | Subgiant | about 10 % |
| III | Giant | about 5 % |
| II, Ib, Ia | Bright giants and supergiants | about 5 % |

- Classes I, II, Ib or Ia combined with F, A, B or O should be exceedingly rare.
- Carbon stars never take II, Ib or Ia.

**Multiplicity (Expl pp.34–35):**

| Stars | Weight |
|---|---|
| 1 | about 30 % |
| 2 | about 55 % |
| 3 | about 10 % |
| 4 or more | about 5 % |

- Companions must be less massive than the primary.
- Wide binaries (about 20+ AU) can each have their own planets. Close binaries share one system.

**Star traits (Expl p.35):** stars carry STA traits the same way characters do. Examples: Yellow Main-Sequence, Low Stellar Activity, Powerful Stellar Wind, Reaching Old Age.

**Canon and STA star anchors.** Use these for calibration, with real 3D coordinates from HYG/Gaia:

| System | Star (per STA) | Note |
|---|---|---|
| Sol | G2V | Reference |
| Vulcan | **40 Eridani A**, Type-K | Expl p.33 |
| Tellar Prime | **61 Cygni**, Type-K | Expl pp.32–33; CL p.294 |
| Andoria | **Procyon**, Type-F, verging on subgiant (IV) | Expl pp.33–34. In *Enterprise*, Andoria is an ice moon of a gas giant, so model it as a moon in the Procyon system. |
| Terra Nova | **Eta Cassiopeiae**, Type-G | Expl p.33 |
| Rigel colonies | **Rigel**, Type-B supergiant | Expl p.33 |
| Nearby references | Proxima Centauri M5V; Kapteyn's Star M1VI; Zeta Ophiuchi (O, 366 ly); Alpha Comae Berenices (F, 58 ly) | Expl pp.33–34 |
| Multiples | Mizar (4 stars), Mintaka (5), Castor (6), QZ Carinae (9) | Expl p.35 |

## 4. Planetary classification (Expl pp.40–46; Core pp.65–69)

**Record fields:**
- class letter
- orbital zone: inner, habitable or outer
- orbital position
- mass and radius
- number of moons, and number of major moons
- biome(s)
- traits

**Class letters (summarized):**

| Class | STA meaning (summarized) | Usual zone |
|---|---|---|
| A | Geothermal: thin or no atmosphere, molten areas, no tectonics | Inner |
| B | Geomorteus: violently volcanic, rich but hard-to-reach minerals (Io-like) | Inner |
| C | Geoinactive: once active, now frozen or thin inert atmosphere (Pluto-like) | Outer |
| D | Barren: airless rock or rock-ice. Asteroids and moons; good for mining and bases | Any |
| E, F, G | "Primordial" habitable-zone worlds, from molten (E) to forming continents (F) to Archean-Earth with first life (G) | Habitable |
| H | Desert: very little water, but a magnetic field and atmosphere; hardy life | Habitable (edges) |
| I | Hot gas giant ("hot Jupiter"), exotic atmospheric chemistry | Inner |
| J | Gas giant, cooler and more varied the farther out; may host habitable moons | Habitable and outer |
| K | Adaptable: Mars-like, thin atmosphere, terraformable with upkeep | Habitable |
| L | Marginal: oxygen from plant life, but breathing gear needed | Habitable |
| M | Terrestrial / Minshara: water at its triple point, complex biomes, humanoid-comfortable gravity. Originally defined on Vulcan's conditions. Subtype: tidally locked M (around red dwarfs, or moons of gas giants) | Habitable |
| N | Reducing: Venus-like, crushing CO₂ atmosphere | Habitable or just inside |
| O | Pelagic / ocean, 80 %+ water | Habitable |
| P | Glaciated: ice over liquid water | Habitable and outer |
| Oe, Pe | "Eyeball" tidally locked ocean or ice worlds | Habitable |
| Os, Ps | Super-Earths, 2–5 Earth masses, deep ocean or ice, not terraformable | Habitable |
| Q | Highly elliptical orbit through the habitable zone; seasonal life; may be ejected | Variable |
| R | Rogue: between stars, life only near geothermal vents | Interstellar |
| S, T | Super-Jovians near brown-dwarf mass, helium-rich. S orbits inside the habitable zone (like I); T at and beyond it (like J) | S inner; T habitable and outer |
| Y | Demon: extreme weather, high gravity, transuranic crust, radioactive. Usually around young hot stars | Any |

**How the generator places worlds (Expl pp.44–45):**
- The primary world's orbital slot is set first. Worlds inside it are drawn from the inner pool; worlds outside it from the outer pool.
- **Inner pool:** A or Y, B, N, I, D or asteroid belt, H, and occasionally L, K or M.
- **Primary-world pool:** J, L or E, **M**, K, O or P.
- **Outer pool:** L, C, J, D or asteroid belt, T, P.

**Number of planets (Expl p.37):**
- Ranges from 1 to 11. Every notable system has at least one world.
- **By star type:** M −3, K −2, F +1, A, B and O +2.
- **By luminosity:** giants −3, bright giants and supergiants −5.
- **Special stars:** brown dwarf −1, T-Tauri or white dwarf −5.
- **Multiples:** binary member −3; −1 for each star past two.

**Moons (Expl p.45):**
- Non-Jovian worlds usually have 1–5 moons. Subtract 1 in the inner zone, and 1 more around M stars.
- **Jovians** have dozens of minor moons plus about 1–5 major moons.
- A habitable-zone Jovian's major moon can itself be habitable (Class-K or similar).

**Mass and radius (Expl p.46):**
- **Units:** solid worlds in Earth units, gas giants in Jupiter units, moons in Lunar units.
- **Ranges:** mass about 0.6–1.5, radius about 0.8–1.15 of the relevant unit.
- **Modifiers:**
  - by star: M −0.1, K −0.05, O and B +0.05; a moon of a gas giant −0.10
  - by zone: inner −0.05, outer +0.05
- **Super-Jovians:** mass × (2d20).
- **Surface gravity** ≈ mass ÷ radius², in the same units.

**Biomes (Expl pp.51–142):**
- Cave systems, deserts, forests, jungles, mountains and hills, plains, swamps, cold biomes, water biomes.
- Each comes with terrain, event, organism, mission, advantage, complication and story-hook tables.
- Store biome as a planet property, so a Class-M can be "Forest + Plains + Water."

## 5. Phenomena and their STA ratings (Expl pp.26–27, 36–37; CL p.296; Core pp.72–78)

**STA rates phenomena by class or type, and each step affects specific ship systems.** Store the rating and the affected systems on every phenomenon record.

**Sector-scale phenomena (Expl pp.26–27):**

| Phenomenon | Classes seen | Each class adds +1 Difficulty and +1 complication range to… |
|---|---|---|
| Nebula (diffuse or planetary) | III–V | Sensors, Weapons, Engines |
| Nova | IV–V | Sensors, Structure (Shields) |
| Radiation storm (moving at light speed; 1 light-day to several light-weeks thick) | I–V | Sensors, Structure, transporters |
| Ion storm | IV–V | Sensors. Plus one hazard complication per class (e.g., Bussard collectors, transporters, radiation) |
| Pulsar or black hole | II–IV | Shields, Conn, Engines, Sensors, Structure (in the beam or near the accretion disc) |

**System-scale phenomena (Expl pp.36–37):**

| Phenomenon | Types | Effect per type |
|---|---|---|
| Radiation storm / ion storm | I–IV | Sensors, Structure, transporters (ion storms rage longer) |
| Small nebula (from the star, or a volcanic moon like Io) | I | Sensors, Weapons |
| Stellar flare (Carrington-Event scale) | I–IV | Sensors, Structure, transporters; temporary, one scene |
| Gravity waves | I–III | Conn, Engines; hard orbits, warp field instability, frame-dragging and time dilation |

- **Which phenomena occur depends on the star type** (Expl p.36 table): M and dwarfs favor flares and radiation; F favors ion storms; A and B favor nebulae, gravity waves and heavy storms.
- **Captain's Log** uses a simpler five-option version of the notable-phenomena table, with nebula classes 1–4, ember stars, rogue planets, T-Tauri and neutron stars (CL p.296).
- ⚠ **Mismatch:** CL numbers nebula classes 1–4 (Arabic), and the Exploration Guide uses I–V (Roman). Store a normalized integer, plus the source's own label.

**Transient threats (Core pp.75–76):**
- solar flares and coronal mass ejections
- gamma-ray bursts (short or long; beamed; dangerous at dozens of light-years)
- supernovae (dangerous within about a dozen light-years)

**Continuous threats (Core p.76):** cosmic rays, solar wind (planets without a magnetic field are exposed).

**Spacetime and subspace (Core pp.77–78):**
- Wormholes can be spatial, temporal or both. Tachyon or chronometric surges may herald one.
- Subspace communication runs through relay buoys, and signals fade with distance squared, so a buoy network is a real map layer.

**Stellar life cycle (Core pp.72–73):** nebula → protostar → main sequence → red giant → white dwarf + planetary nebula, or (if massive) supernova → neutron star / black hole. Use it to keep remnants and nebulae consistent with their stars.

## 6. Warp speed by era (CL p.29)

STA's own worked numbers confirm that the scale changes by century:

| Era | Warp 6 | Earth → Proxima (4.24 ly) |
|---|---|---|
| 23rd century | **216 c** (W³) | about **7 days 4 hours** |
| 24th century (scale recalibrated) | **392 c** (W^10/3) | nearly **4 days** |
| 24th century, top end (Intrepid, warp 9.975) | **5,126 c** (asymptotic, not the formula) | a little over **7 hours** |

**Implement:**
- **Pre-recalibration:** v = W³ c.
- **Post-recalibration:** v = W^(10/3) c up to warp 9. Above 9, use a lookup table, because the TNG scale bends toward warp 10 there.
- **Switch year:** the TNG Technical Manual dates the recalibration to 2312. Owner to confirm.
- **GM override per voyage,** since on-screen travel times are inconsistent.
- **Transwarp is a separate mode, not a faster warp factor** (CL p.29). Borg conduits, either generated by a ship or stable, give a much higher effective speed. Keep it a network type, as you already have it.

## 7. Source tags for every record

Use these values: `canon-onscreen` · `licensed` · `STA:<book> p.<n>` · `STA-generated (method p.<n>)` · `mod:<dataset>` · `campaign:<name>` · `GM-defined` · `unknown`.

Show the tag in the LCARS readout. A generated star that follows STA's method is labeled as generated, never as observed.

## 8. Campaign layer to seed first (Polis Legacy, Omega-001, 2254–56)

**Canon or STA systems:**
- Sol, Vulcan, Tellar, Andoria, Starbase 6
- the Armens system and Sheliak space
- Halka
- Talos IV (restricted zone)
- the Klingon border

**Campaign-only:**
- the Kessik system (Kessik IV, the relay)
- Narendra Station / Starbase 364 and the Shackleton Expanse (later eras)
- a political-border era slider: 2250s, 2290s, 2370s, 2410
