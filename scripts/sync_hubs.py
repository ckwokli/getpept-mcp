#!/usr/bin/env python3
"""Multi-hub open-data syndicator for getpept.io.

Publishes the public, source-checked getpept U.S. peptide therapy clinic dataset
to high-authority open-data hubs whenever their API credentials are configured
as GitHub Actions secrets. Any hub whose secret is unset is skipped cleanly.

Supported hubs & environment variables:
  1. Hugging Face Datasets:
       HF_TOKEN             (required to enable)
       HF_DATASET_REPO      (optional, default: ckwokli/us-peptide-therapy-clinics)
  2. Kaggle Datasets:
       KAGGLE_USERNAME      (required to enable)
       KAGGLE_KEY           (required to enable)
       KAGGLE_DATASET_SLUG  (optional, default: us-peptide-therapy-clinics-and-prices)
  3. Zenodo (CERN open-research DOI, monthly release guard):
       ZENODO_TOKEN         (required to enable)
       ZENODO_CONCEPT_ID    (optional existing concept recid for versioning)
       FORCE_ZENODO=1       (optional override to publish outside monthly window)
"""
import csv
import datetime
import json
import os
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TODAY = datetime.date.today().isoformat()


def count_clinics_and_cities():
    csv_path = os.path.join(ROOT, 'data', 'clinics.csv')
    n_clinics, cities, states, priced = 0, set(), set(), 0
    if os.path.exists(csv_path):
        with open(csv_path, encoding='utf-8', newline='') as f:
            for row in csv.DictReader(f):
                n_clinics += 1
                if row.get('city'):
                    cities.add(row['city'])
                if row.get('state'):
                    states.add(row['state'])
                if row.get('pricing_status') in ('published', 'partial'):
                    priced += 1
    return n_clinics, len(cities), len(states), priced


def build_hf_readme(n_clinics, n_cities, n_states, n_priced):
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

# getpept U.S. Peptide Therapy Clinic Index

Source-checked open dataset of **{n_clinics} U.S. peptide therapy clinics across {n_cities} cities in {n_states} states** (updated `{TODAY}`), mirrored automatically from **[getpept.io](https://getpept.io/)**.

- **Homepage & Live Directory:** [https://getpept.io/](https://getpept.io/)
- **2026 Pricing & Oversight Report:** [https://getpept.io/landscape-2026/](https://getpept.io/landscape-2026/)
- **Published Prices ({n_priced} clinics):** [https://getpept.io/prices/](https://getpept.io/prices/)
- **Public MCP Server (no auth):** `https://getpept.io/api/mcp/` ([Developer Docs](https://getpept.io/for-agents/))
- **OpenAPI 3.1 Spec:** [https://getpept.io/openapi.json](https://getpept.io/openapi.json)
- **Live REST Search API (no auth, CORS `*`):** `https://getpept.io/api/search/?city=chicago&peptide=bpc-157` ([API Docs](https://getpept.io/for-agents/#rest-api))
- **State-by-State License & 503A/503B Checker:** [https://getpept.io/check-a-clinic/](https://getpept.io/check-a-clinic/)
- **Compounding Pharmacies Directory:** [https://getpept.io/pharmacies/](https://getpept.io/pharmacies/)
- **License & 503A/503B Verification Guide:** [https://getpept.io/guides/check-a-clinician-license/](https://getpept.io/guides/check-a-clinician-license/)
- **RUO vs. Prescribed Guide:** [https://getpept.io/guides/research-use-vs-prescribed/](https://getpept.io/guides/research-use-vs-prescribed/)

## Major City Directories, Cost Guides & Peptide Indexes

- **Miami, FL:** [Clinics](https://getpept.io/cities/miami/) · [Cost Guide](https://getpept.io/cities/miami/cost/)
- **Austin, TX:** [Clinics](https://getpept.io/cities/austin/) · [Cost Guide](https://getpept.io/cities/austin/cost/) · [BPC-157 Clinics](https://getpept.io/cities/austin/bpc-157/)
- **Chicago, IL:** [Clinics](https://getpept.io/cities/chicago/) · [Cost Guide](https://getpept.io/cities/chicago/cost/) · [BPC-157 Clinics](https://getpept.io/cities/chicago/bpc-157/)
- **New York, NY:** [Clinics](https://getpept.io/cities/new-york/) · [Cost Guide](https://getpept.io/cities/new-york/cost/)
- **Los Angeles, CA:** [Clinics](https://getpept.io/cities/los-angeles/) · [Cost Guide](https://getpept.io/cities/los-angeles/cost/)
- **Denver, CO:** [Clinics](https://getpept.io/cities/denver/) · [Cost Guide](https://getpept.io/cities/denver/cost/)
- **Dallas, TX:** [Clinics](https://getpept.io/cities/dallas/) · [Cost Guide](https://getpept.io/cities/dallas/cost/)
- **Nashville, TN:** [Clinics](https://getpept.io/cities/nashville/) · [Cost Guide](https://getpept.io/cities/nashville/cost/)
- **Named Peptides & Published Prices:** [BPC-157](https://getpept.io/peptides/bpc-157/) · [Sermorelin](https://getpept.io/peptides/sermorelin/) · [Tirzepatide](https://getpept.io/peptides/tirzepatide/) · [GHK-Cu](https://getpept.io/peptides/ghk-cu/) · [CJC-1295](https://getpept.io/peptides/cjc-1295/) · [Ipamorelin](https://getpept.io/peptides/ipamorelin/) · [All Peptides](https://getpept.io/peptides/)

## Files Included

- `clinics.csv`: Flat clinic summary (location, oversight tier, confirmed active state board licenses, NPI match count, named pharmacies, lowest published prices by category, named peptides, neutral 65/35 score).
- `clinics.json`: Full clinic dossiers with source URLs and check dates for every fact.
- `peptides.json`: Canonical peptides and GLP-1s named across listed clinics, grouped by city.
- `schema.json`: JSON Schema (draft 2020-12) for clinic dossiers.
- `openapi.json`: OpenAPI 3.1 specification for live search & data endpoints.
- `REPORT-2026.md`: Markdown snapshot of the 2026 U.S. Peptide Clinic Pricing & Oversight Report.

## Editorial & Citation Policy

Published by **Peptimonium, LLC** at [getpept.io](https://getpept.io/). getpept sells no peptides, gives no medical advice, does not endorse clinics, and is unrelated to `getpept.com`, `getpept.shop`, or `hellopepti.com`. Paid status never affects rank.

**Cite as:**
> getpept. (2026). *getpept U.S. Peptide Therapy Clinic Index* (updated {TODAY}). https://getpept.io/data/
"""


def stage_bundle(bundle_dir, n_clinics, n_cities, n_states, n_priced):
    os.makedirs(bundle_dir, exist_ok=True)
    for src_rel, dst_name in [
        ('data/clinics.csv', 'clinics.csv'),
        ('data/peptides.json', 'peptides.json'),
        ('data/schema.json', 'schema.json'),
        ('openapi.json', 'openapi.json'),
        ('llms.txt', 'llms.txt'),
        ('SKILL.md', 'SKILL.md'),
    ]:
        src = os.path.join(ROOT, src_rel)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(bundle_dir, dst_name))

    # Fetch full clinics.json and 2026 report directly from live production for dataset hubs.
    for url, dst_name in [
        ('https://getpept.io/data/clinics.json', 'clinics.json'),
        ('https://getpept.io/landscape-2026.md', 'REPORT-2026.md'),
    ]:
        try:
            urllib.request.urlretrieve(url, os.path.join(bundle_dir, dst_name))
        except Exception as e:
            print(f"warning: could not fetch {url}: {e}")

    with open(os.path.join(bundle_dir, 'README.md'), 'w', encoding='utf-8') as f:
        f.write(build_hf_readme(n_clinics, n_cities, n_states, n_priced))


def sync_huggingface(bundle_dir):
    token = (os.environ.get('HF_TOKEN') or '').strip()
    if not token:
        print('huggingface: SKIP (HF_TOKEN not set)')
        return
    repo_id = (os.environ.get('HF_DATASET_REPO') or 'ckwokli/us-peptide-therapy-clinics').strip()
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


def sync_kaggle(bundle_dir, n_clinics, n_cities, n_states, n_priced):
    user = (os.environ.get('KAGGLE_USERNAME') or '').strip()
    key = (os.environ.get('KAGGLE_KEY') or '').strip()
    api_token = (os.environ.get('KAGGLE_API_TOKEN') or '').strip()
    if not user or (not key and not api_token):
        print('kaggle: SKIP (KAGGLE_USERNAME and KAGGLE_API_TOKEN/KAGGLE_KEY not set)')
        return
    slug = (os.environ.get('KAGGLE_DATASET_SLUG') or 'us-peptide-therapy-clinics-and-prices').strip()
    readme_body = build_hf_readme(n_clinics, n_cities, n_states, n_priced).split('---\n', 2)[-1].strip()
    meta = {
        'title': 'U.S. Peptide Therapy Clinics & Prices (getpept)',
        'id': f'{user}/{slug}',
        'licenses': [{'name': 'other'}],
        'subtitle': f'Source-checked index of {n_clinics} U.S. peptide clinics in {n_cities} cities ({n_states} states)',
        'description': readme_body,
        'keywords': ['healthcare', 'medical', 'pricing', 'united states', 'public health'],
    }
    kdir = os.path.join(bundle_dir, '_kaggle')
    os.makedirs(kdir, exist_ok=True)
    for fn in ('clinics.csv', 'clinics.json', 'peptides.json', 'schema.json', 'openapi.json', 'REPORT-2026.md'):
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


def sync_zenodo(bundle_dir, n_clinics, n_cities, n_states):
    token = (os.environ.get('ZENODO_TOKEN') or '').strip()
    if not token:
        print('zenodo: SKIP (ZENODO_TOKEN not set)')
        return
    # Only mint a new DOI on the 1st of the month unless FORCE_ZENODO=1.
    if datetime.date.today().day != 1 and os.environ.get('FORCE_ZENODO') != '1':
        print('zenodo: SKIP (monthly release runs on day 1; set FORCE_ZENODO=1 to publish now)')
        return
    headers = {'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'}
    req = urllib.request.Request('https://zenodo.org/api/deposit/depositions', data=b'{}', headers=headers, method='POST')
    dep = json.loads(urllib.request.urlopen(req, timeout=30).read().decode())
    dep_id = dep['id']
    bucket_url = dep['links']['bucket']

    for fn in ('clinics.csv', 'clinics.json', 'peptides.json', 'schema.json', 'openapi.json', 'REPORT-2026.md', 'README.md'):
        fpath = os.path.join(bundle_dir, fn)
        if not os.path.exists(fpath):
            continue
        with open(fpath, 'rb') as f:
            put = urllib.request.Request(
                f'{bucket_url}/{fn}',
                data=f.read(),
                headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/octet-stream'},
                method='PUT',
            )
            urllib.request.urlopen(put, timeout=60).read()

    meta = {
        'metadata': {
            'title': f'getpept U.S. Peptide Therapy Clinic Pricing & Oversight Dataset ({TODAY[:7]})',
            'upload_type': 'dataset',
            'publication_date': TODAY,
            'description': (
                f'Independent, source-checked open dataset of {n_clinics} U.S. peptide therapy clinic locations '
                f'across {n_cities} cities in {n_states} states, documenting published prices, named peptides, '
                'named clinician oversight, confirmed state medical board licenses, and 503A/503B pharmacy disclosures. '
                'Full interactive index and live MCP server at https://getpept.io/ and https://getpept.io/landscape-2026/.'
            ),
            'creators': [{'name': 'Peptimonium, LLC (getpept)', 'affiliation': 'getpept.io'}],
            'keywords': ['peptide therapy', 'healthcare pricing', 'medical oversight', 'compounding pharmacy', 'open dataset'],
            'related_identifiers': [
                {'identifier': 'https://getpept.io/landscape-2026/', 'relation': 'isSupplementTo', 'scheme': 'url'},
                {'identifier': 'https://getpept.io/data/', 'relation': 'isIdenticalTo', 'scheme': 'url'},
                {'identifier': 'https://github.com/ckwokli/getpept-mcp', 'relation': 'isDerivedFrom', 'scheme': 'url'},
            ],
            'access_right': 'open',
            'version': TODAY,
        }
    }
    put_meta = urllib.request.Request(
        f'https://zenodo.org/api/deposit/depositions/{dep_id}',
        data=json.dumps(meta).encode(),
        headers=headers,
        method='PUT',
    )
    urllib.request.urlopen(put_meta, timeout=30).read()
    pub = urllib.request.Request(
        f'https://zenodo.org/api/deposit/depositions/{dep_id}/actions/publish',
        data=b'',
        headers={'Authorization': f'Bearer {token}'},
        method='POST',
    )
    published = json.loads(urllib.request.urlopen(pub, timeout=30).read().decode())
    print(f"zenodo: OK -> DOI {published.get('doi')} ({published.get('links', {}).get('record_html')})")


def main():
    n_clinics, n_cities, n_states, n_priced = count_clinics_and_cities()
    print(f'Loaded getpept snapshot: {n_clinics} clinics, {n_cities} cities, {n_states} states, {n_priced} priced')
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        stage_bundle(tmp, n_clinics, n_cities, n_states, n_priced)
        for name, fn in [
            ('huggingface', lambda: sync_huggingface(tmp)),
            ('kaggle', lambda: sync_kaggle(tmp, n_clinics, n_cities, n_states, n_priced)),
            ('zenodo', lambda: sync_zenodo(tmp, n_clinics, n_cities, n_states)),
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
