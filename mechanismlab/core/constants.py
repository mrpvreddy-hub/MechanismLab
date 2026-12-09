"""Course identity taken from the R25 A9313 syllabus document."""

COLLEGE = "Vardhaman College of Engineering"
AUTHOR = "Dr. PV Reddy"
DEPARTMENT = "Mechanical Engineering"
PROGRAMME = "B.Tech. Mechanical Engineering"
REGULATION = "R25"
SEMESTER = "II B.Tech. II Semester"
COURSE_CODE = "A9313"
COURSE_TITLE = "Kinematics of Machinery"
PREREQUISITE = "A9303 – Engineering Mechanics"

APP_TITLE = "MechanismLab – Kinematics of Machinery"
APP_SHORT = "MechanismLab"

# The syllabus table merges CI / LI headers inconsistently.
# The numeric row is read as L, T, P, SL, H, C, CIE, SEE, Total.
# L + T + P + SL = 45 + 0 + 0 + 45 = 90, which matches H.
SCHEME = {
    "lecture_hours": 45,
    "tutorial_hours": 0,
    "practical_hours": 0,
    "self_learning_hours": 45,
    "total_hours": 90,
    "credits": 3,
    "cie": 40,
    "see": 60,
    "total_marks": 100,
}

# Official course-outcome statements from the A9313 syllabus table.
# These differ from a swapped numbering sometimes used in briefing notes:
# A9313.2 is analysis, A9313.3 is selection, A9313.4 is gears, A9313.5 is cams.
OUTCOMES = (
    (
        "A9313.1",
        "Explain the principles of kinematic links, pairs, and their classification, "
        "Inversions and planar mechanisms.",
        "Unit I",
    ),
    (
        "A9313.2",
        "Analyze the planar mechanisms for position, velocity and acceleration.",
        "Units II and III",
    ),
    (
        "A9313.3",
        "Select planar four bar and slider crank mechanisms for specified kinematic conditions.",
        "Units I to III",
    ),
    (
        "A9313.4",
        "Evaluate gear tooth geometry and select appropriate gears for the required applications.",
        "Unit V",
    ),
    (
        "A9313.5",
        "Choose the cams and followers for specified motion profiles.",
        "Unit IV",
    ),
)

TEXTBOOKS = (
    "S. S. Rattan (2009), Theory of Machines and Mechanisms, 3rd edition, Tata McGraw-Hill.",
    "Thomas Bevan (2012), Theory of Machines, 3rd edition, CBS Publishers.",
    "V. P. Singh (2012), Theory of Machines, 3rd edition, Dhanpat Rai & Co.",
    "R. K. Bansal (2010), Theory of Machines, 5th edition, Lakshmi Publications.",
    "R. L. Norton (2011), Kinematics and Dynamics of Machinery, Tata McGraw-Hill.",
    "A. Ghosh and A. K. Mallick, Theory of Mechanisms and Machines, Affiliated East-West.",
    "R. S. Khurmi and J. K. Gupta (2010), Theory of Machines, S. Chand.",
    "Jagadish Lal (2006), Theory of Mechanisms and Machines, 2nd edition, Metropolitan.",
)

CONTENT_REVISION = "unit1-examples-r1"
