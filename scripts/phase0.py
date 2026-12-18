"""Phase 0 smoke test. No network, publishing, or historical asset generation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
from shutil import which
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / 'web'
BUILD = ROOT / '.build'
PROBE = BUILD / 'sample' / '__probe__' / 'probe.glb'


def find_blender():
    custom = os.environ.get('BLENDER_BIN')
    candidates = [custom] if custom else [
        ROOT / '.tools/Blender.app/Contents/MacOS/Blender',
        which('blender'),
        '/Applications/Blender.app/Contents/MacOS/Blender',
    ]
    for entry in candidates:
        if entry and Path(entry).is_file() and os.access(entry, os.X_OK):
            return str(Path(entry).resolve())
    raise SystemExit('找不到 Blender。请将 BLENDER_BIN 设为可执行文件路径。')


def run(*args, cwd=ROOT):
    subprocess.run(args, cwd=cwd, check=True)


def check_input():
    scene = json.loads((WEB / 'probe/empty.json').read_text(encoding='utf-8'))
    if scene['status'] != 'empty' or any(scene[k] for k in ('components', 'clues', 'cameras')):
        raise ValueError('此命令仅验证阶段 0 空场景，不能用来验收正式场景。')
    if any(value is not None for pair in scene['models'].values() for value in pair.values()):
        raise ValueError('空场景不可挂载模型。')
    fields = set('id title type creator date_created holding_institution url retrieved_at '
                 'license usable_in_product local_path evidence_level notes'.split())
    ids = set()
    for line in (ROOT / 'data/sources.jsonl').read_text(encoding='utf-8').splitlines():
        row = json.loads(line)
        if fields - row.keys() or not row['id'] or row['id'] in ids:
            raise ValueError('资料字段缺失或 ID 重复')
        ids.add(row['id'])
        if row['evidence_level'] not in ('A','B','C','D'):
            raise ValueError(row['id'] + ' 证据等级错误')
        allowed = ('public_domain', 'CC-BY', 'CC-BY-SA')
        if row['license'] not in (*allowed, 'unknown', 'copyrighted'):
            raise ValueError(row['id'] + ' 未登记许可')
        if type(row['usable_in_product']) is not bool:
            raise TypeError('usable_in_product 必须是布尔值')
        if row['license'] not in allowed and (row['usable_in_product'] or row['local_path']):
            raise ValueError(row['id'] + ' 权利状态与资产登记冲突')
    return len(ids)


def check_glb(path):
    buf = path.read_bytes()
    magic, version, length, size, kind = struct.unpack_from('<4sIII4s', buf)
    if (magic, version, length, kind) != (b'glTF', 2, len(buf), b'JSON'):
        raise ValueError('Invalid GLB header')
    document = json.loads(buf[20:20 + size])
    nodes = [node for node in document['nodes'] if 'mesh' in node]
    expected = {'evidence_id': '__probe__', 'evidence_level': 'D', 'test_only': True}
    if len(nodes) != 1 or nodes[0].get('extras') != expected:
        raise ValueError('测试网格或证据属性缺失')
    return hashlib.sha256(buf).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--browser', action='store_true', help='Also test two local Chromium viewports')
    args = parser.parse_args()
    BUILD.mkdir(exist_ok=True)
    report = BUILD / 'smoke.json'
    report.unlink(missing_ok=True)
    blender = find_blender()
    if not (WEB / 'node_modules/.bin/vite').exists():
        raise SystemExit('缺少依赖，请先在 web/ 中运行 npm ci --ignore-scripts --legacy-peer-deps')
    versions = {'python': platform.python_version()}
    for name, path in [('node', 'node'), ('npm', 'npm'), ('blender', blender)]:
        versions[name] = subprocess.check_output([path, '--version'], text=True).splitlines()[0]
    count = check_input()
    print('Environment', versions, 'sources:', count, flush=True)
    PROBE.parent.mkdir(parents=True, exist_ok=True)
    PROBE.unlink(missing_ok=True)
    run(blender, '-b', '--factory-startup', '--disable-autoexec', '--python-exit-code', '1',
        '-P', ROOT / 'blender/probe.py', '--', PROBE)
    digest = check_glb(PROBE)
    run(WEB / 'node_modules/.bin/vite', 'build', 'probe', '--config', 'probe/vite.config.ts', cwd=WEB)
    dist = BUILD / 'probe-dist'
    if check_glb(dist / '__probe__/probe.glb') != digest:
        raise ValueError('测试 GLB 在打包过程中发生变化')
    for asset in dist.rglob('*'):
        rel = asset.relative_to(dist)
        if asset.is_file() and str(rel) not in ('index.html', '__probe__/probe.glb'):
            if rel.parent != Path('assets') or rel.suffix not in ('.js', '.css'):
                raise ValueError(f'非预期测试资产 {rel}')
    run('node', 'probe/check.mjs', *(['--browser'] if args.browser else []), cwd=WEB)
    result = dict(phase=0, test_only=True, versions=versions, source_count=count,
                  probe_sha256=digest, browser_checked=args.browser, published=False)
    report.write_text(json.dumps(result, indent=2) + '\n')
    print('PASS · phase 0 · .build/smoke.json')


if __name__ == '__main__':
    main()
