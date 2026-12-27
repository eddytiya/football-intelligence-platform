"""Evaluate the saved website ensemble on results after its training cutoff."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, log_loss

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.services.machine_learning.historical_match_model import HistoricalMatchModel


def main():
    model = HistoricalMatchModel.load()
    # Rebuilding pre-match features advances the in-memory history cutoff.
    cutoff = model.training_data_through
    if not cutoff:
        raise ValueError("Missing training cutoff")
    features, labels = model.build_training_data()
    dates = pd.to_datetime([row["match_date"] for row in model.historical_examples])
    mask = dates > max(pd.Timestamp(cutoff), pd.Timestamp("2026-11-30"))
    if not mask.any():
        raise ValueError("No post-training results available")
    x, y = features.loc[mask], labels.loc[mask]
    probabilities, original = [], []
    for row, ml, home, away in zip(
        x.to_dict("records"), model.pipeline.predict_proba(x),
        model.home_goals_pipeline.predict(x), model.away_goals_pipeline.predict(x),
    ):
        signals = (
            dict(zip(model.pipeline.classes_, ml)), model._elo_outcome_probabilities(row),
            model._poisson_outcome_probabilities(home, away),
        )
        for adjusted, results in [(True, probabilities), (False, original)]:
            combined = model._ensemble_probabilities(*signals, draw_adjusted=adjusted)
            results.append([combined[i] for i in range(3)])
    print("Original correct", sum(np.argmax(original, axis=1) == y), "log loss", log_loss(y, original, labels=[0,1,2]))
    picks = np.argmax(probabilities, axis=1)
    print("Trained through", cutoff, "tested", dates[mask].min(), "to", dates[mask].max())
    print("Correct", sum(picks == y), "/", len(y), "accuracy", (picks == y).mean())
    print("Home baseline", (y == 2).mean(), "log loss", log_loss(y, probabilities, labels=[0, 1, 2]))
    print("Actual rows, predicted columns (away, draw, home)")
    print(confusion_matrix(y, picks, labels=[0, 1, 2]))


if __name__ == "__main__":
    main()
