"""Build and scan a quarantined OS-package fix; never run the application."""
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import subprocess
import sys
import tarfile
from datetime import datetime, timedelta, timezone
import urllib.request

import yaml
import supply_chain as sc

ROOT = Path(__file__).resolve().parents[2]
INPUT = Path('dev/rancher/identity/zlib-remediation.lock.json')
LABEL = 'com.edgepulse.identity-runtime-remediation'
KEV_URL = 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def file_digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def call(args, timeout=120, allowed=(0,), diagnostic=None):
    result = subprocess.run([str(x) for x in args], stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE, timeout=timeout)
    if result.returncode not in allowed:
        if diagnostic is not None:
            diagnostic.write_text(sc.diagnostic_text((result.stdout+result.stderr).decode('utf-8', errors='replace')),
                                  encoding='utf-8')
        raise ValueError('Command failed: '+str(args[0])+' '+str(args[1]))
    return result


def hosted_preflight():
    if sys.platform != 'linux' or any(os.environ.get(k) != v for k, v in (
            ('GITHUB_ACTIONS', 'true'), ('RUNNER_OS', 'Linux'),
            ('RUNNER_ENVIRONMENT', 'github-hosted'))):
        raise ValueError('Candidate builds are limited to GitHub-hosted Linux; no local engine')
    context = json.loads(call(['docker', 'context', 'inspect', 'default']).stdout)[0]
    if context['Endpoints']['docker']['Host'] != 'unix:///var/run/docker.sock':
        raise ValueError('Unexpected hosted Docker endpoint')
    info = json.loads(call(['docker', '--context', 'default', 'info', '--format', '{{json .}}']).stdout)
    if info['OSType'] != 'linux' or info['Architecture'] not in ('x86_64', 'amd64') \
            or 'Rancher' in info['OperatingSystem']:
        raise ValueError('Unexpected build engine')
    return {k:info[k] for k in ('OSType', 'Architecture', 'OperatingSystem', 'ServerVersion')}


def validate_apk(raw, pin):
    if len(raw) != pin['bytes'] or digest(raw) != pin['sha256']:
        raise ValueError('Fixed APK integrity mismatch')


def build_command(tag, context, commit):
    return ['docker', '--context', 'default', 'build', '--platform', 'linux/amd64',
            '--network=none', '--no-cache', '--label', LABEL+'='+commit,
            '--tag', tag, '--file', str(context/'Dockerfile'), str(context)]


def archive_identity(path):
    """Bind the saved config and every uncompressed layer to the image ID."""
    with tarfile.open(path, 'r:') as archive:
        names = archive.getnames()
        if len(names) != len(set(names)) or len(names) > 10000:
            raise ValueError('Ambiguous image archive')
        for name in names:
            relative = PurePosixPath(name)
            if relative.is_absolute() or '..' in relative.parts or '\\' in name or ':' in name:
                raise ValueError('Unsafe image archive path')
        def read(name, limit):
            member = archive.getmember(name)
            if not member.isfile() or member.size > limit:
                raise ValueError('Unexpected image archive member')
            return archive.extractfile(member).read()
        manifests = json.loads(read('manifest.json', 1000000))
        if len(manifests) != 1:
            raise ValueError('Expected one archived image')
        manifest = manifests[0]
        config_raw = read(manifest['Config'], 2000000)
        config = json.loads(config_raw)
        if config['architecture'] != 'amd64' or config['os'] != 'linux':
            raise ValueError('Wrong image archive platform')
        layers = manifest['Layers']
        expected = config['rootfs']['diff_ids']
        if not layers or len(layers) != len(expected):
            raise ValueError('Image layer count mismatch')
        for name, wanted in zip(layers, expected, strict=True):
            member = archive.getmember(name)
            if not member.isfile() or member.size > 2*1024**3:
                raise ValueError('Unexpected image layer')
            actual = 'sha256:'+hashlib.file_digest(archive.extractfile(member), 'sha256').hexdigest()
            if actual != wanted:
                raise ValueError('Image layer content mismatch')
        return 'sha256:'+digest(config_raw)


def verify_candidate(sbom, findings, expected_packages, kev):
    if not isinstance(sbom.get('artifacts'), list) or not isinstance(kev.get('vulnerabilities'), list) \
            or not isinstance(kev.get('catalogVersion'), str):
        raise ValueError('Incomplete scanner or KEV evidence')
    observed = {}
    for name, version in expected_packages.items():
        values = [v for v in sbom['artifacts'] if v['name'] == name]
        if len(values) != 1 or values[0]['version'] != version:
            raise ValueError('Candidate package proof failed: '+name)
        if values[0]['type'] != ('binary' if name == 'openjdk' else 'apk'):
            raise ValueError('Candidate package type differs: '+name)
        observed[name] = version
    ids = {v['cveID'] for v in kev['vulnerabilities']}
    critical = [v for v in findings if v['severity'] == 'Critical']
    high = [v for v in findings if v['severity'] == 'High' and v['fixAvailable']]
    known = [v for v in findings if set(v['aliases']) & ids]
    return dict(status='failed' if critical or high or known else 'passed',
                packages=observed, totalFindings=len(findings), critical=len(critical),
                fixableHigh=len(high), kev=len(known),
                blockers=[{k:v[k] for k in ('package', 'version', 'vulnerability', 'severity', 'fixVersions')}
                          for v in critical+high+known])


def validate_database(data, now):
    built = datetime.fromisoformat(data['built'].replace('Z', '+00:00'))
    if data.get('valid') is not True or built.tzinfo is None or not timedelta(0) <= now-built <= timedelta(hours=48):
        raise ValueError('Scanner database is invalid, future-dated or older than 48 hours')


def build_and_scan(root):
    engine = hosted_preflight()
    lock = sc.read(root/INPUT)
    current = yaml.safe_load((root/'dev/rancher/identity/runtime.yaml').read_text(encoding='utf-8'))
    if lock['baseImage'] != current['image'] or lock['platform'] != 'linux/amd64':
        raise ValueError('Remediation base differs from the reviewed input')
    recipe = (root/'dev/rancher/identity/Dockerfile').read_text(encoding='utf-8')
    if re.findall(r'^FROM\s+(\S+)', recipe, re.M) != [lock['baseImage']]:
        raise ValueError('Unreviewed image build input')
    commit = call(['git', '-C', root, 'rev-parse', 'HEAD']).stdout.decode().strip()
    if not re.fullmatch(r'[a-f0-9]{40}', commit):
        raise ValueError('Immutable source commit required')
    out = root/'target/identity-runtime-remediation'
    if not out.resolve().is_relative_to(root.resolve()):
        raise ValueError('Candidate output escaped the checkout')
    out.mkdir(parents=True, exist_ok=False)
    context = out/'context'
    context.mkdir()
    pin = lock['apk']
    url = pin['url']
    if url != 'https://dl-cdn.alpinelinux.org/alpine/v3.24/main/x86_64/zlib-1.4-r0.apk':
        raise ValueError('Unreviewed fixed-package URL')
    with urllib.request.urlopen(url, timeout=120) as response:
        raw = response.read(1000001)
    validate_apk(raw, pin)
    (context/'zlib-1.4-r0.apk').write_bytes(raw)
    (context/'zlib.sha256').write_text(pin['sha256']+'  zlib-1.4-r0.apk\n', encoding='utf-8')
    (context/'Dockerfile').write_text(recipe, encoding='utf-8', newline='\n')
    tag = 'edgepulse-identity-runtime-remediation:'+secrets.token_hex(8)
    image_id = None
    try:
        call(build_command(tag, context, commit), timeout=1200, diagnostic=out/'build.stderr.log')
        image_id = call(['docker', '--context', 'default', 'image', 'inspect', '--format', '{{.Id}}', tag]).stdout.decode().strip()
        if not re.fullmatch(r'sha256:[a-f0-9]{64}', image_id):
            raise ValueError('Invalid built image identity')
        archive = out/'runtime.docker.tar'
        call(['docker', '--context', 'default', 'image', 'save', '--output', archive, tag], timeout=300)
        if archive_identity(archive) != image_id:
            raise ValueError('Built image differs from saved archive')
        tools = sc.verify_tools(root/'target/scan-tools/bin', root)
        scans = out/'scans'
        target = 'artifact:edgepulse-identity-runtime@'+image_id
        plan = dict(version=1, full=True, base=None, lockfiles=[], coverage=[], images=[
            dict(target=target, source='docker-archive:'+archive.as_posix(), digest=image_id,
                 platform='linux/amd64', introduced=True, origins=[])])
        result = sc.scan(plan, tools, out/'cache', scans, root)
        validate_database(result['database'], datetime.now(timezone.utc))
        kev_raw = sc.fetch(KEV_URL)
        (scans/'kev.json').write_bytes(kev_raw)
        kev = json.loads(kev_raw)
        sbom_path = scans/'sboms'/(image_id.split(':')[1]+'.syft.json')
        sbom = sc.read(sbom_path)
        if sbom['source']['metadata']['imageID'] != image_id:
            raise ValueError('SBOM does not identify the saved image')
        verification = verify_candidate(sbom, result['findings'], lock['expectedPackages'], kev)
        verification.update(sourceCommit=commit, imageID=image_id, imageArchiveSHA256=file_digest(archive),
                            baseImage=lock['baseImage'], apk=pin, dockerfileSHA256=digest(recipe.encode()),
                            syftSHA256=file_digest(sbom_path), database=result['database'],
                            kevCatalogVersion=kev['catalogVersion'], kevDownloadSHA256=digest(kev_raw),
                            engine=engine, scope='quarantined rebuilt image only; main gates remain separate',
                            admission='pending', applicationExecuted=False, promoted=False,
                            artifactPublication='Not known until GitHub artifact upload; no inherited cool-off')
        sc.write(out/'verification.json', verification)
        print('Quarantined image: '+verification['status']+'; Critical '+str(verification['critical'])+
              '; fixable High '+str(verification['fixableHigh'])+'; KEV '+str(verification['kev']))
        if verification['status'] != 'passed':
            raise ValueError('Remediated candidate did not meet the strict scan threshold')
    finally:
        inspection = call(['docker', '--context', 'default', 'image', 'inspect', '--format', '{{json .Config.Labels}}', tag], allowed=(0, 1))
        if inspection.returncode == 0:
            if json.loads(inspection.stdout).get(LABEL) != commit:
                raise ValueError('Build cleanup ownership differs')
            call(['docker', '--context', 'default', 'image', 'rm', tag])
        elif image_id is not None:
            raise ValueError('Build cleanup could not verify its image')


if __name__ == '__main__':
    try:
        build_and_scan(ROOT)
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired, tarfile.TarError) as error:
        print('Quarantined remediation refused: '+str(error), file=sys.stderr)
        raise SystemExit(1)
