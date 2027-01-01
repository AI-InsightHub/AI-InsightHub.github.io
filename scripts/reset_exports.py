"""Build subscriptions after editing ai-reset-calendar/events.json."""
import json, hashlib
from pathlib import Path
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
import xml.etree.ElementTree as X
from urllib.parse import urlparse
base=Path(__file__).resolve().parents[1]/'ai-reset-calendar'
d=json.loads((base/'events.json').read_text())
kst=ZoneInfo('Asia/Seoul')
def utc(t):
 return t.astimezone(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
def parse(t):
 return datetime.fromisoformat(t).replace(tzinfo=kst)
def escape(s):
 return s.replace('\\','\\\\').replace(',','\\,').replace(';','\\;').replace('\n','\\n')
def fold(s):
 line=''
 for c in s:
  if len((line+c).encode())>75:
   yield line
   line=' '
  line+=c
 yield line
root=X.Element('rss',version='2.0')
ch=X.SubElement(root,'channel')
for tag,value in [('title','AI InsightHub 리셋 일정'),('link','https://ai-insighthub.github.io/ai-reset-calendar/'),('description','공식 행사와 정기 초기화 · 한국시간')]:
 X.SubElement(ch,tag).text=value
ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//AI InsightHub//Reset KO','X-WR-CALNAME:AI 리셋 일정']
seen=set()
for freq,label in [('events',''),('daily','매일'),('weekly','매주'),('monthly','매월')]:
 for e in d[freq]:
  start=parse(e['at'])
  title=e['app']+' '+e['type']
  assert urlparse(e['url']).scheme=='https' and not any(c in str(e['url']) for c in '\r\n')
  uid=hashlib.sha256((title+e['at']).encode()).hexdigest()[:24]+'@ai-insighthub.github.io'
  assert uid not in seen
  seen.add(uid)
  when=label+' '+e['at'].replace('T',' ')+' KST'
  if e.get('pacific'):when='매일 미국 태평양 자정 (한국 16시 또는 17시)'
  item=X.SubElement(ch,'item')
  for tag,value in [('title',title),('link',e['url']),('description',when+' · '+e['note'])]:
   X.SubElement(item,tag).text=value
  X.SubElement(item,'guid',isPermaLink='false').text=uid
  ics+=['BEGIN:VEVENT','UID:'+uid,'DTSTAMP:'+d['checked'].replace('-','')+'T000000Z','DTSTART:'+utc(start),'SUMMARY:'+escape(title),'DESCRIPTION:'+escape(e['note']),'URL:'+e['url']]
  if e.get('end'):
   assert parse(e['end'])>start
   ics.append('DTEND:'+utc(parse(e['end'])))
  else:ics.append('DURATION:PT10M')
  if e.get('pacific'):
   assert freq=='daily'
   local=start.astimezone(ZoneInfo('America/Los_Angeles'))+timedelta(days=1)
   while local.year<=int(d['checked'][:4])+1 and (not e.get('until') or local<=parse(e['until'])):
    ics.append('RDATE:'+utc(local))
    local+=timedelta(days=1)
  elif label:ics.append('RRULE:FREQ='+freq.upper()+(';UNTIL='+utc(parse(e['until'])) if e.get('until') else ''))
  if not label:ics+=['BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:AI reset','TRIGGER:-PT10M','END:VALARM']
  ics.append('END:VEVENT')
ics.append('END:VCALENDAR')
(base/'events.ics').write_bytes(('\r\n'.join(v for line in ics for v in fold(line))+'\r\n').encode())
X.indent(root)
X.ElementTree(root).write(base/'feed.xml',encoding='utf-8',xml_declaration=True)
