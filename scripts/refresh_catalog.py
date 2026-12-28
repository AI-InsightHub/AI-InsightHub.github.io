"""Refresh offers and public AI app candidates. Never execute remote content."""
import json, os, re, subprocess, concurrent.futures
from pathlib import Path
from datetime import datetime, timedelta, timezone
from bs4 import BeautifulSoup

today = datetime.now(timezone(timedelta(hours=9))).date()
root = Path('data/deals')
root.mkdir(parents=True, exist_ok=True)
sources = {
 'openrouter':'https://openrouter.ai/api/v1/models',
 'freefordev':'https://raw.githubusercontent.com/ripienaar/free-for-dev/master/README.md',
 'spaces':'https://huggingface.co/api/spaces?sort=trendingScore&limit=100'
}

def fetch(url):
    return subprocess.check_output(['curl','--proto','=https','-fsSL','--compressed','--retry','1',
        '--max-time','30','--max-filesize','12000000',url],timeout=70)

def catalog(name, raw):
    rows = {}
    if name == 'spaces':
        for x in json.loads(raw):
            key=x['id']
            if x.get('private') is not False or x.get('sdk')!='gradio' or x.get('likes',0)<5: continue
            if not re.fullmatch(r'[\w-]+/[\w-]+',key,re.ASCII): continue
            if re.search('nsfw|adult|18plus|uncensored|face[-_ ]?swap|head[-_ ]?swap|nudify|deepfake',key+str(x.get('tags')),re.I): continue
            date=datetime.fromisoformat(x['createdAt'].replace('Z','+00:00')).date()
            if 0 <= (today-date).days <= 30:
                rows[key.lower()]=dict(id=key,created=str(date),likes=int(x['likes']))
        return sorted(rows.values(),key=lambda r:(r['created'],r['likes']),reverse=True)[:18]
    if name=='openrouter':
        for x in json.loads(raw)['data']:
            key=x['id']
            if not re.fullmatch(r'[\w.~-]+/[\w.~-]+:free',key,re.ASCII) or '..' in key: continue
            if any(float(x['pricing'].get(k,-1))!=0 for k in ('prompt','completion')): continue
            rows[key]=dict(vendor='OpenRouter',title=key+' · API 입력·출력 토큰 무료',category='llm API',
                offer_type='free tier',eligibility='요청 제한과 추가 기능 비용은 모델 페이지에서 확인하세요.',
                source_url='https://openrouter.ai/'+key)
    else:
        section=raw.decode().split('## Generative AI\n')[1].split('\n## ')[0]
        for vendor,desc in re.findall(r'(?m)^\s*[*-]\s*\[([^\]]{1,60})\]\(https://[^)]+\)\s*[-–]\s*(.+)$',section):
            if not re.fullmatch(r"[\w .+&'-]+",vendor): continue
            if re.search(r'\b(no|without|not a) free',desc,re.I): continue
            plan=re.search(r'\bfree (tier|plan)\b',desc,re.I)
            if not plan and not re.search(r'\bfree trial\b',desc,re.I): continue
            rows[vendor.casefold()]=dict(vendor=vendor,category='dev services',
                title=vendor+(' 무료 요금제' if plan else ' 무료 체험')+' · 개발 도구',
                eligibility='커뮤니티 목록 기준 · 가입 전 제공사에서 대상과 한도를 확인하세요.',
                offer_type='free tier' if plan else 'free-trial',
                source_url='https://github.com/ripienaar/free-for-dev#generative-ai')
    return list(rows.values())

def save(name,rows):
    if not rows: raise ValueError('empty result')
    path=root/(name+'.json')
    if path.exists() and len(rows)<json.loads(path.read_text())['count']*0.45:
        raise ValueError('unexpected drop')
    path.write_text(json.dumps(dict(source=name,count=len(rows),offers=rows),ensure_ascii=False,indent=2)+'\n')
    print(name,len(rows))

def domestic():
    # Reuse official URLs without executing the standalone monitors.
    urls=re.findall(r'"(https://[^"]+)"',''.join(Path('scripts/check_'+part+'.py').read_text()
                    for part in ('card_terms','education_telecom')))
    return {k:next(u for u in urls if marker in u) for k,marker in
        [('woori','theOpusBlue'),('kb','card.kbcard'),('google','blog.google'),
         ('skt','shop.tworld'),('kt','product.kt'),('lg','lguplus')]}

rules=[
 ('woori','cards','the OPUS blue',r'해당 가맹점에서 1만원 이상 결제 시 (\d+)% 청구 할인 전월실적.{0,140}ChatGPT, Claude, Grok'),
 ('kb','cards','NEED Pay',r'AI구독/인앱결제/해외 ChatGPT/Claude 등 (\d+)% 할인'),
 ('google','students','Google AI Pro',r'Google AI Pro.{0,40}할인된 월 ([\d,]+)원에 최대 4년간'),
 ('skt','telecom','베스트 Pro · Google AI Plus 2TB',r'Google AI Plus 2TB \+ 유튜브 프리미엄 4,800원 ([\d,]+)원'),
 ('kt','telecom','Google AI Plus 400GB',r'Google AI Plus\(400GB\) [\d,]+원 KT 구독 판매가 ([\d,]+)원'),
 ('kt','telecom','Google AI Plus 2TB',r'Google AI Plus\(2TB\) [\d,]+원 KT 구독 판매가 ([\d,]+)원'),
 ('kt','telecom','Google AI Pro 5TB',r'Google AI Pro\(5TB\) [\d,]+원 KT 구독 판매가 28,000원 프로모션가 ([\d,]+)원'),
 ('lg','telecom','Google AI Plus 400GB',r'구글 AI Plus 월 ([\d,]+)원 2026-07-21 ~ 2026-12-31')
]

def update(html,url,heading,pattern,source,card):
    matches=set(re.findall(pattern,source))
    if len(matches)!=1: raise ValueError('ambiguous or missing price')
    number=matches.pop()
    if not re.fullmatch(r'\d{1,3}(?:,\d{3})*|\d+',number): raise ValueError('format')
    value=int(number.replace(',',''))
    blocks=[x for x in re.findall(r'<article\b.*?</article>',html,re.S)
            if url in x and '<h2>'+heading+'</h2>' in x]
    if len(blocks)!=1: raise ValueError('target')
    block=blocks[0]
    end=re.search(r'data-end="([0-9-]+)"',block)
    if end and end[1]<str(today): return html
    m=re.search(r'<strong>(?:월 (?:추가 )?)?([\d,]+)(%|원)</strong>',block)
    if not m or (m[2]=='%')!=card: raise ValueError('unit')
    old=int(m[1].replace(',',''))
    if value==old:return html
    if not (0<value<=(100 if card else 100000) and old*.5<=value<=old*1.5):
        raise ValueError('large change')
    new=block[:m.start(1)]+format(value,',')+block[m.end(1):]
    if card:new=new.replace(str(old)+'% 할인',str(value)+'% 할인')
    new=re.sub(r'<small class="sync-date">.*?</small>','',new)
    new=new.replace('</article>',f'<small class="sync-date">공식 자료 변경 반영 {today}</small></article>')
    print(heading,old,'->',value)
    return html.replace(block,new)

def main():
    official=domestic()
    failures=[]
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        tasks={k:pool.submit(fetch,url) for k,url in {**sources,**official}.items()}
        for key in sources:
            try:save(key,catalog(key,tasks[key].result()))
            except Exception as e:failures.append((key,type(e).__name__))
        for key,page,title,pattern in rules:
            try:
                source=re.sub(r'\s+',' ',BeautifulSoup(tasks[key].result(),'html.parser').get_text(' ',strip=True))
                path=Path('deals')/page/'index.html'
                html=path.read_text()
                new=update(html,official[key],title,pattern,source,page=='cards')
                if new!=html:path.write_text(new)
            except Exception as e:failures.append((key+' '+title,type(e).__name__))
    for key,reason in failures:print('::warning::',key,reason,'기존 데이터 유지')
    if failures and os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as f:
            for key,reason in failures:print('- 검토 필요',key,reason,file=f)

if __name__=='__main__': main()
