# Contributing

Thank you for helping. The most useful contribution right now is **giving towns their district and checking their names**. You don't need to install anything or know JavaScript or Python: you can do it all in your browser on GitHub.

We review pull requests within 24 hours. First-time contributors get a friendly review.

## Give a town its district (about 15 minutes)

Every town has its own small file in [`data/localities/`](data/localities/), so many people can work at the same time without getting in each other's way. Over 1,000 towns came in from Wikidata, and most still have `"district": null`. Filling those in is the main job right now.

Here is the whole fix for one town, Brummana.

1. **Claim an issue.** You need a free GitHub account. Pick an issue labeled [`good first issue`](https://github.com/tarekhatib/lebanon-data/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) that nobody has claimed, and comment "I'll take this". Hold one open issue at a time. Each issue lists about 8 towns with their file names.
2. **Open the town's file.** Brummana is [`data/localities/q2424525.json`](data/localities/q2424525.json):

   ```json
   {
     "id": "q2424525",
     "name_en": "Brummana",
     "name_ar": "برمانا",
     "name_fr": "Broummana",
     "governorate": "mount-lebanon",
     "district": null,
     "type": null,
     "lat": 33.8825,
     "lon": 35.628333,
     "wikidata": "Q2424525",
     "source": "https://www.wikidata.org/wiki/Q2424525",
     "status": "needs-review"
   }
   ```

3. **Look it up.** Open the `source` link. On Wikidata, the statement **"located in the administrative territorial entity"** gives the district. For Brummana that is Matn District.
4. **Find the district id** in [`data/districts.json`](data/districts.json). Matn is `"matn"`, in governorate `"mount-lebanon"`. It must be in the same governorate as the town; CI checks that.
5. **Edit one line.** On GitHub, click the pencil icon on the file and change:

   ```diff
   -  "district": null,
   +  "district": "matn",
   ```

   The first time, GitHub asks you to fork the repository. Click **Fork this repository**: it makes your own copy to edit.

   Change nothing else. If the issue also asks for the `type` (city, town, village or neighbourhood), set that too.
6. **Open the pull request.** Click **Commit changes**, then **Propose changes**, then **Create pull request**. In the description, write `Closes #123` (your issue's number) and paste the Wikidata links you used.
7. **Do the other towns in the same pull request.** Open your fork, switch from `main` to the branch GitHub made for you (usually `patch-1`), edit the next file and commit straight to that branch. The pull request updates by itself.

On your first pull request, the checks wait until a maintainer approves them, so "awaiting approval" is normal. After that they take about a minute. A red cross names the exact problem, for example `"Brummana": district "zahle" is in beqaa, but governorate is mount-lebanon`.

**Watch out for Minieh-Danniyeh.** In English and Arabic, Wikidata currently labels [Q2621181](https://www.wikidata.org/wiki/Q2621181) "bsharre District", but that item is Minieh-Danniyeh. If a town links to Q2621181, use `"miniyeh-danniyeh"`, not `"bsharri"`. CI can't catch this one, because both districts are in North Lebanon.

**If something doesn't fit** (Wikidata only names the governorate, gives a district in another governorate, gives none, or the place isn't a town at all), leave it as `null` and say so in the pull request. Don't guess.

## Add a town that's missing

Search the repo first, in English and Arabic, in case it's there under another spelling. If it's missing, find its Wikidata item and add `data/localities/q<number>.json` (copy any town file as a template). Fill every field, use `null` for what you don't know, and set `source` to the Wikidata link or another open source. Do **not** copy from proprietary map or directory products.

## Other data fixes

- **Missing Arabic name:** set `name_ar` from the Arabic label on Wikidata. Many of these towns have none there, so you may need another open source, such as the municipality's own site. Link it in the pull request. Arabic letters only.
- **Wrong value:** fix it, and cite the source in the pull request.

## Rules for every data change

- Every change names a source in the pull request. Every record keeps a `source` field.
- New and edited records stay `needs-review`. Only someone other than the author marks a record `verified`.
- One issue, one pull request, one real fix. Please don't open pull requests that only change spacing or wording.
- Files keep the standard layout. If CI complains about formatting, run `node scripts/format.mjs`, or ask in the pull request and we'll fix it.

## Verify existing data

Records marked `needs-review` can be promoted to `verified`. Check the record against a source **you cite in the pull request**, then change `status` to `verified`. Please do not verify records you added yourself.

## Report a mistake

Use the **Data correction** issue form. Say what is wrong, what it should be, and your source.

## Code changes

Phone rules, LBP formatting and search live in `packages/js/` and `packages/py/`. Keep the two packages behaving the same, add tests for any change, and run:

```bash
(cd packages/js && npm test)
(cd packages/py && PYTHONPATH=src python3 -m unittest discover -s tests)
```

## For the maintainer: issues

`python3 scripts/issues/make_backlog.py` writes the issue backlog to `scripts/issues/backlog.json` from the current data (one town is never in two issues). `python3 scripts/issues/open_issues.py --repo tarekhatib/lebanon-data --labels --wave 1` creates the labels and opens a wave. Both need only Python 3; opening issues needs the GitHub CLI (`gh auth login`).
