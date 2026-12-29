#!/usr/bin/env python3
"""Build deterministic discovery files from actual public static HTML and validate them."""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import date, datetime, time, timezone, timedelta
from email.utils import format_datetime
from html import escape, unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit, unquote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
BASE = "https://ai-insighthub.github.io"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
ATOM = "http://www.w3.org/2005/Atom"
CATEGORIES = ("입문·글쓰기", "문서·리서치", "개발", "이미지·영상", "업무·생산성")
DESC = "AI 프롬프트, PDF 문서 요약, AI 검색 검증, 코딩, 이미지와 영상 생성, 회의록, 업무 자동화까지. 목적별로 따라 할 수 있는 실전 AI 사용법을 예시 프롬프트와 공식 출처를 바탕으로 정리했습니다. 원하는 가이드를 검색하고 관련 AI 서비스와 성능 비교 정보를 함께 확인하세요."
JSONLD = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
CARD_GRID = re.compile(r'(<div class="guide-card-grid">).*?(</div><p class="empty" id="guide-empty")', re.S)
KST = timezone(timedelta(hours=9))
GTM_SNIPPET = '<!-- Google Tag Manager -->\n<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-P4MHVR6Z"></script>\n<script>\n  window.dataLayer = window.dataLayer || [];\n  function gtag(){dataLayer.push(arguments);}\n  gtag(\'js\', new Date());\n</script>\n<!-- End Google Tag Manager -->'
ET.register_namespace("", NS)
ET.register_namespace("atom", ATOM)

class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.meta, self.links, self.ids, self.canonicals = {}, [], set(), []
        self.h1, self.title, self.lang = 0, "", ""
        self.in_title = False
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"): self.ids.add(a["id"])
        if tag == "html": self.lang = a.get("lang", "")
        if tag == "h1": self.h1 += 1
        if tag == "title": self.in_title = True
        if tag == "meta" and a.get("name"):
            self.meta[a["name"].lower()] = a.get("content", "")
        if tag == "link" and a.get("rel") == "canonical":
            self.canonicals.append(a.get("href", ""))
        for attr in ("href", "src"):
            if tag in ("a", "img", "link", "script", "source") and a.get(attr):
                self.links.append((tag, attr, a[attr]))
    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
    def handle_data(self, data):
        if self.in_title: self.title += data

def page_url(path):
    rel = path.relative_to(ROOT).as_posix()
    return BASE + "/" + (rel[:-10] if rel.endswith("index.html") else rel)

def jsonld(src):
    result = []
    for m in JSONLD.finditer(src):
        d = json.loads(m.group(2))
        result.extend(d.get("@graph", [d]) if isinstance(d, dict) else d)
    return result

def valid_date(value):
    return date.fromisoformat(value).isoformat()

def article(path, src):
    url = page_url(path)
    nodes = [n for n in jsonld(src) if n.get("@type") in ("Article", "BlogPosting")]
    if len(nodes) != 1: raise ValueError(f"{path}: expected one Article")
    a = nodes[0]
    for key in ("headline", "description", "articleSection", "datePublished", "dateModified", "author", "citation"):
        if not a.get(key): raise ValueError(f"{path}: missing Article {key}")
    if a["articleSection"] not in CATEGORIES: raise ValueError(f"{path}: unrecognized category")
    for d in ("datePublished", "dateModified"): valid_date(a[d])
    if a["dateModified"] < a["datePublished"]: raise ValueError(f"{path}: dateModified precedes publication")
    if not isinstance(a["citation"], list) or any(not isinstance(c,str) or not c.startswith("https://") for c in a["citation"]):
        raise ValueError(f"{path}: invalid citations")
    if not re.search(r'<article\b[^>]*class="[^"]*\bguide-article\b[^"]*"[^>]*>.*?</article>',src,re.S):
        raise ValueError(f"{path}: expected visible guide article")
    return {"url":url, "path":url.removeprefix(BASE), "a":a, "src":src}

CSP_META = """<meta http-equiv="Content-Security-Policy" content="base-uri 'none'; object-src 'none'; form-action 'self'; upgrade-insecure-requests; script-src 'self' https://www.googletagmanager.com https://www.google-analytics.com 'sha256-jYHg7tXSuuVUqjy+JeRT8vyG97+Spkw5IFHdQEBbmrw='; script-src-attr 'none'">"""


def check_policy(src, path):
    import base64, hashlib
    for code in re.findall(r"<script\s*>(.*?)</script\s*>", src, re.S | re.I):
        digest = base64.b64encode(hashlib.sha256(code.encode()).digest()).decode()
        if f"'sha256-{digest}'" not in CSP_META:
            raise ValueError(f"{path}: unexpected inline script, use a local JS file")
    head = re.search(r"<head\b[^>]*>(.*?)</head\s*>", src, re.I | re.S)
    if not head or src.count(CSP_META) != 1 or not re.match(
        r'\s*(?:<meta\s+charset=["\x27]utf-8["\x27]\s*/?>\s*)?' + re.escape(CSP_META),
        head.group(1), re.I
    ):
        raise ValueError(f"{path}: place the baseline CSP immediately after head or charset")


def discover():
    found = {}
    for path in sorted(ROOT.rglob("*.html")):
        if any(part.startswith(".") for part in path.relative_to(ROOT).parts): continue
        src = path.read_text(encoding="utf-8")
        p = Page(src)
        if "noindex" in p.meta.get("robots","").lower(): continue
        check_policy(src, path)
        expected = page_url(path)
        if p.canonicals != [expected]: raise ValueError(f"{path}: canonical must be {expected}")
        if expected in found: raise ValueError(f"Duplicate canonical {expected}")
        found[expected] = (path, src, p)
    return found

def plain_json(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<","\\u003c")

def update_guide_index(guides, old):
    def card(g):
        a = g["a"]; title = escape(a["headline"]); desc = escape(a["description"])
        cat = escape(a["articleSection"]); href = escape(g["path"])
        search = escape(" ".join([a["headline"], str(a.get("keywords","")), a["articleSection"], a["description"]]), quote=True)
        d=a["datePublished"]; shown=d.replace("-",".")
        return (f'<article class="guide-card" data-guide-category="{cat}" data-guide-search="{search}">'
                f'<div class="guide-card-top"><span class="guide-topic">{cat}</span><time datetime="{d}">{shown}</time></div>'
                f'<h3><a href="{href}">{title}</a></h3><p>{desc}</p>'
                f'<a class="guide-card-link" href="{href}" aria-label="{title} 읽기">가이드 읽기 <span aria-hidden="true">→</span></a></article>')
    old = re.sub(r"\d+개 실전 AI 사용법", "실전 AI 사용법", old)
    old = re.sub(r'(id="guide-count" role="status">)\d+개 가이드', lambda m:m[1]+f"{len(guides)}개 가이드", old)
    old,n=CARD_GRID.subn(lambda m:m[1]+"".join(map(card,guides))+m[2],old)
    if n!=1: raise ValueError("Guide index grid missing or ambiguous")
    def schema(m):
        data=json.loads(m[2])
        for node in data["@graph"]:
            if node.get("@type")=="CollectionPage": node["description"]=DESC
            if node.get("@type")=="ItemList":
                node["numberOfItems"]=len(guides)
                node["itemListElement"]=[{"@type":"ListItem","position":i+1,"name":g["a"]["headline"],"url":g["url"]} for i,g in enumerate(guides)]
        return m[1]+plain_json(data)+m[3]
    return JSONLD.sub(schema,old)

class FeedBody(HTMLParser):
    """Keep the complete visible editorial text, with links and noninteractive markup."""
    allowed = {"p","h1","h2","h3","h4","ul","ol","li","strong","b","em","i","pre","code","table","thead","tbody","tr","th","td","a","blockquote","br","figure","figcaption","img"}
    ignored = {"nav","button","script","style"}
    def __init__(self, source, url):
        super().__init__(convert_charrefs=True)
        self.chunks=[]; self.skip=[]; self.url=url
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        if self.skip:
            if tag in self.ignored: self.skip.append(tag)
            return
        if tag in self.ignored: self.skip.append(tag);return
        a=dict(attrs)
        if tag=="summary": self.chunks.append("<p><strong>");return
        if tag not in self.allowed: return
        attr=""
        if tag=="a" and a.get("href"):
            href=urljoin(self.url,a["href"])
            if urlsplit(href).scheme in ("http","https"): attr=f' href="{escape(href)}"'
        if tag=="img" and a.get("src"):
            href=urljoin(self.url,a["src"])
            if urlsplit(href).scheme not in ("http","https"): return
            attr=f' src="{escape(href)}" alt="{escape(a.get("alt",""))}"'
        self.chunks.append(f"<{tag}{attr}>")
    def handle_endtag(self, tag):
        if self.skip:
            if tag==self.skip[-1]: self.skip.pop()
            return
        if tag=="summary": self.chunks.append("</strong></p>");return
        if tag in self.allowed and tag not in ("br","img"): self.chunks.append(f"</{tag}>")
    def handle_data(self, data):
        if not self.skip: self.chunks.append(escape(data, quote=False))

def xml_bytes(root):
    ET.indent(root, space="  ")
    return '<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding="unicode")+"\n"

def feed_xml(guides):
    rss=ET.Element("rss",{"version":"2.0"})
    channel=ET.SubElement(rss,"channel")
    for key,value in [("title","AI InsightHub 활용 가이드"),("link",BASE+"/guides/"),("description",DESC),("language","ko")]:
        ET.SubElement(channel,key).text=value
    ET.SubElement(channel,f"{{{ATOM}}}link",{"href":BASE+"/guides/feed.xml","rel":"self","type":"application/rss+xml"})
    for g in guides[:50]:
        a=g["a"]; it=ET.SubElement(channel,"item")
        for key,val in [("title",a["headline"]),("link",g["url"]),("category",a["articleSection"])]:
            ET.SubElement(it,key).text=val
        ET.SubElement(it,"guid",{"isPermaLink":"true"}).text=g["url"]
        ET.SubElement(it,"pubDate").text=format_datetime(datetime.combine(date.fromisoformat(a["datePublished"]), time.min, tzinfo=KST))
        body=re.search(r'<article\b[^>]*class="[^"]*\bguide-article\b[^"]*"[^>]*>(.*?)</article>',g["src"],re.S)[1]
        intro=re.search(r'<section class="category-hero guide-hero">.*?<h1>.*?</h1>\s*(<p>.*?</p>)',g["src"],re.S)
        text=(intro[1] if intro else "<p>"+escape(a["description"])+"</p>")+body
        ET.SubElement(it,"description").text="".join(FeedBody(text,g["url"]).chunks)
    return xml_bytes(rss)

def sitemap_xml(pages, guides):
    path=ROOT/"sitemap.xml"; old={}
    if path.exists():
        for u in ET.parse(path).getroot().findall(f"{{{NS}}}url"):
            loc=u.findtext(f"{{{NS}}}loc"); last=u.findtext(f"{{{NS}}}lastmod")
            if loc and last: old[loc]=valid_date(last)
    guide_dates={g["url"]:g["a"]["dateModified"] for g in guides}
    sm=ET.Element(f"{{{NS}}}urlset")
    for url,(_,src,_) in pages.items():
        last=guide_dates.get(url)
        if not last:
            for n in jsonld(src):
                if n.get("@type") in ("WebPage","CollectionPage","Article","BlogPosting") and n.get("dateModified"):
                    last=valid_date(n["dateModified"]); break
        if url==BASE+"/guides/" and guides:
            last=max([g["a"]["dateModified"] for g in guides]+([old[url]] if url in old else []))
        last=last or old.get(url)
        u=ET.SubElement(sm,f"{{{NS}}}url")
        ET.SubElement(u,f"{{{NS}}}loc").text=url
        if last: ET.SubElement(u,f"{{{NS}}}lastmod").text=last
    return xml_bytes(sm)

def generated(pages):
    guides=[article(p,src) for url,(p,src,_) in pages.items() if re.fullmatch(re.escape(BASE)+r"/guides/[a-z0-9-]+/",url)]
    # Preserve the existing editorial order for entries on the same publication date.
    index=ROOT/"guides/index.html"; src=index.read_text(encoding="utf-8")
    order={}
    for n in jsonld(src):
        if n.get("@type")=="ItemList":
            order={v["url"]:v["position"] for v in n.get("itemListElement",[])}
    guides.sort(key=lambda g:(-date.fromisoformat(g["a"]["datePublished"]).toordinal(),order.get(g["url"],999999),g["url"]))
    return {index:update_guide_index(guides,src), ROOT/"guides/feed.xml":feed_xml(guides), ROOT/"sitemap-pages.xml":sitemap_xml(pages,guides), ROOT/"sitemap.xml":sitemap_xml(pages,guides)},guides

def validate(pages, files, guides, manifest):
    errors=[]; titles=Counter(); descriptions=Counter(); inbound=Counter()
    known_files=set(manifest or [])|{p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()}
    for url,(path,src,p) in pages.items():
        if src.count(GTM_SNIPPET) != 1 or src.count("GTM-P4MHVR6Z") != 1:
            errors.append(f"{url}: missing or duplicate GTM container")
        if url.startswith(BASE+"/deals/"):
            for key in ("og:title","og:description","og:image","og:url","twitter:card"):
                if src.count('"'+key+'"') != 1:
                    errors.append(f"{url}: missing or repeated {key}")
            if not any(n.get("@type")=="BreadcrumbList" for n in jsonld(src)):
                errors.append(f"{url}: missing breadcrumb")
        if p.h1!=1: errors.append(f"{url}: H1 count {p.h1}")
        if p.lang!="ko": errors.append(f"{url}: missing Korean language")
        if not p.title.strip() or not p.meta.get("description"): errors.append(f"{url}: missing title/description")
        titles[p.title]+=1; descriptions[p.meta.get("description","")]+=1
        try:
            if not jsonld(src): errors.append(f"{url}: missing JSON-LD")
        except (ValueError, TypeError) as e: errors.append(f"{url}: JSON-LD {e}")
        for tag,attr,link in p.links:
            absolute=urljoin(url,link)
            u=urlsplit(absolute)
            if u.netloc!=urlsplit(BASE).netloc or u.scheme not in ("http","https"): continue
            target=BASE+u.path
            if target in pages:
                if tag=="a" and target!=url: inbound[target]+=1
                if u.fragment and unquote(u.fragment) not in pages[target][2].ids: errors.append(f"{url}: missing anchor {link}")
                continue
            file=unquote(u.path.lstrip("/"))
            file=file+"index.html" if not file or file.endswith("/") else file
            if file not in known_files: errors.append(f"{url}: missing local target {link}")
    for label,counter in (("title",titles),("description",descriptions)):
        errors.extend(f"duplicate {label}: {value}" for value,n in counter.items() if n>1)
    errors.extend(f"orphan page: {url}" for url in pages if url!=BASE+"/" and not inbound[url])
    robots=(ROOT/"robots.txt").read_text()
    if "Sitemap: "+BASE+"/sitemap.xml" not in robots or re.search(r"(?im)^\s*Disallow:\s*/\s*$",robots):
        errors.append("robots.txt fails discovery checks")
    if len(files[ROOT/"guides/feed.xml"].encode())>=10_000_000: errors.append("RSS exceeds Naver size limit")
    return errors

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true",help="regenerate the guide index, RSS and sitemap")
    parser.add_argument("--manifest",type=Path,help=argparse.SUPPRESS)
    args=parser.parse_args()
    pages=discover()
    files,guides=generated(pages)
    if args.write:
        for path,content in files.items():
            if not path.exists() or path.read_text(encoding="utf-8")!=content:
                path.write_text(content,encoding="utf-8"); print("Updated",path.relative_to(ROOT))
        pages=discover()
    else:
        out=[str(p.relative_to(ROOT)) for p,c in files.items() if not p.exists() or p.read_text(encoding="utf-8")!=c]
        if out: print("Generated files are stale; run seo.py --write:",", ".join(out),file=sys.stderr); return 1
    errors=validate(pages,files,guides,json.loads(args.manifest.read_text()) if args.manifest else None)
    for e in errors: print(e,file=sys.stderr)
    if errors: return 1
    print(f"PASS: {len(pages)} indexable canonical pages, {len(guides)} guides, {min(50,len(guides))} full-text RSS items")
    return 0

if __name__=="__main__": sys.exit(main())
