# data/

The source of truth. The packages under `packages/` are generated from these files by `node scripts/build.mjs`, so edit here and never edit `packages/js/data.js` or `packages/py/src/lebanon_data/data.json` by hand.

- `governorates.json`, `districts.json`: administrative divisions.
- `localities/<district-id>.json`: towns and villages of one district.
- `schema/*.schema.json`: JSON Schema for each record type, useful for editor autocompletion. `scripts/validate.mjs` enforces the same rules.

See [CONTRIBUTING.md](../CONTRIBUTING.md) for how to add data.
