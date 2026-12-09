import { test } from 'node:test';
import assert from 'node:assert/strict';
import { parsePhone, isValidPhone } from '../index.js';

test('mobile 7-digit (03)', () => {
  const r = parsePhone('03 123 456');
  assert.deepEqual(r, { valid: true, type: 'mobile', e164: '+9613123456', international: '+961 3 123 456', national: '03 123 456' });
});

test('mobile 8-digit prefixes', () => {
  for (const p of ['70', '71', '76', '78', '79', '81']) {
    const r = parsePhone(`+961 ${p} 123 456`);
    assert.equal(r.valid, true, p);
    assert.equal(r.type, 'mobile', p);
    assert.equal(r.e164, `+961${p}123456`);
    assert.equal(r.international, `+961 ${p} 123 456`);
  }
});

test('landlines', () => {
  const r = parsePhone('01 234 567');
  assert.equal(r.valid, true);
  assert.equal(r.type, 'landline');
  assert.equal(r.e164, '+9611234567');
  for (const n of ['04 123 456', '05 123 456', '06 123 456', '07 123 456', '08 123 456', '09 123 456']) assert.equal(parsePhone(n).type, 'landline', n);
});

test('accepts common input styles', () => {
  for (const s of ['+961 70 123 456', '00961 70 123 456', '961-70-123-456', '070 123 456', '70123456', '(70) 123-456', 70123456]) {
    assert.equal(parsePhone(s).e164, '+96170123456', String(s));
  }
});

test('accepts Arabic-Indic digits', () => {
  assert.equal(parsePhone('٠٣ ١٢٣ ٤٥٦').e164, '+9613123456');
});

test('rejects bad input with a reason', () => {
  assert.deepEqual(parsePhone(''), { valid: false, reason: 'empty' });
  assert.equal(parsePhone('abc').reason, 'invalid-characters');
  assert.equal(parsePhone('+33 1 23 45 67 89').valid, false);
  assert.equal(parsePhone('+962 7 9012 3456').reason, 'wrong-country-code');
  assert.equal(parsePhone('3 12').reason, 'wrong-length');
  assert.equal(parsePhone('72 123 456').reason, 'unknown-prefix'); // 72 is not an assigned mobile prefix
  assert.equal(parsePhone(null).reason, 'not-a-string');
  assert.equal(isValidPhone('03 123 456'), true);
  assert.equal(isValidPhone('12345'), false);
});
