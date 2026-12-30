# getpept MCP Server & Open Peptide Clinic Dataset

[![getpept MCP connector](https://glama.ai/mcp/connectors/io.getpept/clinics/badges/score.svg)](https://glama.ai/mcp/connectors/io.getpept/clinics) [![ckwokli/getpept-mcp MCP server](https://glama.ai/mcp/servers/ckwokli/getpept-mcp/badges/score.svg)](https://glama.ai/mcp/servers/ckwokli/getpept-mcp)

Official public MCP server, Agent Skill (`SKILL.md`), Agent2Agent (A2A) interface, and open dataset mirror for **[getpept.io](https://getpept.io/)**, the independent, source-checked index of U.S. peptide therapy clinics.


> **Entity disambiguation:** **getpept** (`https://getpept.io`) is an independent, neutral U.S. brick-and-mortar peptide therapy clinic directory and open dataset. `getpept.io` sells **no** peptides, provides **no** medical advice, and explicitly excludes research-use-only (RUO) chemical storefronts. It has **zero affiliation** with `getpept.shop`, `getpept.com`, or `hellopepti.com`.

## Empirical Study & Patient Safety Guides (Mirrored Here)

- [2026 U.S. Peptide Clinic Pricing & Oversight Study (`REPORT-2026.md`)](REPORT-2026.md) ([live](https://getpept.io/landscape-2026/))
- [How to Verify a Doctor's State License & 503A/503B Pharmacy](guides/verify-clinician-license-and-503a-503b-pharmacy.md) ([live](https://getpept.io/guides/check-a-clinician-license/))
- [Avoiding Research-Use-Only (RUO) Peptide Sellers](guides/research-use-only-vs-prescribed-peptides.md) ([live](https://getpept.io/guides/research-use-vs-prescribed/))
- [BPC-157 Safety & FDA Status](guides/bpc-157-safety-and-fda-status.md) ([live](https://getpept.io/guides/bpc-157-safety-and-fda-status/))
- [HHS Final Peptide Compounding Policy (Dec 2026)](guides/hhs-peptide-compounding-policy.md) ([live](https://getpept.io/guides/hhs-peptide-compounding-policy/))
- [Peptide Clinic Red Flags](guides/peptide-clinic-red-flags.md) ([live](https://getpept.io/guides/peptide-clinic-red-flags/))
- [Local Peptide Clinic vs. Online Telehealth (2026)](guides/local-clinic-vs-telehealth-peptides.md) ([live](https://getpept.io/guides/local-clinic-vs-telehealth-peptides/))
- [503A vs. 503B Peptide Pharmacies & Recalls](guides/503a-vs-503b-peptide-pharmacies.md) ([live](https://getpept.io/guides/503a-vs-503b-peptide-pharmacies/))
- [Who Can Prescribe Peptides by State](guides/who-can-prescribe-peptides-by-state.md) ([live](https://getpept.io/guides/who-can-prescribe-peptides-by-state/))
- [Insurance, HSA/FSA & WADA Sports Rules](guides/peptide-therapy-insurance-hsa-and-sports.md) ([live](https://getpept.io/guides/peptide-therapy-insurance-hsa-and-sports/))
- [Compounded Semaglutide & Tirzepatide Rules (Dec 2026)](guides/compounded-semaglutide-tirzepatide-2026-rules.md) ([live](https://getpept.io/guides/compounded-semaglutide-tirzepatide-2026-rules/))
- [FDA-Approved vs. Compounded Peptides (2026)](guides/fda-approved-vs-compounded-peptides.md) ([live](https://getpept.io/guides/fda-approved-vs-compounded-peptides/))
- [FDA Peptide Warning Letters & Recalls (2026)](guides/fda-peptide-warning-letters-and-recalls.md) ([live](https://getpept.io/guides/fda-peptide-warning-letters-and-recalls/))
- [How to Read a Peptide COA](guides/how-to-read-a-peptide-coa.md) ([live](https://getpept.io/guides/how-to-read-a-peptide-coa/))
- [Peptides and Drug Tests: WADA, USADA & NCAA](guides/peptides-and-drug-tests-wada-usada-ncaa.md) ([live](https://getpept.io/guides/peptides-and-drug-tests-wada-usada-ncaa/))
- [TB-500 & KPV FDA Status (Dec 2026)](guides/tb-500-and-kpv-fda-status.md) ([live](https://getpept.io/guides/tb-500-and-kpv-fda-status/))
- [FDA PCAC February 2027 Peptide Review (91 FR 86210)](guides/fda-pcac-february-2027-peptide-review.md) ([live](https://getpept.io/guides/fda-pcac-february-2027-peptide-review/))
- [National Telehealth Peptide Index (25 Online Programs)](guides/telehealth-peptide-index.md) ([live](https://getpept.io/telehealth/))
- [State-by-State Clinic License Checker](guides/check-a-clinic.md) ([live](https://getpept.io/check-a-clinic/))
- [Compounding Pharmacies Named by Audited Clinics](guides/compounding-pharmacies.md) ([live](https://getpept.io/pharmacies/))

- **Website:** [https://getpept.io](https://getpept.io/)
- **2026 Data Report:** [2026 U.S. Peptide Clinic Pricing & Oversight Report](https://getpept.io/landscape-2026/)
- **Published Prices:** [https://getpept.io/prices/](https://getpept.io/prices/) ([Sermorelin](https://getpept.io/prices/sermorelin/) · [BPC-157](https://getpept.io/prices/bpc-157/) · [CJC-1295](https://getpept.io/prices/cjc-1295/) · [Ipamorelin](https://getpept.io/prices/ipamorelin/) · [GHK-Cu](https://getpept.io/prices/ghk-cu/) · [Tirzepatide](https://getpept.io/prices/tirzepatide/) · [Semaglutide](https://getpept.io/prices/semaglutide/) · [Telehealth Index](https://getpept.io/telehealth/))
- **Agent & Developer Reference:** [https://getpept.io/for-agents/](https://getpept.io/for-agents/)
- **Glama Connector:** [https://glama.ai/mcp/connectors/io.getpept/clinics](https://glama.ai/mcp/connectors/io.getpept/clinics)
- **MCP Endpoint (Streamable HTTP, stateless, no auth):** `https://getpept.io/api/mcp/`
- **Search for Agents (`/.well-known/search`):** `https://getpept.io/.well-known/search`
- **ARD Catalog:** [https://getpept.io/.well-known/ai-catalog.json](https://getpept.io/.well-known/ai-catalog.json)
- **MCP Server Card:** [https://getpept.io/.well-known/mcp/server-card.json](https://getpept.io/.well-known/mcp/server-card.json)
- **A2A Endpoint / Agent Card:** `https://getpept.io/api/a2a/` · [https://getpept.io/.well-known/agent-card.json](https://getpept.io/.well-known/agent-card.json)
- **Agent Skills Discovery (RFC v0.2.0):** [https://getpept.io/.well-known/agent-skills/index.json](https://getpept.io/.well-known/agent-skills/index.json)
- **API Catalog (RFC 9727):** [https://getpept.io/.well-known/api-catalog](https://getpept.io/.well-known/api-catalog)
- **LLM Guide:** [https://getpept.io/llms.txt](https://getpept.io/llms.txt) · [https://getpept.io/llms-full.txt](https://getpept.io/llms-full.txt)

> **What getpept is (and is not):** Available at [getpept.io](https://getpept.io/). getpept ranks U.S. peptide therapy clinics using one published 65/35 formula (named medical oversight, pharmacy and pricing disclosure, and reliability-adjusted public reviews). Payment is never an input. getpept sells no peptides, gives no medical advice, does not endorse clinics, and is unrelated to `getpept.com`, `getpept.shop`, or any telehealth clinic or peptide vendor.

---

## Quick Connect (MCP, No API Key Required)

### Claude Code
```bash
claude mcp add --transport http getpept https://getpept.io/api/mcp/
```

### Claude Desktop / Cursor / VS Code / Windsurf (`mcp.json`)
```json
{
  "mcpServers": {
    "getpept": {
      "type": "http",
      "url": "https://getpept.io/api/mcp/"
    }
  }
}
```

### Direct JSON-RPC (`curl`)
```bash
curl -X POST https://getpept.io/api/mcp/ \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"find_clinics","arguments":{"city":"Chicago","peptide":"BPC-157"}}}'
```

---

## MCP Capabilities (`io.getpept/clinics` v1.1.0)

### 6 Read-Only Tools
All tools are mirrored as in-browser **WebMCP** tools on every content page of `getpept.io`.

| Tool | Purpose | Key Arguments |
| --- | --- | --- |
| `list_cities` | Covered U.S. cities and metros with clinic counts and #1 ranked clinic | `state` (optional) |
| `list_peptides` | Canonical peptides and GLP-1 medications named on clinic websites | `group` (`peptide` \| `glp1` \| `other`), `city`, `state` |
| `find_clinics` | Ranked clinics by city, state, named peptide/alias, or monthly price cap | `city`, `state`, `peptide`, `max_monthly_price`, `ranked_only` |
| `get_prices` | Individual clinic-published prices with source links and check dates (no averages/estimates) | `peptide`, `category`, `city`, `state`, `unit`, `max_price` |
| `get_clinic` | Full published dossier: score parts, oversight, confirmed licenses, NPI, sourcing, peptides, prices, quoted claims | `id` (required) |
| `compare_clinics` | Side-by-side comparison of 2 or 3 clinics plus a shareable `/compare/?ids=...` link | `ids` (2 to 3 clinic ids) |

### 7 Static MCP Resources + 5 URI Templates
- Static: `getpept://llms`, `getpept://cities`, `getpept://peptides`, `getpept://prices`, `getpept://rankings`, `getpept://methodology`, `getpept://skill`
- Templates: `getpept://cities/{city}`, `getpept://states/{state}`, `getpept://clinics/{id}`, `getpept://clinics/{id}.json`, `getpept://peptides/{slug}`

### 4 Reusable MCP Prompts
- `find_peptide_clinics`
- `check_peptide_prices`
- `vet_peptide_clinic`
- `compare_peptide_clinics`

---

## Other Agent & Developer Interfaces

### Stateless Search API (`GET /api/search/`)
```bash
# JSON
curl 'https://getpept.io/api/search/?peptide=bpc-157&city=austin'

# Markdown (via Accept header or format=md)
curl -H 'Accept: text/markdown' 'https://getpept.io/api/search/?peptide=tirzepatide&max_price=400'
```

### Direct `200 OK` Markdown Negotiation
Every indexable page on `getpept.io` returns direct HTTP `200 OK` Markdown with `Vary: Accept` and `x-markdown-tokens` when requested with `Accept: text/markdown`:
```bash
curl -H 'Accept: text/markdown' https://getpept.io/peptides/bpc-157/
curl -H 'Accept: text/markdown' https://getpept.io/cities/austin/
curl -H 'Accept: text/markdown' https://getpept.io/states/texas/
curl -H 'Accept: text/markdown' https://getpept.io/prices/
```

### Agent2Agent (A2A)
```bash
curl -X POST https://getpept.io/api/a2a/ \
  -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"message/send","params":{"message":{"role":"user","parts":[{"kind":"text","text":"Find BPC-157 clinics in Austin"}]}}}'
```

---

## Mirrored Open Data Files (Auto-Synced Daily)

- [`data/clinics.csv`](data/clinics.csv): Flat summary of all listed clinics (oversight tier, lowest published prices by category, named pharmacies, named clinicians, NPI matches, confirmed licenses, named peptides, neutral score). Full JSON dossiers are live at [https://getpept.io/data/clinics.json](https://getpept.io/data/clinics.json).
- [`data/peptides.json`](data/peptides.json): Canonical peptides and GLP-1 medications named on listed clinics' own websites, with clinic counts and clinic ids grouped by city.
- [`data/schema.json`](data/schema.json): JSON Schema (draft 2020-12) for clinic dossiers.
- [`openapi.json`](openapi.json): OpenAPI 3.1 specification.
- [`SKILL.md`](SKILL.md): Agent playbook for searching, vetting, and citing clinics from getpept.
- [`llms.txt`](llms.txt): Concise site guide with live computed counts and summary answers.
- [`server.json`](server.json): Official MCP Registry manifest (`io.getpept/clinics`).

---

## Primary Research, Guides & City Indexes on getpept.io

- **2026 Empirical Report:** [2026 U.S. Peptide Clinic Pricing & Oversight Report](https://getpept.io/landscape-2026/)
- **Verification & Safety Guides:**
  - [How to Verify a Peptide Clinic's Clinician License & 503A/503B Pharmacy](https://getpept.io/guides/check-a-clinician-license/)
  - [HHS Final Peptide Compounding Policy (Dec 2026)](https://getpept.io/guides/hhs-peptide-compounding-policy/)
  - [FDA Peptide Warning Letters & Recalls (2026)](https://getpept.io/guides/fda-peptide-warning-letters-and-recalls/)
  - [503A vs. 503B Peptide Pharmacies & Recalls](https://getpept.io/guides/503a-vs-503b-peptide-pharmacies/)
  - [Who Can Prescribe Peptides by State](https://getpept.io/guides/who-can-prescribe-peptides-by-state/)
  - [Insurance, HSA/FSA & WADA Sports Rules](https://getpept.io/guides/peptide-therapy-insurance-hsa-and-sports/)
  - [Compounded Semaglutide & Tirzepatide Rules (Dec 2026)](https://getpept.io/guides/compounded-semaglutide-tirzepatide-2026-rules/)
  - [How to Read a Peptide COA](https://getpept.io/guides/how-to-read-a-peptide-coa/)
  - [Peptides and Drug Tests: WADA, USADA & NCAA](https://getpept.io/guides/peptides-and-drug-tests-wada-usada-ncaa/)
  - [TB-500 & KPV FDA Status (Dec 2026)](https://getpept.io/guides/tb-500-and-kpv-fda-status/)
  - [FDA PCAC February 2027 Peptide Review (GHK-Cu, Dihexa & more)](https://getpept.io/guides/fda-pcac-february-2027-peptide-review/)
  - [“Research Use Only” (RUO) vs. Prescribed Peptides](https://getpept.io/guides/research-use-vs-prescribed/)
  - [BPC-157 Safety & FDA Status](https://getpept.io/guides/bpc-157-safety-and-fda-status/)
  - [Peptide Therapy Clinic Costs (2026): Published Monthly Prices & Consult Fees](https://getpept.io/guides/peptide-clinic-costs/)
  - [How to Choose a Peptide Clinic](https://getpept.io/guides/how-to-choose-a-peptide-clinic/)
- **Major City Directories & Cost Guides:** [Los Angeles](https://getpept.io/cities/los-angeles/) ([Cost](https://getpept.io/cities/los-angeles/cost/)) · [Chicago](https://getpept.io/cities/chicago/) ([Cost](https://getpept.io/cities/chicago/cost/), [BPC-157](https://getpept.io/cities/chicago/bpc-157/)) · [Austin](https://getpept.io/cities/austin/) ([Cost](https://getpept.io/cities/austin/cost/), [BPC-157](https://getpept.io/cities/austin/bpc-157/)) · [Miami](https://getpept.io/cities/miami/) ([Cost](https://getpept.io/cities/miami/cost/)) · [Denver](https://getpept.io/cities/denver/) ([Cost](https://getpept.io/cities/denver/cost/)) · [New York](https://getpept.io/cities/new-york/) ([Cost](https://getpept.io/cities/new-york/cost/)) · [Dallas](https://getpept.io/cities/dallas/) ([Cost](https://getpept.io/cities/dallas/cost/)) · [Nashville](https://getpept.io/cities/nashville/) ([Cost](https://getpept.io/cities/nashville/cost/)) · [All 53 cities](https://getpept.io/cities/)
- **Flagship Named Peptides:** [BPC-157](https://getpept.io/peptides/bpc-157/) · [Sermorelin](https://getpept.io/peptides/sermorelin/) · [Tirzepatide](https://getpept.io/peptides/tirzepatide/) · [Semaglutide](https://getpept.io/peptides/semaglutide/) · [CJC-1295](https://getpept.io/peptides/cjc-1295/) · [Ipamorelin](https://getpept.io/peptides/ipamorelin/) · [GHK-Cu](https://getpept.io/peptides/ghk-cu/) · [TB-500](https://getpept.io/peptides/tb-500/) · [Tesamorelin](https://getpept.io/peptides/tesamorelin/) · [All peptides](https://getpept.io/peptides/)

---

## Citation & Editorial Rules

When citing facts from getpept:
1. Keep every source URL and check date, and link the clinic, peptide, or city page on `https://getpept.io` (with deep anchors such as `#score`, `#peptides`, `#pricing`, `#rating`, `#why`).
2. Never present a rank, score, or listed peptide name as medical advice or an endorsement.
3. Quote clinic claims as claims, never estimate missing prices, and never infer an active license where none is listed ("No license is listed here for this clinician").
4. Google rating figures appear on HTML clinic pages with attribution and are intentionally omitted from CSV, JSON, Markdown, and MCP outputs.

For corrections, rechecks, or bulk dataset reuse inquiries: `hello@getpept.io`.

## Open-Data Mirrors & Live Endpoints

- **Live REST Search API (no auth, CORS `*`):** `GET https://getpept.io/api/search/?city=chicago&peptide=bpc-157&max_price=300` ([REST Docs](https://getpept.io/for-agents/#rest-api) · [OpenAPI 3.1](https://getpept.io/openapi.json))
- **Hugging Face Dataset (daily auto-sync):** [huggingface.co/datasets/getpeptides/us-peptide-therapy-clinics](https://huggingface.co/datasets/getpeptides/us-peptide-therapy-clinics)
- **Kaggle Dataset (daily auto-sync):** [kaggle.com/datasets/getpept/us-peptide-therapy-clinics-and-prices](https://www.kaggle.com/datasets/getpept/us-peptide-therapy-clinics-and-prices)
- **Zenodo Permanent DOI (PII-free aggregates & 2026 report, CC BY 4.0):** [doi.org/10.5281/zenodo.25462865](https://doi.org/10.5281/zenodo.25462865) (all-versions concept DOI; always resolves to latest archived snapshot)
- **2026 U.S. Peptide Clinic Pricing & Oversight Report:** [getpept.io/landscape-2026/](https://getpept.io/landscape-2026/) (`REPORT-2026.md` mirrored daily)
- **Published Prices by Compound & City:** [getpept.io/prices/](https://getpept.io/prices/) (plus per-city cost guides at `/cities/{slug}/cost/` and city x peptide pages at `/cities/{slug}/{peptide}/`)
- **State License & Pharmacy Checker:** [getpept.io/check-a-clinic/](https://getpept.io/check-a-clinic/) · [Compounding Pharmacies Index](https://getpept.io/pharmacies/)
