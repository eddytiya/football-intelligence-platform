# Forecast and application review · 27 December 2026

## Historical performance

Run `python scripts/backtest_saved_ensemble.py` from the backend directory with the project environment. The saved model was trained through 14 October 2026. The script rebuilds chronological pre-match features using the local historical files, keeps fitted estimators fixed, and scores matches from 16 October through 22 December. Results can change as history or artifacts change. These are reconstructed forecasts and do not enter the live record.

| Method | Correct out of 733 | Accuracy |
| --- | ---: | ---: |
| Always choose home | 324 | 44.20% |
| Classifier alone | 373 | 50.89% |
| Website ensemble | 372 | 50.75% |

The ensemble's three-way log loss was 0.9954. A uniform forecast scores 1.0986. Lower is better. The one-match gap between classifier and ensemble gives little evidence for preferring either.

| Actual outcome | Away pick | Draw pick | Home pick |
| --- | ---: | ---: | ---: |
| Away | 112 | 0 | 126 |
| Draw | 56 | 0 | 115 |
| Home | 64 | 0 | 260 |

The ensemble assigned probabilities to draws but never ranked one first. Before changing decision thresholds, check draw calibration on a separate validation window and reserve fresh fixtures for evaluation.

## Legacy audit

The local predictions table contains 2,315 rows across 2,312 fixtures from July 2026. CatBoost accounts for 2,234 rows and LightGBM for 81. All probability triples sum to one within 0.001. Away wins account for 2,035 picks including one alternate spelling. LightGBM picked away every time. Audit the original class mapping and feature order before reusing these records.

Comparing generation time in UTC to the stored kickoff excludes five late or at-kickoff records. Keeping the earliest eligible record per fixture leaves 2,309. Of these, 709 have finished status. Normalizing outcome spelling and comparing against stored scores yields 270 correct (38.08%). Another 754 scheduled or timed fixtures were already past kickoff, so result coverage is incomplete. The original training and feature cutoffs are unverified. No legacy records were promoted or rewritten.

## Checks

- Local Chromium registration and sign-in passed. The authenticated API returned the profile, saved favourites and watchlist entries, marked a seeded notification read, saved a fan pick and rejected a duplicate. A normal account received 403 for admin performance. A temporary local admin could list matches, read performance and review an upcoming fixture. Test accounts and associated user data were removed. Outbound email and post-match fan settlement were outside these checks.
- The local dashboard fit 320, 390 and 1440 CSS pixels. The first four picks expanded to 12 and a match link opened its detail route. Kickoffs and day boundaries use UTC.
- The existing production landing page fit 390 and 1440 CSS pixels. Chromium first contentful paint at 390 pixels measured 45.56 seconds initially, then 1.16 and 0.23 seconds in repeat runs. Desktop measured 0.26 seconds. The initial outlier remains unexplained. These are unthrottled single-machine observations.
- Production API requests returned HTTP 200. Summary took 2.41 and 1.50 seconds. Command centre took 12.75 seconds. Profile database query counts and Render startup time independently before attributing the delay. The production build also warned about large JavaScript chunks.

## Release follow-up

The preceding audit describes the original release and the database before reconciliation. The backtest script now compares both policies from 1 December onward. Selection used 486 October and November matches after the training cutoff, six weighting schemes and six draw adjustments. Candidates needed five draw picks and were ranked by correct picks plus 0.25 per correct draw, breaking ties by log loss. The selected weights are 40% classifier, 30% Elo and 30% goal model. Draw weight ramps up by at most 30% as goal-model draw probability increases from 25% to 32%, then the probabilities are normalized.

On the remaining 247 December matches, accuracy went from 117/247 (47.37%) to 121/247 (48.99%). Eight of 15 draw picks were correct. Log loss went from 1.00719 to 1.00684. This is a small retrospective comparison. The initial aggregate audit already included December. Validate again on new matches before claiming sustained improvement.

The release uses the earliest verified forecast per fixture for live performance. Public dashboard responses can lag by 20 seconds and league simulations by five minutes. Invalid duplicate-team placeholders were quarantined and the provider's actual knockout fixtures reconciled.
