"""Read-only phase 0 inventory. Never use personal GitHub credentials."""
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import time
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache/github'
CACHE.mkdir(parents=True, exist_ok=True)
contact = os.environ.get('DASHUIFA_CONTACT', 'https://github.com/Mrtanhui/dashuifa').strip()
repos = (ROOT / 'scripts/repositories.txt').read_text().splitlines()
report = []
if not contact or not contact.isascii() or not contact.isprintable():
    raise SystemExit('Set DASHUIFA_CONTACT to a public contact email or URL.')
for repo in repos:
    if not re.fullmatch(r'[\w.-]+/[\w.-]+', repo):
        raise ValueError(repo)
    key = repo.replace('/', '-')
    pair = []
    for suffix, filename in [('', key), ('/commits?per_page=1', key + '-commit')]:
        path = CACHE / (filename + '.json')
        if not path.exists():
            time.sleep(1.1)
            result = subprocess.run([
                'curl', '-q', '--fail', '--silent', '--show-error', '--max-time', '40',
                '--proto', '=https', '--location', '--max-redirs', '2',
                '--user-agent', f'Dashuifa-Rebirth/0.1 (phase-0 dependency audit; {contact})',
                f'https://api.github.com/repos/{repo}{suffix}'], stdout=subprocess.PIPE)
            if result.returncode:
                sys.exit(f'GitHub query stopped at {repo}{suffix}. Check rate limits or access. Cached results retained.')
            response = result.stdout
            json.loads(response)
            path.write_bytes(response)
        if not suffix:
            star_time = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec='seconds')
        pair.append(json.loads(path.read_bytes()))
    project, commits = pair
    commit = commits[0]
    row = dict(repository=project['full_name'], url=project['html_url'],
               branch=project['default_branch'], archived=project['archived'],
               stars=project['stargazers_count'], stars_retrieved_at=star_time,
               spdx=(project['license'] or {}).get('spdx_id'),
               commit=commit['sha'], committed_at=commit['commit']['committer']['date'],
               commit_url=commit['html_url'],
               retrieved_at=datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec='seconds'))
    print(row['repository'],row['stars'],row['spdx'],row['committed_at'],flush=True)
    report.append(row)
(ROOT / 'docs/github.json').write_text(json.dumps(report, indent=2) + '\n')
