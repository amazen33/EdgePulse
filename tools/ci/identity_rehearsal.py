"""Package and guard an identity-only Rancher Desktop rehearsal; no Kubernetes."""
import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import secrets
import shutil
import subprocess
import sys
import time
import zipfile

import yaml

ROOT = Path(__file__).resolve().parents[2]
REPOSITORY = 'amazen33/EdgePulse'
REQUIRED = {'java-platform-bootstrap', 'naming-gate', 'release-checks', 'licence-gate', 'supply-chain-gate'}
INPUT = Path('dev/rancher/identity/runtime.yaml')


def sha(value):
    return hashlib.sha256(value).hexdigest()


def call(args, timeout=60, check=True):
    result = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    if check and result.returncode:
        raise ValueError('Command failed: '+args[0]+' '+args[1])
    return result


def gh(path):
    return json.loads(call(['gh', 'api', 'repos/'+REPOSITORY+'/'+path]).stdout)


def require_green_checks(values):
    names = {value['name'] for value in values}
    if not REQUIRED <= names:
        raise ValueError('Required GitHub checks are missing')
    failed = {v['name'] for v in values if v['name'] in REQUIRED
              and (v['status'] != 'completed' or v['conclusion'] != 'success')}
    if failed:
        raise ValueError('Required GitHub checks are not green: '+', '.join(sorted(failed)))


def validate_publication(config, now):
    published = datetime.fromisoformat(config['published'].replace('Z', '+00:00'))
    eligible = datetime.fromisoformat(config['eligibleFrom'].replace('Z', '+00:00'))
    if published.tzinfo is None or eligible.tzinfo is None or eligible < published+timedelta(days=14):
        raise ValueError('Image publication needs fourteen complete days')
    if now < eligible:
        raise ValueError('Image is still cooling off')
    if config.get('ownerNotBefore'):
        owner_hold = datetime.fromisoformat(config['ownerNotBefore'].replace('Z', '+00:00'))
        if owner_hold.tzinfo is None:
            raise ValueError('Owner promotion hold requires an explicit timezone')
        if now < owner_hold:
            raise ValueError('Owner promotion hold has not elapsed')


def validate_members(names):
    if len(names) > 10000:
        raise ValueError('Too many payload paths')
    if len(names) != len({name.casefold() for name in names}):
        raise ValueError('Duplicate payload paths')
    reserved = {'CON', 'PRN', 'AUX', 'NUL'} | {v+str(n) for v in ('COM', 'LPT') for n in range(1,10)}
    for name in names:
        path = PurePosixPath(name)
        if path.is_absolute() or '..' in path.parts or '\\' in name or ':' in name or not path.parts \
                or path.as_posix() != name or any(p.endswith(('.', ' ')) or p.split('.')[0].upper() in reserved for p in path.parts):
            raise ValueError('Unsafe payload path')
        if name != 'manifest.json' and path.parts[0] not in {'app', 'lib', 'probe'}:
            raise ValueError('Unexpected payload input')


def unpack(raw, destination, commit, image):
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        names = archive.namelist()
        validate_members(names)
        if any(info.file_size > 100_000_000 for info in archive.infolist()) or sum(
                info.file_size for info in archive.infolist()) > 512_000_000:
            raise ValueError('Payload exceeds size bound')
        if any((info.external_attr >> 16) & 0o170000 == 0o120000 for info in archive.infolist()):
            raise ValueError('Payload symlink is forbidden')
        manifest = json.loads(archive.read('manifest.json'))
        if manifest['commit'] != commit or manifest['image'] != image:
            raise ValueError('Payload does not match the reviewed commit/image')
        if set(manifest['files']) != set(names)-{'manifest.json'}:
            raise ValueError('Payload manifest does not cover every file')
        if not any(n.startswith('app/') for n in names) or not any(n.startswith('lib/') for n in names) \
                or 'probe/IdentityContainerProbe.class' not in names:
            raise ValueError('Incomplete identity payload')
        for name, expected in manifest['files'].items():
            if sha(archive.read(name)) != expected:
                raise ValueError('Payload integrity mismatch')
        destination.mkdir(parents=True, exist_ok=False)
        for name in names:
            target = destination.joinpath(*PurePosixPath(name).parts)
            if not target.resolve().is_relative_to(destination.resolve()):
                raise ValueError('Payload escaped its destination')
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(name))
        return manifest


def copy_application(root, destination):
    classes = root/'services/identity/target/classes'
    resources = root/'services/identity/src/main/resources'
    required = {'application.properties', 'log4j2-spring.xml'}
    generated = {name:(root/'contracts'/path).read_bytes() for name, path in (
        ('envelope.proto', 'events/v1/envelope.proto'),
        ('tenant_permissions.proto', 'identity/v1/tenant_permissions.proto'))}
    copied = set()
    for source in sorted(classes.rglob('*')):
        if source.is_symlink():
            raise ValueError('Compiled classes contain a symlink')
        if not source.is_file():
            continue
        relative = source.relative_to(classes).as_posix()
        if relative in generated:
            if source.read_bytes() != generated[relative]:
                raise ValueError('Generated contract resource differs from reviewed source')
            continue  # Protobuf sources copied by Maven are not runtime inputs.
        if relative in required:
            if source.read_bytes() != (resources/relative).read_bytes():
                raise ValueError('Application resource differs from reviewed source')
            copied.add(relative)
        elif source.suffix != '.class':
            raise ValueError('Unexpected application resource in rehearsal payload')
        target = destination/source.relative_to(classes)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
    if copied != required or not (destination/'com/edgepulse/platform/identity/IdentityServiceApplication.class').is_file():
        raise ValueError('Identity application classes or resources are absent')


def package(root, out):
    """Use Maven's resolved runtime graph; no new Maven goal or dependency."""
    config = yaml.safe_load((root/INPUT).read_text(encoding='utf-8'))
    service = root/'services/identity/target'
    classpath = (service/'runtime-classpath.txt').read_text(encoding='utf-8').strip()
    dependencies = [Path(value) for value in classpath.split(';' if sys.platform == 'win32' else ':')]
    if not dependencies or any(not p.is_file() or p.suffix != '.jar' for p in dependencies):
        raise ValueError('Resolved runtime classpath is incomplete')
    payload = out/'payload'
    payload.mkdir(parents=True, exist_ok=False)
    for name in ('app', 'lib', 'probe'):
        (payload/name).mkdir()
    copy_application(root, payload/'app')
    for source in dependencies:
        target = payload/'lib'/source.name
        if target.exists():
            raise ValueError('Runtime jar basename collision')
        shutil.copyfile(source, target)
    call(['javac', '--release', '21', '--add-modules', 'jdk.httpserver', '-cp',
          str(service/'classes')+(';' if sys.platform == 'win32' else ':')+classpath,
          '-d', str(payload/'probe'), str(root/'dev/rancher/identity/IdentityContainerProbe.java')])
    manifest = dict(version=1, commit=call(['git', '-C', str(root), 'rev-parse', 'HEAD']).stdout.decode().strip(),
                    image=config['image'], compiler=call(['java', '-version']).stderr.decode().splitlines()[0],
                    files={p.relative_to(payload).as_posix():sha(p.read_bytes())
                           for p in sorted(payload.rglob('*')) if p.is_file()})
    (payload/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n', encoding='utf-8')
    with zipfile.ZipFile(out/'payload.zip', 'w', zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(payload.rglob('*')):
            if path.is_file():
                archive.write(path, path.relative_to(payload).as_posix())
    print('Identity runtime payload packaged; no image or application was executed')


def docker_command(name, image, payload, uid, label):
    return ['docker', '--context', 'default', 'run', '--name', name, '--rm', '--pull=never',
            '--platform', 'linux/amd64', '--label', 'com.edgepulse.rehearsal='+label,
            '--network', 'none', '--read-only', '--cap-drop=ALL',
            '--security-opt', 'no-new-privileges=true', '--pids-limit', '256',
            '--cpus', '2', '--memory', '1g', '--tmpfs', '/tmp:rw,nosuid,nodev,size=268435456',
            '--user', str(uid)+':0', '--mount', 'type=bind,source='+str(payload)+',destination=/work,readonly',
            '--entrypoint', 'java', image, '--add-modules', 'jdk.httpserver', '-Xmx128m',
            '-XX:ActiveProcessorCount=2', '-cp', '/work/probe:/work/app:/work/lib/*', 'IdentityContainerProbe']


def rancher_preflight():
    if sys.platform != 'win32':
        raise ValueError('Local execution is limited to the authorized Windows Rancher Desktop')
    settings = json.loads(call(['rdctl', 'list-settings']).stdout)
    if settings['containerEngine']['name'] != 'moby' or settings['kubernetes']['enabled']:
        raise ValueError('Expected existing Moby engine with Kubernetes disabled; settings will not be changed')
    context = json.loads(call(['docker', 'context', 'inspect', 'default']).stdout)[0]
    if context['Endpoints']['docker']['Host'] != 'npipe:////./pipe/docker_engine':
        raise ValueError('Unexpected Docker endpoint')
    info = json.loads(call(['docker', '--context', 'default', 'info', '--format', '{{json .}}']).stdout)
    if info['OSType'] != 'linux' or info['Architecture'] != 'x86_64' \
            or info['OperatingSystem'] != 'Rancher Desktop WSL Distribution':
        raise ValueError('Docker endpoint is not the expected Rancher Desktop Linux engine')
    return {k:info[k] for k in ('OperatingSystem', 'Architecture', 'ServerVersion')}


def cleanup_owned(name, label):
    inspection = call(['docker', '--context', 'default', 'inspect', '--format',
                       '{{json .Config.Labels}}', name], check=False)
    if inspection.returncode == 0:
        if json.loads(inspection.stdout).get('com.edgepulse.rehearsal') != label:
            raise ValueError('Cleanup refused: container ownership label differs')
        call(['docker', '--context', 'default', 'rm', '--force', name])
    # Successful exact-name listing distinguishes absence from a daemon/permission failure.
    remaining = call(['docker', '--context', 'default', 'ps', '--all', '--filter',
                      'name=^/'+name+'$', '--format', '{{.ID}}'])
    return not remaining.stdout.strip()


def run(root, run_id):
    commit = call(['git', '-C', str(root), 'rev-parse', 'HEAD']).stdout.decode().strip()
    if call(['git', '-C', str(root), 'status', '--porcelain=v1']).stdout.strip():
        raise ValueError('Unexpected dirty worktree; refusing execution')
    config = yaml.safe_load((root/INPUT).read_text(encoding='utf-8'))
    validate_publication(config, datetime.now(timezone.utc))
    workflow = gh('actions/runs/'+str(run_id))
    if workflow['head_sha'] != commit or workflow['conclusion'] != 'success' \
            or workflow['path'] != '.github/workflows/identity-rehearsal-artifact.yml':
        raise ValueError('Successful artifact workflow does not match this exact commit')
    require_green_checks(gh('commits/'+commit+'/check-runs?filter=latest&per_page=100')['check_runs'])
    if config['admission'] != 'verified':
        raise ValueError('Test runtime image admission is pending; no container will start')
    engine = rancher_preflight()
    artifacts = gh('actions/runs/'+str(run_id)+'/artifacts')['artifacts']
    matches = [a for a in artifacts if a['name'] == 'identity-rehearsal-payload' and not a['expired']]
    if len(matches) != 1:
        raise ValueError('Expected exactly one unexpired payload artifact')
    artifact = matches[0]
    raw = call(['gh', 'api', 'repos/'+REPOSITORY+'/actions/artifacts/'+str(artifact['id'])+'/zip'], timeout=120).stdout
    if 'sha256:'+sha(raw) != artifact['digest']:
        raise ValueError('GitHub payload artifact hash mismatch')
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        if archive.namelist() != ['payload.zip']:
            raise ValueError('Unexpected artifact contents')
        payload_zip = archive.read('payload.zip')
    label = secrets.token_hex(8)
    work = root/'target/identity-rancher-rehearsal'/label
    manifest = unpack(payload_zip, work/'payload', commit, config['image'])
    name = 'edgepulse-identity-rehearsal-'+label
    receipt = dict(commit=commit, image=config['image'], artifactRun=run_id, artifactID=artifact['id'],
                   artifactSHA256=sha(raw), payloadSHA256=sha(payload_zip), engine=engine,
                   scope='Local identity-only functional rehearsal; no persistence or production acceptance',
                   status='failed', cleanupVerified=False)
    started = time.monotonic()
    try:
        call(['docker', '--context', 'default', 'pull', '--platform', 'linux/amd64', config['image']], timeout=600)
        command = docker_command(name, config['image'], work/'payload', 10000+secrets.randbelow(50000), label)
        result = call(command, timeout=max(1, int(900-(time.monotonic()-started))), check=False)
        report = json.loads(result.stdout)
        receipt['probe'] = report
        if result.returncode or report['status'] != 'passed' or len(report['cases']) != 12:
            raise ValueError('Identity rehearsal assertions failed')
        receipt['status'] = 'passed'
    finally:
        try:
            receipt['cleanupVerified'] = cleanup_owned(name, label)
        except (ValueError, OSError, subprocess.TimeoutExpired) as error:
            receipt['cleanupFailure'] = type(error).__name__
        if not receipt['cleanupVerified']:
            receipt['status'] = 'failed'
        receipt['elapsedSeconds'] = round(time.monotonic()-started, 3)
        (work/'result.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
    if receipt['status'] != 'passed':
        raise ValueError('Rehearsal or cleanup failed')
    print('Local identity rehearsal passed; redacted receipt: '+str(work/'result.json'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('package', 'run'))
    parser.add_argument('--run-id', type=int)
    args = parser.parse_args()
    try:
        if args.mode == 'package':
            package(ROOT, ROOT/'target/identity-rehearsal-artifact')
        elif args.run_id is None:
            raise ValueError('An exact successful artifact run is required')
        else:
            run(ROOT, args.run_id)
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired, zipfile.BadZipFile) as error:
        print('Identity rehearsal refused: '+str(error), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
