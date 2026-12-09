"""Diagram and graph images for a saved experiment report."""

from __future__ import annotations

from pathlib import Path

from matplotlib.figure import Figure

from mechanismlab.kinematics.input_motion import input_omega, revolution_period
from mechanismlab.models.registry import model_for
from mechanismlab.plotting.series import build_series, sample_times


def save_report_figures(directory: Path, code: str, params: dict) -> tuple[Path | None, Path | None]:
    """Draw the mechanism and its displacement graph. Returns the two PNG paths."""
    model = model_for(code, params)
    if model is None:
        return None, None
    directory.mkdir(parents=True, exist_ok=True)
    omega, _source = input_omega(params)
    theta0 = float(params.get("theta0_deg", 0.0))
    frame = model.evaluate(0.0, theta0, omega, 1)
    diagram = directory / "diagram.png"
    graph = directory / "graph.png"
    _draw_frame(diagram, frame.links, frame.pivots, frame.message)
    period = revolution_period(omega)
    times = sample_times(0.0, period, max(period / 180.0, 0.01))
    columns = build_series(times, theta0, omega, 1, lambda time: model.evaluate(time, theta0, omega, 1))
    _draw_graph(graph, columns)
    return diagram, graph


def _draw_frame(path: Path, links, pivots, message: str) -> None:
    figure = Figure(figsize=(7.2, 4.2), dpi=120)
    axis = figure.add_subplot(111)
    colours = {"input": "#0F4C81", "coupler": "#0F766E", "output": "#9A3412", "ground": "#4B5563"}
    for link in links:
        axis.plot(
            [link.x1, link.x2],
            [link.y1, link.y2],
            color=colours.get(link.role, "#0F4C81"),
            linewidth=1.4,
        )
    if pivots:
        axis.scatter(
            [pivot.x for pivot in pivots],
            [pivot.y for pivot in pivots],
            c="#1C2833",
            s=18,
            zorder=3,
        )
    axis.set_aspect("equal", adjustable="datalim")
    axis.set_xlabel("x (mm)")
    axis.set_ylabel("y (mm)")
    axis.set_title(message[:110])
    figure.tight_layout()
    figure.savefig(path)
    figure.clear()


def _draw_graph(path: Path, columns: dict) -> None:
    figure = Figure(figsize=(7.2, 3.4), dpi=120)
    axis = figure.add_subplot(111)
    axis.plot(columns["time_s"], columns["x_mm"], label="x")
    axis.plot(columns["time_s"], columns["y_mm"], label="y")
    axis.set_xlabel("Time (s)")
    axis.set_ylabel("Position (mm)")
    axis.set_title("Displacement over one input revolution")
    axis.legend()
    figure.tight_layout()
    figure.savefig(path)
    figure.clear()
