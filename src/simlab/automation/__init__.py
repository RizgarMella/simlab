"""Automation scripts for reactor operations.

Provides the go-critical automaton that automates the startup procedure
by withdrawing rods in adaptive bursts while monitoring neutron count rate
and reactivity for criticality detection.
"""

from simlab.automation.go_critical import GoCriticalAutomaton, GoCriticalPhase

__all__ = ["GoCriticalAutomaton", "GoCriticalPhase"]
