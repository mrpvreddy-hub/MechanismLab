# MechanismLab registry

Syllabus: Vardhaman College of Engineering, B.Tech Mechanical Engineering, regulation R25, course A9313 Kinematics of Machinery.

Status values: `not_started`, `in_progress`, `implemented`, `validated`.
A topic is not marked `implemented` or `validated` until its coordinates come from a tested kinematic model.
Every syllabus topic below is a tested kinematic model. The rotating-crank pipeline check is not a syllabus topic and is not listed here.

Spelling in the syllabus column is the wording of the college document. The display name uses the ordinary engineering spelling.

Foundation check means a relation the Phase 1 program evaluates and tests. It is not the full position, velocity and acceleration model.

## Unit 1 — Fundamentals and Mechanism Inversions

Outcomes: A9313.1, A9313.3

| Code | Module | Display name | Syllabus wording | Phase | Status | DOF | Foundation check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `link-classification` | Module 1 — Fundamentals | Classification of links | Elements or Links, Classification | 2 | validated | — | Prescribed input only |
| `rigid-link` | Module 1 — Fundamentals | Rigid link | Rigid Link | 2 | validated | — | Prescribed input only |
| `flexible-link` | Module 1 — Fundamentals | Flexible link | flexible link | 2 | validated | — | Prescribed input only |
| `fluid-link` | Module 1 — Fundamentals | Fluid link | fluid link | 2 | validated | — | Prescribed input only |
| `mechanism-and-machine` | Module 1 — Fundamentals | Mechanism and machine | Mechanism and machine | 2 | validated | — | Prescribed input only |
| `kinematic-chain` | Module 1 — Fundamentals | Kinematic chain | kinematic chain | 2 | validated | — | Prescribed input only |
| `inversion-principle` | Module 1 — Fundamentals | Inversion of a mechanism | inversion of mechanism | 2 | validated | — | Prescribed input only |
| `sliding-pair` | Module 1 — Fundamentals | Sliding pair | sliding pairs | 2 | validated | — | Prescribed input only |
| `turning-pair` | Module 1 — Fundamentals | Turning pair | turning pairs | 2 | validated | — | Prescribed input only |
| `rolling-pair` | Module 1 — Fundamentals | Rolling pair | rolling pairs | 2 | validated | — | Prescribed input only |
| `screw-pair` | Module 1 — Fundamentals | Screw pair | screw pairs | 2 | validated | — | Prescribed input only |
| `spherical-pair` | Module 1 — Fundamentals | Spherical pair | spherical pairs | 2 | validated | — | Prescribed input only |
| `lower-pair` | Module 1 — Fundamentals | Lower pair | lower pairs | 2 | validated | — | Prescribed input only |
| `higher-pair` | Module 1 — Fundamentals | Higher pair | higher pairs | 2 | validated | — | Prescribed input only |
| `open-pair` | Module 1 — Fundamentals | Open pair | open pairs | 2 | validated | — | Prescribed input only |
| `closed-pair` | Module 1 — Fundamentals | Closed pair | closed pairs | 2 | validated | — | Prescribed input only |
| `completely-constrained` | Module 1 — Fundamentals | Completely constrained motion | completely constrained | 2 | validated | — | Prescribed input only |
| `incompletely-constrained` | Module 1 — Fundamentals | Incompletely constrained motion | incompletely constrained | 2 | validated | — | Prescribed input only |
| `partially-constrained` | Module 1 — Fundamentals | Partially constrained motion | partially constrained | 2 | validated | — | Prescribed input only |
| `successfully-constrained` | Module 1 — Fundamentals | Successfully constrained motion | successfully constrained | 2 | validated | — | Prescribed input only |
| `beam-engine` | Module 2 — Four-bar chain inversions | Beam engine | Beam Engine | 2 | validated | 1 | Grashof class |
| `locomotive-coupling-rod` | Module 2 — Four-bar chain inversions | Coupling rod of a locomotive | Coupling rod of a locomotive | 2 | validated | 1 | Grashof class |
| `watt-indicator` | Module 2 — Four-bar chain inversions | Watt's indicator mechanism | Watt's indicator mechanism | 2 | validated | 1 | Grashof class |
| `pendulum-pump` | Module 3 — Single slider-crank inversions | Pendulum pump | Pendulum pump | 2 | validated | 1 | Full-rotation condition r < l |
| `oscillating-cylinder` | Module 3 — Single slider-crank inversions | Oscillating cylinder engine | Oscillating cylinder engine | 2 | validated | 1 | Full-rotation condition r < l |
| `rotary-ic-engine` | Module 3 — Single slider-crank inversions | Rotary I.C. engine | Rotary I.C. Engine | 2 | validated | 1 | Full-rotation condition r < l |
| `crank-slotted-lever` | Module 3 — Single slider-crank inversions | Crank and slotted lever quick return | Crank and slotted lever quick return motion mechanism | 2 | validated | 1 | Time ratio; lever reach |
| `whitworth-qrm` | Module 3 — Single slider-crank inversions | Whitworth quick return | Whit worth quick return motion mechanism | 2 | validated | 1 | Proportion r > d |
| `elliptical-trammel` | Module 4 — Double slider-crank inversions | Elliptical trammel | Elliptical trammel | 2 | validated | 1 | Prescribed input only |
| `scotch-yoke` | Module 4 — Double slider-crank inversions | Scotch yoke | Scotch yoke mechanism | 2 | validated | 1 | Prescribed input only |
| `oldham-coupling` | Module 4 — Double slider-crank inversions | Oldham's coupling | Oldham's coupling | 2 | validated | 1 | Prescribed input only |
## Unit 2 — Straight-Line Mechanisms and Kinematics

Outcomes: A9313.2, A9313.3

| Code | Module | Display name | Syllabus wording | Phase | Status | DOF | Foundation check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `peaucellier` | Module 5 — Exact straight-line mechanisms | Peaucellier mechanism | Peaucellier | 3 | validated | 1 | Long link longer than the rhombus side |
| `hart` | Module 5 — Exact straight-line mechanisms | Hart mechanism | Hart | 3 | validated | 1 | Long pair longer than the short pair |
| `scott-russell` | Module 5 — Exact straight-line mechanisms | Scott Russell mechanism | Scott Russul | 3 | validated | 1 | Equal moving links |
| `grasshopper` | Module 6 — Approximate straight-line mechanisms | Grasshopper mechanism | Grasshopper | 3 | validated | 1 | Grashof class |
| `watt-straight-line` | Module 6 — Approximate straight-line mechanisms | Watt's mechanism | Watts | 3 | validated | 1 | Grashof class; equal side links |
| `tchebicheff` | Module 6 — Approximate straight-line mechanisms | Tchebicheff mechanism | Tchebicheff | 3 | validated | 1 | Grashof class |
| `roberts` | Module 6 — Approximate straight-line mechanisms | Robert's mechanism | Robert Mechanisms | 3 | validated | 1 | Grashof class |
| `pantograph` | Module 7 — Pantograph | Pantograph | Pantograph | 3 | validated | 2 | Scale equals the arm ratio |
| `relative-velocity` | Module 8 — Velocity and acceleration | Relative velocity method | Application of relative velocity method four bar chain | 3 | validated | 1 | Grashof class |
| `graphical-velocity` | Module 8 — Velocity and acceleration | Graphical velocity and acceleration | Determination of Velocity and acceleration diagrams, Graphical method | 3 | validated | 1 | Grashof class |
| `acceleration-diagram` | Module 8 — Velocity and acceleration | Acceleration diagram | acceleration diagrams | 3 | validated | 1 | Grashof class |
| `link-motion` | Module 8 — Velocity and acceleration | Motion of a link | Motion of link in machine | 3 | validated | — | Prescribed input only |
| `four-bar-analysis` | Module 8 — Velocity and acceleration | Four-bar velocity and acceleration | Application of relative velocity method four bar chain | 3 | validated | 1 | Grashof class |
| `instantaneous-centres` | Module 9 — Instantaneous centres | Instantaneous centres and Kennedy's theorem | Instantaneous center of rotation, three centre's in-line theorem | 3 | validated | 1 | Grashof class |
| `centroids-axodes` | Module 9 — Instantaneous centres | Centroids and axodes | centroids and axodes | 3 | validated | — | Prescribed input only |
| `relative-motion` | Module 9 — Instantaneous centres | Relative motion of two bodies | relative motion between two bodies | 3 | validated | — | Prescribed input only |
## Unit 3 — Kinematic Analysis and Steering

Outcomes: A9313.2, A9313.3

| Code | Module | Display name | Syllabus wording | Phase | Status | DOF | Foundation check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `slider-crank-analysis` | Module 10 — Slider-crank analysis | Slider-crank analysis | Analysis of slider crank chain for displacement, velocity and acceleration of slider | 4 | validated | 1 | Full-rotation condition r < l |
| `kleins-construction` | Module 10 — Slider-crank analysis | Klein's construction | Klein's construction | 4 | validated | 1 | Full-rotation condition r < l |
| `coriolis` | Module 11 — Coriolis acceleration | Coriolis acceleration | Introduction to Coriolis acceleration | 4 | validated | — | Prescribed input only |
| `correct-steering` | Module 12 — Steering mechanisms | Condition for correct steering | Conditions for correct steering | 4 | validated | 1 | Prescribed input only |
| `davis-steering` | Module 12 — Steering mechanisms | Davis steering gear | Davis Steering gear | 4 | validated | 1 | Prescribed input only |
| `ackermann-steering` | Module 12 — Steering mechanisms | Ackermann steering gear | Ackerman's steering gear | 4 | validated | 1 | Prescribed input only |
| `hooke-single` | Module 13 — Hooke's joint | Single Hooke's joint | Single Hooke's joint | 4 | validated | 1 | Prescribed input only |
| `hooke-double` | Module 13 — Hooke's joint | Double Hooke's joint | double Hooke's joint | 4 | validated | 1 | Equal angles and 90° forks |
| `universal-coupling` | Module 13 — Hooke's joint | Universal coupling | Universal coupling | 4 | validated | 1 | Prescribed input only |
## Unit 4 — Cams and Followers

Outcomes: A9313.5

| Code | Module | Display name | Syllabus wording | Phase | Status | DOF | Foundation check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `cam-terminology` | Module 14 — Cam classification | Cam terminology | Definitions of cam and followers, Terminology | 5 | validated | 1 | Angle closure |
| `radial-cam` | Module 14 — Cam classification | Radial cam | Types of followers and cams | 5 | validated | 1 | Angle closure, when the four angles are stored |
| `cylindrical-cam` | Module 14 — Cam classification | Cylindrical cam | Types of followers and cams | 5 | validated | 1 | Angle closure, when the four angles are stored |
| `wedge-cam` | Module 14 — Cam classification | Wedge cam | Types of followers and cams | 5 | validated | 1 | Angle closure, when the four angles are stored |
| `knife-edge-follower` | Module 14 — Cam classification | Knife-edge follower | knife edge follower | 5 | validated | 1 | Prime circle |
| `roller-follower-type` | Module 14 — Cam classification | Roller follower | roller follower | 5 | validated | 1 | Prime circle |
| `flat-faced-follower-type` | Module 14 — Cam classification | Flat-faced follower | flat faced follower | 5 | validated | 1 | Prime circle |
| `uniform-velocity-motion` | Module 15 — Follower motion | Uniform velocity | Uniform velocity | 5 | validated | 1 | Angle closure |
| `shm-motion` | Module 15 — Follower motion | Simple harmonic motion | Simple harmonic motion | 5 | validated | 1 | Angle closure |
| `uar-motion` | Module 15 — Follower motion | Uniform acceleration and retardation | uniform acceleration and retardation | 5 | validated | 1 | Angle closure |
| `cam-knife-edge` | Module 16 — Cam profiles | Cam with knife-edge follower | Cam with knife edge follower | 5 | validated | 1 | Angle closure; prime circle |
| `cam-roller` | Module 16 — Cam profiles | Cam with roller follower | roller follower | 5 | validated | 1 | Angle closure; prime circle |
| `cam-flat-faced` | Module 16 — Cam profiles | Cam with flat-faced follower | flat faced follower | 5 | validated | 1 | Angle closure; prime circle |
## Unit 5 — Gears and Gear Trains

Outcomes: A9313.4

| Code | Module | Display name | Syllabus wording | Phase | Status | DOF | Foundation check |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `friction-wheels` | Module 17 — Gear fundamentals | Friction wheels | Friction wheels | 6 | validated | 1 | Prescribed input only |
| `spur-gears` | Module 17 — Gear fundamentals | Spur gears | toothed gears, types | 6 | validated | 1 | External centre distance |
| `helical-gears` | Module 17 — Gear fundamentals | Helical gears | Helical gearing | 6 | validated | 1 | Prescribed input only |
| `bevel-gears` | Module 17 — Gear fundamentals | Bevel gears | Bevel gearing | 6 | validated | 1 | Prescribed input only |
| `worm-gears` | Module 17 — Gear fundamentals | Worm gears | worm gearing | 6 | validated | 1 | Prescribed input only |
| `law-of-gearing` | Module 18 — Tooth profiles | Law of gearing | law of gearing, condition for constant velocity ratio | 6 | validated | 1 | External centre distance |
| `involute-profile` | Module 18 — Tooth profiles | Involute tooth profile | involute profiles | 6 | validated | 1 | External centre distance |
| `cycloidal-profile` | Module 18 — Tooth profiles | Cycloidal tooth profile | cycloidal profiles | 6 | validated | 1 | External centre distance |
| `gear-sliding` | Module 19 — Gear performance | Velocity of sliding | Velocity of sliding | 6 | validated | 1 | External centre distance |
| `gear-interference` | Module 19 — Gear performance | Interference | phenomena of interferences, Methods of interference | 6 | validated | 1 | External centre distance |
| `simple-gear-train` | Module 20 — Gear trains | Simple gear train | Simple wheel train | 6 | validated | 1 | External centre distance |
| `compound-gear-train` | Module 20 — Gear trains | Compound gear train | Compound wheel train | 6 | validated | 1 | Prescribed input only |
| `reverted-train` | Module 20 — Gear trains | Reverted gear train | reverted wheel train | 6 | validated | 1 | Equal centre distances |
| `epicyclic-train` | Module 20 — Gear trains | Epicyclic gear train | Epicyclic gear Train | 6 | validated | 2 | Annular mesh identity |

Topic count: 83.
