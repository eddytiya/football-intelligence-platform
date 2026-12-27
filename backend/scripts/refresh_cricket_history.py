"""Refresh the IPL results index from Cricsheet (ODC-By)."""
import json
from pathlib import Path
from urllib.request import urlopen
from io import BytesIO
from zipfile import ZipFile

with urlopen("https://cricsheet.org/downloads/ipl_json.zip", timeout=60) as response:
    archive = ZipFile(BytesIO(response.read()))
with archive:
    rows = []
    for name in archive.namelist():
        if not name.endswith(".json"):
            continue
        info = json.loads(archive.read(name))["info"]
        rows.append(dict(id=name[:-5], date=info["dates"][0], teams=info["teams"],
                         winner=info["outcome"].get("winner"), result=info["outcome"].get("result"),
                         venue=info.get("venue"), season=str(info["season"])))
    license_text = archive.read("LICENSE.txt").decode()
rows.sort(key=lambda row: row["date"], reverse=True)
public = Path(__file__).resolve().parents[2] / "frontend" / "public"
(public / "ipl-history.json").write_text(json.dumps(rows, separators=(",", ":")), encoding="utf-8")
(public / "cricsheet-license.txt").write_text(license_text, encoding="utf-8")
