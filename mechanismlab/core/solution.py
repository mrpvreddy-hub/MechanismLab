"""Worked-solution record shown beside every calculation."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class WorkedSolution:
    """Input, equation, substitution, intermediate values and a final answer.

    ``ok`` is False when the geometry cannot be assembled or a required
    identity is not satisfied. A valid non-Grashof linkage is still ``ok``.
    """

    title: str
    inputs: list[tuple[str, str]]
    equations: list[str]
    substitution: list[str]
    intermediate: list[str]
    final_answer: str
    notes: list[str] = field(default_factory=list)
    ok: bool = True

    def as_text(self) -> str:
        lines = [self.title, ""]
        lines.append("Input data")
        for label, value in self.inputs:
            lines.append(f"  {label}: {value}")
        lines.append("")
        lines.append("Governing equations")
        lines.extend(f"  {line}" for line in self.equations)
        lines.append("")
        lines.append("Substitution")
        lines.extend(f"  {line}" for line in self.substitution)
        if self.intermediate:
            lines.append("")
            lines.append("Intermediate results")
            lines.extend(f"  {line}" for line in self.intermediate)
        lines.append("")
        lines.append(f"Final answer: {self.final_answer}")
        for note in self.notes:
            lines.append(f"Note: {note}")
        return "\n".join(lines)
