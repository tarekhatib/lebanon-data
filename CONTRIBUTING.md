# Contributing

Thank you for helping. The most useful contribution right now is **adding and verifying towns and villages**. You do not need to know JavaScript or Python, only how to edit a JSON file and open a pull request.

We aim to review pull requests within 2 days. First-time contributors get a friendly review.

## Add localities to a district (about 20 minutes)

1. **Pick a district** from [`data/localities/`](data/localities/). Each district has one file, for example `data/localities/zahle.json`. To avoid duplicate work, open an issue with the **Add localities** form first, or comment on the tracking issue, saying which district you are taking.
2. **Find a trustworthy source** for the names and Arabic spellings. Official publications, UN OCHA data, municipality or central administration lists, or your own on-the-ground knowledge written up with a clear description. Do **not** copy from proprietary map or directory products.
3. **Edit the district file.** Each entry looks like this (illustrative example, replace with real data and a real source):

   ```json
   {
     "id": "zahle-example-town",
     "name_en": "Example Town",
     "name_ar": "بلدة المثال",
     "alt_names": ["Exampletown"],
     "district": "zahle",
     "type": "town",
     "lat": 33.85,
     "lon": 35.9,
     "source": "https://example.org/the-list-you-used",
     "status": "needs-review"
   }
   ```

   Rules:
   - `id` is lower-case kebab-case and **starts with the district id** (`zahle-...`). It must be unique.
   - `name_ar` must contain Arabic script. `name_en` is the usual English spelling; put other spellings in `alt_names`.
   - `type` is one of `city`, `town`, `village`, `neighbourhood`.
   - `lat` and `lon` are optional, but give both or neither. Only add them if your source has them.
   - `source` is **required**. New records start as `needs-review`.
4. **Check your work (optional if you edit in the browser).** If you have Node installed, no other setup is needed:

   ```bash
   node scripts/validate.mjs
   ```

   It tells you exactly what is wrong. If you edit the file on GitHub's website instead, skip this: CI runs the same check on your pull request and shows any problem. You never need to rebuild anything, a bot regenerates the packaged data after your PR is merged.
5. **Open a pull request.** Fill in the checklist. One district per pull request keeps reviews quick.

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

## For the maintainer: seeding issues

`scripts/seed-issues.sh` creates one "Add localities" issue per district, plus a few general ones, using the GitHub CLI (`gh auth login` first).
