"""Build the stage 3 review from local evidence. Does not fetch, deploy or publish."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from phase0 import ROOT, WEB, BUILD, run, find_blender


def python_runtime():
    wanted = os.environ.get('DASHUIFA_PYTHON')
    options = [wanted] if wanted else [
        ROOT / '.venv/bin/python3', sys.executable,
        Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3',
        shutil.which('python3.12')]
    deps = ROOT / '.tools/python'
    for path in options:
        if not path or not Path(path).is_file():
            continue
        paths = [os.environ.get('PYTHONPATH', '')]
        if deps.is_dir() and not wanted and '.venv' not in str(path):
            paths.insert(0, str(deps))
        env = dict(os.environ, PYTHONPATH=os.pathsep.join(filter(bool, paths)))
        check = subprocess.run([path, '-c', 'import sys; assert __debug__ and sys.version_info >= (3, 10); '
                  'import yaml, PIL.Image, lxml.etree, numpy'], cwd=ROOT, env=env, capture_output=True)
        if check.returncode == 0:
            return path, env
    raise SystemExit('请安装 scripts/model/requirements.txt，或用 DASHUIFA_PYTHON 指定 Python 3.12 解释器。')


def checked_blender(program, *options):
    log = BUILD / ('blender-' + program + '.log')
    print('Blender ·', program, '→', log.relative_to(ROOT), flush=True)
    args = [find_blender(), '-b', '--factory-startup', '--disable-autoexec',
            '--python-exit-code', '1', '-P', ROOT / 'blender' / (program+'.py')]
    if options:
        args.extend(['--', *options])
    with log.open('w') as stream:
        result = subprocess.run(args, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    if result.returncode:
        print(log.read_text(errors='replace')[-2500:], file=sys.stderr)
        raise SystemExit('Blender 失败，日志见 ' + str(log))


def load_saved(py):
    """Only reuse previously verified renders and geometry with the same inputs."""
    last = json.loads((ROOT / 'data/calibration/validation.json').read_text())
    for name, digest in last['inputs'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != digest:
            raise SystemExit('建模输入已改变，请完整重建 · ' + name)
    for name, info in last['artifacts'].items():
        if not name.endswith(('.blend', '.glb', 'scene.json', '-render.png', '-ruins.png')):
            continue
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest() != info['sha256']:
            raise SystemExit('模型或渲染已改变，请完整重建 · ' + name)
    py('-c', "import json,yaml,pathlib; cards=[yaml.safe_load(p.read_text()) for p in "
       "sorted(pathlib.Path('data/evidence').glob('*.yaml'))]; "
       "pathlib.Path('.build/cards.json').write_text(json.dumps([c for c in cards if c.get('model')]))")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check', action='store_true', help='复用已验收网格和原帧，重做投影、网页、报告和校验')
    cli.add_argument('--browser', action='store_true', help='用 Chromium 验证交互及图录。如本地装有 WebKit，再复核单文件')
    args = cli.parse_args()
    BUILD.mkdir(exist_ok=True)
    interp, env = python_runtime()

    def py(*params):
        subprocess.run([interp, *params], env=env, check=True, cwd=ROOT)

    if not (WEB/'node_modules/.bin/vite').exists():
        raise SystemExit('请先在 web 中执行 npm ci --ignore-scripts --legacy-peer-deps')
    find_blender()
    print('本地白模复核' if args.check else '本地白模重建', '·', interp, flush=True)
    py('-m', 'unittest', 'discover', '-s', 'scraper')
    if args.check:
        load_saved(py)
    else:
        py('scripts/model/survey.py')
        run('node', 'scripts/model/fspy.cjs')
    run('node', 'scripts/model/fspy.cjs', '--check')
    if not args.check:
        py('scripts/model/cards.py')
        checked_blender('build')
        run('node', 'web/compress.mjs')
    run('node', 'web/register.mjs')
    checked_blender('audit', '--strict')
    if not args.check:
        checked_blender('render', '--samples', '40')
    run('node', 'web/compose.mjs')
    py('scripts/model/site.py')
    run('npm', 'run', 'build', cwd=WEB)
    run('node', 'inline.mjs', cwd=WEB)
    run('node', 'check.mjs', *(['--browser'] if args.browser else []), cwd=WEB)
    if args.browser and (ROOT / '.tools/pw-webkit').is_dir():
        run('node', 'webkit-check.mjs', cwd=WEB)
    py('scripts/model/report.py')
    py('scripts/check_research.py')
    if args.browser:
        run('node', 'check-gallery.mjs', cwd=WEB)
    print('PASS ·', ROOT / 'docs/white-model.html')


if __name__ == '__main__':
    main()
