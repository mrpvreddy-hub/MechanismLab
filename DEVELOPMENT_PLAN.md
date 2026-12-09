# MechanismLab development plan

Course: Vardhaman College of Engineering, Department of Mechanical Engineering, B.Tech, regulation R25, II B.Tech II Semester.

Course code: A9313. Course title: Kinematics of Machinery. Prerequisite: A9303 Engineering Mechanics.

Teaching scheme, read from the numeric row of the syllabus table: lecture 45 h, tutorial 0, practical 0, self-learning 45 h, total 90 h, 3 credits, CIE 40, SEE 60, total 100. The header cells of that table are merged inconsistently; the numbers are the ones stored in the application.

## Course outcomes

The official syllabus statements are used. A briefing note swapped outcomes 2 with 3 and 4 with 5. The application follows the syllabus.

| Code | Statement | Where it is used |
| --- | --- | --- |
| A9313.1 | Links, pairs, classification, inversions and planar mechanisms | Unit I |
| A9313.2 | Position, velocity and acceleration of planar mechanisms | Units II and III |
| A9313.3 | Select four-bar and slider-crank mechanisms | Units I to III |
| A9313.4 | Gear tooth geometry and gear selection | Unit V |
| A9313.5 | Cams and follower motion profiles | Unit IV |

Textbooks are stored as title, author and publisher only. The application does not reproduce book text.

Syllabus spelling is kept in the syllabus-name column (Whit worth, Scott Russul, Watts, Ackerman's). The display name uses the ordinary spelling (Whitworth, Scott Russell, Watt's, Ackermann).

## What Phase 1 is

Phase 1 is the foundation the later units sit on:

- Modular Python package `mechanismlab`.
- PySide6 window: navigation, dashboard, five unit pages, experiment list, calculation page, assessment page, reports page, settings, and one simulation workspace.
- Light and dark styles, high-DPI rounding, resize, saved window geometry.
- SQLite database with the tables required by the brief.
- Playback clock, graph series, CSV, PNG and a short PDF observation record.
- Foundation calculations that have automated tests.
- A rotating-crank pipeline check whose coordinates drive the animation and the graphs.

A syllabus topic stays `not_started` until its own kinematic model is coded and tested. Opening a syllabus topic shows a prescribed-input dial (a needle), the editable parameters, the learning text, and any foundation check that already applies. The needle is not drawn as the mechanism.

## Architecture

```
mechanismlab/
  app.py                 process entry, logging, high DPI, database open
  core/                  course constants, paths, errors, worked-solution text
  data/                  catalog, SQLite, repository, registry renderer
  kinematics/            mobility, Grashof, time ratio, gear identities, input motion
  geometry/              circle intersection and a SciPy root wrapper
  animation/             playback clock only; it does not invent coordinates
  plotting/              one-revolution samples, CSV, PNG
  reports/               Phase 1 observation PDF
  education/             the thirteen learning-section names
  gui/                   theme, window, pages, widgets
  resources/styles/      light.qss, dark.qss
tests/                   kinematics, catalog, database, registry
scripts/smoke_phase1.py  offscreen visit of every page
```

The GUI never solves a linkage. A page asks the kinematics package for a `WorkedSolution` or a `FrameState`. The view draws that frame. The graph samples the same function over one revolution and does not depend on the playback speed.

Coordinate convention: model Y is upward, in millimetres. The view negates Y for Qt. Counter-clockwise input is positive. A prescribed input is θ = θ0 + Ω t, with Ω = ±ω and α = 0. Playback direction is separate from the sense of rotation. Arrow lengths on screen are scaled so the longest arrow is 36 mm of display length. The results panel and the CSV file keep the true components.

## Database

File: `data/mechanismlab.db`.

Tables: `units`, `mechanisms`, `mechanism_parameters`, `experiments`, `experiment_observations`, `simulation_history`, `students`, `assessments`, `questions`, `assessment_results`, `application_settings`.

`questions` and `assessment_results` exist and are empty. Five assessment shells are seeded, one per course outcome, with zero questions.

`CONTENT_REVISION` is `phase1-r1`. If that string changes, `initialize()` drops and reseeds the database. Saved observations and settings are lost on a revision change. That is recorded as a limitation until a migration exists.

Default student: id 1, name Student, roll ME-STUDENT. The name shown on a report is the setting `student_name`.

## Catalog

Every syllabus topic is one record in `data/topics_unit1.py` through `topics_unit5.py`, assembled by `data/catalog.py`. Each record has a stable code, unit, module, display name, syllabus wording, category, mobility where a single number is meaningful, the phase that will implement the drawing, status `not_started`, thirteen learning sections, and parameters with physical limits.

`data/registry_doc.py` renders `MECHANISM_REGISTRY.md`. The test `test_registry_file_matches_catalog` fails if the file and the catalog disagree. The pipeline crank is not in the registry.

## Calculations that Phase 1 evaluates

These are the only numerical results a syllabus topic may show. Each one returns a worked solution with input data, governing equations, substitution, intermediate results and a final answer, and each one has a test.

**Planar Gruebler / Kutzbach.** F = 3(n − 1) − 2 j1 − j2. The expression is held in SymPy and evaluated with numbers.

**Spatial Kutzbach.** F = 6(n − 1) − 5 j1 − 4 j2 − 3 j3 − 2 j4 − j5.

**Four-bar assembly and Grashof class.** Lengths must satisfy longest < sum of the other three, within 1e-4 mm. A parallelogram (crank equal to output and coupler equal to the fixed link) is named first. Otherwise the class is crank-rocker, rocker-crank, double-crank, Grashof double-rocker, triple-rocker, change-point or degenerate. A linkage that cannot assemble, and a degenerate change-point case, set `ok` false. A non-Grashof triple rocker is still a valid linkage (`ok` true).

**Slider that can rotate fully.** r < l.

**Crank and slotted lever.** The extreme positions are the tangents from the lever pivot C to the crank circle about O. With OC = d and crank r, and r < d, cos(∠TOC) = r / d, so the return angle is 2 arccos(r / d). Time ratio = (360° − θ_return) / θ_return. The lever must also reach the far pin: L ≥ d + r. The reference case r = 50 mm, d = 100 mm gives return 120°, forward 240°, time ratio 2.

**Whitworth.** Only the proportion r > d is evaluated. The slotted-lever time-ratio formula is not reused.

**Peaucellier.** The long link is longer than a rhombus side.

**Hart.** The long pair is longer than the short pair.

**Scott Russell.** The two moving links are equal.

**Pantograph.** The stored scale matches the arm ratio, within 1e-3.

**Double Hooke's layout.** The two shaft angles are equal and the fork angle is 90°. The speed formula is not evaluated.

**Cam angles.** Rise + inner dwell + return + outer dwell = 360°, within 0.2°.

**Prime circle.** Roller follower: prime = base + roller radius. Knife-edge and flat-faced: prime = base.

**External spur centre distance.** a = m (z1 + z2) / 2. Used for spur studies and for a simple train's first mesh. Helical, bevel and worm topics do not use this formula.

**Reverted train.** z1 + z2 = z3 + z4 for the same module.

**Epicyclic annular mesh.** zr = zs + 2 zp. The train value is not computed. Mobility is stored as 2 until a member is fixed.

**Circle–circle intersection** and a SciPy `optimize.root` wrapper are available for later closure solvers. They are tested and are not yet called by a mechanism.

**Rotating crank** (pipeline check only). x = r cos θ, y = r sin θ, velocity (−r ω sin θ, r ω cos θ), acceleration (−r ω² cos θ, −r ω² sin θ). At r = 80 mm, ω = 2 rad/s, θ = 0: position (80, 0) mm, velocity (0, 160) mm/s, acceleration (−320, 0) mm/s², speed 160 mm/s, centripetal acceleration 320 mm/s², tangential acceleration 0.

## Calculations that are written in the learning text and are not evaluated

Slider-crank displacement, Klein's construction, Coriolis acceleration 2 ω v, steering cot θ − cot φ = c / b, Hooke's tan φ = cos α tan θ, cam displacement laws, helical centre distance, bevel pitch cones, worm lead and ratio, gear-train values, transmission angle, and interference as a numerical limit. Interference below 18 teeth at 20° is a note, not a blocked tooth count, because the syllabus studies that case.

## Workspace behaviour

Playback: play, pause, stop, reset, step forward, step back, speed 0.25× to 3×, time step 0.005 s to 0.2 s, rotation sense, playback direction, loop, single cycle, continuous, and a scrubber. Space toggles play. Left and Right step.

Graphs, sampled once per parameter change rather than every frame: position, velocity and acceleration against time, and the same three against crank angle. Without a point coordinate the position plots are labelled as input-only. PNG and CSV export use a file dialog and default to `exports/`.

Display: dimensions, labels, velocity arrows, acceleration arrows, trajectory, axes, scale, fit, screenshot, full screen, and highlight of the next named link. Faculty role can hide the governing-equations section.

## How a later phase adds a mechanism

1. Keep the catalog code. Change status only when the model and its tests exist.
2. Add a class that returns a `FrameState` from the same parameters the panel already stores.
3. Drive every joint from that frame. Do not keyframe a drawing.
4. Add analytical or numerical tests against a known case before calling the model validated.
5. Bump `CONTENT_REVISION` only when stored rows must be rebuilt, and say so in `PROJECT_STATUS.md`.

Phase 2 reuses the circle-intersection kernel for four-bar and slider closure. Whitworth timing is a new derivation; it must not call `slotted_lever_timing`.

## Phases

| Phase | Content | Status |
| --- | --- | --- |
| 1 | Architecture, GUI shell, workspace, graphs, database, foundation checks | Done |
| 2 | Unit I drawings: pairs, constrained motion, four-bar inversions, slider-crank inversions | Done |
| 3 | Unit II: straight-line mechanisms, pantograph, velocity and acceleration, instantaneous centres | Done. Hart's tracer is the inverse of a crank circle through the pole |
| 4 | Unit III: slider-crank analysis, Coriolis, Davis, Ackermann, Hooke's joints | Done. Klein's chord is drawn; the analytical length is used only when the circles collapse |
| 5 | Unit IV: cam types, motion laws, profile generation | Done. An undercut roller or a concave flat-face law is refused |
| 6 | Unit V: tooth profiles, trains, interference, epicyclic table with the ring fixed | Done. Helical centre distance uses the normal module |
| 7 | Quiz on the five outcomes, experiment procedure, PDF with equations and the saved observation | Done. The PDF also embeds the mechanism drawing and the displacement graph |
| 8 | Packaging with PyInstaller | Portable windowed build in `dist/MechanismLab`. Inno Setup is not on this computer, so there is no setup wizard |

The portable program is `dist/MechanismLab/MechanismLab.exe`. It keeps its database and exports beside the executable. The development copy is still run from the virtual environment.

## Run and test

```
.\.venv\Scripts\python.exe run.py
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\smoke_phase1.py
```

Use the project virtual environment. The commands above call Python 3.11 inside `.venv`.
