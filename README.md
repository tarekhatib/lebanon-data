# lebanon-data

Open data and small helpers for building software for Lebanon, in English and Arabic.

- **Administrative data:** governorates, districts (qada) and, with your help, towns and villages.
- **Search:** find places by English or Arabic name, ignoring accents and Arabic spelling variants (`زحلة` = `زحله`, `Saida` = `Sidon`).
- **Phone numbers:** validate, classify (mobile or landline) and format `+961` numbers.
- **LBP formatting:** format and parse Lebanese pound amounts, with Arabic-Indic digits if you want them.
- Two packages, **JavaScript** and **Python**, with no dependencies, built from the same data files in [`data/`](data/).

## Status

This is **v0.1 and not yet published** to npm or PyPI. Use it from source for now.

The data is honest about how finished it is. Every record has a `status`:

| status | meaning |
|---|---|
| `needs-review` | entered from a stated source, not yet independently checked |
| `verified` | checked against a cited source by someone other than the author |

Right now the 8 governorates and 26 districts are `needs-review`, and **localities (towns and villages) are empty**. That is the main job, and where help is most useful. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Use it

### JavaScript (Node 18+, ESM)

```js
import { search, getDistrict, districtsOf, parsePhone, formatLbp } from './packages/js/index.js';

search('صيدا')[0].item.name_en;      // "Sidon"
search('Zahlé')[0].item.id;          // "zahle"
districtsOf('LB-NA').map((d) => d.name_en); // Nabatieh governorate districts

parsePhone('03 123 456');
// { valid: true, type: 'mobile', e164: '+9613123456', international: '+961 3 123 456', national: '03 123 456' }

formatLbp(1500000);                                  // "1,500,000 LBP"
formatLbp(1500000, { symbol: 'ل.ل.', digits: 'arab' }); // "١٬٥٠٠٬٠٠٠ ل.ل."
```

### Python (3.9+)

```python
from lebanon_data import search, parse_phone, format_lbp   # PYTHONPATH=packages/py/src

search("صيدا")[0]["item"]["name_en"]   # "Sidon"
parse_phone("70 123 456")["e164"]      # "+96170123456"
format_lbp(89500, symbol="LL", position="before")  # "LL 89,500"
```

## Data model

```
data/
  governorates.json      8 records, with ISO 3166-2:LB codes
  districts.json         26 records, each pointing to a governorate
  localities/<district>.json   one file per district, a list of towns and villages
  schema/                JSON Schemas describing each record
```

Each record has `name_en`, `name_ar`, optional `alt_names`, a required `source`, and a `status`.
The packages are generated from `data/` by `node scripts/build.mjs`, so a fix to a data file reaches both languages.

## Develop

No install step is needed.

```bash
node scripts/validate.mjs     # check all data files
node scripts/build.mjs        # regenerate the bundled data for both packages (CI does this for you on main)
(cd packages/js && npm test)
(cd packages/py && PYTHONPATH=src python3 -m unittest discover -s tests)
```

## Contributing

First contribution? Pick a district from [`data/localities/`](data/localities/), add a few towns with a source, and open a pull request. The guide walks through a whole example: [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code and data are MIT licensed, see [LICENSE](LICENSE). Data sources and attribution are in [NOTICE.md](NOTICE.md).
