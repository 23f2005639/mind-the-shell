"""Makes everything the wall needs, once: photos in one tone, board textures, four maps, fonts.   python prep.py"""
import json, subprocess, sys, urllib.request
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

HERE, WORK, SKILL = Path(__file__).parent, Path.home() / ".cache/mts-cine/wall", Path.home() / ".claude/skills/cinematic-film/scripts"
(WORK / "assets").mkdir(parents=True, exist_ok=True); (WORK / "fonts").mkdir(exist_ok=True)
photos = json.loads((HERE.parent / "photos/photos.json").read_text()); link = WORK / "assets/photos"
link.exists() or link.symlink_to(HERE.parent / "photos")
crop = {"compound": None}
(WORK / "photos.json").write_text(json.dumps({"grade": "natural", "photos": [{"id": k, "file": next(HERE.parent.glob(f"photos/{k}.*")).name} for k in photos]}))

world, two = "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-50m.json", "https://cdn.jsdelivr.net/npm/world-atlas@2/countries-10m.json"
flat = lambda name, src, lon, lat, frame, keep, places: {"name": name, "source": src, "object": "countries", "projection": {"type": "equirect", "lon0": lon, "lat0": lat}, "keep": keep, "frame": frame, "places": places}
(WORK / "map.json").write_text(json.dumps({"maps": [
    flat("belize", two, -89, 16.5, [-93, 13.4, -83.4, 18.7], ["Belize", "Guatemala", "Mexico", "Honduras", "El Salvador", "Nicaragua"], {"San Pedro": [17.92, -87.96], "Rio Dulce": [15.66, -89.0]}),
    flat("ukraine", two, 37, 49.5, [29.5, 46.3, 45, 52.4], ["Ukraine", "Russia", "Belarus", "Moldova", "Romania", "Poland", "Georgia"], {"Donetsk": [48.0, 37.8], "Luhansk": [48.57, 39.31], "Snizhne": [47.97, 38.76], "Kursk": [51.73, 36.19]}),
    flat("cold", world, -35, 45, [-132, 12, 78, 71], ["United States of America", "Canada", "Mexico", "Greenland", "Iceland", "United Kingdom", "Ireland", "Norway", "Sweden", "Finland", "Denmark", "Germany", "France", "Spain", "Portugal", "Italy", "Poland", "Austria", "Switzerland", "Czechia",
         "Slovakia", "Hungary", "Romania", "Bulgaria", "Greece", "Turkey", "Ukraine", "Belarus", "Lithuania", "Latvia", "Estonia", "Russia", "Netherlands", "Belgium", "Serbia", "Croatia", "Bosnia and Herz.", "Slovenia", "Albania", "Macedonia", "Montenegro", "Kosovo", "Moldova", "Luxembourg", "Morocco", "Algeria",
         "Tunisia", "Libya", "Egypt", "Mauritania", "Mali", "Niger", "Chad", "Sudan", "W. Sahara", "Saudi Arabia", "Iraq", "Syria", "Jordan", "Israel", "Lebanon", "Iran", "Georgia", "Armenia", "Azerbaijan", "Kazakhstan", "Cuba", "Haiti", "Dominican Rep.", "Bahamas", "Jamaica", "Puerto Rico", "Turkmenistan", "Kuwait", "Palestine", "Cyprus"],
         {"Washington": [38.9, -77.0], "Moscow": [55.75, 37.6], "New York": [40.7, -74.0], "Vienna": [48.2, 16.4], "Berkeley": [37.87, -122.3], "Virginia": [38.9, -77.2], "Hanover": [52.4, 9.7], "London": [51.5, 0]})]}))

def font(role, src, **axes):
    f = TTFont(src); f.flavor = None
    if "fvar" in f and axes: f = instancer.instantiateVariableFont(f, axes)
    f.save(WORK / f"fonts/{role}.ttf")
site = HERE.parent.parent / "docs/fonts"
font("mono", site / "Mono.woff2", wght=600)
raw = "https://raw.githubusercontent.com/google/fonts/main/ofl/"
for role, url, axes in (("cond", "bebasneue/BebasNeue-Regular.ttf", {}), ("serif", "librebaskerville/LibreBaskerville%5Bwght%5D.ttf", {"wght": 500}), ("label", "googlesans/GoogleSans%5BGRAD%2Copsz%2Cwght%5D.ttf", None)):
    if axes is None: continue
    f = WORK / f"fonts/{role}.src"
    f.exists() or f.write_bytes(urllib.request.urlopen(raw + url, timeout=60).read()); font(role, f, **axes)
for role, w in (("label", 700), ("labelm", 500), ("caption", 600)): font(role, site / "GoogleSans.woff2", wght=w)
for tool in ("prep_assets.py", "make_map.py"): subprocess.run([sys.executable, SKILL / tool, "--project", WORK], check=True)
