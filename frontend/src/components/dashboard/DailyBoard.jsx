import { useState } from "react";
import { Link } from "react-router-dom";
import "./DailyBoard.css";

export default function DailyBoard({ board }) {
  const [expanded, setExpanded] = useState(false);
  if (!board) return null;
  const { today, correct, incorrect, pending, accuracy } = board;
  return (
    <section className="daily-board" aria-labelledby="daily-title">
      <div className="flood-section-heading">
        <h2 id="daily-title">Today’s predictions</h2>
        <small>Kickoff in UTC</small>
      </div>
      <div className="daily-record">
        <strong>All verified picks</strong>
        <span>{pending} pending</span>
        <span>{correct} correct</span>
        <span>{incorrect} incorrect</span>
        <b>{accuracy == null ? "Awaiting results" : `${accuracy}% accuracy from ${correct + incorrect} settled`}</b>
      </div>
      {!today.length && <p>No verified predictions for today yet.</p>}
      <div id="daily-list">
        {today.slice(0, expanded ? today.length : 4).map((row) => {
          const result = !row.actual ? "Pending" : row.actual === row.pick ? "Correct" : "Incorrect";
          const pick = row.pick === "Draw" ? "Draw" : row.pick === "Home Win" ? row.home : row.away;
          return (
            <Link key={row.id} to={`/matches/${row.id}`} className="daily-row">
              <time dateTime={row.kickoff}>{row.kickoff.slice(11, 16)}</time>
              <strong>{row.home} <small>vs</small> {row.away}</strong>
              <span>Pick · {pick}</span>
              <b data-result={result}>{result}</b>
            </Link>
          );
        })}
      </div>
      {today.length > 4 && (
        <button type="button" aria-controls="daily-list" aria-expanded={expanded}
          onClick={() => setExpanded(!expanded)}>
          {expanded ? "Show fewer" : `Show all ${today.length} predictions`}
        </button>
      )}
    </section>
  );
}
