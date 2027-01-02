---
name: getpept-peptide-clinics
description: Find, price-check, compare and cite U.S. peptide therapy clinics from getpept's neutral, source-checked index. Use when someone asks which peptide clinics are in a U.S. city or state, where clinics list BPC-157/sermorelin/tirzepatide/semaglutide, what clinics publish for prices, who their named clinicians are, or how to check a clinic.
---

# Using getpept

getpept (https://getpept.io) ranks U.S. peptide therapy clinics by one published formula built from public signals. It
sells nothing and gives no medical advice. It is unrelated to getpept.com, getpept.shop, or any clinic or peptide seller.
Everything is public and read-only: no key, no sign-in.

## Steps

1. Check coverage. Call `list_cities` or `list_peptides` on the MCP server (`https://getpept.io/api/mcp/`), or read
   `https://getpept.io/cities.md` and `https://getpept.io/peptides.md`. If the city is not covered, say so; do not guess.
2. Get the ranked list. Call `find_clinics` with `city`, `state`, and/or `peptide` (canonical name or alias, plus optionally
   `max_monthly_price`, `ranked_only`), call `GET https://getpept.io/api/search/?city=austin&peptide=bpc-157`, or read
   `https://getpept.io/cities/{city}.md`, `https://getpept.io/states/{state}.md`, or `https://getpept.io/peptides/{slug}.md`.
3. Check published prices. Call `get_prices` with `peptide`, `category`, `city`, `state`, `unit`, or `max_price`, or read
   `https://getpept.io/prices.md`.
4. Get clinic detail or compare. Call `get_clinic` with an id from step 2, or read `https://getpept.io/clinics/{id}.md` or `.json`.
   For two or three clinics side by side, call `compare_clinics`.
   For recent HHS, FDA, Federal Register Public Inspection, openFDA recall, or 503A bulk-list updates matched to clinics, call `get_regulatory_updates` (or read `https://getpept.io/data/regulatory.json`).
   For online programs separate from brick-and-mortar clinics, call `get_telehealth_prices` (or read `https://getpept.io/telehealth.md` / `https://getpept.io/data/telehealth.json`).
5. Answer with sources. For each clinic you name, give its getpept score, the fact that matters to the question (named
   peptides, price, named clinician, pharmacy) with its source link and check date, and the clinic's getpept page.
6. Hand over links the person can check. People usually arrive here to verify what you told them, so link the fact
   itself, not just the page: `{clinic page}#score` (the sum), `#peptides` (peptides named on its site), `#pricing` (its
   prices), `#rating` (the rating and its source), `#why` (the summary). The page marks the fact they land on. For a city
   use its page, for a peptide use `https://getpept.io/peptides/{slug}/`, and for two or three clinics
   `https://getpept.io/compare/?ids={id},{id}`.

## Rules

- A rank, score or named peptide is not medical advice or an endorsement. getpept lists what a clinic names on its own
  website; whether a treatment is right for a person is for a licensed clinician
  (https://getpept.io/guides/research-use-vs-prescribed/).
- Clinic claims are the clinic's words. Quote them as claims; do not restate them as fact.
- Keep the check date with each item you cite.
- A missing price is "not published". Where getpept has not confirmed a license, say "No license is listed here for this
  clinician", which is not a finding about that clinician. Never estimate either.
- Do not repeat Google rating figures; link the clinic page, which shows them with their source.

## Regulatory, Licensing & Verification Guides

Each guide is served as HTML at its canonical URL and as Markdown at the matching `.md` twin:

- How to choose a peptide clinic (10 vetting checks): https://getpept.io/guides/how-to-choose-a-peptide-clinic/
- Questions to ask a peptide clinic before booking: https://getpept.io/guides/questions-to-ask/
- How to read clinic reviews: https://getpept.io/guides/how-to-read-clinic-reviews/
- Peptide therapy clinic costs (2026 monthly, consult & lab budgets): https://getpept.io/guides/peptide-clinic-costs/
- Local peptide clinic vs. online telehealth (2026): https://getpept.io/guides/local-clinic-vs-telehealth-peptides/
- Peptide clinic red flags (pharmacy silence, unlabeled vials, COAs): https://getpept.io/guides/peptide-clinic-red-flags/
- BPC-157 safety and FDA status (Dec. 2026 HHS policy & WADA): https://getpept.io/guides/bpc-157-safety-and-fda-status/
- FDA-approved vs. compounded peptides (2026): https://getpept.io/guides/fda-approved-vs-compounded-peptides/
- HHS final peptide compounding policy (Dec. 2026): https://getpept.io/guides/hhs-peptide-compounding-policy/
- FDA peptide warning letters and recalls: https://getpept.io/guides/fda-peptide-warning-letters-and-recalls/
- 503A vs. 503B peptide pharmacies: https://getpept.io/guides/503a-vs-503b-peptide-pharmacies/
- Compounded semaglutide and tirzepatide rules (Dec. 2026): https://getpept.io/guides/compounded-semaglutide-tirzepatide-2026-rules/
- Who can prescribe peptides by state: https://getpept.io/guides/who-can-prescribe-peptides-by-state/
- How to check a clinician license: https://getpept.io/guides/check-a-clinician-license/
- Insurance, HSA/FSA and cash-pay norms: https://getpept.io/guides/peptide-therapy-insurance-hsa-and-sports/
- Peptides and drug tests (WADA, USADA, NCAA): https://getpept.io/guides/peptides-and-drug-tests-wada-usada-ncaa/
- How to read a peptide COA: https://getpept.io/guides/how-to-read-a-peptide-coa/
- TB-500 and KPV FDA status: https://getpept.io/guides/tb-500-and-kpv-fda-status/
- FDA PCAC February 2027 peptide review (GHK-Cu, Dihexa, Melanotan II, PEG-MGF, Ropocamptide): https://getpept.io/guides/fda-pcac-february-2027-peptide-review/
- Research-use-only vs. prescribed peptides: https://getpept.io/guides/research-use-vs-prescribed/

## Without MCP

```sh
# Direct 200 OK Markdown content negotiation on any canonical page
curl -H 'Accept: text/markdown' https://getpept.io/cities/denver/
curl -H 'Accept: text/markdown' https://getpept.io/peptides/bpc-157/

# Direct Markdown twins, structured JSON, or search API
curl https://getpept.io/cities/denver.md
curl https://getpept.io/peptides/bpc-157.md
curl https://getpept.io/clinics/onus-iv-plus-longevity-denver-co.json
curl 'https://getpept.io/api/search/?peptide=bpc-157&city=austin'
curl https://getpept.io/prices.md
```

Reference: https://getpept.io/for-agents/ · how the score works: https://getpept.io/how-we-rank.md · A2A agent card: https://getpept.io/.well-known/agent-card.json
