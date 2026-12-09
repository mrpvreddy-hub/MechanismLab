"""Errors a student or faculty member can act on."""


class MechanismLabError(Exception):
    """Base class for expected MechanismLab failures."""


class ValidationError(MechanismLabError):
    """An input is outside the range the model will accept."""


class ConfigurationError(MechanismLabError):
    """The links or gears cannot be assembled with the given sizes."""


class SingularConfigurationError(MechanismLabError):
    """The position is reachable but the velocity solution is not unique."""


class ConvergenceError(MechanismLabError):
    """A numerical solver did not reach a solution."""
