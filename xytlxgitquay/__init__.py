
"""XytlxGitQuay • Independent Git desktop client."""
from .git import Repo, Problem, demo

VERSION = "0.1.1"


def launch(window):
    from .ui import App
    return App(window)
