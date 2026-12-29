#!/usr/bin/env python3
"""Prepare an approved editorial JSON draft as static HTML; never call an AI service."""
import argparse
from datetime import datetime
from html import escape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit
from seo import ROOT, BASE, CATEGORIES, KST, valid_date, plain_json, GTM_SNIPPET

def require(value,label):
    if not isinstance(value,str) or not value.strip() or "[작성" in value:
        raise ValueError(f"Missing or placeholder {label}")
    return value.strip()

def strings(values,label,minimum):
    if not isinstance(values,list) or len(values)<minimum: raise ValueError(f"{label} requires at least {minimum} items")
    return [require(v,label) for v in values]

def pair_list(values,label,keys,minimum):
    if not isinstance(values,list) or len(values)<minimum: raise ValueError(f"{label} requires at least {minimum} items")
    return [{k:require(item.get(k),f"{label}.{k}") for k in keys} for item in values]

def e(v): return escape(v,quote=True)

def render(d):
    if d.get("approved") is not True: raise ValueError("Draft needs editorial approval (approved: true)")
    slug=require(d.get("slug"),"slug")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or len(slug)>80: raise ValueError("Invalid slug")
    title=require(d.get("title"),"title"); desc=require(d.get("description"),"description")
    category=require(d.get("category"),"category")
    if category not in CATEGORIES: raise ValueError("Invalid category")
    intro=require(d.get("intro"),"intro")
    keywords=strings(d.get("keywords"),"keywords",1)
    summary=strings(d.get("summary"),"summary",2)
    conclusion=require(d.get("conclusion"),"conclusion")
    secs=d.get("sections")
    if not isinstance(secs,list) or len(secs)<3: raise ValueError("At least three substantive sections required")
    sections=[]
    for s in secs:
        sections.append((require(s.get("heading"),"section heading"),strings(s.get("paragraphs"),"section paragraphs",1)))
    faq=pair_list(d.get("faq"),"faq",("question","answer"),3)
    sources=pair_list(d.get("sources"),"sources",("label","url"),2)
    for source in sources:
        u=urlsplit(source["url"])
        if u.scheme!="https" or not u.hostname or u.username or u.password: raise ValueError("Source must be public HTTPS URL")
    if len({x["url"] for x in sources}) != len(sources): raise ValueError("Duplicate sources")
    checked=valid_date(require(d.get("verified_date"),"verified_date")); today=datetime.now(KST).date().isoformat()
    if checked>today: raise ValueError("Verification date is in the future")
    pub=today
    related=pair_list(d.get("related"),"related",("label","path"),1)
    for x in related:
        if not re.fullmatch(r"/(?:[a-z0-9-]+/)*",x["path"]) or not (ROOT/x["path"].lstrip("/")/"index.html").exists():
            raise ValueError(f"Invalid related path {x['path']}")
    prompts=pair_list(d.get("prompts",[]),"prompts",("label","text"),0)
    url=BASE+"/guides/"+slug+"/"; pdir=ROOT/"guides"/slug
    if pdir.exists(): raise ValueError("Refusing to overwrite existing guide")
    brand={"@type":"Organization","name":"AI InsightHub","url":BASE+"/"}
    graph={"@context":"https://schema.org","@graph":[
      {"@type":"WebPage","@id":url+"#webpage","url":url,"name":title,"description":desc,"inLanguage":"ko-KR","isPartOf":{"@id":BASE+"/#website"},"breadcrumb":{"@id":url+"#breadcrumb"},"mainEntity":{"@id":url+"#article"}},
      {"@type":"BreadcrumbList","@id":url+"#breadcrumb","itemListElement":[{"@type":"ListItem","position":1,"name":"홈","item":BASE+"/"},{"@type":"ListItem","position":2,"name":"AI 활용 가이드","item":BASE+"/guides/"},{"@type":"ListItem","position":3,"name":title,"item":url}]},
      {"@type":"Article","@id":url+"#article","headline":title,"description":desc,"datePublished":pub,"dateModified":pub,"author":brand,"publisher":brand,"inLanguage":"ko-KR","mainEntityOfPage":{"@id":url+"#webpage"},"articleSection":category,"citation":[s["url"] for s in sources],"keywords":", ".join(keywords)}]}
    fulltitle=title+" | AI InsightHub"; image=BASE+"/images/og-ai-insighthub.png"
    head=f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="base-uri 'none'; object-src 'none'; form-action 'self'; upgrade-insecure-requests">
{GTM_SNIPPET}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(fulltitle)}</title><meta name="description" content="{e(desc)}"><meta name="robots" content="index, follow, max-image-preview:large"><link rel="canonical" href="{url}"><meta name="theme-color" content="#10244a">
<link rel="icon" type="image/png" sizes="64x64" href="/favicon.png"><link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="article"><meta property="og:locale" content="ko_KR"><meta property="og:site_name" content="AI InsightHub"><meta property="og:title" content="{e(fulltitle)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{url}"><meta property="og:image" content="{image}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(fulltitle)}"><meta name="twitter:description" content="{e(desc)}"><meta name="twitter:image" content="{image}"><link rel="alternate" type="application/rss+xml" title="AI InsightHub 활용 가이드 RSS" href="/guides/feed.xml"><link rel="stylesheet" href="/assets/css/insighthub.css"><script type="application/ld+json">{plain_json(graph)}</script><script src="/assets/js/guides.js" defer></script></head>'''
    shell=(ROOT/"guides/ai-pdf-summary/index.html").read_text(encoding="utf-8")
    header=shell.split("</head>",1)[1].split('<main id="main">',1)[0]
    footer=shell.split("</main>",1)[1]
    hero=f'<main id="main"><section class="category-hero guide-hero"><div class="category-hero-inner"><nav class="breadcrumb" aria-label="현재 페이지 위치"><a href="/">홈</a><span aria-hidden="true">›</span><a href="/guides/">AI 활용 가이드</a><span aria-hidden="true">›</span><span aria-current="page">{e(category)}</span></nav><h1>{e(title)}</h1><p>{e(intro)}</p><div class="page-meta"><span>작성: AI InsightHub</span><span>발행일 <time datetime="{pub}">{pub.replace("-",".")}</time></span><span>정보 확인일 <time datetime="{checked}">{checked.replace("-",".")}</time></span></div></div></section>'
    toc=[(f"section-{i+1}",h) for i,(h,_) in enumerate(sections)]
    if prompts: toc.append(("prompts","실전 프롬프트"))
    toc += [("faq","자주 묻는 질문"),("conclusion","정리 및 다음 단계"),("sources","공식 출처")]
    links="".join(f'<a href="#{id}">{e(h)}</a>' for id,h in toc)
    body='<div class="category-layout guide-layout"><article class="category-main guide-article" aria-label="'+e(title)+'"><section class="panel answer-panel guide-summary"><h2>핵심 요약</h2><ul>'+''.join(f'<li>{e(x)}</li>' for x in summary)+'</ul></section><nav class="panel guide-mobile-toc" aria-label="본문 목차"><h2>목차</h2><ol>'+''.join(f'<li><a href="#{id}">{e(h)}</a></li>' for id,h in toc)+'</ol></nav>'
    for i,(h,paragraphs) in enumerate(sections,1):
        body+=f'<section class="panel guide-content-section" id="section-{i}"><h2>{e(h)}</h2>'+''.join(f'<p>{e(p)}</p>' for p in paragraphs)+'</section>'
    if prompts:
        body+='<section class="panel guide-content-section" id="prompts"><h2>실전 프롬프트</h2><div class="prompt-examples">'
        for i,p in enumerate(prompts,1):
            body+=f'<div class="prompt-box"><div class="prompt-heading"><h3>{e(p["label"])}</h3><button type="button" class="copy-prompt" data-copy="prompt-{i}" hidden>복사</button></div><pre id="prompt-{i}">{e(p["text"])}</pre><span class="copy-status" role="status"></span></div>'
        body+='</div></section>'
    body+='<section class="panel faq" id="faq"><h2>자주 묻는 질문</h2>'+''.join(f'<details><summary>{e(f["question"])}</summary><p>{e(f["answer"])}</p></details>' for f in faq)+'</section>'
    body+='<section class="panel guide-content-section" id="conclusion"><h2>정리 및 다음 단계</h2><p>'+e(conclusion)+'</p><h3>관련 AI 도구·가이드</h3><div class="related-grid guide-related">'+''.join(f'<a class="related-link" href="{e(x["path"])}"><strong>{e(x["label"])}</strong><span>자세히 보기 →</span></a>' for x in related)+'</div></section>'
    body+='<section class="panel source-panel" id="sources"><h2>공식 출처 및 확인일</h2><ul class="guide-sources">'+''.join(f'<li><a href="{e(x["url"])}" target="_blank" rel="noopener noreferrer">{e(x["label"])} ↗</a></li>' for x in sources)+f'</ul><p class="note">정보 확인일 <time datetime="{checked}">{checked.replace("-",".")}</time> · <a href="https://github.com/AI-InsightHub/AI-InsightHub.github.io/issues">오류 제보</a></p></section></article>'
    body+='<aside class="category-sidebar guide-sidebar"><div class="sidebar-panel"><h2>이 글의 목차</h2><nav aria-label="본문 목차">'+links+'</nav><a class="sidebar-all" href="/guides/">전체 AI 활용 가이드 →</a></div></aside></div></main>'
    return pdir, head+header+hero+body+footer

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("slug"); args=p.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*",args.slug) or len(args.slug)>80: p.error("Invalid slug")
    draft=ROOT/".github/guide-drafts"/(args.slug+".json")
    d=json.loads(draft.read_text(encoding="utf-8"))
    if d.get("slug")!=args.slug: p.error("Draft filename and slug differ")
    target,content=render(d)
    target.mkdir()
    (target/"index.html").write_text(content,encoding="utf-8")
    print("Prepared",target.relative_to(ROOT))
if __name__=="__main__": main()
