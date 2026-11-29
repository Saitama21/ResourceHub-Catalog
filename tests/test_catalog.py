import ipaddress
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import catalog as c

class TestCatalog(unittest.TestCase):
    def test_duplicate_preserves_sections_and_old_url(self):
        a={'name':'Старое','url':'https://github.com/Dotnet/WPF/','category':'wpf','tags':['C#']}
        b={'name':'WPF','url':'https://github.com/dotnet/wpf?utm_source=x','githubStars':0}
        self.assertEqual(c.merge([a],[b]),[{**a,'name':'WPF','githubStars':0}])
        self.assertNotEqual(c.identity('https://example.org/#a'),c.identity('https://example.org/#b'))
        self.assertNotEqual(c.identity('https://example.org/?version=1'),c.identity('https://example.org/?version=2'))

    def test_invalid_targets(self):
        for u in ['https://localhost','https://10.0.0.1','https://127.0.0.1','http://[::ffff:127.0.0.1]',
                  'https://user@host.example','https://example.org:81','file:///a','http://0x7f.0.0.1','http://127.1','http://random.internal']:
            with self.subTest(u=u), self.assertRaises(ValueError): c.public(u,resolve=False)
        with patch.object(c.socket,'getaddrinfo',return_value=[(0,0,0,'',('10.0.0.1',443))]):
            with self.assertRaises(ValueError): c.public('https://example.org')

    def test_pinned_https_does_not_resolve_origin_again(self):
        opener=c.pinned_opener([ipaddress.ip_address('93.184.216.34')])
        with patch.object(c.socket,'create_connection',side_effect=ConnectionRefusedError) as mock:
            with self.assertRaises(OSError): opener.open('https://example.org',timeout=1)
            self.assertEqual(mock.call_args.args[0],('93.184.216.34',443))

    def test_github_license_and_original_description(self):
        class Fake:
            def get(self,url,is_api=False):
                self.url=url
                assert is_api
                return 200,{},json.dumps(dict(private=False,stargazers_count=0,archived=False,full_name='a/b',name='b',pushed_at='2026-11-27',html_url='https://github.com/a/b',description='original',license={'spdx_id':'NOASSERTION'})).encode(),url
        row=dict(name='b',url='https://github.com/a/b',description='Русское описание')
        meta=c.collect(row,Fake())
        self.assertEqual(meta['githubStars'],0)
        self.assertEqual(meta['sourceDescription'],'original')
        self.assertEqual(c.merge([row],[{**meta,'name':'b','url':row['url']}])[0]['description'],row['description'])
        self.assertNotIn('license',meta)
        self.assertEqual(meta['linkCheck']['status'],'reachable')

    def test_open_graph_not_a_redistribution_grant(self):
        class Fake:
            def get(self,url,is_api=False):
                return 200,{'content-type':'text/html; charset=utf-8'},b'<head><title>Title</title><meta property="og:title" content="OG"><meta property="og:image" content="/social.png"></head>',url
        meta=c.collect({'url':'https://example.org/docs'},Fake())
        self.assertEqual(meta['sourceTitle'],'OG')
        self.assertEqual(meta['openGraphImage'],'https://example.org/social.png')
        self.assertNotIn('logo',meta)

    def test_retry_and_pause(self):
        http=c.Http()
        with patch.object(http,'_once',side_effect=[(503,{},b''),(200,{},b'')]) as mock, patch.object(c.time,'sleep'):
            self.assertEqual(http.get('https://example.org')[0],200)
            self.assertEqual(mock.call_count,2)
        with patch.object(http,'_once',return_value=(429,{'retry-after':'300'},b'')) as mock:
            self.assertEqual(http.get('https://example.org')[0],429)
            self.assertEqual(mock.call_count,1)
            self.assertIn('example.org',http.paused)

    def test_downgrade_and_bad_redirect(self):
        h=c.Http()
        with patch.object(h,'_once',return_value=(302,{'location':'http://example.org'},b'')):
            with self.assertRaises(ValueError): h.get('https://example.org')
        with patch.object(c.socket,'getaddrinfo',return_value=[(0,0,0,'',('8.8.8.8',443))]):
            with patch.object(h,'_once',wraps=h._once) as m:
                # Manually pass the first hop to exercise validation before a redirect request.
                m.side_effect=[(302,{'location':'https://127.0.0.1'},b''), ValueError('Непубличный адрес')]
                with self.assertRaises(ValueError): h.get('https://example.org')

if __name__=='__main__': unittest.main()
