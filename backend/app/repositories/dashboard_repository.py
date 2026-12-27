from app.repositories.prediction_analytics_repository import PredictionAnalyticsRepository
from collections import Counter
from time import monotonic
from threading import Lock
from datetime import datetime, timedelta
from app.models.match import Match
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload

from app.models.competition import Competition
from app.models.player import Player
from app.models.prediction import Prediction
from app.models.prediction_evaluation import PredictionEvaluation


_race_lock = Lock()
_race_cache = {}


def _league_race(db):
    """Share the expensive public season simulation for five minutes per engine."""
    from app.services.competition_intelligence import CompetitionIntelligenceService

    engine = db.get_bind()
    with _race_lock:
        cached = _race_cache.get(engine)
        if cached and monotonic() < cached[0]:
            return cached[1]
        league = db.query(Competition).filter(Competition.name == "Premier League").first()
        if not league:
            return [], None
        report = CompetitionIntelligenceService(db).get_intelligence(league.id, simulations=500)
        result = report.get("table", [])[:4], report.get("strength_basis")
        _race_cache[engine] = (monotonic() + 300, result)
        return result


class DashboardRepository:
    """
    Repository responsible for dashboard queries.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_summary_statistics(self):
        """
        Get summary statistics for the dashboard.
        """

        stats = PredictionAnalyticsRepository(self.db)
        return {
            "total_predictions": stats.get_total_predictions(),
            "correct_predictions": stats.get_correct_predictions(),
            "incorrect_predictions": stats.get_incorrect_predictions(),
            "today_predictions": len(stats.today),
            "accuracy": stats.get_accuracy(),
        }

    def get_forecast_board(self):
        stats = PredictionAnalyticsRepository(self.db)
        correct = stats.get_correct_predictions()
        incorrect = stats.get_incorrect_predictions()
        actuals = {row.id: actual for row, actual in stats.rows}
        snapshots = {row.match_id: row for row in stats.today}
        fixtures = self.db.query(Match).options(
            joinedload(Match.home_team), joinedload(Match.away_team)
        ).filter(Match.id.in_(snapshots.keys())).order_by(Match.utc_date, Match.id)
        picks = []
        for match in fixtures:
            row = snapshots[match.id]
            actual = actuals[row.id]
            prediction = row.payload["predicted_outcome"]
            picks.append({
                "id": match.id, "kickoff": match.utc_date,
                "home": match.home_team.name, "away": match.away_team.name,
                "pick": prediction, "actual": actual,
            })
        return {
            "today": picks, "accuracy": stats.get_accuracy(),
            "correct": correct, "incorrect": incorrect,
            "pending": stats.get_total_predictions() - correct - incorrect,
        }

    def get_recent_predictions(self, limit: int = 10):
        """
        Returns the most recent predictions.
        """

        rows = (
            self.db.query(
                Prediction.id,
                Prediction.prediction,
                Prediction.home_probability,
                Prediction.draw_probability,
                Prediction.away_probability,
                Prediction.predicted_at,
                PredictionEvaluation.actual_result,
                PredictionEvaluation.correct,
            )
            .outerjoin(
                PredictionEvaluation,
                Prediction.id == PredictionEvaluation.prediction_id,
            )
            .order_by(Prediction.predicted_at.desc())
            .limit(limit)
            .all()
        )

        predictions = []

        for row in rows:

            confidence = max(
                row.home_probability,
                row.draw_probability,
                row.away_probability,
            )

            predictions.append(
                {
                    "match": f"Prediction #{row.id}",
                    "prediction": row.prediction,
                    "actual_result": row.actual_result,
                    "correct": row.correct,
                    "confidence": round(confidence * 100, 2),
                }
            )

        return predictions

    def get_upcoming_matches(self, limit: int = 10):
        """
        Returns upcoming scheduled matches.
        """

        rows = (
            self.db.query(Match)
            .filter(
                Match.status.in_(
                    [
                        "SCHEDULED",
                        "TIMED",
                    ]
                )
            )
            .order_by(Match.utc_date.asc())
            .limit(limit)
            .all()
        )

        matches = []

        for match in rows:
            matches.append(
                {
                    "home_team": match.home_team.name,
                    "away_team": match.away_team.name,
                    "competition": match.competition.name,
                    "utc_date": match.utc_date,
                }
            )

        return matches

    def get_model_performance(self):
        """
        Returns model performance statistics.
        """

        stats = PredictionAnalyticsRepository(self.db)
        return {"accuracy": stats.get_accuracy(), "total_predictions": stats.get_total_predictions()}

    @staticmethod
    def _match_payload(match):
        return {
            "id": match.id,
            "home_team_id": match.home_team_id,
            "away_team_id": match.away_team_id,
            "home_team": match.home_team.name,
            "away_team": match.away_team.name,
            "home_crest": match.home_team.crest,
            "away_crest": match.away_team.crest,
            "competition": match.competition.name,
            "competition_id": match.competition_id,
            "utc_date": match.utc_date,
            "status": match.status,
            "match_week": match.match_week,
            "home_score": match.home_score,
            "away_score": match.away_score,
        }

    def get_command_centre(self):
        """A live, data-only home-board. No demo teams or invented metrics."""
        now = datetime.utcnow()
        base = self.db.query(Match).options(
            joinedload(Match.home_team), joinedload(Match.away_team), joinedload(Match.competition),
        )
        live_statuses = {"IN_PLAY", "PAUSED", "LIVE", "FIRST_HALF", "SECOND_HALF", "HALFTIME"}
        # Do not allow an unsynchronised old SCHEDULED row to masquerade as
        # today's football. A fixture remains eligible for live display only
        # around its kick-off window, while upcoming fixtures must be future.
        live = base.filter(
            Match.status.in_(live_statuses),
            Match.utc_date >= now - timedelta(hours=6),
        ).order_by(Match.utc_date.asc()).limit(6).all()
        scheduled = base.filter(
            Match.status.in_({"SCHEDULED", "TIMED"}),
            Match.utc_date >= now,
        ).order_by(Match.utc_date.asc()).limit(24).all()
        finished = base.filter(Match.status.in_({"FINISHED", "AWARDED"})).order_by(Match.utc_date.desc()).limit(8).all()
        featured = live[0] if live else (scheduled[0] if scheduled else None)

        # Attach a saved pre-kick-off forecast where one exists. The dashboard
        # deliberately presents forecast vs final score, not an accuracy rate.
        prediction_rows = self.db.query(Prediction).filter(
            Prediction.match_id.in_([match.id for match in finished]) if finished else False,
        ).order_by(Prediction.predicted_at.desc()).all() if finished else []
        predictions = {}
        for prediction in prediction_rows:
            predictions.setdefault(prediction.match_id, prediction)
        timeline = []
        for match in finished[:5]:
            prediction = predictions.get(match.id)
            timeline.append({
                **self._match_payload(match),
                "forecast": prediction.prediction if prediction else None,
                "final_score": f"{match.home_score}–{match.away_score}",
            })

        next_two_weeks = [match for match in scheduled if match.utc_date and match.utc_date <= now + timedelta(days=14)]
        congestion = Counter(team_id for match in next_two_weeks for team_id in (match.home_team_id, match.away_team_id))
        congested_team_id, congested_count = congestion.most_common(1)[0] if congestion else (None, 0)
        congested_team = None
        if congested_team_id:
            match = next(item for item in next_two_weeks if congested_team_id in (item.home_team_id, item.away_team_id))
            congested_team = match.home_team if match.home_team_id == congested_team_id else match.away_team

        race, race_basis = _league_race(self.db)
        squad_teams, squad_players, latest_squad_update = self.db.query(
            func.count(func.distinct(Player.team_id)), func.count(Player.id), func.max(Player.last_updated)
        ).filter(Player.api_id < 0).one()
        return {
            "generated_at": now,
            "forecasts": self.get_forecast_board(),
            "featured": self._match_payload(featured) if featured else None,
            "live_matches": [self._match_payload(match) for match in live],
            "upcoming": [self._match_payload(match) for match in scheduled[:10]],
            "timeline": timeline,
            "league_race": race,
            "league_race_basis": race_basis,
            "insights": {
                "featured_label": "Live now" if live else "Next featured fixture",
                "fixture_congestion": {
                    "team": congested_team.name if congested_team else None,
                    "crest": congested_team.crest if congested_team else None,
                    "matches": congested_count,
                    "period": "next 14 days",
                },
                "next_fixture_count": len(scheduled),
            },
            "squad_coverage": {
                "clubs": squad_teams,
                "players": squad_players,
                "last_updated": latest_squad_update,
            },
        }
