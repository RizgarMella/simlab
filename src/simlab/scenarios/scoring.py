"""Scenario scoring framework: base class, score report, and score entries.

Provides the ScenarioScorer base class and supporting types for
evaluating operator performance during scenario execution.

The scoring system uses the read-only observer pattern (same as the alarm
system): scorers read reactor state each frame but NEVER modify it.
All timing uses sim_time exclusively -- never wall-clock time -- so scores
are independent of time warp settings.

Each scenario defines a scorer subclass that:
    - Accumulates per-category metrics during update() (called each frame)
    - Produces a ScoreReport on finalize() (called at scenario completion)
    - Uses linear interpolation for score curves (0-100 range)

Exports:
    ScoreEntry       - NamedTuple for a single scoring category result
    ScoreReport      - Dataclass with entries list, total property, format_lines()
    ScenarioScorer   - Base class for per-scenario scoring
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from simlab.engine.simulation import Simulator


class ScoreEntry(NamedTuple):
    """A single scoring category result.

    Attributes:
        category: Category name (e.g., "TIME TO CRITICAL").
        score: Score value from 0 to 100.
        weight: Category weight from 0.0 to 1.0 for weighted average.
        detail: Human-readable explanation (e.g., "145s", "MAX 52.3%").
    """

    category: str
    score: float
    weight: float
    detail: str


@dataclass
class ScoreReport:
    """Final score report after scenario completion.

    Collects ScoreEntry results and computes a weighted total.
    Formats output for 80-column event log display.

    Attributes:
        entries: List of per-category score entries.
    """

    entries: list[ScoreEntry] = field(default_factory=list)

    @property
    def total(self) -> float:
        """Weighted average score (0-100).

        Returns sum(score * weight) / sum(weight), or 0.0 if no entries
        or total weight is zero.
        """
        if not self.entries:
            return 0.0
        total_weight = sum(e.weight for e in self.entries)
        if total_weight == 0:
            return 0.0
        return sum(e.score * e.weight for e in self.entries) / total_weight

    def format_lines(self) -> list[str]:
        """Format score report for event log display.

        Produces lines fitting within 80 columns::

            --- PERFORMANCE SCORE ---
              CATEGORY             XX.X / 100  detail text
              ...
              TOTAL                XX.X / 100
            ----------------------------------------

        Returns:
            List of formatted strings for display.
        """
        lines = ["--- PERFORMANCE SCORE ---"]
        for entry in self.entries:
            lines.append(
                f"  {entry.category:<20s} {entry.score:5.1f} / 100  {entry.detail}"
            )
        lines.append(f"  {'TOTAL':<20s} {self.total:5.1f} / 100")
        lines.append("-" * 40)
        return lines


class ScenarioScorer:
    """Base class for per-scenario scoring.

    Subclasses override update() and finalize() to implement
    scenario-specific scoring criteria. The scorer is a pure observer:
    it reads reactor state but never modifies it.

    This is a regular class (not a dataclass) for inheritance convenience.
    """

    def update(self, sim: Simulator, dt: float) -> None:
        """Called each frame with current simulator state and elapsed sim dt.

        Subclasses accumulate scoring metrics here by reading sim.state.
        Base implementation is a no-op.

        Args:
            sim: Simulator instance to observe (read-only).
            dt: Elapsed simulation time this frame (sim-seconds).
        """

    def finalize(self, sim: Simulator) -> ScoreReport:
        """Produce final score report on scenario completion.

        Called once when the scenario ends (success or failure).
        Base implementation returns an empty ScoreReport.

        Args:
            sim: Simulator instance at completion time.

        Returns:
            ScoreReport with per-category entries and weighted total.
        """
        return ScoreReport()


# ---------------------------------------------------------------------------
# Self-test
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    print("=" * 60)
    print("Scoring Framework Self-Test")
    print("=" * 60)

    # Test 1: ScoreReport with 3 equal-weight entries
    report = ScoreReport(entries=[
        ScoreEntry("CATEGORY A", 80.0, 0.33, "detail A"),
        ScoreEntry("CATEGORY B", 60.0, 0.33, "detail B"),
        ScoreEntry("CATEGORY C", 100.0, 0.34, "detail C"),
    ])
    expected_total = (80.0 * 0.33 + 60.0 * 0.33 + 100.0 * 0.34) / (0.33 + 0.33 + 0.34)
    assert abs(report.total - expected_total) < 0.01, (
        f"Total should be ~{expected_total:.2f}, got {report.total:.2f}"
    )
    print(f"\n  Test 1: Weighted total = {report.total:.2f} (expected {expected_total:.2f})")
    print("  PASS: Weighted average computed correctly")

    # Test 2: format_lines produces expected structure
    lines = report.format_lines()
    assert lines[0] == "--- PERFORMANCE SCORE ---", f"Header wrong: {lines[0]}"
    assert len(lines) == 6, f"Expected 6 lines (header + 3 entries + total + separator), got {len(lines)}"
    assert "TOTAL" in lines[-2], f"Second-to-last line should contain TOTAL: {lines[-2]}"
    assert lines[-1] == "-" * 40, f"Last line should be separator: {lines[-1]}"
    print("\n  Test 2: format_lines structure:")
    for line in lines:
        print(f"    {line}")
    print("  PASS: Format lines match expected structure")

    # Test 3: Empty report returns 0.0
    empty = ScoreReport()
    assert empty.total == 0.0, f"Empty report total should be 0.0, got {empty.total}"
    print(f"\n  Test 3: Empty report total = {empty.total}")
    print("  PASS: Empty report returns 0.0")

    # Test 4: Zero-weight entries return 0.0
    zero_weight = ScoreReport(entries=[
        ScoreEntry("ZERO", 50.0, 0.0, "zero weight"),
    ])
    assert zero_weight.total == 0.0, f"Zero-weight total should be 0.0, got {zero_weight.total}"
    print(f"\n  Test 4: Zero-weight report total = {zero_weight.total}")
    print("  PASS: Zero-weight entries return 0.0")

    # Test 5: ScenarioScorer base returns empty report
    scorer = ScenarioScorer()
    base_report = scorer.finalize(None)  # type: ignore[arg-type]
    assert len(base_report.entries) == 0, f"Base scorer should return empty report"
    print(f"\n  Test 5: Base scorer entries = {len(base_report.entries)}")
    print("  PASS: Base scorer returns empty report")

    # Test 6: Lines fit within 80 columns
    wide_report = ScoreReport(entries=[
        ScoreEntry("LONG CATEGORY NAME", 99.9, 0.5, "MAX 1234.5 C VERY LONG"),
        ScoreEntry("ANOTHER CATEGORY", 50.0, 0.5, "detail text here"),
    ])
    for line in wide_report.format_lines():
        assert len(line) <= 80, f"Line exceeds 80 cols ({len(line)}): {line}"
    print("\n  Test 6: All lines fit within 80 columns")
    print("  PASS: Format width constraint satisfied")

    print("\n  All assertions passed!")
    print("=" * 60)
