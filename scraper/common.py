"""Serial, cached retrieval of permitted public resources on the project's whitelist."""
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser
from lxml import etree, html

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / '.cache/heritage'
LOCAL_MAIL = ROOT / '.local/collector-mail'
EMAIL = os.environ.get('DASHUIFA_CONTACT_EMAIL', LOCAL_MAIL.read_text().strip() if LOCAL_MAIL.is_file() else '')
if EMAIL and not re.fullmatch(r'[a-zA-Z0-9_.+%-]+@[a-zA-Z0-9.-]+[.][a-zA-Z]+', EMAIL):
    raise ValueError('invalid project contact address')
CONTACT_PAGE = os.environ.get('DASHUIFA_REPO_URL') or 'https://github.com/Mrtanhui/dashuifa'
if CONTACT_PAGE and not re.fullmatch(r'https://github.com/[\w.-]+/[\w.-]+', CONTACT_PAGE):
    raise ValueError('DASHUIFA_REPO_URL must reference the public GitHub repository')
AGENT = 'Dashuifa-Rebirth/1.0 (' + (f'mailto:{EMAIL} ' if EMAIL else '') + f'+{CONTACT_PAGE})'
HOSTS = {'commons.wikimedia.org','upload.wikimedia.org'}
LIMIT = Path(__file__).with_name('blocked_hosts.txt')
DENIED = {401, 403, 407, 429, 451}
CHALLENGE = re.compile(
    r'captcha|access denied|forbidden|\blog[ -]?in\b|\bsign[ -]?in\b|'
    r'just a moment|verify (?:that )?you are (?:a )?human|security check|'
    r'登[录錄入]|驗證碼|验证码|人[机機][验驗][证證]|安全[验驗][证證]|'
    r'拒[绝絕][访訪][问問]|[访訪][问問]受限', re.I
)


def challenge(body):
    """Inspect human-verification gates without treating a navigation link as a login wall."""
    if not body or body.startswith(b'\xff\xd8\xff'):
        return False
    sample = body[:512 * 1024].decode('utf-8-sig', 'replace').strip()
    if '<' not in sample:
        return bool(CHALLENGE.search(sample[:200]))
    try:
        doc = html.fromstring(sample)
    except (etree.ParserError, ValueError):
        return bool(CHALLENGE.search(sample[:200]))
    if any(CHALLENGE.search(el.text_content()) for el in doc.xpath('//title|//h1')):
        return True
    message = ' '.join(doc.text_content().split())
    if len(message) <= 512 and not doc.xpath('//a') and CHALLENGE.search(message):
        return True
    for el in doc.xpath('//input|//form|//iframe|//div[@id or @class]|//script[@src]'):
        if el.get('type', '').lower() == 'password':
            return True
        if el.tag == 'form' and CHALLENGE.search(el.get('action', '')):
            return True
        gate = ' '.join(el.get(k, '') for k in ('id','class','name','src'))
        if re.search(r'captcha|cf-turnstile|cf-chl-|challenge-platform|challenge-form', gate, re.I):
            return True
    return False


def record_stop(host, url, cause):
    if not blocked(host):
        with LIMIT.open('a') as f:
            f.write(host+'\n')
        with (ROOT/'docs/open_questions.md').open('a') as f:
            f.write(f'\n- [{host}]({url}) · {cause}。该站停止，不再尝试。\n')
    raise PermissionError(f'{host}: {cause}')


def blocked(host):
    return LIMIT.exists() and host in LIMIT.read_text().splitlines()


def blocked_pattern(policy, url):
    """Also handle wildcard and terminal '$' rules ignored by older robotparser."""
    parts = urlsplit(url)
    target = parts.path + ('?' + parts.query if parts.query else '')
    agents, in_rules = [], False
    for raw in policy.splitlines():
        key, _, value = raw.split('#', 1)[0].partition(':')
        key, value = key.strip().lower(), value.strip()
        if key == 'user-agent':
            if in_rules:
                agents, in_rules = [], False
            agents.append(value.lower())
        elif key in ('allow', 'disallow', 'crawl-delay'):
            in_rules = True
            if key != 'disallow' or not value or not any(
                    a == '*' or a in AGENT.split('/')[0].lower() for a in agents):
                continue
            if '*' in value or value.endswith('$'):
                parts_re = [re.escape(x) for x in value.removesuffix('$').split('*')]
                expr = '.*'.join(parts_re) + ('$' if value.endswith('$') else '')
                if re.match(expr, target):
                    return True
    return False


def _fetch(url, is_robots):
    host = urlsplit(url).hostname
    path = CACHE/(host+'.robots' if is_robots else hashlib.sha256(url.encode()).hexdigest())
    if path.exists():
        return path
    if blocked(host):
        raise PermissionError(host+' skipped')
    delay = 1.15
    if not is_robots:
        robots = _fetch('https://'+host+'/robots.txt',True)
        rules = RobotFileParser()
        policy = robots.read_text(encoding='utf-8-sig', errors='replace')
        if policy.lstrip().startswith('<'):
            record_stop(host, 'https://'+host+'/robots.txt', 'robots.txt 返回网页，无法核实许可')
        rules.parse(policy.splitlines())
        if not rules.can_fetch(AGENT,url) or blocked_pattern(policy, url):
            record_stop(host, url, 'robots.txt 禁止访问')
        delay = max(delay, rules.crawl_delay(AGENT) or 0)
    timestamp = CACHE / 'last'
    if timestamp.exists():
        time.sleep(max(0,delay+timestamp.stat().st_mtime-time.time()))
    try:
        res = subprocess.run(['curl','-q','-sS','--proto','=https','--max-time','180',
            '--compressed','-A',AGENT,'--write-out','%{http_code}',url],stdout=subprocess.PIPE)
    finally:
        timestamp.touch()
    code=int(res.stdout[-3:]) if res.stdout[-3:].isdigit() else 0
    body=res.stdout[:-3]
    if code in DENIED:
        record_stop(host,url,'HTTP '+str(code))
    if res.returncode:
        record_stop(host, url, '连接失败，curl 退出码 '+str(res.returncode))
    if 300<=code<400:
        record_stop(host,url,'重定向，未跟进')
    if challenge(body):
        record_stop(host,url,'登录、拒绝访问或人工验证提示')
    if is_robots and code==404:
        body=b'User-agent: *\nAllow: /'
    elif is_robots and (code != 200 or body.decode('utf-8-sig','replace').lstrip().startswith('<')):
        record_stop(host,url,'无法解析 robots.txt，HTTP '+str(code))
    elif code!=200:
        raise OSError(f'HTTP {code} {url}')
    path.with_suffix('.pending').write_bytes(body)
    path.with_suffix('.pending').replace(path)
    with (CACHE/'fetch.jsonl').open('a') as f:
        f.write(json.dumps(dict(url=url,code=code,cache=path.name,utc=time.strftime('%FT%TZ', time.gmtime())))+'\n')
    return path


def fetch(url):
    parts=urlsplit(url)
    if parts.scheme!='https' or parts.netloc not in HOSTS:
        raise ValueError(url)
    CACHE.mkdir(exist_ok=True, parents=True)
    cached=CACHE/hashlib.sha256(url.encode()).hexdigest()
    if cached.exists():
        return cached
    with (CACHE/'lock').open('a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        return _fetch(url,False)
