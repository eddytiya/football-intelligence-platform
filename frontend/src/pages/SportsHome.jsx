import { Link } from "react-router-dom";
import { TbBallFootball, TbCricket } from "react-icons/tb";
import { FiArrowUpRight } from "react-icons/fi";
import ThemeToggle from "../components/layout/ThemeToggle";

export default function SportsHome() {
  return <main className="sports-home">
    <header><Link to="/sports"><TbBallFootball /> Sports Intelligence</Link><ThemeToggle /></header>
    <div className="sports-intro"><span>YOUR SPORT DASHBOARD</span>
      <h1>Choose your sport.</h1><p>Explore fixtures, statistics and insights for the games you follow.</p></div>
    <div className="sport-options">
      {[
        ["/dashboard", "Football Intelligence", "Matchday schedules, forecasts and club analysis.", TbBallFootball, "football"],
        ["/cricket", "Cricket Intelligence", "Explore IPL match history and team results.", TbCricket, "cricket"],
      ].map(([url,title,description,Icon,style]) => <Link className={"sport-option "+style} key={url} to={url}>
        <Icon className="sport-icon" aria-hidden /><div><h2>{title}</h2><p>{description}</p></div><FiArrowUpRight aria-hidden />
      </Link>)}
    </div>
  </main>;
}
