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
# for the case films
WANT |= {"tanenbaum": "Andrew S. Tanenbaum 2012.jpg", "stallman": "Richard Stallman Bologna 2024 abc1 (3x4, rule of thirdscropped).jpg", "frontier": "Frontier Supercomputer (2).jpg", "ingenuity": "NASA's Ingenuity helicopter on Mars by Perseverance Mastcam-Z, Sol 768 (53475637956).jpg",
         "hamilton": "Alexander Hamilton by John Trumbull, 1806.png", "madison": "James Madison (NPG).jpg", "jay": "Albert Rosenthal - John Jay - 1917.707 - Cleveland Museum of Art.jpg", "belllabs": "AT&T Murray Hill.jpg", "kernighan": "Brian Kernighan in 2012 at Bell Labs 1(cropped).jpg", "mcilroy": "Douglas McIlroy.jpeg",
         "situation": "Obama and Biden await updates on bin Laden.jpg", "elizabeth": "Darnley stage 3.jpg", "walsingham": "Sir Francis Walsingham by John De Critz the Elder.jpg", "babington": "Portrait of young gentleman said to be Anthony Babington.jpg", "james": "JamesIEngland.jpg",
         "grabeel": "GeneGrabeel.jpg", "fuchs": "Klaus Fuchs - police photograph.jpg", "rosenberg": "Julius and Ethel Rosenberg NYWTS.jpg", "philby": "Kim Philby 1955.jpg", "weisband": "WeisbandW.jpg", "wichita": "Wichita, Kansas skyline.jpg",
         "sunflower": "Along The Way (47616856).jpeg", "fbi": "FBI Headquarters - J. Edgar Hoover Building (53840035941).jpg", "chapman": "Anna Chapman 02 (cropped).jpg", "cern": "CERN-aerial 2.jpg", "cailliau": "Robert Cailliau On Desk.jpg", "andreessen": "Marc Andreessen-9 (cropped).jpg",
         "glenpark": "Exterior of San Francisco Glen Park Branch Library (2002).jpg", "laptop": "November 2020 Ross William Ulbricht's Laptop (50586804768).jpg", "mh17": "Malaysia Airlines Boeing 777-2H6ER (9M-MRD) at Hong Kong International Airport.jpg",
         "memorial": "Amsterdam Airport Flight MH17 Memorial (14698472052).jpg", "girkin": "Igor Ivanovich Strelkov Yekaterinburg5 (cropped).JPG", "gavin": "Gavin Andresen at 2014 Web Summit.jpg"}
pages = []
for i in range(0, len(WANT), 40):
    q = urllib.parse.urlencode({"action": "query", "titles": "|".join("File:" + f for f in list(WANT.values())[i:i + 40]), "prop": "imageinfo", "iiprop": "extmetadata|url", "iiurlwidth": 1280, "format": "json", "formatversion": 2})
    pages += json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + q, headers=UA), timeout=60))["query"]["pages"]
plain = lambda s: re.sub(r"\s+", " ", re.sub("<.*?>", "", s or "")).strip()
by, out = {p["title"][5:]: p for p in pages}, {}
for key, name in WANT.items():
    i = by[name]["imageinfo"][0]; m = lambda k: plain(i["extmetadata"].get(k, {}).get("value"))
    licence = m("LicenseShortName")
    assert re.match(r"CC BY|CC0|Public domain|No restrictions", licence), (name, licence)
    f = HERE / (key + (".png" if i["thumburl"].endswith(".png") else ".jpg"))
    if not f.exists():
        for wait in (0, 30, 90):
            time.sleep(wait or 3)
            try: f.write_bytes(urllib.request.urlopen(urllib.request.Request(i["thumburl"], headers=UA), timeout=60).read()); break
            except urllib.error.HTTPError as e: print(key, e.code)
    out[key] = {"file": name, "author": m("Artist"), "licence": licence, "licence_url": m("LicenseUrl"), "page": i["descriptionurl"], "ok": f.exists()}
(HERE / "photos.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print({k: v["ok"] for k, v in out.items() if not v["ok"]} or "all here")
