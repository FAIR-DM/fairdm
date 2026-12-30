"""A cell that a spreadsheet would run as a formula is written as text and read back as it was."""

import pytest

from fairdm.contrib.import_export.formulas import FormulaGuard

TRIGGERED = ["=1+1", "+1", "-1", "@SUM(A1)", "\tcell", "\rcell", "'=1+1", "''-1"]
PLAIN = ["", "granite", "a=b", "'quoted'", "'", "5"]


class TestNeutralise:
    @pytest.mark.parametrize("value", TRIGGERED)
    def test_a_cell_that_could_run_gets_a_quote_in_front(self, value):
        assert FormulaGuard.neutralise(value) == "'" + value

    @pytest.mark.parametrize("value", [*PLAIN, None, 5, 2.5])
    def test_any_other_cell_is_left_alone(self, value):
        assert FormulaGuard.neutralise(value) == value


class TestRestore:
    @pytest.mark.parametrize("value", [*TRIGGERED, *PLAIN])
    def test_what_an_export_wrote_reads_back_unchanged(self, value):
        assert FormulaGuard.restore(FormulaGuard.neutralise(value)) == value

    @pytest.mark.parametrize("value", ["=1+1", "'text", "''"])
    def test_a_cell_without_the_guard_is_left_alone(self, value):
        assert FormulaGuard.restore(value) == value
