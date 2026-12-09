#!/usr/bin/env bash
# Creates the starter issue backlog. Requires the GitHub CLI, logged in: gh auth login
# Usage: ./scripts/seed-issues.sh   (run from the repo root; safe to run once)
set -euo pipefail
REPO="${1:-tarekhatib/lebanon-data}"

gh label create "data" --repo "$REPO" --color 0E8A16 --description "Data changes" 2>/dev/null || true
gh label create "good first issue" --repo "$REPO" --color 7057FF --description "Good for newcomers" 2>/dev/null || true
gh label create "help wanted" --repo "$REPO" --color 008672 --description "Extra attention is needed" 2>/dev/null || true
gh label create "arabic" --repo "$REPO" --color 1D76DB --description "Arabic names and spelling" 2>/dev/null || true

body_loc() {
  cat <<BODY
Add the towns and villages of **$1** to \`data/localities/$2.json\`.

How: see [CONTRIBUTING.md](https://github.com/tarekhatib/lebanon-data/blob/main/CONTRIBUTING.md#add-localities-to-a-district-about-20-minutes). Every record needs a source. Comment below to claim this district.

Done when: the file has verified-source records, \`node scripts/validate.mjs\` passes, and generated files are rebuilt.
BODY
}

node -e '
const d=require("fs").readFileSync("data/districts.json","utf8");
for (const x of JSON.parse(d)) console.log(x.id+"\t"+x.name_en);
' | while IFS=$'\t' read -r id name; do
  gh issue create --repo "$REPO" --title "Add localities: $name" --label "data,good first issue,help wanted" --body "$(body_loc "$name" "$id")"
done

gh issue create --repo "$REPO" --title "Cross-check governorates and districts against UN OCHA COD-AB" --label "data,help wanted" \
  --body "Compare data/governorates.json and data/districts.json with the OCHA COD-AB Lebanon dataset on HDX. Fix differences, cite the source, and mark records verified. Check the dataset license first and credit it in NOTICE.md."
gh issue create --repo "$REPO" --title "Verify Arabic names and alternative spellings of districts" --label "data,arabic,good first issue" \
  --body "Check name_ar and alt_names for all 26 districts against a cited source. Add common alternative spellings."
gh issue create --repo "$REPO" --title "Verify mobile and landline prefix rules against the regulator's numbering plan" --label "help wanted" \
  --body "Compare the rules at the top of packages/js/phone.js and packages/py/src/lebanon_data/phone.py with the official numbering plan. Open a PR with corrections and tests if they differ."
gh issue create --repo "$REPO" --title "Add a postal-style address helper" --label "help wanted" \
  --body "Design a small helper that formats a Lebanese address from governorate, district and locality ids, in English and Arabic. Discuss the API in this issue first."
echo "Done."
