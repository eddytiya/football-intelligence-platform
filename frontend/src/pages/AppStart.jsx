import { Link } from "react-router-dom";
import Logo from "../components/layout/Logo";
import AppAccess from "../components/layout/AppAccess";
import { forecastLeagues } from "../utils/forecastLeagues";
import emblems from "../utils/competitionEmblems.json";

const results = {
  BSA: "Campeonato Brasileiro Série A", CL: "UEFA Champions League",
  CLI: "Copa Libertadores", EC: "UEFA European Championship", WC: "FIFA World Cup",
};

function Coverage({ title, names }) {
  return <section>
    <h2>{title}</h2>
    <ul>{Object.entries(names).map(([code, name]) =>
      <li key={code}>{emblems[code] ? <img src={emblems[code]} alt="" /> : <Logo />}{name}</li>
    )}</ul>
  </section>;
}

export default function AppStart() {
  return <main className="app-start">
    <Link to="/"><Logo /> Football Intelligence Platform</Link>
    <h1>Your matchday</h1>
    <p>Sign in to see fixtures, make your picks and follow your clubs.</p>
    <div><Link className="flood-button" to="/login">Sign in</Link>
      <Link to="/register">Create account</Link></div>
    <AppAccess />
    <Coverage title="Leagues with predictions" names={forecastLeagues} />
    <Coverage title="More fixtures and results" names={results} />
  </main>;
}
