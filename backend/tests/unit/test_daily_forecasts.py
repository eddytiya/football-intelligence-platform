from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

from app.api.prediction import get_todays_predictions
from app.repositories.dashboard_repository import DashboardRepository


def test_dashboard_scores_only_settled_verified_matches_and_counts_by_kickoff():
    today = datetime.now(timezone.utc).replace(hour=12, minute=0)
    yesterday = today - timedelta(days=1)
    payload = dict(leakage_protocol_version=1, training_data_through="2020-01-01",
                   history_through="2020-01-01", predicted_outcome="Home Win",
                   home_win_probability=.6, draw_probability=.2, away_win_probability=.2)

    def pair(key, kickoff, status):
        match = SimpleNamespace(id=key, utc_date=kickoff, status=status, home_score=2, away_score=1)
        snapshot = SimpleNamespace(id=key, match_id=key, kind="pre_match", payload=payload,
                                   model_version="test", generated_at=kickoff-timedelta(days=1),
                                   kickoff_at=kickoff)
        return snapshot, match

    pending = pair(1, today, "TIMED")
    settled = pair(2, yesterday, "FINISHED")
    db = MagicMock()
    query = db.query.return_value.join.return_value.filter.return_value.order_by.return_value
    query.all.return_value = [pending]
    dashboard = DashboardRepository(db)
    assert dashboard.get_model_performance()["accuracy"] is None
    query.all.return_value = [pending, settled, settled]
    assert dashboard.get_summary_statistics() == dict(total_predictions=2, correct_predictions=1,
        incorrect_predictions=0, today_predictions=1, accuracy=100)
    assert [row.match_id for row in get_todays_predictions(db)] == [1]


def test_draw_adjustment_is_normalized_and_preserves_original_replay():
    from app.services.machine_learning.historical_match_model import HistoricalMatchModel
    combine = HistoricalMatchModel._ensemble_probabilities
    signal = {0: .34, 1: .32, 2: .34}
    before = combine(signal, signal, signal, draw_adjusted=False)
    after = combine(signal, signal, signal)
    assert before == signal
    assert max(after, key=after.get) == 1
    assert abs(sum(after.values()) - 1) < 1e-10
    strong = {0: .1, 1: .2, 2: .7}
    assert combine(strong, strong, strong)[2] > .69
