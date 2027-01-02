# lebanon-data

Open data and small helpers for building software for Lebanon, in English and Arabic.

- **Administrative data:** governorates, districts (qada) and over 1,000 towns and villages, in English, Arabic and French.
- **Search:** find places by English or Arabic name, ignoring accents and Arabic spelling variants (`زحلة` = `زحله`, `Saida` = `Sidon`).
- **Phone numbers:** validate, classify (mobile or landline) and format `+961` numbers.
- **LBP formatting:** format and parse Lebanese pound amounts, with Arabic-Indic digits if you want them.
- Two packages, **JavaScript** and **Python**, with no dependencies, built from the same data files in [`data/`](data/).

## Status

This is **v0.2**. The JavaScript package is on [npm](https://www.npmjs.com/package/lebanon-data) and the Python package is on [PyPI](https://pypi.org/project/lebanon-data/).

The data is honest about how finished it is. Every record has a `status`:

| status | meaning |
|---|---|
| `needs-review` | entered from a stated source, not yet independently checked |
| `verified` | checked against a cited source by someone other than the author |

Right now the governorates and districts are `needs-review`. The 1,035 towns came from Wikidata (public domain) and are `needs-review` too: most still need their district filled in, and some need an Arabic name. That is the main job, and where help is most useful. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Use it

### JavaScript (Node 18+, ESM)

```bash
npm install lebanon-data
```

```js
import {
  search, getDistrict, getLocality, localityByWikidata, districtsOf, parsePhone, formatLbp,
} from 'lebanon-data';

search('صيدا')[0].item.name_en;      // "Sidon"
search('Zahlé')[0].item.id;          // "zahle"
districtsOf('LB-NA').map((d) => d.name_en); // Nabatieh governorate districts
getLocality('q3820').name_en;          // "Beirut"
localityByWikidata('Q26338').name_en;  // "Aley" (Wikidata id differs from the record id)

parsePhone('03 123 456');
// { valid: true, type: 'mobile', e164: '+9613123456', international: '+961 3 123 456', national: '03 123 456' }

formatLbp(1500000);                                  // "1,500,000 LBP"
formatLbp(1500000, { symbol: 'ل.ل.', digits: 'arab' }); // "١٬٥٠٠٬٠٠٠ ل.ل."
```

### Python (3.9+)

```bash
pip install lebanon-data
```

```python
from lebanon_data import search, get_locality, locality_by_wikidata, parse_phone, format_lbp

search("صيدا")[0]["item"]["name_en"]   # "Sidon"
get_locality("q3820")["name_en"]          # "Beirut"
locality_by_wikidata("Q26338")["name_en"] # "Aley"
parse_phone("70 123 456")["e164"]      # "+96170123456"
format_lbp(89500, symbol="LL", position="before")  # "LL 89,500"
```

## Data model

```
data/
  governorates.json          8 records, with ISO 3166-2:LB codes
  districts.json             26 records, each pointing to a governorate
  localities/<id>.json       one file per town or village
  schema/                    JSON Schemas describing each record
```

A locality has `name_en`, `name_ar`, optional `name_fr` and `alt_names`, its `governorate` and `district` (either can be `null` while unknown), `type`, optional `lat`/`lon`, its `wikidata` id when it has one, a required `source`, and a `status`.
The packages are generated from `data/` by `node scripts/build.mjs`, so a fix to a data file reaches both languages.

## CSV and GeoJSON downloads from source

Run `python3 scripts/export_localities.py` to generate `dist/localities.csv`
and `dist/localities.geojson` without installing either package. Use
`--output-dir PATH` to choose a different directory. Both files include every
locality, including records still marked `needs-review`.

The CSV uses UTF-8, the locality schema's columns, empty cells for absent or null
fields, and JSON arrays in the `alt_names` column. The GeoJSON uses
longitude/latitude points and retains every original field in feature
properties; localities without coordinates have null geometry. See
[NOTICE.md](NOTICE.md) for data sources and attribution.

## Develop

No install step is needed.

```bash
node scripts/validate.mjs     # check all data files
node scripts/build.mjs        # regenerate the bundled data for both packages (CI does this for you on main)
(cd packages/js && npm test)
(cd packages/py && PYTHONPATH=src python3 -m unittest discover -s tests)
python3 -m unittest discover -s scripts/tests  # test locality exports
```

## Contributing

First contribution? Pick an issue labeled [`good first issue`](https://github.com/tarekhatib/lebanon-data/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22): most are 15-minute fixes you can do in your browser, like looking up a few towns on Wikidata and filling in their district. The guide walks through a whole example: [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Code and data are MIT licensed, see [LICENSE](LICENSE). Data sources and attribution are in [NOTICE.md](NOTICE.md).
