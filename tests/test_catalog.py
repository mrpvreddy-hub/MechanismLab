"""Catalog defaults stay inside the limits the checks understand."""

from mechanismlab.data.catalog import MECHANISMS, UNITS
from mechanismlab.kinematics.checks import derived_solutions


def test_five_units_and_unique_codes():
    assert [unit["code"] for unit in UNITS] == ["U1", "U2", "U3", "U4", "U5"]
    codes = [item["code"] for item in MECHANISMS]
    assert len(codes) == len(set(codes))
    assert len(codes) >= 80


def test_every_topic_has_the_learning_sections_and_a_speed():
    required = {
        "introduction",
        "objective",
        "construction",
        "working_principle",
        "links_and_joints",
        "degree_of_freedom",
        "governing_equations",
        "applications",
        "advantages",
        "limitations",
        "engineering_observations",
        "numerical_example",
        "practical_experiment",
    }
    for item in MECHANISMS:
        assert required <= item["learning"].keys()
        keys = {param["key"] for param in item["params"]}
        assert keys & {"omega_rad_s", "cam_rpm", "shaft_rpm"}
        assert item["status"] in {"not_started", "validated"}


def test_named_mechanisms_from_the_syllabus_are_present():
    codes = {item["code"] for item in MECHANISMS}
    expected = {
        "beam-engine",
        "locomotive-coupling-rod",
        "watt-indicator",
        "pendulum-pump",
        "oscillating-cylinder",
        "rotary-ic-engine",
        "crank-slotted-lever",
        "whitworth-qrm",
        "elliptical-trammel",
        "scotch-yoke",
        "oldham-coupling",
        "peaucellier",
        "hart",
        "scott-russell",
        "grasshopper",
        "watt-straight-line",
        "tchebicheff",
        "roberts",
        "pantograph",
        "slider-crank-analysis",
        "kleins-construction",
        "coriolis",
        "davis-steering",
        "ackermann-steering",
        "hooke-single",
        "hooke-double",
        "universal-coupling",
        "radial-cam",
        "cylindrical-cam",
        "wedge-cam",
        "cam-knife-edge",
        "cam-roller",
        "cam-flat-faced",
        "uniform-velocity-motion",
        "shm-motion",
        "uar-motion",
        "spur-gears",
        "helical-gears",
        "bevel-gears",
        "worm-gears",
        "involute-profile",
        "cycloidal-profile",
        "simple-gear-train",
        "compound-gear-train",
        "reverted-train",
        "epicyclic-train",
        "friction-wheels",
        "law-of-gearing",
        "gear-interference",
    }
    assert expected <= codes


def test_default_checks_accept_the_catalog_proportions():
    for item in MECHANISMS:
        params = {param["key"]: param["value"] for param in item["params"]}
        for solution in derived_solutions(item["category"], params):
            assert solution.ok, f"{item['code']}: {solution.final_answer}"
