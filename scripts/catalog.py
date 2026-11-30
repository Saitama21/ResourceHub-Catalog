#!/usr/bin/env python3
"""ResourceHub: repeatable collection and review, without runtime network dependencies."""
import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from http.client import HTTPConnection, HTTPSConnection
import ipaddress
import json
import os
from pathlib import Path
import re
import socket
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urljoin, urlsplit, urlunsplit
from urllib.request import HTTPHandler, HTTPSHandler, HTTPRedirectHandler, ProxyHandler, Request, build_opener, getproxies, proxy_bypass

ROOT = Path(__file__).resolve().parent.parent
MAX_BODY = 384 * 1024
TRACKING = {'fbclid', 'gclid', 'mc_cid', 'mc_eid'}
RETRY = {429, 500, 502, 503, 504}
GITHUB = 'api.github.com'
# Reviewed replacements only; identity and all exported favorite keys remain unchanged.
REVIEWED_LINKS = {
    'https://www.freecadweb.org/': 'https://github.com/FreeCAD/FreeCAD/releases/latest',
}
REPO = re.compile(r'^/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+/?$')
CATEGORIES = {'pwa','wpf','design','graphics','tools','docs','security','cad','opensource','other','ai','virtualization'}

def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def url_parts(url):
    p = urlsplit(url)
    if (p.scheme not in ('http','https') or not p.hostname or p.username is not None
            or p.password is not None or '\\' in url or p.port not in (None, 80 if p.scheme=='http' else 443)
            or any(ord(c) < 32 or c.isspace() for c in url)):
        raise ValueError('Только публичные HTTP(S)-адреса без учётных данных и нестандартных портов')
    return p

def identity(url):
    p = url_parts(url)
    host = p.hostname.encode('idna').decode().lower().rstrip('.')
    path = p.path or '/'
    query = '&'.join(s for s in p.query.split('&') if s.split('=',1)[0].lower() not in TRACKING and not s.split('=',1)[0].lower().startswith('utm_'))
    if host in {'github.com','www.github.com'} and REPO.fullmatch(path):
        # Only repo roots; docs, issue URLs and commit URLs remain independent.
        return 'github.com' + re.sub(r'\.git$', '', path.rstrip('/'), flags=re.I).lower() + ('?'+query if query else '') + ('#'+p.fragment if p.fragment else '')
    return urlunsplit((p.scheme, host, path, query, p.fragment))

def repo_for(url):
    p = url_parts(url)
    if p.hostname not in ('github.com','www.github.com') or not REPO.fullmatch(p.path):
        return None
    a, b = p.path.strip('/').split('/')
    b = re.sub(r'\.git$', '', b, flags=re.I)
    return None if a in ('.','..') or b in ('','.','..') else (a,b)

def public(url, resolve=True):
    p = url_parts(url)
    host = p.hostname.rstrip('.')
    if '.' not in host and ':' not in host:
        raise ValueError('Локальный адрес запрещён')
    if host.lower().endswith(('.local','.localhost','.internal','.home.arpa','.onion')):
        raise ValueError('Локальный адрес запрещён')
    try: literal=ipaddress.ip_address(host)
    except ValueError: literal=None
    if not resolve and literal is None and (not re.fullmatch(r'[A-Za-z0-9.-]+',host.encode('idna').decode()) or not host.rsplit('.',1)[-1].isalpha()):
        raise ValueError('Недопустимый адрес для доверенного прокси')
    ips=([literal] if literal is not None else []) if not resolve else list(dict.fromkeys(ipaddress.ip_address(item[4][0]) for item in socket.getaddrinfo(host,p.port or (443 if p.scheme=='https' else 80),type=socket.SOCK_STREAM)))
    if (resolve and not ips) or any(not x.is_global or x.is_multicast for x in ips):
        raise ValueError('Непубличный адрес запрещён')
    return p,ips

def pinned_opener(ips):
    # Use the vetted addresses without a second DNS lookup; HTTP Host and TLS SNI stay original.
    def dial(address, timeout, source_address):
        last=None
        for ip in ips:
            try: return socket.create_connection((str(ip),address[1]),timeout,source_address)
            except OSError as exc: last=exc
        raise last or OSError('No public endpoint')
    def factory(cls):
        def create(*a,**kw):
            conn=cls(*a,**kw)
            conn._create_connection=dial
            return conn
        return create
    class PinHttp(HTTPHandler):
        def http_open(self, req): return self.do_open(factory(HTTPConnection),req)
    class PinHttps(HTTPSHandler):
        def https_open(self, req): return self.do_open(factory(HTTPSConnection),req,context=self._context)
    return build_opener(ProxyHandler({}),NoRedirect,PinHttp,PinHttps)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*_args,**_kwargs):
        return None

class RatePaused(RuntimeError):
    pass

class Http:
    def __init__(self, delay=1.0, attempts=3, timeout=10, max_wait=20, agent='ResourceHubCatalog/1.0', trust_proxy_dns=False):
        self.delay,self.attempts,self.timeout,self.max_wait = delay,attempts,timeout,max_wait
        self.trust_proxy_dns=trust_proxy_dns
        self.opener = build_opener(NoRedirect) if trust_proxy_dns else None
        self.agent = agent
        self.last = {}
        self.paused = {}

    def _once(self,url,is_api):
        p,ips = public(url, resolve=not self.trust_proxy_dns)
        if self.trust_proxy_dns and proxy_bypass(p.hostname):
            raise ValueError("Доверенный прокси обходится для этого домена")
        host = p.hostname
        if is_api and (host != GITHUB or p.scheme != 'https'):
            raise ValueError('API GitHub не переносится на другой домен')
        if time.time() < self.paused.get(host,0):
            raise RatePaused(host)
        time.sleep(max(0,self.delay-(time.monotonic()-self.last.get(host,0))))
        self.last[host] = time.monotonic()
        headers={'User-Agent':self.agent, 'Accept':'application/vnd.github+json' if is_api else 'text/html,application/xhtml+xml,*/*;q=0.2'}
        if is_api:
            headers['X-GitHub-Api-Version']='2022-11-28'
            if token:=os.environ.get('GITHUB_TOKEN'):
                headers['Authorization']='Bearer '+token
        try:
            opener=self.opener or pinned_opener(ips)
            with opener.open(Request(url,headers=headers), timeout=self.timeout) as res:
                h = {k.lower():v for k,v in res.headers.items()}
                if not is_api and not re.search(r'(?:text/html|application/xhtml\+xml)',h.get('content-type',''),re.I):
                    return res.status,h,b''
                return res.status,h,res.read(MAX_BODY)
        except HTTPError as err:
            with err:
                return err.code,{k.lower():v for k,v in err.headers.items()},err.read(4096) if is_api and err.code in (403,429) else b''

    def get(self,url,is_api=False):
        visited=set()
        origin_https=urlsplit(url).scheme=='https'
        for _ in range(7):
            if url in visited: raise ValueError('Петля перенаправлений')
            visited.add(url)
            for i in range(self.attempts):
                try:
                    status,h,body=self._once(url,is_api)
                except (URLError, OSError, TimeoutError):
                    if i+1==self.attempts: raise
                    time.sleep(min(2**i,self.max_wait))
                    continue
                if is_api and status==403 and b'rate limit' in body.lower(): h['x-resourcehub-rate-limit']='1'
                limited = (status==429 or (is_api and status==403 and (h.get('x-ratelimit-remaining')=='0' or 'retry-after' in h or 'x-resourcehub-rate-limit' in h)))
                if status not in RETRY and not limited: break
                if not h and status==429: break
                backoff=float(2**i)
                if 'retry-after' in h:
                    try: backoff=max(backoff,float(h['retry-after']))
                    except ValueError:
                        try: backoff=max(backoff,parsedate_to_datetime(h['retry-after']).timestamp()-time.time())
                        except (TypeError,ValueError,OverflowError): pass
                elif limited:
                    if h.get('x-ratelimit-remaining')=='0':
                        try: backoff=max(backoff,float(h.get('x-ratelimit-reset',0))-time.time())
                        except ValueError: pass
                    else: backoff=max(backoff,60)
                if not (i+1<self.attempts and backoff<=self.max_wait):
                    if limited: self.paused[urlsplit(url).hostname]=time.time()+backoff
                    break
                time.sleep(backoff)
            if status in (301,302,303,307,308) and h.get('location'):
                url=urljoin(url,h['location'])
                if origin_https and urlsplit(url).scheme!='https':
                    raise ValueError('HTTPS → HTTP: переход заблокирован')
                continue
            return status,h,body,url
        raise ValueError('Слишком много перенаправлений')

class OpenGraph(HTMLParser):
    def __init__(self):
        super().__init__()
        self.meta={}
        self.title=''
        self.in_title=False
        self.in_head=True
    def handle_starttag(self,tag,attrs):
        if tag=='body': self.in_head=False
        if not self.in_head: return
        self.in_title=tag=='title'
        if tag=='meta':
            a=dict(attrs)
            key=(a.get('property') or a.get('name') or '').lower()
            if key in ('og:title','og:description','og:image','og:url','description') and a.get('content'):
                self.meta.setdefault(key,' '.join(a['content'].split())[:1500])
    def handle_endtag(self,tag):
        if tag=='title': self.in_title=False
        if tag=='head': self.in_head=False
    def handle_data(self,data):
        if self.in_title: self.title=(self.title+data)[:200]

def status_name(status):
    if 200<=status<300: return 'reachable'
    if status in (404,410): return 'not_found'
    if status in (401,403,451): return 'restricted'
    if status==429: return 'rate_limited'
    if status>=500: return 'server_error'
    return 'http_error'

def scan_target(row):
    stable_url=row['url']
    destination=REVIEWED_LINKS.get(identity(stable_url))
    return destination if destination and row.get('officialUrl')==destination else stable_url

def collect(row,http):
    url=scan_target(row)
    checked=now()
    result={}
    repo=repo_for(url)
    source='https://api.github.com/repos/'+'/'.join(quote(p,safe='') for p in repo) if repo else url
    try:
        status,headers,body,final=http.get(source,is_api=bool(repo))
        state=status_name(status)
        if repo and status==403 and (headers.get('x-ratelimit-remaining')=='0' or 'retry-after' in headers or 'x-resourcehub-rate-limit' in headers):
            state='rate_limited'
        result['linkCheck']={'status':state,'httpStatus':status,'finalUrl':final,'checkedAt':checked,'sourceUrl':source,'method':'github_api' if repo else 'website'}
        if status==200 and repo:
            gh=json.loads(body)
            if gh.get('private') is not False:
                return {'linkCheck':{**result['linkCheck'],'status':'not_public'}}
            spdx=(gh.get('license') or {}).get('spdx_id')
            result.update(githubStars=gh['stargazers_count'],archived=gh['archived'],githubRepo=gh['full_name'],
                          updatedAt=gh.get('pushed_at'),checkedAt=checked[:10],githubMetaSource=source)
            if spdx and spdx!='NOASSERTION': result['license']=spdx
            if gh.get('description'): result['sourceDescription']=gh['description'][:1500]
            result['officialName']=gh['name']
            result['canonicalUrl']=gh['html_url']
        elif status==200 and body:
            og=OpenGraph()
            m=re.search(r'charset\s*=\s*["\x27]?([\w.-]+)', headers.get('content-type',''), re.I)
            try: content=body.decode(m.group(1) if m else 'utf-8',errors='replace')
            except LookupError: content=body.decode('utf-8',errors='replace')
            og.feed(content)
            title=og.meta.get('og:title') or ' '.join(og.title.split())
            desc=og.meta.get('og:description') or og.meta.get('description')
            if title: result['sourceTitle']=title
            if desc: result['sourceDescription']=desc
            # Preview is evidence only, not a logo/screenshot or a redistribution grant.
            if og.meta.get('og:image'):
                preview=urljoin(final,og.meta['og:image'])
                try:
                    url_parts(preview)
                    result['openGraphImage']=preview
                except ValueError: pass
    except (ValueError,OSError,KeyError,TypeError,AttributeError) as exc:
        result['linkCheck']={'status':'unverified','checkedAt':checked,'sourceUrl':source,'reason':type(exc).__name__}
    return result

def read_rows(path):
    rows=json.loads(Path(path).read_text(encoding='utf-8-sig'))
    if not isinstance(rows,list): raise ValueError('Ожидается массив ресурсов')
    for row in rows:
        if not isinstance(row,dict) or not isinstance(row.get('name'),str) or not row['name'].strip():
            raise ValueError('Нужны name и url')
        identity(row['url'])
    return rows

def classify(rows):
    # Reuse the original Russian section label, but distinguish the list from an official source.
    pattern=re.compile(r'^Ресурс раздела «([^»]+)» из открытой подборки ([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)\.$')
    for row in rows:
        if m:=pattern.match(row.get('description','')):
            row.setdefault('subcategory',m[1])
            row.setdefault('catalogSource','https://github.com/'+m[2])
    return rows

def merge(base, *overlays):
    rows={}
    for layer in (base,*overlays):
        for row in layer:
            key=identity(row['url'])
            if key in rows:
                old=rows[key]
                target=scan_target(old)
                evidence=row.get('linkCheck') or {}
                if target!=old['url'] and evidence.get('sourceUrl') and evidence['sourceUrl']!=target:
                    # Discard scans of an obsolete target, including their metadata.
                    continue
                rows[key]={**old,**{k:v for k,v in row.items() if k!='url' and v is not None}}
            else:
                rows[key]=row.copy()
    return list(rows.values())

def render(rows):
    return 'window.ResourceHubSeed=' + json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('\u2028','\\u2028').replace('\u2029','\\u2029') + ';\n'

def write(path,value):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:
        scratch=f.name
        try:
            f.write(value)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            os.unlink(scratch)
            raise
    try: os.replace(scratch,path)
    finally:
        if os.path.exists(scratch): os.unlink(scratch)

def pretty(rows):
    return json.dumps(rows,ensure_ascii=False,indent=2)+'\n'

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    subs=parser.add_subparsers(dest='command',required=True)
    scan=subs.add_parser('scan',help='Собрать метаданные в отдельный файл; базу не изменяет')
    scan.add_argument('--input',default=ROOT/'data/resources.json',type=Path)
    scan.add_argument('--output',required=True,type=Path)
    scan.add_argument('--resume',action='store_true')
    scan.add_argument('--retry-failed',action='store_true')
    scan.add_argument('--trust-proxy-dns',action='store_true',help='DNS на стороне доверенного egress-прокси, который блокирует обращения к частным адресам')
    scan.add_argument('--source',choices=('all','github','web'),default='all')
    scan.add_argument('--limit',type=int,help='Бюджет одного запуска (не ограничивает размер базы)')
    scan.add_argument('--delay',type=float,default=1)
    scan.add_argument('--attempts',type=int,default=3)
    scan.add_argument('--timeout',type=float,default=10)
    check=subs.add_parser('validate')
    check.add_argument('--input',default=ROOT/'data/resources.json',type=Path)
    check.add_argument('--seed',default=ROOT/'data/resources.js',type=Path)
    pack=subs.add_parser('merge',help='Объединить проверенные карточки и синхронно пересоздать офлайн-базу')
    pack.add_argument('--input',default=ROOT/'data/resources.json',type=Path)
    pack.add_argument('--output',default=ROOT/'data/resources.json',type=Path)
    pack.add_argument('--seed',default=ROOT/'data/resources.js',type=Path)
    pack.add_argument('--classify-legacy',action='store_true')
    pack.add_argument('overlays',type=Path,nargs='*')
    args=parser.parse_args()
    rows=read_rows(args.input)
    if args.command=='validate':
        if len({identity(x['url']) for x in rows})!=len(rows): parser.error('Есть дубликаты')
        if render(rows)!=args.seed.read_text(encoding='utf-8'): parser.error('Офлайн-база не синхронизирована')
        print(f'OK: {len(rows)}')
    elif args.command=='merge':
        if args.output.resolve()==args.seed.resolve(): parser.error('Выберите разные пути для JSON и JS.')
        rows=merge(classify(rows) if args.classify_legacy else rows,*(read_rows(x) for x in args.overlays))
        write(args.output,pretty(rows))
        write(args.seed,render(rows))
        print(f'Всего: {len(rows)}')
    else:
        if args.output.resolve()==args.input.resolve(): parser.error('Вывод сборщика не должен заменять исходную базу.')
        if args.limit is not None and args.limit<1 or args.delay<0.25 or args.attempts<1 or args.timeout<=0:
            parser.error('Недопустимый бюджет, задержка, тайм-аут или число попыток.')
        if args.output.exists() and not args.resume: parser.error('Вывод уже существует, используйте --resume.')
        cached=read_rows(args.output) if args.resume and args.output.exists() else []
        by_key={identity(x['url']):x for x in cached}
        n=0
        if args.trust_proxy_dns and not (getproxies().get('https') and getproxies().get('http')):
            parser.error('Для этого режима настройте доверенные HTTP_PROXY и HTTPS_PROXY.')
        http=Http(args.delay,args.attempts,args.timeout,trust_proxy_dns=args.trust_proxy_dns)
        for row in rows:
            key=identity(row['url'])
            target=scan_target(row)
            if args.source!='all' and bool(repo_for(target))!=(args.source=='github'): continue
            existing=by_key.get(key)
            if target!=row['url'] and existing and (existing.get('linkCheck') or {}).get('sourceUrl')!=target:
                existing=None
            if existing and (not args.retry_failed or existing.get('linkCheck',{}).get('status')=='reachable'): continue
            if args.limit is not None and n>=args.limit: break
            try: meta=collect(row,http)
            except RatePaused:
                if args.source=='github': break
                continue
            by_key[key]={'name':row['name'],'url':row['url'],**meta}
            write(args.output,pretty(list(by_key.values())))
            n+=1
        print(f'Проверено за запуск: {n}; накоплено: {len(by_key)}')

if __name__=='__main__':
    main()
