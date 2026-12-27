"""Read-only audit of verified forecasts and available competition coverage."""
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.db.session import SessionLocal
from app.models.competition import Competition
from app.models.forecast_snapshot import ForecastSnapshot
from app.models.match import Match
from app.services.prediction.admin_review import actual_outcome, genuine_snapshot


def main():
    with SessionLocal() as db:
        competitions = db.query(Competition).order_by(Competition.code).all()
        rows = (db.query(ForecastSnapshot, Match, Competition)
                .join(Match, Match.id == ForecastSnapshot.match_id)
                .join(Competition, Competition.id == Match.competition_id)
                .filter(ForecastSnapshot.kind == 'pre_match')
                .order_by(ForecastSnapshot.generated_at, ForecastSnapshot.id).all())
        seen = set()
        scores = defaultdict(lambda: [0, 0, 0])
        for snapshot, match, competition in rows:
            if match.id in seen or not genuine_snapshot(snapshot, match):
                continue
            seen.add(match.id)
            actual = actual_outcome(match)
            counts = scores[competition.code]
            if actual is None:
                counts[2] += 1
            else:
                counts[0] += 1
                counts[1] += snapshot.payload['predicted_outcome'] == actual
        print('Verified forecasts as of', datetime.now(timezone.utc).isoformat())
        print('Competition | Settled | Correct | Pending | Accuracy')
        for competition in competitions:
            settled, correct, pending = scores[competition.code]
            accuracy = f'{correct / settled:.1%}' if settled else 'awaiting results'
            print(f'{competition.name} | {settled} | {correct} | {pending} | {accuracy}')


if __name__ == '__main__':
    main()
