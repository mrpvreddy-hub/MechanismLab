"""Worked cases from the Unit I introduction lecture.

The mobility numbers are not stored here. Each degree-of-freedom case is
passed through planar_mobility, which is the equation the tests check.
A joint where three links meet is counted as two binary joints.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DofExample:
    title: str
    picture: str
    n: int
    j1: int
    j2: int = 0

    @property
    def mobility(self) -> int:
        return 3 * (self.n - 1) - 2 * self.j1 - self.j2


DOF_EXAMPLES: tuple[DofExample, ...] = (
    DofExample(
        "Triangle on a fixed base",
        "Two bars and the ground form a triangle, with a turning pair at each corner. "
        "n = 3 and j1 = 3. Nothing can move, so this is a structure, like a roof truss.",
        n=3,
        j1=3,
    ),
    DofExample(
        "Four-bar chain",
        "Four links and four turning pairs: the crank, coupler, rocker and frame of the lecture figure. "
        "n = 4 and j1 = 4. One input, the crank angle, places every link.",
        n=4,
        j1=4,
    ),
    DofExample(
        "Slider-crank chain",
        "Frame, crank, connecting rod and slider. Three turning pairs and one sliding pair, so j1 = 4. "
        "The pendulum pump, the oscillating cylinder and the rotary engine are this same count with a different link fixed.",
        n=4,
        j1=4,
    ),
    DofExample(
        "Six-bar linkage on one frame",
        "The lecture figure with three pivots on the ground and six numbered links. "
        "Count n = 6 and seven turning pairs.",
        n=6,
        j1=7,
    ),
    DofExample(
        "Three bars meeting at one pin",
        "Three bars run from a common pin down to three pivots on the ground. "
        "The common pin joins three links, so it counts as two binary joints. "
        "n = 4 and j1 = 5.",
        n=4,
        j1=5,
    ),
    DofExample(
        "Cam with a roller that can spin",
        "Frame, cam, roller and follower. Three turning pairs, plus the cam touching the roller, which is a higher pair. "
        "n = 4, j1 = 3, j2 = 1. The second freedom is only the roller spinning on its own pin.",
        n=4,
        j1=3,
        j2=1,
    ),
    DofExample(
        "Cam with the roller fixed to the follower",
        "The roller is welded to the follower, so that idle spin disappears. "
        "n = 3, two turning pairs, and one higher pair where the cam touches the follower.",
        n=3,
        j1=2,
        j2=1,
    ),
)


LECTURE_NOTES: dict[str, str] = {
    "link-classification": (
        "A rigid link keeps the distance between its elements, for example a crank or a lever. "
        "A flexible link carries tension only: a belt, a rope or a chain. "
        "A fluid link is oil or air sealed in a pipe, as in a hydraulic jack. "
        "A link with one element is unary, such as the bucket of an excavator. "
        "Two elements make a binary link, three a ternary link, and four a quaternary link."
    ),
    "mechanism-and-machine": (
        "Fix one link of a kinematic chain and the chain becomes a mechanism. A printing machine, a windscreen wiper and a robot arm are mechanisms. "
        "A machine does work as well as moving, so it transforms energy. "
        "A railway bridge or a roof truss is a structure: the members do not move relative to each other and they carry load only."
    ),
    "kinematic-chain": (
        "Work the four-bar from the lecture sheet. n = 4 links, including the frame, and j1 = 4 turning pairs. "
        "F = 3(4 − 1) − 2(4) = 1. One crank angle fixes the coupler and the rocker. "
        "The triangle beside it has n = 3 and j1 = 3, so F = 0. That triangle is a structure, not a mechanism. "
        "The same count is on Engineering calculations, under Lecture examples."
    ),
    "inversion-principle": (
        "One kinematic chain, several mechanisms. Fix the frame of a four-bar and a crank can rock a beam: the beam engine. "
        "Keep the frame but make opposite sides equal and both cranks turn together: the coupling rod of a locomotive. "
        "Fix a different link of the slider-crank chain and the cylinder rocks, or the cylinders revolve about a fixed crank."
    ),
    "sliding-pair": (
        "A sliding pair allows one translation and nothing else. "
        "The lecture examples are a piston in its cylinder, a crosshead on its guides, the ram of a shaper, and the tailstock on a lathe bed. "
        "Each has one degree of freedom."
    ),
    "turning-pair": (
        "A turning pair allows one rotation. "
        "The lecture examples are a lathe spindle in the headstock, and a bicycle wheel turning on its axle. "
        "Collars or shoulders stop the shaft from sliding out, so the motion is completely constrained."
    ),
    "rolling-pair": (
        "A wheel on a rail, a ball in a bearing, and a belt on a pulley are the lecture examples. "
        "Contact is a line or a point, so the pair is a higher pair. Pure rolling means the two surfaces have the same velocity at the contact."
    ),
    "screw-pair": (
        "A lathe lead screw in its nut, and a bolt in a nut, are screw pairs. "
        "One turn advances the nut by the lead, so rotation and translation are one freedom, not two."
    ),
    "spherical-pair": (
        "A ball-and-socket joint, a car mirror on its ball, and a pen stand are spherical pairs. "
        "The ball can swivel in three directions, so the pair has three degrees of freedom."
    ),
    "higher-pair": (
        "Gear teeth, a belt on a pulley, a ball bearing and a cam on its follower touch on a line or a point. "
        "That contact is a higher pair. In the planar count it is one j2 joint, not a turning pair."
    ),
    "completely-constrained": (
        "A square bar in a square hole can only slide. A shaft with a collar at each end, in a round hole, can only turn. "
        "The shape alone leaves one possible motion, whichever way the force is applied."
    ),
    "incompletely-constrained": (
        "A round shaft in a round hole can turn and can also slide. The two motions are not tied together. "
        "An automobile wheel that is free both to spin and to move along the axle is the same idea."
    ),
    "successfully-constrained": (
        "A shaft in a footstep bearing could lift, but its weight keeps it seated, so it only turns. "
        "An engine valve stays on its seat by the spring, and a piston stays on the cylinder axis because the connecting-rod force lies along the bore. "
        "The metal allows more than one motion; the force selects one."
    ),
    "beam-engine": (
        "The crank turns about a fixed centre. The beam rocks about a second fixed centre. "
        "A pump rod on the far end of the beam moves up and down. "
        "Count: n = 4, j1 = 4, F = 3(3) − 2(4) = 1. Play the model and watch the beam swing while the crank goes all the way round."
    ),
    "locomotive-coupling-rod": (
        "The two cranks are equal and the coupling rod equals the distance between the axles. "
        "Both wheels therefore turn together, and the rod stays parallel to the frame. "
        "The purpose is to carry rotation from one wheel to the other. "
        "At the flat positions the chain can fold either way, which is why the wheels must already be turning."
    ),
    "watt-indicator": (
        "The four links are the fixed frame, a short link, a long link, and the lever that carries the tracing point. "
        "As the mechanism moves, that tracing point stays close to a straight line for part of the stroke, which is what lets an indicator pencil record pressure. "
        "It is an approximate line, not an exact one."
    ),
    "pendulum-pump": (
        "The crank turns. The connecting rod swings about a pin fixed to the frame, like a pendulum, and the piston on the rod reciprocates. "
        "This is the bull engine: the slider-crank chain with the sliding member arranged as the driven pump. "
        "F = 3(4 − 1) − 2(4) = 1, because the sliding pair is still one lower pair."
    ),
    "oscillating-cylinder": (
        "The connecting-rod link is the fixed one. The piston is pinned to the crank, and the cylinder rocks on a trunnion so that it can follow the piston. "
        "One crank revolution therefore produces both the sliding of the piston and the oscillation of the cylinder."
    ),
    "rotary-ic-engine": (
        "The crank is the fixed link. Several cylinders lie in one plane and revolve about that fixed centre. "
        "Each piston still reciprocates inside its own cylinder. The lecture figure uses seven cylinders; the model lets you change that number."
    ),
    "crank-slotted-lever": (
        "The crank pin slides in the slotted lever, so the lever rocks about its fixed pivot and drives the ram. "
        "Cutting happens while the crank turns through the larger angle between the two extreme positions. "
        "The return happens through the smaller angle, so the ram comes back faster. "
        "The Results panel reports that time ratio from cos(θ_return / 2) = r / d."
    ),
    "elliptical-trammel": (
        "The two slots are the fixed axes. Let the bar make an angle θ with the horizontal, and let the tracing point lie at distance a from one slider and b from the other. "
        "Its coordinates are x = a cos θ and y = b sin θ. "
        "Dividing and adding the squares gives x²/a² + y²/b² = 1, which is an ellipse. "
        "a and b are the semi-axes. Set them equal and the path becomes a circle."
    ),
    "scotch-yoke": (
        "Fix one slider of the double slider-crank chain and the frame reciprocates as the crank turns. "
        "With the crank at angle θ the yoke moves by r sin θ from mid-stroke. "
        "At constant crank speed that displacement is simple harmonic: velocity rΩ cos θ and acceleration −rΩ² sin θ."
    ),
}


def lecture_note(code: str) -> str | None:
    return LECTURE_NOTES.get(code)
