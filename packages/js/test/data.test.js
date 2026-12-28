import { test } from 'node:test';
import assert from 'node:assert/strict';
import { governorates, districts, getGovernorate, getDistrict, districtsOf, search, normalize } from '../index.js';

test('administrative structure', () => {
  assert.equal(governorates.length, 8);
  assert.equal(districts.length, 26);
  assert.equal(getGovernorate('LB-BI').name_en, 'Beqaa');
  assert.equal(getGovernorate('beqaa').iso, 'LB-BI');
  assert.equal(getDistrict('sidon').governorate, 'south-lebanon');
  assert.equal(getDistrict('nope'), null);
  assert.deepEqual(districtsOf('LB-NA').map((d) => d.id).sort(), ['bint-jbeil', 'hasbaya', 'marjayoun', 'nabatieh']);
  assert.equal(districtsOf('beirut').length, 1);
});

test('every district belongs to a known governorate', () => {
  for (const d of districts) assert.ok(getGovernorate(d.governorate), d.id);
});

test('normalize handles Arabic and Latin variants', () => {
  assert.equal(normalize('Zahlé'), 'zahle');
  assert.equal(normalize('زحلة'), normalize('زحله'));
  assert.equal(normalize('أعالي'), normalize('اعالي'));
  assert.equal(normalize('  Bint-Jbeil  '), 'bint jbeil');
});

test('search finds by English, Arabic and alternative names', () => {
  assert.equal(search('Sidon')[0].item.id, 'sidon');
  assert.equal(search('Saida')[0].item.id, 'sidon');
  assert.equal(search('صيدا')[0].item.id, 'sidon');
  assert.equal(search('زحله')[0].item.id, 'zahle');
  assert.equal(search('byblos', { types: ['district'] })[0].item.id, 'jbeil');
  assert.equal(search('  ')[0], undefined);
  assert.equal(search('Beirut', { types: ['governorate'] }).length, 1);
  assert.ok(search('a', { limit: 3 }).length <= 3);
});

test('localities: one record per town, linked to known places', async () => {
  const { localities, localitiesOf, getDistrict, getGovernorate } = await import('../index.js');
  assert.ok(localities.length > 1000);
  for (const l of localities) {
    if (l.governorate !== null) assert.ok(getGovernorate(l.governorate), l.id);
    if (l.district !== null) assert.equal(getDistrict(l.district).governorate, l.governorate, l.id);
  }
  assert.ok(localitiesOf('beirut').some((l) => l.wikidata === 'Q3820'));
  assert.equal(search('Jounieh', { types: ['locality'] })[0].item.wikidata, 'Q26155');
  assert.equal(search('Beyrouth', { types: ['locality'] })[0].item.wikidata, 'Q3820');
});
