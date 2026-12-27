import { useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

export default function Cricket() {
  const [matches,setMatches] = useState(null);
  const [error,setError] = useState(false);
  const [season,setSeason] = useState("all");
  const [team,setTeam] = useState("all");
  const [limit,setLimit] = useState(25);
  useEffect(() => {
    fetch("/ipl-history.json").then(r => { if (!r.ok) throw Error(); return r.json(); })
      .then(setMatches).catch(() => setError(true));
  }, []);
  const seasons = useMemo(() => [...new Set((matches || []).map(m => m.season))], [matches]);
  const teams = useMemo(() => [...new Set((matches || []).flatMap(m => m.teams))].sort(), [matches]);
  const filtered = (matches || []).filter(m => (season === "all" || m.season === season) && (team === "all" || m.teams.includes(team)));
  return <main className="cricket-page sports-home">
    <header><Link to="/sports">Sports Intelligence</Link><Link to="/sports">Switch sport</Link></header>
    <div className="sports-intro"><span>CRICKET INTELLIGENCE</span><h1>IPL match centre</h1>
      <p>Explore recorded results across IPL seasons.</p></div>
    <div className="cricket-filters">
      <label>Season<select value={season} onChange={e => {setSeason(e.target.value);setLimit(25);}}>
        <option value="all">All seasons</option>{seasons.map(s => <option key={s}>{s}</option>)}</select></label>
      <label>Team<select value={team} onChange={e => {setTeam(e.target.value);setLimit(25);}}>
        <option value="all">All teams</option>{teams.map(t => <option key={t}>{t}</option>)}</select></label>
    </div>
    <h2>Match results <small>{filtered.length} matches</small></h2>
    {error ? <p role="alert">Cricket history could not be loaded. Refresh to try again.</p> : !matches ? <p>Loading history…</p> :
      <div className="cricket-results">{filtered.slice(0,limit).map(m => <article key={m.id}>
        <time>{m.date}</time><strong>{m.teams.join(" vs ")}</strong>
        <span>{m.winner ? m.winner+" won" : m.result || "Result unavailable"}</span><small>{m.venue}</small>
      </article>)}</div>}
    {limit < filtered.length && <button onClick={() => setLimit(limit+25)}>Load more</button>}
    <p className="cricket-credit">Historical data from <a href="https://cricsheet.org/" target="_blank" rel="noreferrer">Cricsheet</a> · <a href="https://cricsheet.org/downloads/" target="_blank" rel="noreferrer">Source</a> · ODC Attribution License</p>
  </main>;
}
