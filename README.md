# AI-InsightHub.github.io

## AI 모델 벤치마크 자동 갱신

- 성능: [Epoch Capabilities Index](https://epoch.ai/eci), [공개 CSV](https://epoch.ai/data/eci_scores.csv), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). 원본 ECI 점수만 사용하며 타 지표와 섞지 않습니다.
- `.github/scripts/update_benchmarks.py --check-only`로 매일 소스 구조, 데이터 변경과 신규 모델을 점검합니다. 실제 변경은 매주 월요일 08:00 KST 예약 작업에서 처리합니다.
- `assets/data/benchmark-metrics.json`: 공식 API 가격(USD/100만 텍스트 토큰, 입력/출력 분리), 공개 재사용 허용 속도(출력 토큰/초), 정확한 모델 ID, 확인일, URL 및 측정 조건. 출처 및 조건을 재확인한 뒤 필요한 값만 변경합니다. 확인되지 않은 값은 제거하고 임의로 추정하지 않습니다. 속도는 재사용 가능 라이선스 명시가 필수입니다.
- `python3 .github/scripts/update_benchmarks.py` → `python3 .github/scripts/seo.py --write` → `python3 .github/scripts/seo.py`. 동일 스냅샷에서 홈페이지, 순위표, 비교 페이지 및 데이터 JSON을 생성합니다. 변경이 없으면 날짜만 바꾸지 않습니다. CSV 오류 시 기존 정상 데이터 유지. 대량 누락, 중복, 비정상 수치 검사.
- 예약 작업은 GitHub 연결을 사용해 검사를 통과한 변경을 main에 원자적으로 커밋하고 기존 Pages 배포를 확인합니다. API 키·유료 데이터 공급사는 필요하지 않습니다. 연결 끊김·데이터 오류 시 배포하지 않고 알립니다.
- 구글·네이버 인증 및 애널리틱스 설정을 보존합니다. AI 서비스 상세 페이지 추가는 이 모델 목록과 별개입니다.

## AI practical guides (Stage 5)

- `/guides/`: searchable guide index. Eight static, crawlable practical articles (prompting, PDF summary, source verification, coding, image prompting, video prompting, meeting notes, and automation).
- Each article includes source links, worked prompt templates, steps, FAQ, metadata, Article and BreadcrumbList JSON-LD. Update only after checking sources; date labels refer to publication and source verification, not live product test results.
- `/guides/feed.xml`: guide RSS feed. Update feed items, the guide directory, internal links, and sitemap when adding a guide.

## 6단계: 기술 SEO와 검토형 발행

### 자동 검사·발행 작업

- [SEO quality check](../../actions/workflows/seo-check.yml): main 변경 및 PR마다 canonical, H1, 제목·설명 중복, JSON-LD 파싱, 정적 내부 링크/앵커, 고아 페이지, sitemap 및 RSS의 일치 여부를 검사합니다.
- 신규 원고는 `.github/guide-drafts/example.json`을 복제해 실제 영어 slug의 JSON 파일로 작성합니다. 원고와 공식 출처를 검토한 후에만 `approved: true`로 설정하세요. 공개 저장소이므로 비공개 자료, 개인정보, API 키를 입력하지 않습니다.
- GitHub **Actions → Prepare approved AI guide → Run workflow → slug**를 입력하면 HTML, 가이드 목록, RSS, sitemap을 생성하고 검사한 뒤 별도 검토 브랜치를 만듭니다. 실행 Summary의 비교 링크에서 PR을 만들고 검토 후 main에 병합하면 기존 GitHub Pages 방식으로 배포됩니다. 자동화 토큰이 main에 직접 푸시하면 Pages 빌드가 자동 발동하지 않을 수 있으므로 이 단계에서는 main을 자동 수정하지 않습니다.
- 로컬 검토: `python3 .github/scripts/publish_guide.py <slug>` → `python3 .github/scripts/seo.py --write` → `python3 .github/scripts/seo.py`. 기존 글 수정 시 실제 본문·공식 출처를 변경한 경우에만 Article의 dateModified/본문 표시 및 필요한 sitemap lastmod를 바꿉니다. SEO 스크립트는 날짜만 무조건 덮어쓰지 않습니다.
- 현재 자동화는 검토한 원고의 HTML 변환과 발행 준비를 담당합니다. AI API 없이 새로운 사실을 자동 조사·생성하지 않으며 정해진 발행 주기나 자동 병합을 설정하지 않았습니다. AI 원고 초안도 발행 전에 출처, 날짜, 조건 및 중복 콘텐츠를 검증해야 합니다.
- 가이드 RSS는 최근 50개 글까지 전체 본문(목차/복사 버튼 제외)을 제공하고 발행일만 알려진 글은 한국 시간 00:00을 날짜 표시용으로 사용합니다.

### Google / Naver 등록 (계정 권한 필요)

1. [Google Search Console](https://search.google.com/search-console)에서 URL 접두어 속성 `https://ai-insighthub.github.io/` 등록 및 소유권 확인 → Sitemaps에서 `sitemap.xml` 제출 → 홈·순위·추천·가이드 대표 URL 검사 및 필요한 경우 색인 요청.
2. [네이버 서치어드바이저](https://searchadvisor.naver.com/)에서 동일 사이트 등록 및 소유 확인 → 요청의 사이트맵 제출에 `https://ai-insighthub.github.io/sitemap.xml`, RSS 제출에 `https://ai-insighthub.github.io/guides/feed.xml`.
3. 소유확인 HTML 파일이나 메타태그는 각 서비스가 발급한 실제 값을 사용하세요. 소유권 검증 전에는 색인이나 노출 결과를 확인할 수 없습니다. 일반 정보성 페이지에 Google Indexing API를 사용하지 않습니다.
4. 배포 후 검색엔진 리포트에서 색인 제외 사유, 선택 canonical, 수집 오류를 확인합니다. 사이트맵 제출만으로 색인·노출을 보장하지 않습니다.

공식 문서: [Google 사이트맵](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [URL 재수집 요청](https://developers.google.com/search/docs/crawling-indexing/ask-google-to-recrawl), [Indexing API 적용 범위](https://developers.google.com/search/apis/indexing-api/v3/quickstart), [네이버 RSS/사이트맵](https://searchadvisor.naver.com/guide/request-feed), [네이버 소유확인](https://searchadvisor.naver.com/guide/faq-start-register), [GitHub Pages 발행 소스](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site).

## Google Tag Manager (Analytics)

- 컨테이너: `GTM-P4MHVR6Z`. 홈과 모든 SEO 대상 HTML, 새 가이드 발행 템플릿에 Google Tag Manager 설치 코드 1회 적용. 기존 noindex 테마 예제는 제외합니다.
- GitHub Actions SEO 검사에서 컨테이너 누락·중복을 확인합니다. GA4 측정 ID 및 Google tag가 해당 GTM 컨테이너에 적절히 설정되고 게시되어 있어야 실제 통계가 수집됩니다. GTM 컨테이너 ID 자체가 GA4 측정 ID는 아닙니다.
