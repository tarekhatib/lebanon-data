# Data sources and attribution

## Current data

- **Governorates and districts (`data/governorates.json`, `data/districts.json`):** the official administrative divisions of Lebanon and the ISO 3166-2:LB codes. This is an initial seed entered by the maintainer. Every record is `needs-review` until cross-checked against a cited source.
- **Localities (`data/localities/`):** empty at v0.1. Each contributed record must cite its own source.

## Planned sources

- **UN OCHA COD-AB (Common Operational Datasets, administrative boundaries) for Lebanon on HDX.** Not imported yet. Its license and attribution terms must be confirmed before any data is imported, and credit added here when it is.

## Phone numbering

The mobile and landline prefix rules in `packages/js/phone.js` and `packages/py/src/lebanon_data/phone.py` summarise public numbering-plan information. They should be cross-checked against the regulator's current plan. Corrections are welcome.

## Rule for contributors

Only add data you are allowed to license under MIT. Do not copy from proprietary or restrictively licensed maps and directories. If a source requires attribution, add it to this file in the same pull request.
