"""IOT-WO-08: Linux PostgreSQL candidate evidence; no admission or activation."""
import argparse
import json
from pathlib import Path
import re
import sys

import edgepulse_supply_chain as ep
import supply_chain as sc
from tb_refresh_evidence import compare, identities

ROOT = Path(__file__).resolve().parents[2]
REVIEW = 'security/evidence/iot-wo-08/cnpg-postgresql-18.7-202611230809-precheck-2026-11-28.json'
REPOSITORY = 'ghcr.io/cloudnative-pg/postgresql'
COVERAGE_LIMIT = ('The pinned scanners do not match PGDG PostgreSQL server or libpq packages. '
                  'This image comparison does not resolve PR #71 or establish their advisory coverage.')


def reviewed_pair(record):
    """The merged precheck supplies exact images and package proofs, not admission."""
    refs = []
    for role in ('candidate', 'baseline'):
        entry = record[role]
        ref = ep.canonical(record['repository']+'@'+entry['indexDigest'])
        if ref.split('@')[0] != REPOSITORY:
            raise ValueError('PostgreSQL evidence requires the approved upstream repository')
        if not re.fullmatch(r'18\.7-\d{12}-minimal-trixie', entry['tag']):
            raise ValueError('PostgreSQL assessment stays on 18.7 minimal-trixie')
        if not entry.get('packages') or not {'postgresql-18', 'libpq5'} <= entry['packages'].keys():
            raise ValueError('Missing reviewed PostgreSQL package proof')
        refs.append(ref)
    if refs[0] == refs[1]:
        raise ValueError('Candidate must differ from the reviewed baseline')
    return tuple(refs)


def package_proof(sbom, expected, required):
    """Reject missing, incomplete, different-version and duplicate Debian packages."""
    if not expected or not required <= expected.keys():
        raise ValueError('Reviewed proof omits a fixable Critical/High package')
    observed = {name: [] for name in expected}
    for artifact in sbom['artifacts']:
        if artifact['type'] == 'deb' and artifact['name'] in observed:
            observed[artifact['name']].append(artifact['version'])
    for name, version in expected.items():
        if observed[name] != [version]:
            raise ValueError('Package differs from the reviewed single-copy proof: '+name)
    if not re.fullmatch(r'18\.7-\S+', expected.get('postgresql-18', '')):
        raise ValueError('Scanned server package must remain PostgreSQL 18.7')
    return observed


def scan_plan(root, record):
    candidate, baseline = reviewed_pair(record)
    current = {ref: paths for ref, paths in ep.image_references(root).items()
               if ref.split('@')[0] == REPOSITORY}
    if len(current) != 1 or not set(current) <= {baseline, candidate}:
        raise ValueError('Active PostgreSQL inputs differ from the reviewed image pair')
    origins = [path+':'+REPOSITORY for path in next(iter(current.values()))]
    prior = [dict(target=baseline, source='registry:'+baseline, digest=baseline.split('@')[1],
                  platform='linux/amd64', component=origin) for origin in origins]
    image = dict(target=candidate, source='registry:'+candidate, digest=candidate.split('@')[1],
                 platform='linux/amd64', origins=origins, introduced=True,
                 previousInputs=prior, historicalTargets=[baseline])
    return dict(version=1, base=sc.git(root, 'rev-parse', 'HEAD').strip(), images=[image],
                lockfiles=[], coverage=[], full=False,
                scope='Complete baseline and candidate PostgreSQL images; assessment only')


def run(root, tools_path, out, cache, review_path=REVIEW):
    if sys.platform != 'linux':
        raise ValueError('Full PostgreSQL image comparison requires Linux')
    record = sc.read(root/review_path)
    plan = scan_plan(root, record)
    out.mkdir(parents=True, exist_ok=True)
    sc.write(out/'inventory.json', plan)
    result = sc.scan(plan, sc.verify_tools(tools_path, root), cache, out, root=root)
    candidate, baseline = reviewed_pair(record)
    required = {name for name, _ in identities(result['findings']) | identities(result['previousFindings'])}
    packages = {}
    for role, ref in (('candidate', candidate), ('baseline', baseline)):
        sbom = sc.read(out/'sboms'/(ref.split('@sha256:')[1]+'.syft.json'))
        packages[role] = package_proof(sbom, record[role]['packages'], required)
    sc.write(out/'package-proof.json', packages)
    comparison = compare(result)
    comparison.update(candidate=candidate, baseline=baseline, packages=packages,
                      record=Path(review_path).as_posix(), database=result['database'],
                      date=sc.today().isoformat(), toolVersions=ep.scanner_metadata(root),
                      scope=plan['scope'])
    sc.write(out/'net-improvement.json', comparison)
    ep.canonical_sboms(plan, out)
    with ep.github_reads():
        state, link = sc.previous_state(ep.REPOSITORY)
    raw = sc.fetch('https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json')
    (out/'kev.json').write_bytes(raw)
    report = ep.evaluate(result, sc.read(root/'security/vulnerability-exceptions.json'),
                         json.loads(raw), root, state if link else None)
    report.update(trackingIssue=link, netImprovement=comparison,
                  scannerCoverageLimits=[COVERAGE_LIMIT], admission='not performed')
    report['kev']['downloadSHA256'] = sc.sha(raw)
    if not comparison['netImprovement']:
        report['status'] = 'failed'
    report['markdown'] = sc.markdown(report)
    sc.write(out/'report.json', report)
    (out/'report.md').write_text(report['markdown']+'\n\nCoverage limit: '+COVERAGE_LIMIT+'\n',
                                 encoding='utf-8')
    print('Full Linux PostgreSQL comparison: net improvement '+
          ('passed' if comparison['netImprovement'] else 'failed')+'; '+
          str(sum(value['blocked'] for value in report['findings']))+
          ' blocking findings; admission not performed')
    return int(report['status'] != 'passed')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=ROOT)
    parser.add_argument('--review', default=REVIEW)
    parser.add_argument('--tools', type=Path, default=ROOT/'target/scan-tools/bin')
    parser.add_argument('--out', type=Path, default=ROOT/'target/pg-refresh')
    parser.add_argument('--cache', type=Path, default=ROOT/'target/supply-chain-cache')
    args = parser.parse_args()
    try:
        return run(args.root, args.tools, args.out, args.cache, args.review)
    except (ValueError, KeyError, OSError) as error:
        print('PostgreSQL evidence failure: '+str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
