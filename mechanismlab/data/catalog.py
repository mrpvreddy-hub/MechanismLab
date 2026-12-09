"""Syllabus catalog: units, outcomes and every mechanism."""

from mechanismlab.core.constants import OUTCOMES
from mechanismlab.data.topics_unit1 import MECHANISMS as U1
from mechanismlab.data.topics_unit2 import MECHANISMS as U2
from mechanismlab.data.topics_unit3 import MECHANISMS as U3
from mechanismlab.data.topics_unit4 import MECHANISMS as U4
from mechanismlab.data.topics_unit5 import MECHANISMS as U5

UNITS = [
    {
        "code": "U1",
        "number": 1,
        "title": "Fundamentals and Mechanism Inversions",
        "summary": (
            "Links, kinematic pairs, constrained motion, machines and inversions of the "
            "four-bar, single slider-crank and double slider-crank chains."
        ),
        "outcomes": "A9313.1, A9313.3",
    },
    {
        "code": "U2",
        "number": 2,
        "title": "Straight-Line Mechanisms and Kinematics",
        "summary": (
            "Exact and approximate straight-line mechanisms, the pantograph, velocity and "
            "acceleration diagrams, and instantaneous centres."
        ),
        "outcomes": "A9313.2, A9313.3",
    },
    {
        "code": "U3",
        "number": 3,
        "title": "Kinematic Analysis and Steering",
        "summary": (
            "Slider-crank analysis, Klein's construction, Coriolis acceleration, "
            "steering gears and Hooke's joint."
        ),
        "outcomes": "A9313.2, A9313.3",
    },
    {
        "code": "U4",
        "number": 4,
        "title": "Cams and Followers",
        "summary": (
            "Cam and follower types, uniform velocity, simple harmonic motion, "
            "uniform acceleration and retardation, and cam profiles."
        ),
        "outcomes": "A9313.5",
    },
    {
        "code": "U5",
        "number": 5,
        "title": "Gears and Gear Trains",
        "summary": (
            "Friction wheels, spur, helical, bevel and worm gears, involute and cycloidal "
            "teeth, interference, and simple, compound, reverted and epicyclic trains."
        ),
        "outcomes": "A9313.4",
    },
]

MECHANISMS = U1 + U2 + U3 + U4 + U5
COURSE_OUTCOMES = [
    {"code": code, "statement": statement, "unit_scope": scope}
    for code, statement, scope in OUTCOMES
]
