"""Read-only checks. Report missing evidence without changing published rates."""
import concurrent.futures
import os
import re
import subprocess
from bs4 import BeautifulSoup

urls = ["https://www.hanacard.co.kr/OPI41000000D.web?CD_PD_SEQ=19150","https://m.wooricard.com/ai-data/cardDetail_theOpusBlue.html","https://m.wooricard.com/ai-data/cardDetail_standard25Routine.html","https://www.hyundaicard.com/upload/card/20260330_%EA%B0%80%EC%9D%B4%EB%93%9C%EB%B6%81_the%20Orange.pdf#page=4","https://card.kbcard.com/CRD/DVIEW/HCAMCXPRICAC0076?cooperationcode=09800"]
checks = [
    ("MOVING ONLINE", ["ChatGPT","Claude","Perplexity","50%","50만원","1만하나머니","20000원"]),
    ("the OPUS blue", ["ChatGPT","Claude","Grok","10%","50만원","1만원","300000원"]),
    ("ROUTINE", ["ChatGPT","USD","30%","50만원","5000원","10000원","28000원"]),
    ("the Orange", ["ChatGPT","GoogleOne","10%","100만원","1만M포인트","200000원"]),
    ("NEED Pay", ["ChatGPT","Claude","10%","40만원","3천원","1만9천원"])
]

def check(i):
    name, tokens = checks[i]
    try:
        data = subprocess.check_output(["curl","-fsSL","--compressed","--retry","1","--retry-delay","4","--max-time","25",
                                        "--max-filesize","12000000", urls[i]],timeout=60)
        if i == 3:
            content = subprocess.check_output(["pdftotext","-","-"],input=data,timeout=15).decode()
        else:
            content = BeautifulSoup(data,"html.parser").get_text()
        clean = re.sub(r"[\s,]", "", content).lower()
        missing = [s for s in tokens if s.lower() not in clean]
        if missing:
            return name, "수동 검토 필요 · 미검출 " + ", ".join(missing)
        return name, "핵심 문구 탐지"
    except Exception as exc:
        return name, "접속 또는 분석 실패 · " + type(exc).__name__

with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
    results=list(pool.map(check,range(len(checks))))
report = "## AI 카드 공식 자료 점검\n\n문구 존재만 확인합니다. 실제 혜택 변경 여부는 원문 대조가 필요합니다.\n\n"
for i,(name,status) in enumerate(results):
    report += f"- [{name}]({urls[i]}) — {status}\n"
    if status != "핵심 문구 탐지":
        print(f"::warning::{name} {status}")
print(report)
if os.getenv("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as stream:
        stream.write(report)
