# lebanon-data (JavaScript)

Lebanon administrative data (governorates, districts, localities in English and Arabic), phone validation and LBP formatting. No dependencies. ESM, Node 18+.

See the [project README](https://github.com/tarekhatib/lebanon-data#readme) for the full API, data status and how to contribute.

```bash
npm install lebanon-data
```

```js
import { search, parsePhone, formatLbp } from 'lebanon-data';

search('صيدا')[0].item.name_en;        // "Sidon"
parsePhone('03 123 456').e164;         // "+9613123456"
formatLbp(1500000);                    // "1,500,000 LBP"
```
