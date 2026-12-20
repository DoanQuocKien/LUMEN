import importlib.util
import json
from pathlib import Path

import pytest

script = Path(__file__).resolve().parents[1] / "scripts/evaluate_intent.py"
spec = importlib.util.spec_from_file_location("evaluate_intent", script)
evaluation = importlib.util.module_from_spec(spec)
spec.loader.exec_module(evaluation)


def test_error_analysis_keeps_row_numbers_and_omits_titles():
    rows = [{"title": "Học phí", "reviewed_label": "hoc_phi"},
            {"title": "WeTalk special", "reviewed_label": "hoat_dong"},
            {"title": "Học bổng", "reviewed_label": "hoc_bong"},
            {"title": "Chương trình", "reviewed_label": "khac"}]
    predictions = [("hoc_phi", .31), ("khac", 2.0), ("hoc_phi", .3), ("hoc_phi", .29)]
    result = evaluation.error_analysis(rows, predictions)
    assert (result["total"], result["correct"], result["rule_correct"]) == (4, 1, 3)
    assert (result["eligible"], result["eligible_wrong"], result["both_wrong"]) == (2, 1, 1)
    assert [r["row"] for r in result["errors"]] == [3, 4, 5]
    assert sum(r["count"] for r in result["confusions"]) == 3
    assert "WeTalk" not in json.dumps(result)


def test_error_analysis_rejects_partial_predictions():
    with pytest.raises(ValueError):
        evaluation.error_analysis([{"title": "a", "reviewed_label": "khac"}], [])
