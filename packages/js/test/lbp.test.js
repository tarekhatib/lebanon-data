import { test } from 'node:test';
import assert from 'node:assert/strict';
import { formatLbp, parseLbp } from '../index.js';

test('formats with default symbol', () => {
  assert.equal(formatLbp(1500000), '1,500,000 LBP');
  assert.equal(formatLbp(0), '0 LBP');
  assert.equal(formatLbp(999), '999 LBP');
  assert.equal(formatLbp(1000), '1,000 LBP');
});

test('rounds to whole pounds and handles negatives', () => {
  assert.equal(formatLbp(1234.6), '1,235 LBP');
  assert.equal(formatLbp(-89500), '-89,500 LBP');
  assert.equal(formatLbp(-0.2), '0 LBP');
});

test('symbol, position and Arabic digits', () => {
  assert.equal(formatLbp(89500, { symbol: 'LL', position: 'before' }), 'LL 89,500');
  assert.equal(formatLbp(89500, { symbol: 'none' }), '89,500');
  assert.equal(formatLbp(1500000, { symbol: 'ل.ل.', digits: 'arab' }), '١٬٥٠٠٬٠٠٠ ل.ل.');
});

test('rejects bad amounts', () => {
  assert.throws(() => formatLbp(NaN), TypeError);
  assert.throws(() => formatLbp('5'), TypeError);
  assert.throws(() => formatLbp(1, { symbol: 'USD' }), RangeError);
});

test('parseLbp round-trips', () => {
  assert.equal(parseLbp('1,500,000 LBP'), 1500000);
  assert.equal(parseLbp('LL 89,500'), 89500);
  assert.equal(parseLbp('١٬٥٠٠٬٠٠٠ ل.ل.'), 1500000);
  assert.equal(parseLbp('-89,500 LBP'), -89500);
  assert.ok(Number.isNaN(parseLbp('abc')));
  assert.ok(Number.isNaN(parseLbp('')));
});
