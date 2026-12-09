"""Playback clock. It does not compute mechanism coordinates."""

from __future__ import annotations

from mechanismlab.core.exceptions import ValidationError


class Playback:
    """Time base for one revolution, a single pass, or continuous running.

    ``play_direction`` is the direction of time while the animation plays.
    Rotation sense of the machine is separate and lives with the input motion.
    """

    def __init__(self) -> None:
        self.time_s = 0.0
        self.playing = False
        self.speed = 1.0
        self.play_direction = 1
        self.mode = "loop"
        self.step_s = 0.02
        self.period_s = 1.0

    def set_speed(self, speed: float) -> None:
        if speed <= 0:
            raise ValidationError("Animation speed must be positive.")
        self.speed = float(speed)

    def set_step(self, step_s: float) -> None:
        if step_s <= 0:
            raise ValidationError("The time step must be positive.")
        self.step_s = float(step_s)

    def set_mode(self, mode: str) -> None:
        if mode not in {"loop", "single", "continuous"}:
            raise ValidationError("Animation mode must be loop, single cycle, or continuous.")
        self.mode = mode

    def set_period(self, period_s: float) -> None:
        if period_s <= 0:
            raise ValidationError("The motion period must be positive.")
        self.period_s = float(period_s)

    def play(self) -> None:
        if self.mode == "single" and self.play_direction > 0 and self.time_s >= self.period_s:
            self.time_s = 0.0
        if self.mode == "single" and self.play_direction < 0 and self.time_s <= 0:
            self.time_s = self.period_s
        self.playing = True

    def pause(self) -> None:
        self.playing = False

    def stop(self) -> None:
        self.playing = False
        self.time_s = 0.0

    def step_forward(self) -> None:
        self.playing = False
        self._move(self.step_s)

    def step_back(self) -> None:
        self.playing = False
        self._move(-self.step_s)

    def advance_wall(self, wall_dt: float) -> None:
        if not self.playing or wall_dt <= 0:
            return
        self._move(self.play_direction * self.speed * wall_dt)

    def set_fraction(self, fraction: float) -> None:
        fraction = min(1.0, max(0.0, fraction))
        self.time_s = fraction * self.period_s

    def fraction(self) -> float:
        if self.mode == "continuous":
            return (self.time_s % self.period_s) / self.period_s
        if self.period_s <= 0:
            return 0.0
        return min(1.0, max(0.0, self.time_s / self.period_s))

    def _move(self, delta_s: float) -> None:
        self.time_s += delta_s
        self._apply_mode(delta_s)

    def _apply_mode(self, delta_s: float) -> None:
        if self.mode == "loop":
            self.time_s %= self.period_s
            if self.time_s < 0:
                self.time_s += self.period_s
            return
        if self.mode == "continuous":
            if self.time_s < 0:
                self.time_s = 0.0
                self.playing = False
            return
        if self.time_s >= self.period_s:
            self.time_s = self.period_s
            self.playing = False
        elif self.time_s <= 0:
            self.time_s = 0.0
            if delta_s < 0:
                self.playing = False
