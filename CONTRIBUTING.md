# Contributing

Thank you for helping. The most useful contribution right now is **giving towns their district and checking their names**. You don't need to install anything or know JavaScript or Python: you can do it all in your browser on GitHub.

We review pull requests within 24 hours. First-time contributors get a friendly review.

## Give a town its district (about 15 minutes)

Every town has its own small file in [`data/localities/`](data/localities/), so many people can work at the same time without getting in each other's way. Over 1,000 towns came in from Wikidata, and most still have `"district": null`. Filling those in is the main job right now.

Here is the whole fix for one town, Brummana.

1. **Claim an issue.** Pick an issue labeled `good first issue` and comment "I'll take this". Hold one open issue at a time. Each issue lists about 8 towns with their file names.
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

   Change nothing else. If the issue also asks for the `type` (city, town, village or neighbourhood), set that too.
6. **Open the pull request.** Commit to a new branch and propose the change. Write `Closes #123` and paste the Wikidata links you used. Do all the towns of your issue in one pull request: after the first file, open the next one from your branch and commit to the same branch, or press `.` on the repo page to edit in github.dev.

CI runs within a minute. A red cross names the exact problem, for example `"Brummana": district "zahle" is in beqaa, but governorate is mount-lebanon`.

**If something doesn't fit** (Wikidata gives a district in another governorate, gives none, or the place isn't a town at all), leave it as `null` and say so in the pull request. Don't guess.

## Add a town that's missing

Search the repo first, in English and Arabic, in case it's there under another spelling. If it's missing, find its Wikidata item and add `data/localities/q<number>.json` (copy any town file as a template). Fill every field, use `null` for what you don't know, and set `source` to the Wikidata link or another open source. Do **not** copy from proprietary map or directory products.

## Other data fixes

- **Missing Arabic name:** set `name_ar` from the Arabic label on Wikidata, or another open source you link. Arabic letters only.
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
