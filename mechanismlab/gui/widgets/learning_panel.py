"""Syllabus notes for the open topic."""

import html

from PySide6.QtWidgets import QTextBrowser

from mechanismlab.education import SECTIONS


class LearningPanel(QTextBrowser):
    def __init__(self) -> None:
        super().__init__()
        self.setOpenExternalLinks(False)
        self._sections: dict[str, str] = {}
        self._hide_equations = False

    def set_learning(self, sections: dict[str, str]) -> None:
        self._sections = sections
        self._render()

    def set_equations_hidden(self, hidden: bool) -> None:
        self._hide_equations = hidden
        self._render()

    def _render(self) -> None:
        parts = ["<body style='font-family: Segoe UI; font-size: 14px;'>"]
        for key, title in SECTIONS:
            body = self._sections.get(key, "")
            if key == "governing_equations" and self._hide_equations:
                body = "Hidden for the demonstration. Turn the control off to show the equations again."
            safe = html.escape(body).replace("\n", "<br>")
            parts.append(f"<h3>{html.escape(title)}</h3><p>{safe}</p>")
        parts.append("</body>")
        self.setHtml("".join(parts))
