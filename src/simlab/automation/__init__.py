"""Automation scripts for reactor operations.

Provides automation state machines for reactor startup (go-critical),
power ascension, and load following.  The AutomationManager enforces
mutual exclusion -- only one automation script can be active at a time --
and provides a unified abort mechanism.
"""

from simlab.automation.go_critical import GoCriticalAutomaton, GoCriticalPhase
from simlab.automation.load_follow import LoadFollowAutomaton, LoadFollowPhase
from simlab.automation.manager import AutomationManager
from simlab.automation.power_ascension import PowerAscensionAutomaton, PowerAscensionPhase

__all__ = [
    "GoCriticalAutomaton",
    "GoCriticalPhase",
    "PowerAscensionAutomaton",
    "PowerAscensionPhase",
    "LoadFollowAutomaton",
    "LoadFollowPhase",
    "AutomationManager",
]
