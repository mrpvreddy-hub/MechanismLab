# MechanismLab

Offline desktop laboratory for A9313 Kinematics of Machinery, Vardhaman College of Engineering, B.Tech Mechanical Engineering, regulation R25.

Developed by Dr. PV Reddy, Vardhaman College of Engineering.

Units I to V are interactive kinematic models, including Hart's inversor and Klein's acceleration chord. The drawing can be shown as a solid 3D view. Steering topics are a left turn seen from above, with the inner wheel turning more than the outer wheel. The quiz covers the five course outcomes. A PDF report includes the drawing, the displacement graph, the equations and the saved observation. A portable Windows build is `dist/MechanismLab/MechanismLab.exe` after `build_windows.bat`. The rotating-crank pipeline check on the dashboard is a software test, not a syllabus mechanism.

The iPad page is `ipad/MechanismLab.html`. Apple does not accept a Windows program as an iPad app. Open that file in Safari and use Share, then Add to Home Screen. It teaches the steering gears with the same correct-steering equation as the desktop laboratory.

## Run

From this folder, after the virtual environment exists:

```
.\.venv\Scripts\python.exe run.py
```

Or double-click `run.bat`.

Python 3.11 is required. Create the environment and install the libraries with:

```
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Tests

```
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe scripts\smoke_phase1.py
```

The database file is `data/mechanismlab.db`. Exports go to `exports/`. The log is `logs/mechanismlab.log`.

See `DEVELOPMENT_PLAN.md` for the architecture and `PROJECT_STATUS.md` for what is finished.
