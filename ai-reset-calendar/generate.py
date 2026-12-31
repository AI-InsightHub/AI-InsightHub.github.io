import json,datetime as dt,xml.etree.ElementTree as ET
from pathlib import Path
import hashlib
root=Path(__file__).parent
data=json.loads((root/'events.json').read_text())
def date(s):
 return dt.datetime.fromisoformat(s+'+09:00').astimezone(dt.timezone.utc).strftime('%Y%m%dT%H%M%SZ')
feed=ET.Element('rss',version='2.0')
ch=ET.SubElement(feed,'channel')
for k,v in [('title','AI InsightHub 리셋 일정'),('link','https://ai-insighthub.github.io/ai-reset-calendar/'),('description','공식 초기화 일정 및 한도 변경 · 한국시간')]: ET.SubElement(ch,k).text=v
lines=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//AI InsightHub//Reset KO','X-WR-CALNAME:AI 리셋 일정']
for e in sorted(data['events']+data['monthly'],key=lambda x:x['at'],reverse=True):
 title=e['app']+' '+e['type']
 uid=hashlib.sha256((title+e['at']).encode()).hexdigest()[:24]+'@ai-insighthub.github.io'
 item=ET.SubElement(ch,'item')
 for k,v in [('title',title),('link',e['url']),('description',('매월 1일 09:00' if e in data['monthly'] else e['at'].replace('T',' '))+' KST · '+e['note'])]: ET.SubElement(item,k).text=v
 ET.SubElement(item,'guid',isPermaLink='false').text=uid
 lines.extend(['BEGIN:VEVENT','UID:'+uid,'DTSTAMP:'+date(data['checked']+'T09:00'),'DTSTART:'+date(e['at']),'SUMMARY:'+title,'URL:'+e['url']])
 if 'end' in e:lines.append('DTEND:'+date(e['end']))
 else:lines.append('DURATION:PT10M')
 if e in data['monthly']:lines.append('RRULE:FREQ=MONTHLY;BYMONTHDAY=1')
 lines.extend(['BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:AI reset','TRIGGER:-PT10M','END:VALARM','END:VEVENT'])
lines.append('END:VCALENDAR')
with (root/'events.ics').open('wb') as f:
 for line in lines:
  buf=b''
  for c in line:
   if len(buf+c.encode())>74:f.write(buf+b'\r\n');buf=b' '
   buf+=c.encode()
  f.write(buf+b'\r\n')
ET.indent(feed)
ET.ElementTree(feed).write(root/'feed.xml',encoding='utf-8',xml_declaration=True)
