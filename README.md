# money-koreainsuranceinfo

`https://money.koreainsuranceinfo.com` — **생활지원금 노트**, 한국어 지원금·세금·절약 정보 매거진 (static site).

- 호스팅: **Cloudflare Pages** (무료, Git 연동 자동 빌드)
- 빌드: `python3 build.py` → `dist/` 출력 (Python 표준 라이브러리만 사용)
- 출력 디렉터리: `dist`
- AdSense: `ca-pub-8744625866268565` (모든 페이지 `<head>`에 async 스크립트 1회)

## 폴더 구조

```
build.py               정적 사이트 생성기 (의존성 0)
calculator_pages.py    무료 계산기 페이지 생성 모듈 (build.py 에서 import)
content/
  site.json            사이트 설정·카테고리·AdSense·연락처
  posts.json           글 목록 (배열) — 새 글은 여기에 추가
  pages.json           고정 페이지 (소개·개인정보처리방침·문의·면책조항)
static/
  _headers             Cloudflare Pages 응답 헤더
  ads.txt              ads.txt (루트 도메인과 동일한 publisher 라인)
  favicon.svg
  assets/
    style.css, main.js
    calculators/       무료 계산기 JS (net-salary.js, cert-dday.js, salary-tax-table-2026.js)
    images/            표지·OG·파비콘 이미지
dist/                  빌드 산출물 (.gitignore, Cloudflare Pages가 생성)
```

## 무료 계산기 (2026-12-27 추가)

- `/calculators/` — 허브 (두 계산기 소개)
- `/calculators/net-salary/` — 연봉·월급 실수령액 계산기: 2026년 4대보험 요율(국민연금 4.75%·건강보험 3.595%·장기요양 13.14%·고용보험 0.9%) + 국세청 근로소득 간이세액표(2026.2.27. 개정, 7,106칸) + 자녀세액공제 + 지방소득세 10%. 100% 클라이언트 JS.
- `/calculators/cert-dday/` — 자격증 시험 D-day·접수 일정 계산기: 시험일·원서접수 마감일·공부 시작일·목표 시간 입력 → 접수 D-day / 시험 D-day / 공부 가능 주수 / 일일 권장 분량 + 즐겨찾기(localStorage) + 월 달력. 공식 일정은 지어내지 않음.
- 두 페이지 모두 기존 `head_block`·`page_shell`·AdSense 슬롯 `6550255881`을 그대로 쓰고, 헤더 내비 `계산기`, 홈 상단 `무료 계산기` 섹션, `sitemap.xml`에 포함됩니다.

## 새 글 추가하기 (n8n / 무료 AI 자동 발행용)

`content/posts.json` 배열 맨 앞이나 맨 뒤에 아래 형태의 객체를 **추가**하고 커밋·푸시하면
Cloudflare Pages가 자동으로 `python3 build.py`를 실행해 배포합니다.

```json
{
  "slug": "lowercase-hyphen-slug",
  "title": "글 제목",
  "category": "support | tax",
  "date": "2026-12-26",
  "updated": "2026-12-26",
  "order": 1,
  "featured": false,
  "author": "데일리 라이프 편집부",
  "description": "검색 결과에 보일 80~155자 요약 (SEO description)",
  "excerpt": "홈 카드에 보일 2문장 요약",
  "cover": "assets/images/cover-xxx.jpg",
  "cover_alt": "표지 사진 설명",
  "cover_credit": "Pixabay",
  "tags": ["태그1", "태그2"],
  "summary": ["핵심 1", "핵심 2", "핵심 3"],
  "body": "## 소제목\n\n본문 ... (마크다운)",
  "sources": [
    { "label": "기관명 '보도자료 제목'(날짜)", "url": "https://..." }
  ]
}
```

### 글쓰기 규칙 (빌드가 자동 검사)

- `slug`: 소문자·숫자·하이픈만 (`^[a-z0-9]+(?:-[a-z0-9]+)*$`), 중복 금지
- `category`: `living`(생활정보) / `trend`(트렌드·이슈) / `tips`(알짜 팁)
- `date`: `YYYY-MM-DD`
- `cover`: `static/` 기준 상대 경로. 파일이 없으면 빌드 실패. 권장 크기 1200×630 JPEG
- **본문 `body`는 공백 포함 1,500자 이상** (미만이면 빌드 실패)
- `body` 마크다운 지원:
  - `## 소제목` → h2 (목차 자동 생성, 3개 이상일 때)
  - `### 소제목` → h3
  - `- 목록`, `1. 번호 목록`, `- [ ] 체크리스트`
  - `| 표 | 헤더 |` + `| --- | --- |` 구분선
  - `> 인용`, `---` 구분선, `**굵게**`, `[링크](https://...)`, `` `코드` ``
- `sources`: 공식 출처 링크. 본문 아래 "공식 출처" 박스로 렌더링
- `featured: true`: 홈 상단 히어로에 노출 (없으면 최신 글)
- 같은 날짜 글은 `order`가 큰 순서대로 위에 표시

### 검증 실패 시

`python3 build.py`가 0이 아닌 종료 코드를 내고 Cloudflare Pages 빌드가 실패합니다.
어떤 글의 어떤 필드가 문제인지 stderr에 표시됩니다. (잘못된 글 한 편이 사이트 전체를 막지 않도록
자동화 스크립트에서 커밋 전에 `python3 build.py`를 한 번 돌려 성공을 확인하는 것을 권장)

## 로컬 실행

```bash
python3 build.py          # dist/ 생성
python3 -m http.server 8000 -d dist   # http://localhost:8000 미리보기
```

## 배포 흐름

1. `main` 브랜치에 push
2. Cloudflare Pages 프로젝트 `daily-koreainsuranceinfo`가 Git 커밋을 감지
3. 빌드 명령 `python3 build.py` 실행 → `dist/` 업로드 → 자동 배포

수동 재배포: Cloudflare 대시보드 → Workers & Pages → `daily-koreainsuranceinfo` → Deployments → Retry deployment.
자동 발행(n8n)은 GitHub Contents API로 `content/posts.json`(필요 시 `static/assets/images/` 이미지)을
커밋하면 됩니다. (기본 브랜치 `main`)

## 사이트 기본값

| 항목 | 값 |
| --- | --- |
| 기본 URL | `https://daily.koreainsuranceinfo.com` |
| 사이트 이름 | 데일리 라이프 |
| 카테고리 | 생활정보(`living`) · 트렌드·이슈(`trend`) · 알짜 팁(`tips`) |
| 문의 이메일 | junghs2288@gmail.com |
| AdSense | `ca-pub-8744625866268565` |

## 이미지 출처

표지 사진 3장은 Pixabay 라이선스(무료 상업 이용 가능, 출처 표기 의무 없음) 자료이며 글 하단에 `사진 Pixabay`로 표기합니다.
아이콘·OG 기본 이미지는 저장소에서 직접 제작했습니다.
