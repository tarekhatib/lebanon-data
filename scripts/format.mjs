// Rewrites every town file in data/localities/ in the standard layout.
// Run: node scripts/format.mjs
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const FIELDS = ['id', 'name_en', 'name_ar', 'name_fr', 'alt_names', 'governorate', 'district', 'type', 'lat', 'lon', 'wikidata', 'source', 'status'];
const dir = join(root, 'data/localities');
let changed = 0;
for (const f of readdirSync(dir).filter((x) => x.endsWith('.json'))) {
  const path = join(dir, f);
  const text = readFileSync(path, 'utf8');
  const o = JSON.parse(text);
  const ordered = {};
  for (const k of FIELDS) if (k in o) ordered[k] = o[k];
  for (const k of Object.keys(o)) if (!(k in ordered)) ordered[k] = o[k];
  const out = JSON.stringify(ordered, null, 2) + '\n';
  if (out !== text) { writeFileSync(path, out); changed++; }
}
console.log(`Formatted ${changed} file(s).`);
