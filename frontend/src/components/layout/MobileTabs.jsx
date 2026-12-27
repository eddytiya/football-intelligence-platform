import { useRef, useEffect } from "react";
import { createPortal } from "react-dom";
import { NavLink, useLocation } from "react-router-dom";
import { FiHome, FiCalendar, FiTrendingUp, FiAward, FiGrid, FiX } from "react-icons/fi";
import { more } from "./navigation";

const tabs = [
  ["/dashboard", "Home", FiHome], ["/matches", "Matches", FiCalendar],
  ["/predictions", "Predictions", FiTrendingUp], ["/competitions", "Leagues", FiAward],
];

export default function MobileTabs({ account }) {
  const sheet = useRef(null);
  const { pathname } = useLocation();
  useEffect(() => {
    sheet.current?.close();
    window.scrollTo(0, 0);
  }, [pathname]);
  const items = [
    ["/your-matchday", "Your matchday"],
    ...more.filter(([url]) => url !== "/competitions"),
    ["/account", "Account"],
  ];
  if (account?.is_admin) items.push(["/admin/predictions", "Model performance"]);
  const active = !tabs.some(([url]) => pathname === url || pathname.startsWith(url + "/"));
  return createPortal(<>
    <nav className="phone-tabs" aria-label="Matchday tabs">
      {tabs.map(([url, label, Icon]) => <NavLink key={url} to={url}><Icon aria-hidden />{label}</NavLink>)}
      <button type="button" className={active ? "active" : ""} aria-haspopup="dialog"
        onClick={() => sheet.current.showModal()}><FiGrid aria-hidden />More</button>
    </nav>
    <dialog ref={sheet} className="phone-sheet" aria-labelledby="more-title"
      onClick={e => { if (e.target === sheet.current) sheet.current.close(); }}>
      <section>
        <header><h2 id="more-title">More</h2><button type="button" aria-label="Close menu" onClick={() => sheet.current.close()}><FiX /></button></header>
        <nav aria-label="More sections">
          {items.map(([url, label]) => <NavLink key={url} to={url} onClick={() => sheet.current.close()}>{label}</NavLink>)}
        </nav>
      </section>
    </dialog>
  </>, document.body);
}
