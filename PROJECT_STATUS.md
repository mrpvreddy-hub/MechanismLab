# MechanismLab project status

Developed by Dr. PV Reddy, Vardhaman College of Engineering.

Phases 1 to 8 are in the application, and version 0.9.0 adds the solid view and the corrected steering picture. The portable program is `dist/MechanismLab/MechanismLab.exe` after `build_windows.bat`. Inno Setup is not installed on this computer, so there is no setup wizard. The iPad page is `ipad/MechanismLab.html`. Open it in Safari and use Share, then Add to Home Screen. A Windows executable cannot be installed as an iPad app.

## What runs

Launch with `run.bat` or `.\.venv\Scripts\python.exe run.py`.

Units I to V open as kinematic models. The figure, the results and the graphs use the same coordinates. A topic stays `not_started` until that is true, and it is marked `validated` only when a test checks its equations.

Checked with `pytest` after this phase: the full suite passes, including the Unit I–III closures and the cam and gear checks. Those later checks cover simple-harmonic mid-rise, uniform velocity, parabolic acceleration reversing at mid-rise, the knife and roller radii, the flat-face offset, spur and helical centre distance, the bevel cone angle, the compound train value 0.16, the epicyclic ratio with the ring fixed, the 18-tooth rack limit, and the worm lead.

## Unit I

Fundamentals are joint pictures whose moving point follows the joint equation: a slide, a turning pair, a screw with lead 10 mm, rolling and belt ratios, and an incompressible fluid column `A1 x1 = A2 x2`.

The beam engine, Watt's indicator and the locomotive coupling rod are four-bar solutions. The locomotive is the open parallelogram: both cranks stay parallel.

The pendulum pump is the inline slider-crank. The oscillating cylinder, rotary engine, crank and slotted lever, Whitworth quick return, elliptical trammel, Scotch yoke and Oldham coupling each have their own closure.

Whitworth's ram slides on a guide offset from the line of centres by the centre distance. Its time ratio is the crank travel between the ram's dead centres. It is not the slotted-lever formula.

## Unit II

Peaucellier's tracer is the inverse of the driven joint. With the crank equal to the distance between the fixed pivots, the path is the straight line `x = (L² − s²) / (2 m)`.

Scott Russell's tracer stays on the perpendicular while the two moving links are equal.

Watt, Tchebicheff, Roberts and the grasshopper are four-bars. Watt and Tchebicheff trace the coupler midpoint. Roberts traces the equilateral point on the coupler. The grasshopper traces a point on the coupler extended past the output joint.

The pantograph copies the prescribed input path at the arm ratio.

Velocity, acceleration and instantaneous-centre topics use the four-bar solution. `|ω2/ω4|` from the centres matches the loop solution. The rolling wheel shows the rail as the space centroid and a contact point of zero velocity.

Hart's inversor uses a crank whose circle passes through the pole. The tracer is the inverse of the crank pin, so its x-coordinate stays at `(long² − short²) / (4 × long)`. The cell does not turn through a full revolution; angles that do not assemble are left blank on the graph.

## Unit III

Slider-crank analysis uses `s = r cos θ + l cos φ`, `sin φ = (r/l) sin θ`, with θ = 0 at the outer dead centre. At that position the acceleration is `−ω² r (1 + r/l)`.

Klein's construction extends the connecting rod to the perpendicular through the crank centre at M, then draws the circle centred on the crank pin and the circle on the rod as diameter. Their common chord meets the line of stroke at N. The piston velocity is `−ω` times the y-coordinate of M, and the piston acceleration is `−ω²` times the x-coordinate of N. When the circles collapse, the figure draws the analytical length instead and says so.

Coriolis acceleration is `2 ω × v_rel` for a block on a link rotating at constant speed.

Davis steering and the correct-steering diagram use `cot θ − cot φ = c / b`, with θ the outer angle and φ the larger inner angle. Both wheels yaw the same way in a left turn seen from above. Ackermann steering solves the track-rod length and is close to that angle without equalling it.

A single Hooke's joint uses `tan φ = cos α tan θ` and `ω_out/ω_in = cos α / (1 − sin²α sin²θ)`. Equal angles and a 90° fork make the double joint's speed ratio 1.

## Unit IV

Uniform velocity, simple harmonic motion and uniform acceleration and retardation are evaluated over rise, dwell, return and outer dwell. A knife-edge cam has radius base + s. A roller cam offsets the pitch curve inward by the roller radius and is refused when the roller is larger than the local curvature. A flat-faced cam is the envelope of the face; the contact offset is ds/dθ, and a concave law is refused. The wedge uses s = (lift / stroke) × x. The cylindrical cam is the same law drawn on the unwrapped circumference.

## Unit V

External spur centre distance is m(z1 + z2)/2, and the drawn flank is an involute of the base circle. Helical centre distance uses the normal module and cos of the helix angle. Bevel pitch angles use the shaft angle; at 90°, tan γ = z1/z2. A worm's speed ratio is starts / wheel teeth and its lead is starts × π × axial module. The worm diameter on screen is a display size.

One external mesh has train value −z1/z2. A compound train of two external meshes has ω4/ω1 = (z1/z2)×(z3/z4). A reverted train is drawn only when z1 + z2 = z3 + z4. With the ring fixed, the epicyclic carrier ratio is z_sun / (z_sun − z_ring). Sliding velocity is zero at the pitch point. A 20° full-depth pinion needs 18 teeth against a rack; fewer teeth is a warning, not a blocked value.

## Quiz and reports

Each course outcome has three questions. Submitting a quiz stores the score in the local database. The PDF report includes the mechanism drawing, the displacement graph, the objective, the procedure, the governing equations and the saved observation. The figures are drawn from the saved parameters, not captured from the screen.

## Still open

The worm diameter on screen is a display size, because the syllabus parameters do not fix it. Changing `CONTENT_REVISION` (now `unit1-examples-r1`) rebuilds the database and clears saved observations and quiz scores. The Windows build is a portable folder, not an Inno Setup installer. The iPad file is a steering viewer, not the full quiz and report laboratory.
