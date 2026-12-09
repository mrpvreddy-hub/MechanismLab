"""Render MECHANISM_REGISTRY.md from the catalog so the two cannot drift."""

from mechanismlab.data.catalog import MECHANISMS, UNITS

_CHECKS = {
    "four_bar": "Grashof class",
    "watt_line": "Grashof class; equal side links",
    "tchebicheff": "Grashof class",
    "roberts": "Grashof class",
    "grasshopper": "Grashof class",
    "slider_family": "Full-rotation condition r < l",
    "slotted_qrm": "Time ratio; lever reach",
    "whitworth": "Proportion r > d",
    "peaucellier": "Long link longer than the rhombus side",
    "hart": "Long pair longer than the short pair",
    "scott_russell": "Equal moving links",
    "pantograph": "Scale equals the arm ratio",
    "hooke_double": "Equal angles and 90° forks",
    "cam_roller": "Angle closure; prime circle",
    "cam_knife": "Angle closure; prime circle",
    "cam_flat": "Angle closure; prime circle",
    "follower_roller": "Prime circle",
    "follower_knife": "Prime circle",
    "follower_flat": "Prime circle",
    "cam_terms": "Angle closure",
    "cam_type": "Angle closure, when the four angles are stored",
    "follower_motion": "Angle closure",
    "spur": "External centre distance",
    "simple_train": "External centre distance",
    "gear_study": "External centre distance",
    "reverted_train": "Equal centre distances",
    "epicyclic": "Annular mesh identity",
}


def render_registry_markdown() -> str:
    lines = [
        "# MechanismLab registry",
        "",
        "Syllabus: Vardhaman College of Engineering, B.Tech Mechanical Engineering, regulation R25, course A9313 Kinematics of Machinery.",
        "",
        "Status values: `not_started`, `in_progress`, `implemented`, `validated`.",
        "A topic is not marked `implemented` or `validated` until its coordinates come from a tested kinematic model.",
        "Every syllabus topic below is a tested kinematic model. The rotating-crank pipeline check is not a syllabus topic and is not listed here.",
        "",
        "Spelling in the syllabus column is the wording of the college document. The display name uses the ordinary engineering spelling.",
        "",
        "Foundation check means a relation the Phase 1 program evaluates and tests. It is not the full position, velocity and acceleration model.",
        "",
    ]
    by_unit = {unit["code"]: unit for unit in UNITS}
    current = None
    for item in MECHANISMS:
        if item["unit"] != current:
            current = item["unit"]
            unit = by_unit[current]
            lines.append(f"## Unit {unit['number']} — {unit['title']}")
            lines.append("")
            lines.append(f"Outcomes: {unit['outcomes']}")
            lines.append("")
            lines.append("| Code | Module | Display name | Syllabus wording | Phase | Status | DOF | Foundation check |")
            lines.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
        dof = "—" if item["dof"] is None else str(item["dof"])
        check = _CHECKS.get(item["category"], "Prescribed input only")
        lines.append(
            f"| `{item['code']}` | {item['module']} | {item['name']} | {item['syllabus_name']} | {item['phase']} | {item['status']} | {dof} | {check} |"
        )
    lines.append("")
    lines.append(f"Topic count: {len(MECHANISMS)}.")
    lines.append("")
    return "\n".join(lines)
