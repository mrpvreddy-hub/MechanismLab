"""Which syllabus topics have a tested kinematic model."""

from __future__ import annotations

from mechanismlab.kinematics.input_motion import prescribed_motion
from mechanismlab.models.assemble import frame_for

VALIDATED = frozenset({
    "link-classification", "rigid-link", "flexible-link", "fluid-link",
    "mechanism-and-machine", "kinematic-chain", "inversion-principle",
    "sliding-pair", "turning-pair", "rolling-pair", "screw-pair", "spherical-pair",
    "lower-pair", "higher-pair", "open-pair", "closed-pair",
    "completely-constrained", "incompletely-constrained", "partially-constrained",
    "successfully-constrained",
    "beam-engine", "locomotive-coupling-rod", "watt-indicator",
    "pendulum-pump", "oscillating-cylinder", "rotary-ic-engine",
    "crank-slotted-lever", "whitworth-qrm",
    "elliptical-trammel", "scotch-yoke", "oldham-coupling",
    "peaucellier", "hart", "scott-russell",
    "grasshopper", "watt-straight-line", "tchebicheff", "roberts", "pantograph",
    "relative-velocity", "graphical-velocity", "acceleration-diagram", "link-motion",
    "four-bar-analysis", "instantaneous-centres", "centroids-axodes", "relative-motion",
    "slider-crank-analysis", "kleins-construction", "coriolis",
    "correct-steering", "davis-steering", "ackermann-steering",
    "hooke-single", "hooke-double", "universal-coupling",
    "cam-terminology", "radial-cam", "cylindrical-cam", "wedge-cam",
    "knife-edge-follower", "roller-follower-type", "flat-faced-follower-type",
    "uniform-velocity-motion", "shm-motion", "uar-motion",
    "cam-knife-edge", "cam-roller", "cam-flat-faced",
    "friction-wheels", "spur-gears", "helical-gears", "bevel-gears", "worm-gears",
    "law-of-gearing", "involute-profile", "cycloidal-profile", "gear-sliding", "gear-interference",
    "simple-gear-train", "compound-gear-train", "reverted-train", "epicyclic-train",
})


class LinkageModel:
    """Evaluate one syllabus topic. ``params`` is the dictionary the panel edits."""

    def __init__(self, code: str, params: dict):
        self.code = code
        self.params = params

    def evaluate(self, time_s: float, theta0_deg: float, omega_mag: float, rotation_sign: int):
        theta, omega, alpha = prescribed_motion(theta0_deg, omega_mag, rotation_sign, time_s)
        frame = frame_for(self.code, self.params, time_s, theta, omega, alpha)
        if frame is None:
            raise KeyError(self.code)
        return frame


def model_for(code: str, params: dict) -> LinkageModel | None:
    if code not in VALIDATED:
        return None
    return LinkageModel(code, params)
