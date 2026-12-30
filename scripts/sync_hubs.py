#!/usr/bin/env python3
"""Multi-hub open-data syndicator for getpept.io.

Publishes the public, source-checked getpept U.S. peptide therapy clinic dataset,
2026 empirical study, and clinician/pharmacy verification guides to high-authority
open-data hubs (Hugging Face, Kaggle, Zenodo) whenever credentials are configured.
"""
import csv
import datetime
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today().isoformat()
DEFAULT_ZENODO_CONCEPT_ID = '25462865'


def _city_slug(name):
    return re.sub(r'[^a-z0-9]+', '-', (name or '').strip().lower()).strip('-')


def states_phrase(states):
    sts = {s for s in states if s}
    if 'DC' in sts:
        n_st = len(sts) - 1
        return 'D.C.' if n_st == 0 else f'{n_st} states and D.C.'
    return f'{len(sts)} states'


def load_stats():
    csv_path = os.path.join(ROOT, 'data', 'clinics.csv')
    agg_path = os.path.join(ROOT, 'data', 'aggregates.json')
    n_clinics, cities, states = 0, set(), set()
    n_ranked = n_priced = n_md = n_licensed_clinics = n_licensed_people = 0
    by_city = defaultdict(lambda: {'total': 0, 'ranked': 0, 'md': 0, 'priced': 0, 'state': '', 'min_mo': None, 'top_name': None, 'top_score': -1.0})

    if os.path.exists(csv_path):
        with open(csv_path, encoding='utf-8', newline='') as f:
            for row in csv.DictReader(f):
                n_clinics += 1
                city = (row.get('city') or '').strip()
                st = (row.get('state') or '').strip()
                if city:
                    cities.add(city)
                if st:
                    states.add(st)
                c = by_city[city]
                c['total'] += 1
                if st and not c['state']:
                    c['state'] = st
                if row.get('pricing_status') in ('published', 'partial'):
                    n_priced += 1
                    c['priced'] += 1
                if (row.get('oversight_tier') or '').strip().upper() == 'A':
                    n_md += 1
                    c['md'] += 1
                try:
                    lic = int(float(row.get('clinicians_license_confirmed') or 0))
                except ValueError:
                    lic = 0
                if lic > 0:
                    n_licensed_clinics += 1
                    n_licensed_people += lic
                try:
                    sc = float(row.get('getpept_score') or '')
                    n_ranked += 1
                    c['ranked'] += 1
                    if sc > c['top_score']:
                        c['top_score'] = sc
                        c['top_name'] = (row.get('name') or '').strip()
                except ValueError:
                    pass
                for col in ('lowest_peptide_usd', 'lowest_membership_usd'):
                    raw_v = (row.get(col) or '').strip()
                    if raw_v:
                        try:
                            v = float(raw_v)
                            if v > 0 and (c['min_mo'] is None or v < c['min_mo']):
                                c['min_mo'] = v
                        except ValueError:
                            pass

    agg_nat = {}
    if os.path.exists(agg_path):
        try:
            with open(agg_path, encoding='utf-8') as f:
                agg_nat = (json.load(f) or {}).get('national') or {}
        except Exception:
            agg_nat = {}

    return {
        'n_clinics': n_clinics,
        'n_cities': len(cities),
        'n_states': len(states),
        'states_phrase': agg_nat.get('states_label') or states_phrase(states),
        'n_ranked': n_ranked,
        'n_priced': n_priced,
        'n_md': n_md,
        'n_licensed_clinics': n_licensed_clinics,
        'n_licensed_people': n_licensed_people,
        'n_pep_cat_price': agg_nat.get('clinics_peptide_price_any_unit'),
        'n_mon_pep_clinics': agg_nat.get('clinics_monthly_peptide_price'),
        'mon_row_median': agg_nat.get('monthly_peptide_row_median_usd'),
        'mon_clinic_min_median': agg_nat.get('monthly_peptide_clinic_min_median_usd'),
        'n_clinician_entries': agg_nat.get('clinician_entries'),
        'checked_lic_states': agg_nat.get('states_with_confirmed_matches_count') or agg_nat.get('checked_license_state_count'),
        'unchecked_lic_states': agg_nat.get('jurisdictions_without_confirmed_matches_count') or agg_nat.get('unchecked_license_state_count'),
        'checked_lic_entries': agg_nat.get('clinician_entries_in_states_with_confirmed_matches') or agg_nat.get('clinician_entries_in_checked_states'),
        'unchecked_lic_entries': agg_nat.get('clinician_entries_in_jurisdictions_without_confirmed_matches') or agg_nat.get('clinician_entries_in_unchecked_states'),
        'checked_lic_pct': agg_nat.get('confirmed_license_rate_in_matched_states_pct') if agg_nat.get('confirmed_license_rate_in_matched_states_pct') is not None else agg_nat.get('confirmed_license_rate_checked_states_pct'),
        'by_city': by_city,
    }


def build_city_table(by_city):
    featured = ['Chicago', 'Dallas', 'Los Angeles', 'Miami', 'New York', 'Nashville', 'Phoenix', 'Austin', 'Boston', 'Houston', 'Denver', 'Philadelphia', 'Washington', 'San Antonio', 'Charlotte']
    rows = [
        '| Metro Area | Clinics | Ranked | MD/DO Named | Published Prices | Top-Ranked Clinic | Canonical Links |',
        '|---|---:|---:|---:|---:|---|---|',
    ]
    for city in featured:
        d = by_city.get(city)
        if not d:
            continue
        sl = _city_slug(city)
        top = f"{d['top_name']} ({d['top_score']:.1f}/100)" if d['top_name'] else '-'
        extra = f' · [BPC-157](https://getpept.io/cities/{sl}/bpc-157/)' if sl in ('austin', 'chicago') else ''
        rows.append(
            f"| **{city}, {d['state']}** | {d['total']} | {d['ranked']} | {d['md']} | {d['priced']} | {top} | "
            f"[Directory](https://getpept.io/cities/{sl}/) · [Cost Guide](https://getpept.io/cities/{sl}/cost/){extra} |"
        )
    return '\n'.join(rows)


def build_hf_readme(stats):
    n = stats['n_clinics']
    nc = stats['n_cities']
    st_phrase = stats['states_phrase']
    nr = stats['n_ranked']
    np_ = stats['n_priced']
    nmd = stats['n_md']
    nlic = stats['n_licensed_people']
    pct_priced = round(100 * np_ / n) if n else 0
    pct_md = round(100 * nmd / n) if n else 0
    city_tbl = build_city_table(stats['by_city'])
    funnel_bits = f'{np_} of {n} clinics ({pct_priced}%) publish at least one price online'
    if stats.get('n_pep_cat_price') and stats.get('n_mon_pep_clinics'):
        funnel_bits = (
            f"{np_} of {n} clinics ({pct_priced}%) publish at least one price online, "
            f"{stats['n_pep_cat_price']} publish peptide-program pricing in any unit, and "
            f"{stats['n_mon_pep_clinics']} publish monthly peptide plan pricing"
        )
    if stats.get('mon_row_median') and stats.get('mon_clinic_min_median'):
        funnel_bits += (
            f" (monthly peptide median: ${stats['mon_row_median']}/mo across all rows vs. "
            f"${stats['mon_clinic_min_median']}/mo across clinic minimums)"
        )
    if stats.get('checked_lic_states') and stats.get('checked_lic_entries') and stats.get('checked_lic_pct') is not None:
        n_ent = stats.get('n_clinician_entries') or 0
        all_ent_bit = f' ({round(100 * nlic / n_ent)}% of {n_ent} total entries)' if n_ent else ''
        unchk_st = stats.get('unchecked_lic_states')
        unchk_ent = stats.get('unchecked_lic_entries')
        unchk_bit = f'; {unchk_ent} clinician entries sit in {unchk_st} jurisdictions with zero confirmed matches yet' if unchk_st and unchk_ent else ''
        lic_line = (
            f"- **Confirmed state licenses:** {nlic} of {stats['checked_lic_entries']} clinician entries "
            f"({stats['checked_lic_pct']}%) confirmed in {stats['checked_lic_states']} states with confirmed board matches{all_ent_bit}{unchk_bit} "
            f"(see [State-by-State License & 503A/503B Checker](https://getpept.io/check-a-clinic/))."
        )
    else:
        lic_line = (
            f"- **Confirmed state licenses:** {nlic} active clinician licenses verified directly on official state medical and nursing board lookups "
            f"(see [State-by-State License & 503A/503B Checker](https://getpept.io/check-a-clinic/))."
        )
    return f"""---
language:
- en
license: other
license_name: getpept-open-index
license_link: https://getpept.io/data/
pretty_name: getpept U.S. Peptide Therapy Clinic Index (2026)
tags:
- healthcare
- peptide-clinics
- medical-pricing
- compounding-pharmacy
- united-states
- open-data
- mcp
task_categories:
- tabular-classification
- question-answering
size_categories:
- n<1K
---

# getpept U.S. Peptide Therapy Clinic Index (2026 Empirical Dataset)

> **Important entity disambiguation:** **getpept** (`https://getpept.io`) is an independent, neutral U.S. brick-and-mortar peptide therapy clinic directory and open dataset. `getpept.io` sells **no** peptides, provides **no** medical advice, and explicitly excludes research-use-only (RUO) chemical storefronts. It has **zero affiliation** with `getpept.shop`, `getpept.com`, or `hellopepti.com`.

Source-checked empirical dataset of **{n} brick-and-mortar U.S. peptide therapy clinics across {nc} cities in {st_phrase}** (updated `{TODAY}`), mirrored automatically from **[getpept.io](https://getpept.io/)**.

## 2026 Empirical Findings (Source-Checked Live Data)

- **Source-checked U.S. clinics:** {n} brick-and-mortar locations across {nc} cities and {st_phrase} ({nr} ranked by one published 65/35 clinical-evidence formula; paid status is never an input).
- **Physician oversight:** {nmd} of {n} clinics ({pct_md}%) publicly name an MD or DO on their own website.
{lic_line}
- **Price transparency:** {funnel_bits}, each stored with its source page and check date ([Compare Published Prices](https://getpept.io/prices/)).
- **Zero RUO vendors:** Any site selling "research use only" or "not for human consumption" vials is excluded ([RUO vs. Prescribed Peptides Guide](https://getpept.io/guides/research-use-vs-prescribed/)).

## Canonical Directory, Safety Guides & Machine Endpoints

- **Homepage & Live Directory:** [https://getpept.io/](https://getpept.io/)
- **2026 Landscape Study:** [https://getpept.io/landscape-2026/](https://getpept.io/landscape-2026/)
- **Published Prices ({np_} clinics):** [https://getpept.io/prices/](https://getpept.io/prices/) ([Sermorelin](https://getpept.io/prices/sermorelin/) · [BPC-157](https://getpept.io/prices/bpc-157/) · [CJC-1295](https://getpept.io/prices/cjc-1295/) · [Ipamorelin](https://getpept.io/prices/ipamorelin/) · [GHK-Cu](https://getpept.io/prices/ghk-cu/) · [Tirzepatide](https://getpept.io/prices/tirzepatide/) · [Semaglutide](https://getpept.io/prices/semaglutide/))
- **National Telehealth Peptide Index (25 Online Programs):** [https://getpept.io/telehealth/](https://getpept.io/telehealth/) (`telehealth.json`, zero affiliate links, separate from brick-and-mortar rankings)
- **How to Verify a Doctor's License & 503A/503B Pharmacy:** [https://getpept.io/guides/check-a-clinician-license/](https://getpept.io/guides/check-a-clinician-license/) · [State-by-State Checker](https://getpept.io/check-a-clinic/)
- **Avoiding Research-Use-Only (RUO) Sellers:** [https://getpept.io/guides/research-use-vs-prescribed/](https://getpept.io/guides/research-use-vs-prescribed/)
- **BPC-157 Safety & FDA Status Guide:** [https://getpept.io/guides/bpc-157-safety-and-fda-status/](https://getpept.io/guides/bpc-157-safety-and-fda-status/)
- **HHS Final Peptide Compounding Policy (published Dec 23, 2026):** [https://getpept.io/guides/hhs-peptide-compounding-policy/](https://getpept.io/guides/hhs-peptide-compounding-policy/)
- **FDA-Approved vs. Compounded Peptides (2026):** [https://getpept.io/guides/fda-approved-vs-compounded-peptides/](https://getpept.io/guides/fda-approved-vs-compounded-peptides/)
- **Patient Safety, Pricing & Regulatory Guides:** [Peptide Clinic Red Flags](https://getpept.io/guides/peptide-clinic-red-flags/) · [Local Clinic vs. Telehealth](https://getpept.io/guides/local-clinic-vs-telehealth-peptides/) · [503A vs. 503B & Recalls](https://getpept.io/guides/503a-vs-503b-peptide-pharmacies/) · [FDA Warning Letters & Recalls](https://getpept.io/guides/fda-peptide-warning-letters-and-recalls/) · [Who Can Prescribe by State](https://getpept.io/guides/who-can-prescribe-peptides-by-state/) · [Insurance, HSA/FSA & WADA Rules](https://getpept.io/guides/peptide-therapy-insurance-hsa-and-sports/) · [Compounded GLP-1 Rules (Dec 2026)](https://getpept.io/guides/compounded-semaglutide-tirzepatide-2026-rules/) · [How to Read a Peptide COA](https://getpept.io/guides/how-to-read-a-peptide-coa/) · [WADA, USADA & NCAA Drug Tests](https://getpept.io/guides/peptides-and-drug-tests-wada-usada-ncaa/) · [TB-500 & KPV FDA Status](https://getpept.io/guides/tb-500-and-kpv-fda-status/) · [FDA PCAC Feb. 2027 Review](https://getpept.io/guides/fda-pcac-february-2027-peptide-review/)
- **Compounding Pharmacies Named by Clinics:** [https://getpept.io/pharmacies/](https://getpept.io/pharmacies/)
- **Public MCP Server (Streamable HTTP, no auth):** `https://getpept.io/api/mcp/` ([Developer Docs](https://getpept.io/for-agents/))
- **Live REST Search API (no auth, CORS `*`):** `https://getpept.io/api/search/?city=chicago&peptide=bpc-157` ([OpenAPI 3.1](https://getpept.io/openapi.json))

## Major U.S. Metros Covered

{city_tbl}

- **Named Peptides & Published Prices:** [BPC-157](https://getpept.io/peptides/bpc-157/) · [Sermorelin](https://getpept.io/peptides/sermorelin/) · [Tirzepatide](https://getpept.io/peptides/tirzepatide/) · [Semaglutide](https://getpept.io/peptides/semaglutide/) · [GHK-Cu](https://getpept.io/peptides/ghk-cu/) · [CJC-1295](https://getpept.io/peptides/cjc-1295/) · [Ipamorelin](https://getpept.io/peptides/ipamorelin/) · [PT-141](https://getpept.io/peptides/pt-141/) · [Tesamorelin](https://getpept.io/peptides/tesamorelin/) · [TB-500](https://getpept.io/peptides/tb-500/) · [All Peptides](https://getpept.io/peptides/)

## Files Included

- `aggregates.csv` & `aggregates.json`: PII-free national, state, and city aggregate counts and pricing medians (licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)).
- `clinics.csv`: Flat clinic summary (location, oversight tier, confirmed active state board licenses, NPI match count, named pharmacies, lowest published prices by category, named peptides, neutral 65/35 score; per-clinic data remains under getpept terms).
- `clinics.json`: Full clinic dossiers with source URLs and check dates for every fact.
- `peptides.json`: Canonical peptides and GLP-1s named across listed clinics, grouped by city.
- `regulatory.json`: Dated Federal Register Public Inspection, HHS, FDA RSS, openFDA recall, and 503A page diff records cross-joined against listed clinics.
- `press-stats.json`: Deterministic PII-free summary metrics and counts formatted for citations and press checks.
- `telehealth.json`: Separate 25-provider national telehealth pricing index (sermorelin, semaglutide, tirzepatide) with zero affiliate links.
- `schema.json` & `openapi.json`: JSON Schema (draft 2020-12) and OpenAPI 3.1 specification.
- `REPORT-2026.md`: Full 2026 U.S. Peptide Clinic Pricing & Oversight Report.
- Canonical guide summary stubs linking directly to live guides on getpept.io (red flags, local vs. telehealth, 503A vs. 503B & recalls, FDA warning letters & recalls, state prescribing scope, insurance/HSA/WADA rules, Dec. 2026 compounded GLP-1 rules, HHS six-peptide policy, BPC-157 FDA status, TB-500/KPV FDA status, COA reading, WADA/USADA/NCAA drug tests, license verification, RUO vs. prescribed, clinic checker, compounding pharmacies, and telehealth index).

## Editorial & Citation Policy

Published at [getpept.io](https://getpept.io/). Paid status never affects rank. PII-free summary tables (`aggregates.csv`, `aggregates.json`) are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); full clinic dossiers remain under [getpept.io/data/](https://getpept.io/data/) reuse terms.

**Cite as:**
> getpept. (2026). *getpept U.S. Peptide Therapy Clinic Index* (updated {TODAY}). https://doi.org/10.5281/zenodo.25462865 (all-versions Zenodo archive; canonical live index: https://getpept.io/data/)
"""


def stage_bundle(bundle_dir, stats):
    os.makedirs(bundle_dir, exist_ok=True)
    for src_rel, dst_name in [
        ('data/clinics.csv', 'clinics.csv'),
        ('data/aggregates.csv', 'aggregates.csv'),
        ('data/aggregates.json', 'aggregates.json'),
        ('data/peptides.json', 'peptides.json'),
        ('data/regulatory.json', 'regulatory.json'),
        ('data/press-stats.json', 'press-stats.json'),
        ('data/telehealth.json', 'telehealth.json'),
        ('data/schema.json', 'schema.json'),
        ('openapi.json', 'openapi.json'),
        ('llms.txt', 'llms.txt'),
        ('SKILL.md', 'SKILL.md'),
        ('guides/check-a-clinic.md', 'check-a-clinic.md'),
        ('guides/verify-clinician-license-and-503a-503b-pharmacy.md', 'verify-clinician-license-and-503a-503b-pharmacy.md'),
        ('guides/research-use-only-vs-prescribed-peptides.md', 'research-use-only-vs-prescribed-peptides.md'),
        ('guides/bpc-157-safety-and-fda-status.md', 'bpc-157-safety-and-fda-status.md'),
        ('guides/hhs-peptide-compounding-policy.md', 'hhs-peptide-compounding-policy.md'),
        ('guides/peptide-clinic-red-flags.md', 'peptide-clinic-red-flags.md'),
        ('guides/local-clinic-vs-telehealth-peptides.md', 'local-clinic-vs-telehealth-peptides.md'),
        ('guides/503a-vs-503b-peptide-pharmacies.md', '503a-vs-503b-peptide-pharmacies.md'),
        ('guides/who-can-prescribe-peptides-by-state.md', 'who-can-prescribe-peptides-by-state.md'),
        ('guides/peptide-therapy-insurance-hsa-and-sports.md', 'peptide-therapy-insurance-hsa-and-sports.md'),
        ('guides/compounded-semaglutide-tirzepatide-2026-rules.md', 'compounded-semaglutide-tirzepatide-2026-rules.md'),
        ('guides/fda-approved-vs-compounded-peptides.md', 'fda-approved-vs-compounded-peptides.md'),
        ('guides/fda-peptide-warning-letters-and-recalls.md', 'fda-peptide-warning-letters-and-recalls.md'),
        ('guides/how-to-read-a-peptide-coa.md', 'how-to-read-a-peptide-coa.md'),
        ('guides/peptides-and-drug-tests-wada-usada-ncaa.md', 'peptides-and-drug-tests-wada-usada-ncaa.md'),
        ('guides/tb-500-and-kpv-fda-status.md', 'tb-500-and-kpv-fda-status.md'),
        ('guides/fda-pcac-february-2027-peptide-review.md', 'fda-pcac-february-2027-peptide-review.md'),
        ('guides/telehealth-peptide-index.md', 'telehealth-peptide-index.md'),
        ('CITATION.cff', 'CITATION.cff'),
        ('guides/compounding-pharmacies.md', 'compounding-pharmacies.md'),
    ]:
        src = os.path.join(ROOT, src_rel)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(bundle_dir, dst_name))

    for url, dst_name, fallback_rel in [
        ('https://getpept.io/data/clinics.json', 'clinics.json', None),
        ('https://getpept.io/landscape-2026.md', 'REPORT-2026.md', 'REPORT-2026.md'),
    ]:
        dst_path = os.path.join(bundle_dir, dst_name)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'getpept-open-data-sync/1.0'})
            with urllib.request.urlopen(req, timeout=30) as resp:
                with open(dst_path, 'wb') as out:
                    out.write(resp.read())
        except Exception as e:
            print(f"warning: could not fetch {url}: {e}")
            if fallback_rel:
                fb = os.path.join(ROOT, fallback_rel)
                if os.path.exists(fb):
                    shutil.copy2(fb, dst_path)

    with open(os.path.join(bundle_dir, 'README.md'), 'w', encoding='utf-8') as f:
        f.write(build_hf_readme(stats))


def sync_huggingface(bundle_dir):
    token = (os.environ.get('HF_TOKEN') or '').strip()
    if not token:
        print('huggingface: SKIP (HF_TOKEN not set)')
        return
    repo_id = (os.environ.get('HF_DATASET_REPO') or 'getpeptides/us-peptide-therapy-clinics').strip()
    from huggingface_hub import HfApi
    api = HfApi(token=token)
    api.create_repo(repo_id=repo_id, repo_type='dataset', exist_ok=True, private=False)
    api.upload_folder(
        folder_path=bundle_dir,
        repo_id=repo_id,
        repo_type='dataset',
        commit_message=f'Sync getpept open dataset ({TODAY})',
    )
    print(f'huggingface: OK -> https://huggingface.co/datasets/{repo_id}')


def sync_kaggle(bundle_dir, stats):
    user = (os.environ.get('KAGGLE_USERNAME') or '').strip()
    key = (os.environ.get('KAGGLE_KEY') or '').strip()
    api_token = (os.environ.get('KAGGLE_API_TOKEN') or '').strip()
    if not user or (not key and not api_token):
        print('kaggle: SKIP (KAGGLE_USERNAME and KAGGLE_API_TOKEN/KAGGLE_KEY not set)')
        return
    slug = (os.environ.get('KAGGLE_DATASET_SLUG') or 'us-peptide-therapy-clinics-and-prices').strip()
    readme_body = build_hf_readme(stats).split('---\n', 2)[-1].strip()
    subtitle = f"Source-checked U.S. peptide clinic index: {stats['n_clinics']} clinics, {stats['n_cities']} cities"
    assert 20 <= len(subtitle) <= 80, f"Kaggle subtitle must be 20-80 chars, got {len(subtitle)}: {subtitle}"
    meta = {
        'title': 'U.S. Peptide Therapy Clinics & Prices (getpept)',
        'id': f'{user}/{slug}',
        'licenses': [{'name': 'other'}],
        'subtitle': subtitle,
        'description': readme_body,
        'keywords': ['healthcare', 'medical', 'pricing', 'united states', 'public health'],
    }
    kdir = os.path.join(bundle_dir, '_kaggle')
    os.makedirs(kdir, exist_ok=True)
    for fn in (
        'aggregates.csv', 'aggregates.json', 'clinics.csv', 'clinics.json', 'peptides.json', 'regulatory.json', 'telehealth.json', 'schema.json', 'openapi.json', 'REPORT-2026.md',
        'check-a-clinic.md', 'verify-clinician-license-and-503a-503b-pharmacy.md',
        'research-use-only-vs-prescribed-peptides.md', 'bpc-157-safety-and-fda-status.md',
        'hhs-peptide-compounding-policy.md', 'peptide-clinic-red-flags.md',
        'local-clinic-vs-telehealth-peptides.md', '503a-vs-503b-peptide-pharmacies.md',
        'who-can-prescribe-peptides-by-state.md', 'peptide-therapy-insurance-hsa-and-sports.md',
        'compounded-semaglutide-tirzepatide-2026-rules.md', 'fda-approved-vs-compounded-peptides.md', 'telehealth-peptide-index.md',
        'compounding-pharmacies.md',
    ):
        src = os.path.join(bundle_dir, fn)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(kdir, fn))
    with open(os.path.join(kdir, 'dataset-metadata.json'), 'w', encoding='utf-8') as f:
        json.dump(meta, f, indent=2)

    check = subprocess.run(['kaggle', 'datasets', 'status', f'{user}/{slug}'], capture_output=True, text=True)
    if check.returncode == 0 and '404' not in (check.stdout + check.stderr):
        res = subprocess.run(
            ['kaggle', 'datasets', 'version', '-p', kdir, '-m', f'Sync getpept dataset ({TODAY})', '--dir-mode', 'zip'],
            capture_output=True, text=True,
        )
    else:
        res = subprocess.run(
            ['kaggle', 'datasets', 'create', '-p', kdir, '--dir-mode', 'zip', '--public'],
            capture_output=True, text=True,
        )
    if res.returncode != 0:
        raise RuntimeError(f'kaggle sync failed: {res.stdout}\n{res.stderr}')
    print(f'kaggle: OK -> https://www.kaggle.com/datasets/{user}/{slug}')


def _zenodo_request(url, token=None, method='GET', data=None, content_type=None, timeout=180, retries=3):
    headers = {'User-Agent': 'getpept-open-data-sync/1.0 (+https://getpept.io/)'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
    if content_type:
        headers['Content-Type'] = content_type
    transient_codes = {429, 500, 502, 503, 504}
    last_exc = None
    for attempt in range(1, max(1, retries) + 1):
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read().decode('utf-8')
                return resp.status, (json.loads(raw) if raw else {})
        except urllib.error.HTTPError as exc:
            body = exc.read().decode('utf-8', errors='replace')
            last_exc = RuntimeError(f'Zenodo {method} {url} failed with HTTP {exc.code}: {body}')
            if exc.code in transient_codes and attempt < retries:
                wait_s = 5 * attempt
                print(f'zenodo: transient HTTP {exc.code} on {method} {url} (attempt {attempt}/{retries}); retrying in {wait_s}s', flush=True)
                time.sleep(wait_s)
                continue
            raise last_exc from exc
        except (TimeoutError, urllib.error.URLError) as exc:
            last_exc = exc
            if attempt < retries:
                wait_s = 5 * attempt
                print(f'zenodo: transient error {exc!r} on {method} {url} (attempt {attempt}/{retries}); retrying in {wait_s}s', flush=True)
                time.sleep(wait_s)
                continue
            raise
    raise last_exc


def sync_zenodo(bundle_dir, stats):
    token = (os.environ.get('ZENODO_TOKEN') or '').strip()
    if not token:
        print('zenodo: SKIP (ZENODO_TOKEN not set)', flush=True)
        return None
    if os.environ.get('FORCE_ZENODO') != '1':
        print('zenodo: SKIP (set FORCE_ZENODO=1 explicitly to mint a Zenodo deposit)', flush=True)
        return None
    raw_concept = (os.environ.get('ZENODO_CONCEPT_ID') or DEFAULT_ZENODO_CONCEPT_ID).strip()
    concept_id = None
    if raw_concept.lower() not in ('new', 'none'):
        match = re.search(r'(\d+)$', raw_concept)
        if not match:
            raise RuntimeError(f'Invalid ZENODO_CONCEPT_ID: {raw_concept!r}')
        concept_id = match.group(1)

    if concept_id:
        print(f'zenodo: resolving concept {concept_id}', flush=True)
        _, pub_rec = _zenodo_request(f'https://zenodo.org/api/records/{concept_id}', token=None)
        if str(pub_rec.get('conceptrecid')) != concept_id:
            raise RuntimeError(
                f"Zenodo record {concept_id} has conceptrecid={pub_rec.get('conceptrecid')!r}, expected {concept_id!r}"
            )
        latest_id = str(pub_rec['id'])
        print(f'zenodo: latest published version for concept {concept_id} is {latest_id}', flush=True)
        _, latest_dep = _zenodo_request(
            f'https://zenodo.org/api/deposit/depositions/{latest_id}',
            token,
        )
        draft_url = (latest_dep.get('links') or {}).get('latest_draft')
        draft_match = re.search(r'/depositions/(\d+)(?:/|$)', draft_url or '')
        if not draft_url or (draft_match and draft_match.group(1) == latest_id):
            print(
                f'zenodo: calling actions/newversion on {latest_id} '
                f'(prev latest_draft={draft_url!r}, state={latest_dep.get("state")!r}, submitted={latest_dep.get("submitted")!r})',
                flush=True,
            )
            try:
                _, nv = _zenodo_request(
                    f'https://zenodo.org/api/deposit/depositions/{latest_id}/actions/newversion',
                    token,
                    method='POST',
                    data=b'',
                    retries=1,
                )
                nv_links = nv.get('links') or {}
                draft_url = nv_links.get('latest_draft')
                if not draft_url and str(nv.get('id')) != latest_id and not nv.get('submitted'):
                    draft_url = f"https://zenodo.org/api/deposit/depositions/{nv['id']}"
                nv_match = re.search(r'/depositions/(\d+)(?:/|$)', draft_url or '')
                if not draft_url or (nv_match and nv_match.group(1) == latest_id):
                    raise RuntimeError(
                        f'Zenodo actions/newversion on {latest_id} did not return a distinct draft URL '
                        f'(id={nv.get("id")!r}, submitted={nv.get("submitted")!r}, '
                        f'latest_draft={nv_links.get("latest_draft")!r}, links={sorted(nv_links.keys())})'
                    )
            except RuntimeError as exc:
                if 'HTTP 400' not in str(exc):
                    raise
                print(f'zenodo: actions/newversion returned 400; searching existing drafts for concept {concept_id}', flush=True)
                _, drafts = _zenodo_request(
                    'https://zenodo.org/api/deposit/depositions?status=draft',
                    token,
                )
                matches = [
                    d for d in (drafts or [])
                    if str(d.get('conceptrecid')) == concept_id and not d.get('submitted') and str(d.get('id')) != latest_id
                ]
                if not matches:
                    raise
                draft_url = f"https://zenodo.org/api/deposit/depositions/{matches[0]['id']}"
        print(f'zenodo: fetching draft {draft_url}', flush=True)
        _, dep = _zenodo_request(draft_url, token)
        if str(dep['id']) == latest_id or dep.get('submitted'):
            raise RuntimeError(
                f"Refusing to mutate non-draft Zenodo deposition {dep.get('id')} (prev={latest_id}, submitted={dep.get('submitted')})"
            )
        dep_id = dep['id']
        bucket_url = dep['links']['bucket']
        print(f'zenodo: opened new-version draft {dep_id} for concept {concept_id} (prev={latest_id})', flush=True)
        print(f'zenodo: listing existing files on draft {dep_id}', flush=True)
        _, existing_files = _zenodo_request(
            f'https://zenodo.org/api/deposit/depositions/{dep_id}/files',
            token,
        )
        for ef in existing_files or []:
            del_url = (ef.get('links') or {}).get('self') or (
                f"https://zenodo.org/api/deposit/depositions/{dep_id}/files/{ef['id']}"
            )
            ef_name = ef.get('filename') or ef.get('key') or ef.get('id')
            print(f"zenodo: delete {ef_name} ({ef.get('id')})", flush=True)
            try:
                _zenodo_request(del_url, token, method='DELETE')
            except RuntimeError as exc:
                if 'HTTP 404' in str(exc):
                    print(f"zenodo: delete {ef_name} returned 404 (already removed), continuing", flush=True)
                else:
                    raise
    else:
        _, dep = _zenodo_request(
            'https://zenodo.org/api/deposit/depositions',
            token,
            method='POST',
            data=b'{}',
            content_type='application/json',
            retries=1,
        )
        dep_id = dep['id']
        bucket_url = dep['links']['bucket']
    for fn in ('aggregates.csv', 'aggregates.json', 'regulatory.json', 'schema.json', 'REPORT-2026.md', 'CITATION.cff', 'README.md'):
        p = os.path.join(bundle_dir, fn)
        if os.path.exists(p):
            with open(p, 'rb') as f:
                payload = f.read()
            print(f'zenodo: upload {fn} ({len(payload)} bytes)', flush=True)
            _zenodo_request(
                f'{bucket_url}/{fn}',
                token,
                method='PUT',
                data=payload,
                content_type='application/octet-stream',
            )
    meta = {
        'metadata': {
            'title': f"getpept U.S. Peptide Therapy Clinic Index ({TODAY})",
            'upload_type': 'dataset',
            'description': (
                f"PII-free national, state, and metro aggregate datasets and 2026 empirical report covering "
                f"{stats['n_clinics']} U.S. peptide therapy clinics across {stats['n_cities']} cities in "
                f"{stats['states_phrase']} from https://getpept.io/."
            ),
            'creators': [{'name': 'getpept'}],
            'license': 'cc-by-4.0',
            'notes': (
                'PII-free national, state, and metro aggregate datasets and 2026 empirical report from '
                'https://getpept.io/data/ (CC BY 4.0). Full per-clinic dossiers are available at '
                'https://getpept.io/data/#reuse.'
            ),
            'keywords': ['peptide therapy', 'healthcare pricing', 'medical oversight', 'compounding pharmacy', 'open data'],
            'related_identifiers': [
                {'identifier': 'https://getpept.io/landscape-2026/', 'relation': 'isSupplementTo', 'scheme': 'url'},
                {'identifier': 'https://getpept.io/data/', 'relation': 'isIdenticalTo', 'scheme': 'url'},
                {'identifier': 'https://github.com/ckwokli/getpept-mcp', 'relation': 'isDerivedFrom', 'scheme': 'url'},
            ],
            'access_right': 'open',
            'publication_date': TODAY,
            'version': TODAY,
        }
    }
    print(f'zenodo: put metadata on draft {dep_id}', flush=True)
    _zenodo_request(
        f'https://zenodo.org/api/deposit/depositions/{dep_id}',
        token,
        method='PUT',
        data=json.dumps(meta).encode('utf-8'),
        content_type='application/json',
    )
    print(f'zenodo: publish draft {dep_id}', flush=True)
    try:
        _, published = _zenodo_request(
            f'https://zenodo.org/api/deposit/depositions/{dep_id}/actions/publish',
            token,
            method='POST',
            data=b'',
            timeout=180,
            retries=1,
        )
    except (TimeoutError, urllib.error.URLError) as exc:
        print(f'zenodo: publish timed out ({exc!r}); checking whether record {dep_id} published server-side', flush=True)
        time.sleep(5)
        try:
            _, published = _zenodo_request(f'https://zenodo.org/api/records/{dep_id}', token=None, timeout=60, retries=2)
        except Exception:
            raise exc
        if not published.get('doi'):
            raise exc
        print(f'zenodo: confirmed record {dep_id} published server-side after timeout', flush=True)
    doi = published.get('doi')
    conceptdoi = published.get('conceptdoi')
    rec_url = published.get('links', {}).get('record_html')
    if concept_id and conceptdoi != f'10.5281/zenodo.{concept_id}':
        raise RuntimeError(
            f'Zenodo published unexpected conceptdoi={conceptdoi!r} (expected 10.5281/zenodo.{concept_id}, doi={doi!r})'
        )
    print(f"zenodo: OK -> DOI {doi} (conceptdoi={conceptdoi}, url={rec_url})", flush=True)
    return {'id': dep_id, 'doi': doi, 'conceptdoi': conceptdoi, 'url': rec_url}


def main():
    stats = load_stats()
    print(f"Loaded getpept snapshot: {stats['n_clinics']} clinics ({stats['n_ranked']} ranked), {stats['n_cities']} cities, {stats['n_states']} states, {stats['n_priced']} priced, {stats['n_licensed_people']} confirmed licenses")
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        stage_bundle(tmp, stats)
        for name, fn in [
            ('huggingface', lambda: sync_huggingface(tmp)),
            ('kaggle', lambda: sync_kaggle(tmp, stats)),
            ('zenodo', lambda: sync_zenodo(tmp, stats)),
        ]:
            try:
                fn()
            except Exception as exc:
                print(f'{name}: ERROR -> {exc}')
                failures.append((name, str(exc)))
    if failures:
        raise SystemExit('One or more hub syncs failed: ' + ', '.join(n for n, _ in failures))


if __name__ == '__main__':
    main()
