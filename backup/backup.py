"""Download every beer from Firestore and save it as backup/beers.json.

Uses the public Firestore REST API, so no secrets are needed.
"""
import json
import os
import urllib.request

URL = ("https://firestore.googleapis.com/v1/projects/alkolender-jul"
       "/databases/(default)/documents/beers?pageSize=300")


def plain(v):
    """Turn a Firestore typed value into a plain JSON value."""
    if "mapValue" in v:
        return {k: plain(x) for k, x in v["mapValue"].get("fields", {}).items()}
    if "arrayValue" in v:
        return [plain(x) for x in v["arrayValue"].get("values", [])]
    if "integerValue" in v:
        return int(v["integerValue"])
    if "nullValue" in v:
        return None
    return next(iter(v.values()))  # string, double, boolean, timestamp


beers = {}
token = ""
while True:
    with urllib.request.urlopen(URL + (f"&pageToken={token}" if token else "")) as r:
        page = json.load(r)
    for doc in page.get("documents", []):
        beers[doc["name"].rsplit("/", 1)[1]] = plain({"mapValue": doc})
    token = page.get("nextPageToken")
    if not token:
        break

if not beers:
    raise SystemExit("Got no beers from Firestore, keeping the old backup.")

path = os.path.join(os.path.dirname(__file__), "beers.json")
with open(path, "w", encoding="utf-8") as f:
    json.dump(dict(sorted(beers.items())), f, ensure_ascii=False, indent=1, sort_keys=True)
    f.write("\n")
print(f"Saved {len(beers)} beers.")
