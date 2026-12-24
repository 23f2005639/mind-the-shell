#!/usr/bin/env python3
"""Which free picture does Wikipedia use for a person or thing?   python3 find.py "Linus Torvalds" "Ada Lovelace" ...
One request for the pictures, one for the licences (Commons slows down whoever asks a lot)."""
import json, re, sys, urllib.parse, urllib.request
def ask(host, **q):
    r = urllib.request.Request(f"https://{host}/w/api.php?" + urllib.parse.urlencode({**q, "format": "json", "formatversion": 2}), headers={"User-Agent": "study-notes-picture-search/1.0"})
    d = json.load(urllib.request.urlopen(r, timeout=40))
    assert "error" not in d, d["error"]
    return d["query"]
plain = lambda s: re.sub(r"\s+", " ", re.sub("<.*?>", "", s or "")).strip()[:80]
files = {}
if sys.argv[1] == "-f":
    files = {f: "" for f in sys.argv[2:]}
else:
    for p in ask("en.wikipedia.org", action="query", titles="|".join(sys.argv[1:]), prop="pageimages", piprop="name", pilimit=50, redirects=1)["pages"]:
        print(f"{p['title']}: {p.get('pageimage', 'no picture')}")
        if p.get("pageimage"): files[p["pageimage"].replace("_", " ")] = p["title"]
print()
for p in ask("commons.wikimedia.org", action="query", titles="|".join("File:" + f for f in files), prop="imageinfo", iiprop="size|extmetadata|url")["pages"]:
    if "imageinfo" not in p: print("NOT FREE (only on Wikipedia):", p["title"]); continue
    i = p["imageinfo"][0]; g = lambda k: plain(i["extmetadata"].get(k, {}).get("value"))
    print(f"{p['title'][5:]} | {i['width']}x{i['height']} | {g('LicenseShortName')} | {g('Artist')} | {g('Restrictions')}")
