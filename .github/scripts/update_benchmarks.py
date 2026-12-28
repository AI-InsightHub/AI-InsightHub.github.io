#!/usr/bin/env python3
"""Fetch CC BY 4.0 Epoch ECI model scores and regenerate all benchmark views.
Supplemental prices/speeds are only accepted from separately verified sources.
Run from any directory; use --csv for offline testing, --check-only to monitor.
"""
import argparse, csv, hashlib, html, io, json, math, re
from datetime import datetime, date
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[2]
SOURCE='https://epoch.ai/eci'
CSV_URL='https://epoch.ai/data/eci_scores.csv'
METHOD='https://epoch.ai/data/eci-documentation'
LICENSE='https://creativecommons.org/licenses/by/4.0/'
SUPPLEMENT=ROOT/'assets/data/benchmark-metrics.json'
SNAPSHOT=ROOT/'assets/data/benchmark-snapshot.json'
PATHS=['index.html','ai-ranking/index.html','ai-model-compare/index.html']

def esc(x): return html.escape(str(x),quote=True)
def js(x): return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
def number(v):
    val=float(v)
    if not math.isfinite(val): raise ValueError('Non-finite number')
    return val

def numeric(v): return '미확인' if v is None else f'{v:.2f}'.rstrip('0').rstrip('.')
def money(v): return '미확인' if v is None else '$'+f'{v:.2f}'
def dt(s): return s.replace('-','.')
def pretty_date(s): return f'{s[:4]}년 {int(s[5:7])}월 {int(s[8:10])}일'
def valid_url(s): return isinstance(s,str) and s.startswith('https://')

def fetch(path):
    if path: return Path(path).read_bytes()
    req=Request(CSV_URL,headers={'User-Agent':'AI-InsightHub benchmark updater (public CC BY data)'})
    with urlopen(req,timeout=45) as r:
        if r.status!=200: raise ValueError(f'HTTP {r.status}')
        data=r.read(3_000_001)
    if len(data)>3_000_000: raise ValueError('CSV exceeds limit')
    return data

def models_from(raw,metrics):
    rd=csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))
    required={'Model','Display name','eci','eci_ci_low','eci_ci_high','date','Organization','Model accessibility'}
    if not required.issubset(rd.fieldnames or []): raise ValueError('Unexpected ECI CSV columns')
    out=[]; ids=set()
    for row in rd:
        name=row['Model'].strip(); display=row['Display name'].strip(); score=number(row['eci']); release=date.fromisoformat(row['date']).isoformat()
        if not name or not display or not 0<score<1000 or name in ids: raise ValueError(f'Invalid or duplicate model: {name}')
        ids.add(name); provider=row['Organization'].strip() or '미확인'
        lo=number(row['eci_ci_low']) if row['eci_ci_low'] else None; hi=number(row['eci_ci_high']) if row['eci_ci_high'] else None
        if (lo is None)!=(hi is None) or (lo is not None and not lo<=score<=hi): raise ValueError(f'Invalid interval: {name}')
        extra=metrics.get(name,{})
        price=extra.get('price'); speed=extra.get('speed')
        for item,keys in [(price,('input','output')),(speed,('tokens_per_second',))]:
            if item is not None:
                if not valid_url(item.get('url')) or not item.get('conditions') or not item.get('verified_on'): raise ValueError(f'Missing evidence: {name}')
                date.fromisoformat(item['verified_on'])
                for key in keys:
                    if number(item[key])<0: raise ValueError(f'Invalid metric: {name}')
        if price and price.get('unit')!='USD/1M text tokens': raise ValueError(f'Incompatible price units: {name}')
        if speed and (speed.get('unit')!='output tokens/s' or not speed.get('license') or speed.get('license') not in ['CC BY 4.0','CC0','public domain','own measurement']): raise ValueError(f'Unlicensed or incompatible speed: {name}')
        service={'OpenAI':'/tools/chatgpt/','Anthropic':'/tools/claude/','Google DeepMind':'/tools/gemini/'}.get(provider)
        out.append(dict(id=name,name=display,provider=provider,score=score,low=lo,high=hi,release=release,access=row['Model accessibility'],price=price,speed=speed,service=service))
    if len(out)<50: raise ValueError('Suspiciously small source; preserve current snapshot')
    out.sort(key=lambda m:(-m['score'],m['name']))
    last=None; rank=0
    for i,m in enumerate(out,1):
        if m['score']!=last: rank=i
        m['rank']=rank;last=m['score']
    return out

def replace_one(s,pattern,repl):
    out,n=re.subn(pattern,lambda _:repl,s,count=1,flags=re.S)
    if n!=1: raise ValueError('Missing template section: '+pattern[:80])
    return out

def meta(s,title,desc,modified,citations=False):
    s=replace_one(s,r'<title>.*?</title>','<title>'+esc(title)+'</title>')
    for a in ['name="description"','property="og:description"','name="twitter:description"']:
        s=replace_one(s,r'<meta '+a+r' content="[^"]*"\s*/?>','<meta '+a+' content="'+esc(desc)+'">')
    for a in ['property="og:title"','name="twitter:title"']:
        s=replace_one(s,r'<meta '+a+r' content="[^"]*"\s*/?>','<meta '+a+' content="'+esc(title)+'">')
    pat=r'<script type="application/ld\+json">(.*?)</script>'
    d=json.loads(re.search(pat,s,re.S)[1])
    for n in d['@graph']:
        if n['@type'] in ('WebSite','WebPage'):
            n['description']=desc
            if n['@type']=='WebPage':
                n['dateModified']=modified
                if citations:n['name']=title;n['citation']=[SOURCE,METHOD,CSV_URL]
    return replace_one(s,pat,'<script type="application/ld+json">'+js(d)+'</script>')

def credit(day,n):
    return f'<p class="note benchmark-credit">성능 출처: <a href="{SOURCE}">Epoch AI, Epoch Capabilities Index (ECI)</a> · <a href="{CSV_URL}">원본 CSV</a> · <a href="{LICENSE}">CC BY 4.0</a> · 데이터 확인일 <time datetime="{day}">{dt(day)}</time>. {n}개 모델의 공개 점수를 내림차순으로 정렬했습니다. 자체 실측이나 전체 AI 서비스의 순위가 아닙니다.</p>'

def hero(title,sub,path,day):
    return f'<section class="category-hero"><div class="category-hero-inner"><nav class="breadcrumb" aria-label="현재 페이지 위치"><a href="/">홈</a><span aria-hidden="true">›</span><span aria-current="page">{title}</span></nav><h1>{title}</h1><p>{sub}</p><div class="page-meta"><span>Epoch Capabilities Index (ECI)</span><span>확인일 <time datetime="{day}">{dt(day)}</time></span></div></div></section>'

def links(m, ranking_display=False):
    s=f'<a href="{SOURCE}">성능 원문 ↗</a>'
    if m['price']:s+=f'<br><a href="{esc(m["price"]["url"])}">가격 원문 ↗</a>'
    if m['speed']:s+=f'<br><a href="{esc(m["speed"]["url"])}">속도 원문 ↗</a>'
    if m['service']:s+=f'<br><a href="{m["service"]}">서비스 안내 →</a>'
    return s.replace(' ↗</a>', '</a>').replace(' →</a>', '</a>') if ranking_display else s

def metric_value(m,key,ranking_display=False):
    if key=='score':return numeric(m['score'])
    if key=='interval':return '미공개' if m['low'] is None else numeric(m['low'])+'–'+numeric(m['high'])
    if key in ('input','output'):
        p=m['price'];return '미확인' if not p else money(p[key])+('<br><small>'+esc(p['conditions'])+'</small>' if ranking_display else '<small>'+esc(p['conditions'])+' · '+esc(p['verified_on'])+'</small>')
    if key=='speed':
        sp=m['speed'];return '미확인' if not sp else numeric(sp['tokens_per_second'])+'<small>'+esc(sp['conditions'])+' · '+esc(sp['verified_on'])+'</small>'
    return esc(m[key])

METRICS=[('ECI 성능 점수','score'),('ECI 추정 구간','interval'),('입력 가격 (USD/100만 토큰)','input'),('출력 가격 (USD/100만 토큰)','output'),('출력 속도 (토큰/초)','speed'),('모델 공개일','release'),('접근 방식 (출처 기준)','access')]

def ranking(ms,day):
    n=len(ms); top=ms[0]; providers=sorted(set(m['provider'] for m in ms))
    opts=''.join(f'<option>{esc(p)}</option>' for p in providers)
    rows=[]
    for m in ms:
        p=m['price'] or {}; sp=m['speed'] or {}
        rows.append(f'<tr data-model="{esc(m["id"])}" data-provider="{esc(m["provider"])}" data-name="{esc(m["name"]+" "+m["provider"])}" data-score="{m["score"]}" data-input="{p.get("input","")}" data-output="{p.get("output","")}" data-speed="{sp.get("tokens_per_second","")}"><td class="rank-number">{m["rank"]}</td><th scope="row"><strong>{esc(m["name"])} {esc(m["provider"])}</strong><small><strong>{esc(m["access"])} · {m["release"]}</strong></small></th><td class="metric-num">{metric_value(m,"score")}</td><td class="metric-num">{metric_value(m,"input",ranking_display=True)}</td><td class="metric-num">{metric_value(m,"output",ranking_display=True)}</td><td class="metric-num">{metric_value(m,"speed")}</td><td>{links(m, ranking_display=True)}</td></tr>')
    price_count=sum(bool(m['price']) for m in ms); speed_count=sum(bool(m['speed']) for m in ms)
    return hero('AI 성능 순위 · 모델 벤치마크','공개 ECI 성능 점수와 출처를 확인한 API 가격·출력 속도를 비교합니다.','ai-ranking',day)+f'''<div class="content benchmark-page"><section><div class="section-head"><div><h2>{day[:4]}년 {int(day[5:7])}월 AI 모델 성능</h2><p>공개 데이터 기준 매주 월요일 갱신</p></div><a class="benchmark-action" href="/ai-model-compare/">모델 직접 비교 →</a></div><div class="benchmark-summary"><article><span>ECI 점수 선두</span><strong>{esc(top['name'])}</strong><small>{esc(top['provider'])} · {esc(top['access'])}</small><b>{numeric(top['score'])} <small>ECI</small></b><a href="{SOURCE}">원문 확인 ↗</a></article><article><span>성능 데이터</span><strong>{n}개 모델</strong><small>Epoch AI 공개 CSV</small></article><article><span>가격·속도 확인</span><strong>가격 {price_count}개 · 속도 {speed_count}개</strong><small>미확인 값은 표시하지 않습니다.</small></article></div>{credit(day,n)}</section>
<section class="panel" id="leaderboard"><div class="section-head"><div><h2>AI 언어 모델 비교표</h2><p>ECI 점수가 높은 순서이며 동점은 공동 순위입니다. 제한 접근 모델도 포함됩니다.</p></div></div><div class="benchmark-controls" id="rank-controls" hidden><label>모델 검색<input id="rank-search" type="search" placeholder="모델명 또는 개발사"></label><label>개발사<select id="rank-provider"><option value="">전체</option>{opts}</select></label><label>정렬 기준<select id="rank-sort"><option value="score">성능 높은 순</option><option value="input">입력 가격 낮은 순</option><option value="output">출력 가격 낮은 순</option><option value="speed">출력 속도 높은 순</option></select></label><button id="rank-reset" type="button">초기화</button></div><p id="rank-count" class="benchmark-status" role="status">{n}개 모델</p><div class="table-wrap benchmark-table" tabindex="0" role="region" aria-label="AI 모델 벤치마크 비교표"><table><caption>Epoch ECI · {dt(day)} 확인 · API 가격은 USD/100만 텍스트 토큰</caption><thead><tr><th scope="col">성능 순위</th><th scope="col">AI 모델</th><th scope="col">ECI</th><th scope="col">입력 가격</th><th scope="col">출력 가격</th><th scope="col">출력 속도<small>토큰/초</small></th><th scope="col">출처</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div><p id="rank-empty" hidden>일치하는 모델이 없습니다.</p><p class="note">가격은 캐시·배치 할인 전 기본 텍스트 API 요금의 공개 확인값입니다. 조건이 다른 값은 직접 비교에 주의하세요. 측정 근거와 이용 허가가 확실한 속도 데이터가 없으면 미확인으로 표시합니다.</p></section>
<section class="panel" id="methodology"><h2>AI 성능 평가 기준과 한계</h2><div class="guides-grid benchmark-defs"><article><h3>Epoch Capabilities Index</h3><p>여러 AI 평가 결과와 과제 난이도를 결합한 상대적 능력 지표입니다. 100점 만점이나 정답률이 아닙니다. 추정 구간이 겹치는 모델의 작은 점수 차이는 확정적인 우열로 볼 수 없습니다.</p></article><article><h3>가격</h3><p>공식 API의 입력 및 출력 텍스트 단가를 각각 표시합니다. 월 구독료 또는 실제 작업당 총비용과 다릅니다.</p></article><article><h3>속도</h3><p>조건과 출처가 명시된 출력 토큰/초를 사용합니다. 서로 다른 테스트 환경의 속도는 직접 비교하기 어렵습니다.</p></article></div><p class="note">한국어 글쓰기, 이미지, 영상 등 개별 작업의 품질은 따로 평가해야 합니다. <a href="{METHOD}">Epoch AI 평가 방법론 ↗</a></p></section>
<section class="faq panel"><h2>자주 묻는 질문</h2><details><summary>AI 성능 1위는 무엇인가요?</summary><p>{pretty_date(day)} 확인한 Epoch ECI 기준 {esc(top['name'])} ({numeric(top['score'])}점)가 가장 높습니다. 사용 가능 여부와 추정 구간을 함께 보세요.</p></details><details><summary>AI 모델 가격은 월 구독료인가요?</summary><p>아닙니다. 확인 가능한 API 텍스트 입력·출력 토큰 단가입니다.</p></details><details><summary>순위는 언제 갱신되나요?</summary><p>매일 데이터 변화를 점검하고 매주 월요일 오전 8시 한국시간을 기준으로 갱신합니다. 출처 오류나 값 변경이 없으면 기존 검증 자료를 유지합니다.</p></details></section>
<section class="panel"><h2>출처와 업데이트 정책</h2><ul class="source-list"><li><a href="{SOURCE}">Epoch AI · ECI 리더보드</a></li><li><a href="{METHOD}">평가 방법론</a></li><li><a href="{CSV_URL}">공개 CSV</a></li><li><a href="{LICENSE}">CC BY 4.0 라이선스</a></li></ul><p class="note">출처 표기 후 재사용 가능한 Epoch AI의 ECI 결과만 성능 순위에 반영합니다. 공식 API 가격과 이용 허가가 확인된 속도는 별도 자료로 표시합니다.</p></section>{guides()}</div>'''

def guides():return '<section class="panel guide-related-panel" id="practical-guides"><h2>실전 AI 활용 가이드</h2><div class="section-jump"><a href="/guides/ai-research-verification/">AI 검색 활용법 →</a><a href="/guides/ai-coding-workflow/">AI 코딩 활용법 →</a><a href="/guides/">전체 활용 가이드 →</a></div></section>'

def compare(ms,day):
    # Default to top accessible API models from three different developers, when possible.
    defaults=[]; seen=set()
    for m in ms:
        if m['access']=='API access' and m['provider'] not in seen:
            defaults.append(m);seen.add(m['provider'])
            if len(defaults)==3:break
    if len(defaults)<3: defaults=ms[:3]
    selects=''.join(f'<label>모델 {i+1}<select id="compare-{i+1}" data-default="{esc(m["id"])}"><option selected value="{esc(m["id"])}">{esc(m["name"])}</option></select></label>' for i,m in enumerate(defaults))
    header=''.join(f'<th scope="col">{esc(m["name"])}<small>{esc(m["provider"])}</small></th>' for m in defaults)
    rows=''.join(f'<tr><th scope="row">{label}</th>'+''.join(f'<td>{metric_value(m,key)}</td>' for m in defaults)+'</tr>' for label,key in METRICS)
    rows+='<tr><th scope="row">출처 및 관련 서비스</th>'+''.join(f'<td>{links(m)}</td>' for m in defaults)+'</tr>'
    return hero('AI 모델 성능 비교','같은 ECI 지표에서 최대 3개 모델을 선택해 성능·API 가격·출력 속도를 비교하세요.','ai-model-compare',day)+f'''<div class="content benchmark-page"><section class="panel" id="model-comparison"><div class="section-head"><div><h2>모델 나란히 비교</h2><p>{len(ms)}개 모델 중 최대 3개 선택</p></div></div><div class="compare-controls" id="compare-controls" hidden>{selects}<button id="compare-reset" type="button">초기화</button></div><p id="compare-status" class="benchmark-status" role="status">3개 모델 비교</p><div class="table-wrap benchmark-compare" tabindex="0" role="region" aria-label="선택한 AI 모델 성능 비교표"><table id="model-comparison-table"><caption>Epoch ECI · {dt(day)} 확인</caption><thead><tr><th scope="col">비교 기준</th>{header}</tr></thead><tbody>{rows}</tbody></table></div>{credit(day,len(ms))}<p class="note">가격은 API의 기본 텍스트 단가입니다. 미확인 수치는 추정하지 않습니다. ECI 추정 구간이 겹치거나 평가 환경이 다르면 작은 차이로 우열을 단정하지 마세요.</p><a class="benchmark-action secondary" href="/ai-ranking/">전체 AI 모델 순위 →</a></section>
<section class="panel"><h2>비교 결과를 사용하는 방법</h2><div class="guides-grid benchmark-defs"><article><h3>성능</h3><p>ECI 점수와 추정 구간을 보고 후보를 고른 뒤 실제 작업으로 검증하세요.</p></article><article><h3>API 가격·속도</h3><p>단가, 속도 측정 조건과 확인일을 확인하세요. 서로 다른 환경의 속도는 비교할 수 없습니다.</p></article><article><h3>서비스 선택</h3><p>모델과 챗봇 앱은 다릅니다. 실제 이용 가능 여부와 구독 정책도 확인하세요.</p></article></div></section><section class="faq panel"><h2>자주 묻는 질문</h2><details><summary>어떤 모델을 비교할 수 있나요?</summary><p>Epoch AI ECI 공개 결과에 포함된 모델을 선택할 수 있습니다.</p></details><details><summary>가격과 속도가 미확인인 이유는?</summary><p>정확한 모델과 조건으로 검증하지 못했거나 재사용 권한이 명확하지 않은 데이터는 기재하지 않습니다.</p></details></section>{guides()}</div>'''

def homepage(ms,day):
    entries=''.join(f'<a href="/ai-ranking/#leaderboard"><span class="preview-rank">{m["rank"]}위</span><span><strong>{esc(m["name"])}</strong><small>{esc(m["provider"])} · {esc(m["access"])}</small></span><b>{numeric(m["score"])}</b></a>' for m in ms[:3])
    return f'<section id="ranking" class="panel ranking-section"><div class="section-head"><div><h2>AI 성능 순위</h2><p>Epoch Capabilities Index (ECI) · {dt(day)} 확인 · {len(ms)}개 모델</p></div><a class="benchmark-action secondary" href="/ai-ranking/">전체 순위 보기 →</a></div><div class="benchmark-preview">{entries}</div><p class="note">출처 <a href="{SOURCE}">Epoch AI ECI</a> · <a href="{LICENSE}">CC BY 4.0</a> · <a href="/ai-ranking/#methodology">평가 방법론 및 한계</a></p><a class="benchmark-action secondary" href="/ai-model-compare/">AI 모델 성능·가격·속도 직접 비교 →</a></section>'

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--csv');ap.add_argument('--check-only',action='store_true');ap.add_argument('--date');args=ap.parse_args()
    day=date.fromisoformat(args.date).isoformat() if args.date else datetime.now(ZoneInfo('Asia/Seoul')).date().isoformat()
    metrics=json.loads(SUPPLEMENT.read_text()) if SUPPLEMENT.exists() else {}
    raw=fetch(args.csv); ms=models_from(raw,metrics)
    old=json.loads(SNAPSHOT.read_text()) if SNAPSHOT.exists() else None
    digest=hashlib.sha256(js(ms).encode()).hexdigest()
    if old and len(ms)<len(old['models'])*.8:raise ValueError('Source dropped over 20% of models; review before publishing')
    new=set(m['id'] for m in ms)-set(m['id'] for m in (old or {}).get('models',[]))
    print(f'ECI {len(ms)} models, {len(new)} new, {sum(bool(m["price"]) for m in ms)} verified prices, {sum(bool(m["speed"]) for m in ms)} verified speeds; changed={not old or old.get("digest")!=digest}')
    if args.check_only or (old and old.get('digest')==digest):return
    data=dict(source=SOURCE,license=LICENSE,checked_on=day,digest=digest,models=ms)
    desc_home='AI 추천과 성능 순위를 한곳에서 확인하세요. Epoch AI ECI 기반 AI 모델 성능·공개 API 가격·속도 비교와 코딩, 글쓰기, 이미지, 영상 등 용도별 AI 서비스 추천을 제공합니다.'
    desc_rank=f'{day[:4]}년 {int(day[5:7])}월 AI 모델 성능 순위. Epoch AI ECI 점수 {len(ms)}개 모델, 공개 API 가격과 속도를 출처 및 평가 기준과 함께 비교하세요.'
    desc_compare=f'Epoch AI ECI 데이터 {len(ms)}개 모델 중 최대 3개를 선택해 AI 성능 점수, 입력·출력 API 가격 및 출력 속도를 비교하세요.'
    built={}
    for path,title,desc,body in [(PATHS[0],'AI 추천 순위｜최신 AI 성능·가격·모델 비교 | AI InsightHub',desc_home,homepage(ms,day)),(PATHS[1],f'AI 성능 순위 {day[:4]}년 {int(day[5:7])}월 | AI 모델 벤치마크 | AI InsightHub',desc_rank,ranking(ms,day)),(PATHS[2],'AI 모델 비교 | 성능·API 가격·속도 | AI InsightHub',desc_compare,compare(ms,day))]:
        s=(ROOT/path).read_text();s=meta(s,title,desc,day,path!=PATHS[0]);s=s.replace('벤치마크 출처: Artificial Analysis','벤치마크 출처: Epoch AI')
        if path==PATHS[0]:s=replace_one(s,r'<section id="ranking"[^>]*>.*?</section>',body)
        else:s=replace_one(s,r'<main id="main">.*?</main>','<main id="main">'+body+'</main>')
        if path==PATHS[2]:
            html_snap='<script type="application/json" id="model-snapshot">'+js(ms)+'</script>'
            if re.search(r'<script[^>]*id="model-snapshot"',s):s=replace_one(s,r'<script[^>]*id="model-snapshot"[^>]*>.*?</script>',html_snap)
            else:s=s.replace('</body>',html_snap+'</body>')
        if 'Artificial Analysis' in s:raise ValueError(f'Old source remains in {path}')
        built[ROOT/path]=s
    # Build all outputs in memory first, then write; SEO script follows in the same run.
    SNAPSHOT.parent.mkdir(parents=True,exist_ok=True)
    for p,s in built.items():p.write_text(s)
    SNAPSHOT.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')

if __name__=='__main__':main()
