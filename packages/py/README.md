# lebanon-data (Python)

Lebanon administrative data (governorates, districts, localities in English and Arabic), phone validation and LBP formatting. No dependencies. Python 3.9+.

See the [project README](https://github.com/tarekhatib/lebanon-data#readme) for the full API, data status and how to contribute.

```bash
pip install lebanon-data
```

```python
from lebanon_data import search, parse_phone, format_lbp

search("صيدا")[0]["item"]["name_en"]   # "Sidon"
parse_phone("03 123 456")["e164"]      # "+9613123456"
format_lbp(1500000)                    # "1,500,000 LBP"
```
