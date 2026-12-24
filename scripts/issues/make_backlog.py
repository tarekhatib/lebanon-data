"""Generate the issue backlog from the current data.

Writes scripts/issues/backlog.json (each issue's title, body, labels and wave)
and scripts/issues/backlog.md (a readable preview). Nothing is posted to
GitHub; scripts/issues/open_issues.py does that when the maintainer runs it.

Each town appears in at most one issue, so two people are never asked to
edit the same file. Wave 1 is opened first; wave 2 is held back and opened as
wave 1 gets claimed.

Usage: python3 scripts/issues/make_backlog.py
"""

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
OUT = Path(__file__).resolve().parent
REPO = "https://github.com/tarekhatib/lebanon-data"
GUIDE = f"{REPO}/blob/main/CONTRIBUTING.md#give-a-town-its-district-about-15-minutes"

DISTRICT_BATCH = 8
WAVE1_DISTRICT_BATCHES = 24

govs = {g["id"]: g for g in json.loads((DATA / "governorates.json").read_text(encoding="utf-8"))}
districts = json.loads((DATA / "districts.json").read_text(encoding="utf-8"))
towns = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((DATA / "localities").glob("*.json"))]

CLAIM = (
    "**Claim it:** comment \"I'll take this\" before you start. "
    "One open issue per person. Reviews happen within 24 hours."
)

# Wikidata's English and Arabic labels for this district are wrong, and CI can't
# catch the mix-up because both districts are in North Lebanon.
GOV_NOTES = {
    "north-lebanon": "**Watch out:** Wikidata labels [Q2621181](https://www.wikidata.org/wiki/Q2621181) \"bsharre District\", but that item is Minieh-Danniyeh. If a town links to it, use `miniyeh-danniyeh`, not `bsharri`.\n\n",
}

issues = []


def add(title, body, labels, wave=1):
    issues.append({"title": title, "body": body.strip() + "\n", "labels": labels, "wave": wave})


def src(t):
    q = t.get("wikidata")
    return f"[{q}](https://www.wikidata.org/wiki/{q})" if q else f"[source]({t['source']})"


def file_link(t):
    return f"[`{t['id']}.json`]({REPO}/blob/main/data/localities/{t['id']}.json)"


QUALIFIER = re.compile(r"\(([^)]+)\)|,\s*(.+)$")


def name_hint(name):
    m = QUALIFIER.search(name)
    return "name mentions: " + (m.group(1) or m.group(2)).strip() if m else ""


def gov_name(gid):
    return govs[gid]["name_en"] if gid in govs else "unknown"


def chunks(seq, n):
    return [seq[i:i + n] for i in range(0, len(seq), n)]


# --- Pick each town for at most one issue, most specific problem first. ---
SUSPECTS = {
    "q47635498": "Listed under Beirut, but Deir el-Qalaa is generally described as being in Beit Mery, Matn (Mount Lebanon).",
    "q11685469": "Listed under Mount Lebanon, but its name points to Marjeyoun, which is in Nabatieh governorate.",
}
name_count = defaultdict(int)
for t in towns:
    name_count[t["name_en"]] += 1
taken = set()


def pick(pred):
    chosen = [t for t in sorted(towns, key=lambda t: t["name_en"].lower()) if t["id"] not in taken and pred(t)]
    taken.update(t["id"] for t in chosen)
    return chosen


SUSPECT_TOWNS = pick(lambda t: t["id"] in SUSPECTS)
NO_GOV = pick(lambda t: t["governorate"] is None)
DUPS = pick(lambda t: name_count[t["name_en"]] > 1 and t["district"] is None)
NO_COORD = pick(lambda t: "lat" not in t)
NO_AR = pick(lambda t: not t["name_ar"])
QUALIFIED = pick(lambda t: bool(name_hint(t["name_en"])) and t["district"] is None)

# --- 1. District batches, per governorate, alphabetical, interleaved. ---
queues = defaultdict(list)
for gid in sorted(govs):
    members = sorted((t for t in towns if t["governorate"] == gid and t["district"] is None and t["id"] not in taken),
                     key=lambda t: t["name_en"].lower())
    options = "\n".join(f"- `{d['id']}`: {d['name_en']} ({d['name_ar']})" for d in districts if d["governorate"] == gid)
    parts = chunks(members, DISTRICT_BATCH)
    for n, chunk in enumerate(parts, 1):
        rows = "\n".join(f"| {t['name_en']} | {t['name_ar'] or ''} | {src(t)} | {file_link(t)} | {name_hint(t['name_en'])} |" for t in chunk)
        body = f"""
Fill in the `district` for these {len(chunk)} towns in **{gov_name(gid)}** governorate (`"{gid}"`).

| Town | Arabic | Wikidata | File | Note |
|---|---|---|---|---|
{rows}

**Districts in this governorate:**
{options}

**How:** follow the [15-minute guide]({GUIDE}). For each town, open its Wikidata page, read "located in the administrative territorial entity", and set `"district"` in the town's file. Do all {len(chunk)} towns in one pull request and paste the Wikidata links.

{GOV_NOTES.get(gid, '')}**If something doesn't fit** (Wikidata only names the governorate, gives a district outside {gov_name(gid)}, gives none, or the place isn't a town at all), leave that town as `null` and say so in the pull request. Don't guess.

**CI checks:** the district exists and belongs to `{gid}`, and no two towns in one district share a name.

{CLAIM}
"""
        queues[gid].append((f"Add districts for {len(chunk)} towns in {gov_name(gid)} (batch {n} of {len(parts)})", body))
ordered = []
while any(queues.values()):
    for gid in sorted(queues):
        if queues[gid]:
            ordered.append(queues[gid].pop(0))
for i, (title, body) in enumerate(ordered):
    add(title, body, ["good first issue", "data", "districts"], 1 if i < WAVE1_DISTRICT_BATCHES else 2)

# --- 2. Missing Arabic names. ---
parts = chunks(NO_AR, 6)
for n, chunk in enumerate(parts, 1):
    rows = "\n".join(f"| {t['name_en']} | {src(t)} | {file_link(t)} | {gov_name(t['governorate'])} |" for t in chunk)
    add(f"Add Arabic names for {len(chunk)} towns (batch {n} of {len(parts)})", f"""
These towns have `"name_ar": null`.

| Town | Wikidata | File | Governorate |
|---|---|---|---|
{rows}

**How:** open each Wikidata page and find the Arabic label (switch the page language to العربية, or look under "In more languages"). Put it in `name_ar`. Arabic letters only.

Most of these have no Arabic label on Wikidata. Then use the municipality's own site or another open source, and link it in the pull request. If you know the name but can't find a source, say so in the issue instead of guessing.

**CI checks:** `name_ar` contains only Arabic letters.

{CLAIM}
""", ["help wanted", "data", "arabic"])

# --- 3. No governorate. ---
parts = chunks(NO_GOV, 7)
for n, chunk in enumerate(parts, 1):
    rows = "\n".join(f"| {t['name_en']} | {t['name_ar'] or ''} | {src(t)} | {file_link(t)} |" for t in chunk)
    add(f"Find the governorate for {len(chunk)} towns that have none (batch {n} of {len(parts)})", f"""
These records have `"governorate": null`.

| Town | Arabic | Wikidata | File |
|---|---|---|---|
{rows}

**How:** for each one, check Wikidata and set `governorate` (and `district` if you can source it). Some may not be current towns at all, for example an old name of a city that is already in the data, or a place outside Lebanon. Don't edit those: list them in the pull request with your reason, and a maintainer will decide.

{CLAIM}
""", ["data", "help wanted"])

# --- 4. Suspected wrong governorate. ---
rows = "\n".join(f"| {t['name_en']} | {src(t)} | {file_link(t)} | {t['governorate']} | {SUSPECTS[t['id']]} |" for t in SUSPECT_TOWNS)
add(f"Check {len(SUSPECT_TOWNS)} towns that may be in the wrong governorate", f"""
| Town | Wikidata | File | Current governorate | Why it looks wrong |
|---|---|---|---|---|
{rows}

**How:** check each against Wikidata and at least one other public source. If the value is wrong, fix `governorate` and set `district`. Link both sources in the pull request.

{CLAIM}
""", ["data", "help wanted"])

# --- 5. Missing coordinates. ---
if NO_COORD:
    rows = "\n".join(f"| {t['name_en']} | {src(t)} | {file_link(t)} |" for t in NO_COORD)
    add(f"Add coordinates for {len(NO_COORD)} towns", f"""
These towns have no `lat`/`lon`.

| Town | Wikidata | File |
|---|---|---|
{rows}

**How:** Wikidata had no "coordinate location" for these when the issue was written, so find another open source and link it. Add `lat` and `lon` after `type`, rounded to 6 decimals. Don't copy from a proprietary map app.

**CI checks:** the point is inside Lebanon.

{CLAIM}
""", ["help wanted", "data"])

# --- 6. Shared names. ---
groups = defaultdict(list)
for t in DUPS:
    groups[t["name_en"]].append(t)
dup_list = sorted(groups.items())
parts = chunks(dup_list, 4)
for n, chunk in enumerate(parts, 1):
    rows = "\n".join(f"| {name} | " + "<br>".join(f"{src(t)} {file_link(t)} ({gov_name(t['governorate'])})" for t in ts) + " |" for name, ts in chunk)
    add(f"Tell apart towns that share a name (batch {n} of {len(parts)})", f"""
Each row is one English name used by more than one record.

| Name | Records |
|---|---|
{rows}

**How:** check whether the records are different towns or the same town twice.

- **Different towns:** set each one's `district` from Wikidata.
- **Same town twice:** don't delete anything. Say which record looks right in the pull request, with links, and a maintainer will merge them.

**CI checks:** no two towns in the same district share a name.

{CLAIM}
""", ["data", "help wanted"])

# --- 7. Names with a qualifier. ---
parts = chunks(QUALIFIED, 10)
for n, chunk in enumerate(parts, 1):
    rows = "\n".join(f"| {t['name_en']} | {src(t)} | {file_link(t)} | {gov_name(t['governorate'])} |" for t in chunk)
    add(f"Set the district for {len(chunk)} towns whose name includes a place (batch {n} of {len(parts)})", f"""
These English names carry a qualifier, like "Kharayeb (Sidon)", that hints at the district.

| Name | Wikidata | File | Governorate |
|---|---|---|---|
{rows}

**How:** confirm each district on Wikidata and set `district`. Leave `name_en` as it is for now; we'll agree on a naming rule separately.

**CI checks:** the district belongs to the town's governorate.

{CLAIM}
""", ["good first issue", "data", "districts"])

# --- 8. Well-known places that seem to be missing. ---
MISSING = [
    ("Byblos (Jbeil)", "جبيل", "Mount Lebanon"),
    ("Baalbek", "بعلبك", "Baalbek-Hermel"),
    ("Arsal", "عرسال", "Baalbek-Hermel"),
    ("Qaa", "القاع", "Baalbek-Hermel"),
]
for en, ar, gov in MISSING:
    add(f"Add the missing town: {en}", f"""
**{en}** ({ar}, {gov}) doesn't seem to be in `data/localities/`.

1. First search the repo for other spellings, in English and Arabic. If it's already there under another name, comment with the file name and stop: that's a useful finding too.
2. If it's missing, find its Wikidata item. Make sure it's the town, not the district or a monument.
3. Add `data/localities/q<number>.json` (copy any town file as a template) with every field filled from Wikidata, `null` where Wikidata has nothing, `"source"` set to the Wikidata link and `"status": "needs-review"`.

**CI checks:** the file name matches the id, and every field is valid.

{CLAIM}
""", ["good first issue", "data"])

# --- 9. Other real fixes. ---
OTHER = [
    ("Baabda district lists \"Baabdat\" as another name", ["good first issue", "data"],
     "In `data/districts.json`, the `baabda` district has `\"alt_names\": [\"Baabdat\"]`. Baabdat is generally known as a separate town in Matn, not another spelling of Baabda. "
     "Check this against a source, and if it's wrong, remove it and add Baabdat as its own town if it's missing from `data/localities/`."),
    ("Add the Keserwan-Jbeil governorate", ["data", "help wanted"],
     "Wikidata lists Keserwan-Jbeil as a separate governorate (created by law in 2017), but `data/governorates.json` has 8 governorates and puts the `keserwan` and `jbeil` districts under Mount Lebanon. "
     "Find a source for the law and its ISO 3166-2 code, then propose the change in a comment first: it means adding the governorate, moving the two districts, updating their towns and the tests that count 8 governorates."),
    ("Add getLocality(id) and localityByWikidata(id) in both packages", ["help wanted", "enhancement"],
     "There are single-record lookups for governorates and districts but not for towns. Add `getLocality`/`get_locality` and a lookup by Wikidata id, in both packages, with tests in both."),
    ("Add findLocalitiesNear(lat, lon, km) in both packages", ["help wanted", "enhancement"],
     "Return towns within a radius, nearest first (haversine formula), skipping towns without coordinates. Same results in JS and Python, with tests in both."),
    ("Write an Arabic README", ["documentation", "arabic", "help wanted"],
     "Add `README.ar.md` covering install, quick start and how to contribute, in clear Arabic, and link it from the top of `README.md`. Translate; don't add new claims."),
    ("Export the data as CSV and GeoJSON", ["help wanted", "enhancement"],
     "Add a script that writes `dist/localities.csv` and `dist/localities.geojson` (points, all fields as properties) from `data/`, plus a small test, so people who don't use JS or Python can use the data."),
]
for title, labels, text in OTHER:
    add(title, text + "\n\n" + CLAIM, labels)


def main():
    (OUT / "backlog.json").write_text(json.dumps(issues, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    wave1 = [i for i in issues if i["wave"] == 1]
    lines = ["# Issue backlog (preview)", "",
             f"{len(issues)} issues: {len(wave1)} in wave 1, {len(issues) - len(wave1)} held for wave 2.", ""]
    for wave in (1, 2):
        lines += [f"## Wave {wave}", ""] + [f"- {i['title']}  `{', '.join(i['labels'])}`" for i in issues if i["wave"] == wave] + [""]
    (OUT / "backlog.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(issues)} issues ({len(wave1)} in wave 1). Written to scripts/issues/backlog.json and backlog.md")


if __name__ == "__main__":
    main()
