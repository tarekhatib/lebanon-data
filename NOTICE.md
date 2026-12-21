# Data sources and attribution

## Current data

- **Governorates and districts (`data/governorates.json`, `data/districts.json`):** the official administrative divisions of Lebanon and the ISO 3166-2:LB codes. This is an initial seed entered by the maintainer. Every record is `needs-review` until cross-checked against a cited source.
- **Localities (`data/localities/`):** 1,035 towns and villages imported in v0.2 from [Wikidata](https://www.wikidata.org) (CC0 1.0, public domain), using the data file of the npm package [`@geomelon/lebanon`](https://www.npmjs.com/package/@geomelon/lebanon) (CC0 1.0, generated 2026-10-26 by [geomelon.dev](https://geomelon.dev)) as a snapshot. Each record links its Wikidata item in `source`. Credit is not required by CC0; we give it anyway. The three Aley records entered in v0.1 kept their Wikipedia sources and gained their Wikidata ids. Contributed changes cite their own sources.

## Planned sources

- **UN OCHA COD-AB (Common Operational Datasets, administrative boundaries) for Lebanon on HDX.** Not imported. HDX lists its license as "Other" without clear terms, so it must be confirmed before any data is used.

## Phone numbering

The mobile and landline prefix rules in `packages/js/phone.js` and `packages/py/src/lebanon_data/phone.py` summarise public numbering-plan information. They should be cross-checked against the regulator's current plan. Corrections are welcome.

## Rule for contributors

Only add data you are allowed to license under MIT. Do not copy from proprietary or restrictively licensed maps and directories. If a source requires attribution, add it to this file in the same pull request.
