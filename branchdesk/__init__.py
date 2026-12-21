
"""BranchDesk • Independent Git desktop client."""
from .git import Repo, Problem, demo

VERSION = "0.1.0"


def launch(window):
    from .ui import App
    return App(window)
