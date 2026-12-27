import { useState } from "react";
import { Link } from "react-router-dom";
import { FiDownload, FiArrowUpRight } from "react-icons/fi";

let installEvent;
window.addEventListener("beforeinstallprompt", event => {
  event.preventDefault();
  installEvent = event;
});

export default function AppAccess({ qr = false }) {
  const [help, setHelp] = useState(false);
  if (window.matchMedia("(display-mode: standalone)").matches || navigator.standalone) return null;
  async function install() {
    if (!installEvent) return setHelp(!help);
    const prompt = installEvent;
    installEvent = null;
    await prompt.prompt();
  }
  return <section className="app-access" aria-label="Mobile app">
    {qr && <Link to="/app" aria-label="Open the mobile app"><img src="/app-qr.png" alt="Scan to open Matchday on your phone" width="132" height="132" /></Link>}
    <div>
      {qr && <><strong>Matchday on your phone</strong>
        <p>Scan with your camera or Google Lens.</p>
        <Link to="/app">Open app <FiArrowUpRight /></Link></>}
      <button type="button" onClick={install}><FiDownload /> Add to home screen</button>
      {help && <p role="status">On iPhone, open in Safari and tap Share, then Add to Home Screen. On Android, open the Chrome menu and choose Add to Home screen or Install app.</p>}
    </div>
  </section>;
}
