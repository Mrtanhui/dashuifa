"""Offline tests. Every network call is mocked and all state is temporary."""
import hashlib
import json
from pathlib import Path
from subprocess import CompletedProcess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import commons

HOST = 'commons.wikimedia.org'
URL = 'https://' + HOST + '/wiki/File:example.jpg'
ROBOTS = 'https://' + HOST + '/robots.txt'
ALLOW = 'User-agent: *\nAllow: /'


def response(body='', code=200, exit_code=0):
    if isinstance(body, str):
        body = body.encode()
    return CompletedProcess([], exit_code, body + str(code).encode())


class Retrieval(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        (root / 'docs').mkdir()
        self.questions = root / 'docs/open_questions.md'
        self.limit = root / 'blocked_hosts.txt'
        self.cache = root / 'cache'
        for mocked in [patch.multiple(common, ROOT=root, CACHE=self.cache, LIMIT=self.limit),
                       patch.object(common.subprocess, 'run'),
                       patch.object(common.time, 'sleep')]:
            mocked.start()
            self.addCleanup(mocked.stop)
        self.curl = common.subprocess.run

    def assert_stopped(self, *responses):
        # Each denial scenario starts with a new robots policy and empty block list.
        self.curl.reset_mock()
        self.limit.write_text('')
        self.questions.write_text('')
        (self.cache / (HOST + '.robots')).unlink(missing_ok=True)
        self.curl.side_effect = responses
        for url in [URL, URL, URL + '.other']:
            with self.assertRaises(PermissionError):
                common.fetch(url)
        self.assertEqual(self.curl.call_count, len(responses))
        self.assertEqual(self.limit.read_text().splitlines(), [HOST])
        self.assertEqual(self.questions.read_text().count('该站停止'), 1)
        self.assertFalse((self.cache / hashlib.sha256(URL.encode()).hexdigest()).exists())

    def test_refusal_is_permanent_but_other_hosts_continue(self):
        self.assert_stopped(response(ALLOW), response(code=403))
        self.curl.side_effect = [response(ALLOW), response(b'\xff\xd8\xffimage')]
        path = common.fetch('https://upload.wikimedia.org/image.jpg')
        self.assertEqual(path.read_bytes(), b'\xff\xd8\xffimage')

    def test_failures_block_further_requests(self):
        for code in [301, 302, 401, 407, 429, 451]:
            with self.subTest(code=code):
                self.assert_stopped(response(ALLOW), response(code=code))

    def test_transport_failure(self):
        self.assert_stopped(response('', '000', 28))

    def test_challenge_on_success_is_not_cached(self):
        for body in [
            '<html><title>请先登录</title></html>',
            '<form action="/signin"></form>',
            '<form><input TYPE="PASSWORD"></form>',
            '<div class="g-recaptcha"></div>',
            '<div id="challenge-form"></div>',
            '<h1>安全验证</h1>',
            '<body>访问受限，请先登录</body>',
            '<title>Verify you are human</title>',
            '<title>Sign in</title>',
            'Access denied',
        ]:
            with self.subTest(body=body):
                self.assert_stopped(response(ALLOW), response(body))

    def test_captcha_on_service_error(self):
        self.assert_stopped(response(ALLOW), response('<h1>Captcha</h1>', 503))

    def test_robots_html_is_not_a_policy(self):
        self.assert_stopped(response('<html><body>Unavailable</body></html>'))
        self.assertFalse((self.cache / (HOST + '.robots')).exists())

    def test_robots_unauthorized(self):
        self.assert_stopped(response(code=401))
        self.assertIn(ROBOTS, self.questions.read_text())

    def test_robots_disallow_stops_before_fetching_content(self):
        self.assert_stopped(response('User-agent: other\nAllow: /\nUser-agent: *\nDisallow: *.jpg'))
        self.assert_stopped(response('User-agent: *\nDisallow: /wiki/*.jpg$'))
        self.assert_stopped(response('\ufeffUser-agent: *\nDisallow: /wiki/'))
        self.assertEqual(self.curl.call_args.args[0][-1], ROBOTS)

    def test_robots_not_found_uses_allow(self):
        self.curl.side_effect = [response('Not found', 404), response('OK')]
        self.assertEqual(common.fetch(URL).read_text(), 'OK')
        self.assertEqual(self.curl.call_count, 2)

    def test_cache_hits_and_crawl_delay(self):
        image = '<nav><a href="/login">Log in</a></nav><p>File page</p>'
        self.curl.side_effect = [response(ALLOW + '\nCrawl-delay: 4'), response(image), response('OK')]
        first = common.fetch(URL)
        self.assertEqual(first.read_text(), image)
        self.assertEqual(first, common.fetch(URL))
        self.assertEqual(common.fetch(URL + '.other').read_text(), 'OK')
        self.assertEqual(self.curl.call_count, 3)
        self.assertEqual(common.time.sleep.call_count, 2)
        self.assertGreater(common.time.sleep.call_args.args[0], 3)
        for call in self.curl.call_args_list:
            self.assertIn(common.AGENT, call.args[0])
            self.assertNotIn('--retry', call.args[0])
        events = [json.loads(s) for s in (self.cache / 'fetch.jsonl').read_text().splitlines()]
        self.assertEqual([e['url'] for e in events], [ROBOTS, URL, URL + '.other'])

    def test_whitelist(self):
        for url in ['http://commons.wikimedia.org/', 'https://invalid.example/', URL.replace(HOST, HOST + '@invalid.example')]:
            with self.assertRaises(ValueError):
                common.fetch(url)
        self.curl.assert_not_called()


class CommonsMetadata(unittest.TestCase):
    def test_clean_fields_and_rights(self):
        page = b'''<div class="mw-parser-output">
          <table class="fileinfotpl-type-information"><tbody>
          <tr><td>Photographer</td><td><style>.garbage {}</style>
          <table><tr><th><span id="creator">Portrait Artist</span> (1890)</th></tr>
          <tr><td>Not a key</td><td>Not a value</td></tr></table></td></tr>
          <tr><td>Date</td><td>1876<div style="display: none">QS:+1876</div></td></tr>
          <tr><td>Description<span hidden>filename.jpg</span></td><td>Gate</td></tr>
          </tbody></table>
          <table class="licensetpl" style="display:none"><tr><td>
          <span class="licensetpl_short">Public domain</span></td></tr></table>
          <table class="layouttemplate"><tr><td>Check other countries</td></tr></table>
          </div>'''
        data = commons.parse_page('File:example.jpg', URL, page)
        self.assertEqual(data['info'], {'Photographer': 'Portrait Artist', 'Date': '1876', 'Description': 'Gate'})
        self.assertEqual(data['license'], ['Public domain'])
        self.assertEqual(data['rights'], ['Check other countries'])
        self.assertEqual(data['rights_url'], URL)

    def test_plain_caption(self):
        page = '''<div class="mw-parser-output"><ul><li>Entry gate</li></ul>
          <div class="description zh">侧石门</div><h2 id="Licensing">Rights</h2></div>'''
        data = commons.parse_page('File:example.jpg', URL, page.encode())
        self.assertEqual(data['info'], {'Description': 'Entry gate 侧石门'})
        self.assertEqual(data['rights_url'], URL + '#Licensing')
        self.assertEqual(data['license'], [])

    def test_cc_notice_excludes_camera_location(self):
        page = b'''<table class="layouttemplate commons-file-information-table">
          <tr><td>Camera location</td></tr></table>
          <div class="responsive-license-cc layouttemplate licensetpl">Share alike
          <span class="licensetpl_short" style="display:none">CC BY-SA 4.0</span></div>'''
        data = commons.parse_page('File:example.jpg', URL, page)
        self.assertEqual(data['license'], ['CC BY-SA 4.0'])
        self.assertEqual(data['rights'], ['Share alike'])


if __name__ == '__main__':
    unittest.main()
