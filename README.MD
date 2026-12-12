# 🏎️ PyOpenWheel — Open-Wheel Motorsport Physics Engine

![License](https://img.shields.io/badge/License-PolyForm_Noncommercial_1.0.0-111111?style=flat-square)
![Era](https://img.shields.io/badge/Era-1976--1982_Ground_Effect_Era-E10600?style=flat-square)
![Solver](https://img.shields.io/badge/Physics-100_Hz_Runge--Kutta--2-FF6B00?style=flat-square)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![Status](https://img.shields.io/badge/Status-v4.3.4_(Stable)-00A86B?style=flat-square)

**PyOpenWheel** is a high-fidelity, deterministic-meets-stochastic open-wheel motorsport physics engine, regulatory sandbox, and full-grid Grand Prix simulator built from scratch in Python.

Designed strictly as a pure track-day engineering and racing physics platform—free of management bloat—the engine simulates a full **20-car, 10-constructor race weekend** at **100 Hz**. Every vehicle runs through a unified real-time physical, aerodynamic, thermal, mechanical, strategic, and human-factor core with zero hardcoded "magic numbers" in the simulation loop.

---

## 🏗️ Modular Data-Driven Architecture

The codebase separates physics execution, regulatory/calibration parameters, and grid definitions into three clean root-level files:

- **`CONFIG.py`** — **640+ immutable parameters** organized across three frozen top-level registries:
  - **`Physics` (`PHY`)**: Core physical constants, numerical thresholds, and unit conversion scalars (`DT = 0.01s`, gravity, velocity/RPM/power conversions).
  - **`Regulations` (`REG`)**: Technical and sporting rules across 8 rulebook dataclasses (`SPORT`, `PERSONNEL`, `CHASSIS`, `ENGINE`, `TRANS`, `FUEL`, `BRAKE`, `TIRE`).
  - **`Calibration` (`CAL`)**: Physics, aero/suspension setup, tire/component wear, driver psychology, combat, and pitwall strategy scalars across 15 subsystem dataclasses (`SIM`, `WEATHER`, `AERO`, `POWERTRAIN`, `BRAKE`, `TIRE`, `WEAR`, `DRIVER`, `MISTAKE`, `MISMATCH`, `MODE`, `PIT`, `STRATEGY`, `FUEL`, `RACE`).
- **`ERA.json`** — Externalized JSON grid definition containing all 20 drivers, 10 constructors (40 engineering/pitwall personnel), chassis geometry, power units, transmissions, brakes, and car entries.
- **`PyOpenWheel.py`** — Unified `step_tick` 100 Hz simulation kernel (powering Virtual Dyno, Free Practice, Qualifying, and Race from a single physics path), autonomous crew setup solvers, organic driver AI, 50+ point technical scrutineering, interactive Race Control session gates, multi-car `RaceEngine`, `TeeLogger`, and Excel telemetry exporter.

---

## 🛠️ Era Specification: 1976–1982 Ground Effect Era

Out of the box, `PyOpenWheel` models the **1976–1982 Ground Effect Era** under the **CAS Formula World Challenge (FWC)** rulebook:

- **Power Units:** Naturally aspirated `V12` architectures (`60°` and `90°` bank angles, distinct center-of-gravity heights, `12,000 RPM` ceiling, up to `400 Nm` peak torque, zero turbo or hybrid assistance).
- **Aerodynamics & Ground Effect:** Sliding underbody skirts, Venturi tunnels, dynamic pitch/rake efficiency (`0.80°` reference rake), braking nose-dive and acceleration squat weight transfer, progressive front-wing damage cascade, and damped harmonic **porpoising** resonance.
- **Drivetrain & Driver Aids:** 5-speed manual dog-ring gearbox with clutch wear and missed-shift risk. ABS, Traction Control, Launch Control, and Active Aero are strictly prohibited.
- **Brakes & Tires:** Homologated steel alloy rotors (`230°C–540°C` optimal window, severe fade past `760°C`) paired with unheated Goodyear Slick (`Soft`, `Hard`) and Grooved (`Intermediate`, `Wet`) compounds.

### Active Grid (`ERA.json` · 10 Constructors · 20 Drivers)

| Constructor | Status | Power Unit | Drivers |
| :--- | :--- | :--- | :--- |
| **Scuderia Corrente** | All Factory | Corrente V12 (`60°`) | `#11` Dino Agostini · `#13` Jean René Noir |
| **Ashford Motor Racing** | All Factory | Ashford V12 (`90°`) | `#09` Norton Redd · `#10` Miles Miller |
| **Waverley FWC Team** | Chassis & Gearbox | Ashford V12 (`90°`) | `#07` Jack Morelli · `#14` Bryan Watkins |
| **Kestrel Racing** | Chassis & Gearbox | Ashford V12 (`90°`) | `#03` Zakk Amos · `#04` Kieran Kavanagh |
| **Langley-Banks Motorsport** | Chassis & Gearbox | Ashford V12 (`90°`) | `#05` Emil Rinaldi · `#06` Gordon Delacroix |
| **Harrow Autosport** | Chassis & Gearbox | Ashford V12 (`90°`) | `#08` Bernard Johnson · `#18` Liam Drinkwater |
| **Brampton FWC Team** | Vehicle Only | Ashford V12 (`90°`) | `#12` Damon Player · `#15` William Watson |
| **Carlisle FWC Team** | Vehicle Only | Ashford V12 (`90°`) | `#16` Dennis Oswald · `#17` Aiden Norris |
| **Euronorm Motoren** | Vehicle Only | Ashford V12 (`90°`) | `#19` Brennan Luis · `#20` Klaus Bergmann |
| **Volkskraft Racing** | Vehicle Only | Ashford V12 (`90°`) | `#21` Björn Von Daley · `#22` Pablo Perez-Diaz |

---

## ⚙️ Core Physics, AI & Race Engine Systems

### 1. 100 Hz Numerical Kinematics & Tire Dynamics
- **Runge-Kutta Midpoint Integration (`estimate_RK2`):** Evaluates aerodynamic drag, rolling resistance, brake torque, traction-limited thrust, and longitudinal acceleration every `0.01s`, paired with Simpson's-rule thermal braking distance lookahead.
- **Dynamic Pitch, Nose-Dive & Harmonic Porpoising (`get_downforce`, `is_porpoising`):** Couples live longitudinal acceleration (`acc`) into front/rear suspension compression down to the `9 mm` skid block. Heavy braking induces realistic nose-dive, shifting aerodynamic pitch efficiency and bringing Venturi tunnels closer to damped sinusoidal porpoising stall.
- **Pacejka Lateral Grip & Kamm Friction Circle (`get_grip`, `get_pacejka_lateral_mu`):** Computes inner/outer tire lateral load transfer, non-linear vertical load sensitivity ($df_z$), and longitudinal-lateral grip vector coupling.
- **4-State Tire Thermodynamics & Reliability (`wear_tires`, `wear_mechanics`):** Tracks `Cold`, `Optimal`, `Hot`, and `Very Hot` thermal states under friction heating, brake radiation, wind chill, and standing water drainage, alongside calibrated 1970s mechanical DNF attrition and exponential puncture hazards below `57%` compound life.

### 2. Autonomous Crew Engineering
- **Track Aero Index (`Track.aero_index`):** Automatically evaluates each venue's cornering density (`deg/km`) and high-speed straight share (`>= 650 m`) on a `[-1.0, +1.0]` spectrum—from low-drag Monza/Le Mans (`-1.00`) to max-downforce Monaco (`+1.00`).
- **Full Weekend Auto-Setup (`build_track_setup`, `build_track_gearbox`, `build_track_suspension`):** Every weekend, each team's **Chief Aerodynamicist** and **Chief Engineer** autonomously compute wing trim, final-drive ratio, front/rear ride height, static rake, and spring stiffness within `REG` bounds—tailored to the circuit, forecast wetness, and each driver's handling balance preference (`Understeer`, `Neutral`, `Oversteer`).

### 3. Organic Driver AI & Human-Factor Modeling
- **Grip Perception & Balance Preference:** Drivers perceive surface grip with adaptability-scaled lag and perform best when chassis handling matches their preferred balance. Mismatch penalizes cornering pace and amplifies error risk.
- **Fatigue & Rebound Confidence:** Sustained `Neck G` and porpoising `Vertical G` build fatigue scaled by Stamina. Confidence grows on clean laps, overtakes, and defenses, drops on incidents, and recovers via a rebound curve.
- **7-Tier Incident Engine:** Models missed shifts, minor apex misses, braking concentration lapses, cold/wet lockups, exit oversteer snaps, off-track excursions, barrier clips (progressive front-wing damage), and terminal crashes.

### 4. Unified Kernel, Virtual Dyno & Pitwall Strategy
- **Single-Core Execution (`step_tick`):** Virtual Dyno calibration (`load_fuel`), Free Practice, Qualifying, and full-grid Grand Prix sessions all execute through the exact same physics and mistake loop, guaranteeing 100% behavioral consistency across sessions.
- **1-Lap Virtual Dyno & Lift-and-Coast (`load_fuel`):** Silently runs a flying calibration lap before rollout to load exact fuel to the liter, dynamically engaging proportional **Lift & Coast** zones if live consumption projects a deficit.
- **Multi-Stint Strategy Optimizer (`evaluate_pit_strategy`, `pick_available_compound`):** Balances live median tire wear, weather crossover lookahead, mandatory dry-compound rules, undercut/overcut delta, opportunistic Safety Car stops, smart used-tire reuse (prioritizing usable target compounds before fallback), and Sporting Director human variance.
- **7 Live Driving Modes (`100`–`302`):** Dynamically modulates each car across `100 Full Attack`, `101 Engine Attack`, `102 Apex Attack`, `200 Standard`, `300 Full Conserve`, `301 Engine Conserve`, and `302 Apex Conserve` based on live gaps, podium fights, tire life, and engine health.

### 5. Multi-Car Grand Prix Simulation (`RaceEngine`)
- **Standing Starts:** Grid offset spacing, driver reaction times, and launch wheelspin.
- **Slipstream & Dirty Air:** Straight-line drag reduction in tow and cornering downforce loss plus extra tire wear/heat in turbulent air.
- **1970s Wheel-to-Wheel Combat & Stewards:** High-intensity attack/defense duels with symmetric pass geometry, `4.0 m` hysteresis organic pass confirmation (zero ghost passes or DRS ping-pong), asymmetric battle slowdown, wing-clip contact, collisions, and **Stewards Time-Penalty Adjudication** (`+5s` to `+20s` or Racing Incident).
- **Safety Car & Race Control:** Crash/mechanical SC deployment, live pack-convergence verification (auto-extending SC laps until the field bunches up), Blue Flags for lapped traffic, real-time double-stack pit box queueing, and interactive `[F]` session-clearance gates between `Weekend` sessions.
- **50+ Point Technical Scrutineering (`SCRUTINEERING`):** Validates dimensional, weight, setup, powertrain, component, works-supplier eligibility, and personnel compliance before every session.

---

## 🚀 Getting Started

### Prerequisites

Python **3.10+** with `numpy` and `openpyxl`:

```bash
pip install numpy openpyxl
```

### Configuring & Running a Session

Configure the control block near the top of `PyOpenWheel.py`:

```python
CIRCUIT = "GBR"          # 3-letter circuit code (34 venues available, e.g., "GBR", "BRH", "MON", "BEL", "ITA", "NOR", "LMS")
STINT = "Weekend"        # Run:  "Free Practice", "Qualifying", "Race", "Weekend"
                         # Data: "Circuit Info", "Competition Info", "Grid Info"
SURFACE = "Authentic"    # "Authentic" (dynamic weather), "Dry", "Wet", "Extreme Wet"
LOG_OUTPUT = True        # Mirrors full terminal output to Logs/
TELEMETRY_OUTPUT = True  # Exports unified Chart + Telemetry .xlsx workbooks per driver
SAFETY_OUTPUT = False    # Prints peak Speed, Downforce, Neck G, and Vertical G telemetry alerts
```

Launch the simulation:

```bash
python PyOpenWheel.py
```

In `Weekend` mode, **Race Control** pauses before Free Practice, Qualifying, and the Grand Prix so you can review timing sheets and garage reports—press **`F`** + Enter to give the green light for each session.

### Standardized Telemetry & Session Logs

Every run generates a shared `YYYYMMDD-HHMM` timestamp (`RUN_STAMP`) so outputs never overwrite previous runs and sort chronologically by round, circuit, session, and car number:

- **Session Logs (`Logs/`):**
  - Pattern: `<R##|EX##>. <CIRCUIT>. <Session>. <YYYYMMDD-HHMM>.txt`
  - Example: `R07. GBR. Weekend. 20261211-1820.txt`
- **Excel Telemetry (`Telemetry/`):**
  - Pattern: `<R##|EX##>. <CIRCUIT>. <FP|Q#|R>. #<No> <Surname> (<Laps>L). <YYYYMMDD-HHMM>.xlsx`
  - Example: `R07. GBR. R. #11 Agostini (46L). 20261211-1820.xlsx`
  - **`Chart` Sheet:** Lap-by-lap pace, average speed/RPM/forces, fuel/tire remaining, component healths, fatigue, confidence, and driving mode.
  - **`Telemetry` Sheet:** Second-by-second sensor logs across every straight and corner.

---

## 🗺️ Included Circuits (34 Venues)

### Official Circuits (30 Venues)

| Code | Grand Prix | Circuit | Country | Length | Layout Era |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `MON` | Monaco Grand Prix | Circuit de Monaco | Monaco | `3.337 km` | `2015-Present` |
| `ESP` | Spanish Grand Prix | Circuit de Barcelona-Catalunya | Spain | `4.657 km` | `2007-2020` |
| `BRA` | Brazilian Grand Prix | Autódromo José Carlos Pace | Brazil | `4.309 km` | `2000-Present` |
| `MEX` | Mexican Grand Prix | Autódromo Hermanos Rodríguez | Mexico | `4.304 km` | `2015-Present` |
| `USA` | United States Grand Prix | Circuit of the Americas | USA | `5.514 km` | `2012-Present` |
| `CAN` | Canadian Grand Prix | Circuit Gilles Villeneuve | Canada | `4.361 km` | `2002-Present` |
| `GBR` | British Grand Prix | Silverstone Circuit | United Kingdom | `5.891 km` | `2011-Present` |
| `NET` | Dutch Grand Prix | Circuit Zandvoort | Netherlands | `4.259 km` | `2020-Present` |
| `BEL` | Belgian Grand Prix | Circuit de Spa-Francorchamps | Belgium | `7.004 km` | `2007-Present` |
| `FRA` | French Grand Prix | Circuit Paul Ricard | France | `5.843 km` | `2018-Present` |
| `GER` | German Grand Prix | Hockenheimring | Germany | `4.574 km` | `2002-Present` |
| `AUT` | Austrian Grand Prix | Red Bull Ring | Austria | `4.317 km` | `1996-Present` |
| `ITA` | Italian Grand Prix | Autodromo Nazionale Monza | Italy | `5.794 km` | `2000-Present` |
| `HUN` | Hungarian Grand Prix | Hungaroring | Hungary | `4.381 km` | `2003-Present` |
| `TUR` | Turkish Grand Prix | Istanbul Park | Türkiye | `5.337 km` | `2005-Present` |
| `AZE` | Azerbaijan Grand Prix | Baku City Circuit | Azerbaijan | `6.004 km` | `2016-Present` |
| `ABU` | Abu Dhabi Grand Prix | Yas Marina Circuit | UAE | `5.554 km` | `2009-2020` |
| `BHR` | Bahrain Grand Prix | Bahrain International Circuit | Bahrain | `5.412 km` | `2004-Present` |
| `AUS` | Australian Grand Prix | Albert Park Circuit | Australia | `5.304 km` | `1996-2020` |
| `SIN` | Singapore Grand Prix | Marina Bay Street Circuit | Singapore | `5.074 km` | `2008-2012` |
| `MAL` | Malaysian Grand Prix | Sepang International Circuit | Malaysia | `5.543 km` | `1999-Present` |
| `CHN` | Chinese Grand Prix | Shanghai International Circuit | China | `5.451 km` | `2004-Present` |
| `JPN` | Japanese Grand Prix | Suzuka International Racing Course | Japan | `5.807 km` | `2003-Present` |
| `POR` | Portuguese Grand Prix | Autódromo Internacional do Algarve | Portugal | `4.654 km` | `2008-Present` |
| `JER` | Andalusian Grand Prix | Circuito de Jerez-Ángel Nieto | Spain | `4.427 km` | `1992-Present` |
| `IMO` | Emilia Romagna Grand Prix | Autodromo Enzo e Dino Ferrari | Italy | `4.909 km` | `2008-Present` |
| `MUG` | Tuscan Grand Prix | Mugello Circuit | Italy | `5.243 km` | `1974-Present` |
| `BRH` | Brands Hatch Grand Prix | Brands Hatch | United Kingdom | `4.207 km` | `1976-1987` |
| `NOR` | Eifel Grand Prix | Nürburgring Nordschleife | Germany | `22.834 km` | `1967-1982` |
| `LMS` | Le Mans Grand Prix | Circuit de la Sarthe | France | `13.627 km` | `2018-Present` |

### Custom-Made Circuits (4 Original Venues)

| Code | Grand Prix | Circuit | Country | Length | Layout Era |
| :--- | :--- | :--- | :--- | :---: | :--- |
| `IRL` | Irish Grand Prix | Circuit of Ross Lake | Ireland | `25.540 km` | `1978-Present` |
| `SCO` | Scottish Grand Prix | Edinburgh Street Circuit | Scotland | `13.100 km` | `1978-Present` |
| `ANT` | Mediterranean Grand Prix | Antalya Street Circuit | Türkiye | `5.210 km` | `1978-Present` |
| `ABQ` | New Mexico Grand Prix | Rio Grande Valley Circuit | USA | `44.100 km` | `1978-Present` |

---

## 🚦 Development Roadmap

- [x] **Phase 1: Core Physics Engine & Regulatory Sandbox** — 100 Hz RK2 Midpoint solver, dynamic braking nose-dive, Pacejka tire physics, Ground Effect & Porpoising, Virtual Dyno, Lift & Coast, and modular `PHY` / `REG` / `CAL` architecture.
- [x] **Phase 2: Organic Driver & Crew AI Intelligence** — Perception lag, handling balance preferences, fatigue, rebound confidence, 7-tier mistakes, human pitwall strategy errors, and autonomous Crew-driven aero, gearbox, and suspension setup.
- [x] **Phase 3: Unified Kernel & Full-Grid Sessions** — Single `step_tick` core across FP, Qualifying, and Race, externalized `ERA.json` grid, 34-circuit calendar, 50+ point technical Scrutineering, interactive Race Control session gates, and standardized logs & Excel telemetry.
- [x] **Phase 4: Multi-Car Grand Prix `RaceEngine`** — Standing starts, slipstream & dirty air, 1970s wheel-to-wheel duels with hysteresis pass confirmation, Stewards penalties, Safety Car deployment & bunching, smart used-tire reuse, double-stack pit stops, and Blue Flags.

---

## 📄 Copyright & License

**Copyright (c) 2026 Emir Yarkın Yaman.**

This project is licensed under the **[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)** *(Source-Available)*.

- **Permitted:** Viewing, running, modifying, and sharing the code for **personal, educational, research, and other noncommercial purposes** (provided copyright notices and license terms remain intact).
- **Prohibited:** Any commercial use, commercial distribution, resale, or integration into commercial products/services without prior written permission from the author.

For commercial licensing inquiries, contact [emiryaman@hacettepe.edu.tr](mailto:emiryaman@hacettepe.edu.tr). See the [`LICENSE`](LICENSE) file for the complete legal terms.

---

## 📬 Contact

- **Developer:** Emir Yarkın Yaman

- **Email:** [emiryaman@hacettepe.edu.tr](mailto:emiryaman@hacettepe.edu.tr)

*Disclaimer: This is an independent, noncommercial motorsport simulation project created for educational and portfolio purposes. Out of respect for trademark, copyright, and publicity rights, fictionalized names are used in place of real-world originals for all constructors, drivers, and engineering personnel. All other elements—including circuits, Grand Prix titles, and technical component specifications—are modeled directly on authentic open-wheel motorsport. This project is not affiliated with, endorsed by, or connected to any real-world motorsport governing bodies, championships, teams, sponsors, or individuals.*
