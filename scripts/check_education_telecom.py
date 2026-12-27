"""Read-only checks. Report missing evidence without changing published rates."""
import concurrent.futures
import os
import re
import subprocess
from bs4 import BeautifulSoup

sources = [
  [
    "Google",
    "https://blog.google/intl/ko-kr/company-news/inside-google/student-offer-google-ai-kr/",
    [
      "7,300",
      "11,000",
      "2026년12월31일"
    ]
  ],
  [
    "Copilot",
    "https://docs.github.com/ko/copilot/how-tos/copilot-on-github/set-up-copilot/enable-copilot/set-up-for-students",
    [
      "Copilot",
      "학생",
      "무료"
    ]
  ],
  [
    "Perplexity",
    "https://www.perplexity.ai/help-center/en/articles/12590157-what-is-education-pro",
    [
      "$10",
      "SheerID"
    ]
  ],
  [
    "Notion",
    "https://www.notion.com/ko/help/notion-for-education?nxtPslug=notion-for-education",
    [
      "학교이메일",
      "무료"
    ]
  ],
  [
    "SKT",
    "https://shop.tworld.co.kr/magazine/plan/ai-ott-plan-guide.html",
    [
      "2026년12월31일",
      "3,800",
      "GoogleAIPro"
    ]
  ],
  [
    "KT",
    "https://product.kt.com/static/prodetail/1712/web/htmlUploadType_20261008154124.html",
    [
      "27,000",
      "7,000",
      "10,900",
      "28,000"
    ]
  ],
  [
    "LG U+",
    "https://www.lguplus.com/benefit-event/ongoing/82402",
    [
      "5,900",
      "2026-12-31"
    ]
  ]
]
urls = [url for name,url,terms in sources]
checks = [(name,terms) for name,url,terms in sources]

def check(i):
    name, tokens = checks[i]
    try:
        data = subprocess.check_output(["curl","-fsSL","--compressed","--retry","1","--retry-delay","4","--max-time","15",
                                        "--max-filesize","12000000", urls[i]],timeout=40)
        content = BeautifulSoup(data,"html.parser").get_text()
        clean = re.sub(r"[\s,]", "", content).lower()
        clean = clean.replace("1만1000원", "11000원")
        missing = [s for s in tokens if s.lower().replace(",", "") not in clean]
        if missing:
            return name, "수동 검토 필요 · 미검출 " + ", ".join(missing)
        return name, "핵심 문구 탐지"
    except Exception as exc:
        return name, "접속 또는 분석 실패 · " + type(exc).__name__

with concurrent.futures.ThreadPoolExecutor(max_workers=7) as pool:
    results=list(pool.map(check,range(len(checks))))
report = "## 학생·통신사 공식 자료 점검\n\n문구 존재만 확인합니다. 실제 혜택 변경 여부는 원문 대조가 필요합니다.\n\n"
for i,(name,status) in enumerate(results):
    report += f"- [{name}]({urls[i]}) — {status}\n"
    if status != "핵심 문구 탐지":
        print(f"::warning::{name} {status}")
print(report)
if os.getenv("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as stream:
        stream.write(report)
