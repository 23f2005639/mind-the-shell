#!/usr/bin/env python3
"""Downloads the case-study photos from Wikimedia Commons and writes photos.json with author and licence, for the footer."""
import json, re, time, urllib.parse, urllib.request
from pathlib import Path
HERE, UA = Path(__file__).parent, {"User-Agent": "study-notes-picture-search/1.0"}
WANT = {"linus": "LinuxCon Europe Linus Torvalds 03 (cropped).jpg", "ken": "Ken Thompson, 2019.jpg", "dennis": "Dennis Ritchie 2011.jpg", "mars": "Mars helicopter on sol 46.png", "pixar": "Pixaranimationstudios.jpg",
        "osama": "Osama bin Laden portrait.jpg", "compound": "CIA aerial view Osama bin Laden compound Abbottabad.jpg", "usb": "SanDisk-Cruzer-USB-4GB-ThumbDrive.jpg", "petraeus": "DCIA David Petraeus (cropped, rotated, retouched).png",
        "broadwell": "Paula Broadwell.jpg", "mary": "François Clouet - Mary, Queen of Scots (1542-87) - Google Art Project.jpg", "postscript": "Babington postscript.jpg", "gardner": "Meredith Gardner, at far left, working with cryptanalysts.jpg",
        "floppy": "Floppy disk 2009 G1.jpg", "stoll": "San Diego, California, USA - 53946478090 (Clifford Stoll crop).jpg", "tim": "Tim Berners-Lee at the 2025 Web Summit (Cropped).jpg", "next": "First Web Server.jpg", "gonzalez": "Albert-gonzalez.jpg",
        "samy": "Samy Kamkar.jpg", "ulbricht": "Ross Ulbricht by Gage Skidmore.jpg", "mcafee": "John McAfee by Gage Skidmore.jpg", "satoshi": "Bust of Satoshi Nakamoto in Budapest.jpg", "higgins": "Hanns-Joachim-Friedrichs-Preis-2015 Eliot Higgins 3.jpg"}
q = urllib.parse.urlencode({"action": "query", "titles": "|".join("File:" + f for f in WANT.values()), "prop": "imageinfo", "iiprop": "extmetadata|url", "iiurlwidth": 960, "format": "json", "formatversion": 2})
pages = json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers=UA), timeout=60))["query"]["pages"]
plain = lambda s: re.sub(r"\s+", " ", re.sub("<.*?>", "", s or "")).strip()
by, out = {p["title"][5:]: p for p in pages}, {}
for key, name in WANT.items():
    i = by[name]["imageinfo"][0]; m = lambda k: plain(i["extmetadata"].get(k, {}).get("value"))
    licence = m("LicenseShortName")
    assert re.match(r"CC BY|CC0|Public domain", licence), (name, licence)
    f = HERE / (key + (".png" if i["thumburl"].endswith(".png") else ".jpg"))
    if not f.exists():
        for wait in (0, 30, 90):
            time.sleep(wait or 3)
            try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(i["thumburl"], headers=UA), timeout=60).read()); break
            except urllib.error.HTTPError as e: print(key, e.code)
    out[key] = {"file": name, "author": m("Artist"), "licence": licence, "licence_url": m("LicenseUrl"), "page": i["descriptionurl"], "ok": f.exists()}
(HERE / "photos.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print({k: v["ok"] for k, v in out.items() if not v["ok"]} or "all here")
