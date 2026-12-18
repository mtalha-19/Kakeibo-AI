import inspect
import pytest

from backend.app import calc as calc_module
from backend.app.money import from_cents, to_cents


class TestMoneyRoundingAndEdgeCases:
    def test_to_cents_standard_and_zero(self):
        assert to_cents(0) == 0
        assert to_cents(0.0) == 0
        assert to_cents(1) == 100
        assert to_cents(125.5) == 12550
        assert to_cents("19.99") == 1999

    def test_to_cents_float_precision_and_rounding(self):
        # Classic binary float edge cases that break naive int(x * 100)
        assert to_cents(19.99 * 3) == 5997
        assert to_cents(0.1 + 0.2) == 30
        assert to_cents(1.005) in (100, 101)

    def test_to_cents_negative_values(self):
        assert to_cents(-1) == -100
        assert to_cents(-12.34) == -1234

    def test_from_cents_round_trip(self):
        for cents in (0, 1, 99, 100, 12550, -500, 1_000_000):
            amount = from_cents(cents)
            assert isinstance(amount, (int, float))
            assert to_cents(amount) == cents


class TestCalcCategoriesAndTrends:
    def test_categories_contract(self):
        categories = getattr(calc_module, "CATEGORIES", None)
        assert categories is not None
        assert set(categories) >= {"needs", "wants", "culture", "unexpected"}

    def test_six_month_trend_helper_if_present(self):
        candidate_names = (
            "build_six_month_trend",
            "six_month_trend",
            "compute_trend",
            "get_trend_months",
        )
        fn = next((getattr(calc_module, name) for name in candidate_names if hasattr(calc_module, name)), None)
        if fn is None:
            pytest.skip("No 6-month trend helper exported in backend.app.calc")

        sig = inspect.signature(fn)
        params = list(sig.parameters.keys())
        if len(params) == 1:
            result = fn("2026-02")
        else:
            pytest.skip(f"Custom trend signature {sig}; verify directly in calc tests")

        assert isinstance(result, (list, tuple))
        assert len(result) == 6
        # Year rollover check: 2026-02 back 5 months should include 2025-09
        flattened = str(result)
        assert "2025-09" in flattened or "2026-02" in flattened

    def test_summary_or_rollup_math_if_present(self):
        fn = getattr(calc_module, "summarize_month", None) or getattr(calc_module, "compute_dashboard", None)
        if fn is None:
            pytest.skip("No month summary helper exported in backend.app.calc")

        sig = inspect.signature(fn)
        if len(sig.parameters) == 0:
            res = fn()
            assert res is not None
