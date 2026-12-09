// Lebanese phone numbers (country code +961).
//
// Numbering rules implemented (national significant number, without the trunk "0"):
//   mobile    7 digits starting with 3                      e.g. 03 123 456
//   mobile    8 digits starting with 70, 71, 76, 78, 79, 81 e.g. 70 123 456
//   landline  7 digits starting with 1, 4, 5, 6, 7, 8, 9    e.g. 01 123 456
// These follow public numbering-plan information. If the regulator's plan changes,
// update MOBILE_8 / the rules below and the tests. See CONTRIBUTING.md.

const MOBILE_8 = new Set(['70', '71', '76', '78', '79', '81']);
const LANDLINE_FIRST = new Set(['1', '4', '5', '6', '7', '8', '9']);

function invalid(reason) {
  return { valid: false, reason };
}

function group(national) {
  // 7 digits: "3 123 456"  8 digits: "70 123 456"
  const lead = national.length === 8 ? national.slice(0, 2) : national.slice(0, 1);
  const rest = national.slice(lead.length);
  return `${lead} ${rest.slice(0, 3)} ${rest.slice(3)}`;
}

/**
 * Parse and classify a Lebanese phone number.
 * Accepts "+961 3 123 456", "00961 70 123 456", "961-81-123-456", "03 123 456", "70123456".
 * Arabic-Indic digits are accepted.
 */
export function parsePhone(input) {
  if (typeof input !== 'string' && typeof input !== 'number') return invalid('not-a-string');
  let s = String(input)
    .replace(/[٠-٩]/g, (d) => String(d.charCodeAt(0) - 0x0660))
    .replace(/[۰-۹]/g, (d) => String(d.charCodeAt(0) - 0x06f0))
    .trim();
  if (/[^\d\s()+.\-]/.test(s)) return invalid('invalid-characters');
  const hadPlus = s.startsWith('+');
  s = s.replace(/[^\d]/g, '');
  if (!s) return invalid('empty');

  if (s.startsWith('00961')) s = s.slice(5);
  else if (hadPlus || s.startsWith('961')) {
    if (!s.startsWith('961')) return invalid('wrong-country-code');
    s = s.slice(3);
  }
  if (s.startsWith('0')) s = s.slice(1); // trunk prefix

  if (!/^\d+$/.test(s)) return invalid('invalid-characters');
  let type = null;
  if (s.length === 7 && s[0] === '3') type = 'mobile';
  else if (s.length === 8 && MOBILE_8.has(s.slice(0, 2))) type = 'mobile';
  else if (s.length === 7 && LANDLINE_FIRST.has(s[0])) type = 'landline';
  if (!type) return invalid(s.length === 7 || s.length === 8 ? 'unknown-prefix' : 'wrong-length');

  const trunk = `0${group(s)}`;
  return {
    valid: true,
    type,
    e164: `+961${s}`,
    international: `+961 ${group(s)}`,
    national: trunk,
  };
}

export function isValidPhone(input) {
  return parsePhone(input).valid;
}
