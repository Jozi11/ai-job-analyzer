from app.services.evaluation import aggregate_scores, skill_counts


def test_skill_counts():
    counts = skill_counts(predicted=["Python", "Git"], expected=["Python", "SQL"])
    assert counts == {"tp": 1, "fp": 1, "fn": 1}


def test_aggregate_scores():
    all_counts = [
        {"tp": 1, "fp": 1, "fn": 1},
        {"tp": 3, "fp": 0, "fn": 1},
    ]
    scores = aggregate_scores(all_counts)
    assert scores["precision"] == 4 / 5
    assert scores["recall"] == 4 / 6
    assert round(scores["f1"], 4) == round(2 * (4 / 5) * (4 / 6) / (4 / 5 + 4 / 6), 4)


def test_aggregate_scores_without_predictions():
    scores = aggregate_scores([{"tp": 0, "fp": 0, "fn": 2}])
    assert scores["precision"] == 0.0
    assert scores["recall"] == 0.0
    assert scores["f1"] == 0.0


def test_skill_counts_ignores_spelling_variants():
    counts = skill_counts(predicted=["REST API", "Postgres"], expected=["REST APIs", "PostgreSQL"])
    assert counts == {"tp": 2, "fp": 0, "fn": 0}