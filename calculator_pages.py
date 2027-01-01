#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
생활지원금 노트 — 무료 계산기 페이지(허브 · 실수령액 · 자격증 D-day) 생성 모듈.

build.py 에서 import 해 호출합니다. build.py 가 넘기는 head_block / page_shell /
in_article_ad / esc 함수를 그대로 써서 기존 헤더·푸터·AdSense 슬롯(6550255881)·
GA4·디자인을 유지합니다. 외부 스크립트·서버 호출 없이 100% 클라이언트 JS 로 계산합니다.
"""

from __future__ import annotations

CALC_LASTMOD = "2027-01-01"

# ---------------------------------------------------------------------------
# FAQ (화면 표시 + FAQPage JSON-LD 공용)
# ---------------------------------------------------------------------------

NET_SALARY_FAQ = [
    (
        "연봉 3,000만 원이면 월 실수령액이 얼마인가요?",
        "비과세 식대 월 20만 원, 부양가족 본인 1명 기준으로 월 2,244,440원입니다. "
        "세전 월급 2,500,000원에서 4대보험 223,490원과 근로소득세 29,160원·지방소득세 2,910원을 뺀 금액입니다.",
    ),
    (
        "연봉 5,000만 원과 8,000만 원은 월 실수령액이 얼마인가요?",
        "같은 조건(비과세 식대 20만 원, 부양가족 본인 1명)에서 연봉 5,000만 원은 월 3,571,547원, "
        "8,000만 원은 월 5,367,047원입니다. 연봉이 높아질수록 누진세율과 4대보험 상한 때문에 공제율이 커집니다.",
    ),
    (
        "비과세 식대 20만 원이면 실수령액이 얼마나 늘어나나요?",
        "연봉 5,000만 원·부양가족 1명 기준으로 비과세가 0원일 때 월 3,522,737원, 식대 20만 원을 비과세로 넣으면 "
        "월 3,571,547원으로 월 48,810원(연 585,720원) 늘어납니다. 식대 비과세 한도는 2026년에도 월 20만 원(연 240만 원)입니다.",
    ),
    (
        "부양가족 수에는 누구를 넣나요?",
        "본인을 포함해, 연간 소득금액 100만 원 이하(근로소득만 있으면 총급여 500만 원 이하)인 배우자·20세 이하 자녀·"
        "60세 이상 부모 등 기본공제 대상자를 셉니다. 맞벌이 배우자는 제외하고, 자녀는 부부 중 한 명만 넣습니다. "
        "8세 이상 20세 이하 자녀는 '자녀 수' 칸에 따로 넣으면 간이세액표 자녀세액공제가 반영됩니다.",
    ),
    (
        "2026년에 실수령액이 줄어든 이유는 무엇인가요?",
        "2026년부터 국민연금은 9%에서 9.5%(근로자 4.5%→4.75%), 건강보험은 7.09%에서 7.19%(근로자 3.545%→3.595%), "
        "노인장기요양보험료율은 건강보험료의 12.95%에서 13.14%로 올랐습니다. 고용보험(실업급여) 근로자 부담률은 0.9%로 같습니다.",
    ),
    (
        "퇴직금이 연봉에 포함된 계약이면 어떻게 계산하나요?",
        "이 계산기는 연봉을 12개월로 나눠 주는 '퇴직금 별도' 기준입니다. 계약서에 퇴직금 포함이라고 적혀 있으면 "
        "연봉을 13으로 나눈 금액을 월급 칸에 넣어 계산하세요.",
    ),
]

CERT_DDAY_FAQ = [
    (
        "접수 D-day와 시험 D-day는 어떻게 다른가요?",
        "접수 D-day는 원서접수 마감일까지 남은 날, 시험 D-day는 시험일까지 남은 날입니다. 오늘이 해당 날짜면 D-DAY, "
        "지난 날짜는 D+1처럼 지난 일수로 표시합니다.",
    ),
    (
        "즐겨찾기한 일정은 어디에 저장되나요?",
        "지금 쓰는 브라우저의 localStorage에만 저장됩니다. 서버로 전송하지 않으며 다른 기기나 브라우저에서는 보이지 않습니다. "
        "브라우저 방문 기록·사이트 데이터를 지우면 저장한 일정도 함께 삭제됩니다.",
    ),
    (
        "공부 가능 주수와 일일 권장 분량은 어떻게 계산하나요?",
        "공부 가능 주수는 공부 시작일(오늘 이전이면 오늘)부터 시험일까지 남은 일수를 7로 나눈 값이고, "
        "일일 권장 분량은 목표 총 공부 시간을 남은 일수로 나눈 값(올림)입니다. 하루 공부 가능 시간과 비교해 부족·여유도 함께 알려줍니다.",
    ),
    (
        "정보처리기사·컴활·한국사·토익 시험 일정도 알려주나요?",
        "아닙니다. 공식 시험 일정은 해마다 바뀌므로 지어내지 않고, 시행기관(Q-Net·대한상공회의소·한국사능력검정시험·TOEIC 등)의 "
        "공고를 확인해 직접 입력하게 합니다. 인기 자격증 버튼은 이름만 채워 줍니다.",
    ),
    (
        "필기와 실기 일정이 따로 있으면 어떻게 하나요?",
        "일정을 두 번 저장하세요. 예를 들어 '정보처리기사 필기'와 '정보처리기사 실기'를 각각 저장하면 "
        "즐겨찾기 목록과 달력에 두 일정이 함께 표시되고 D-day도 따로 계산됩니다.",
    ),
    (
        "시험일이 지나면 어떻게 표시되나요?",
        "D+7처럼 지난 일수로 표시하고, 일일 권장 분량 계산은 멈춥니다. 다음 시험일을 입력해 다시 계산하세요.",
    ),
]


PENSION_FAQ = [
    (
        "조기노령연금은 얼마나 깎이나요?",
        "정상 지급개시연령보다 1개월 일찍 받을 때마다 0.5%, 1년이면 6%가 평생 감액됩니다. 최대 5년(60개월) 일찍 받으면 "
        "30%가 깎여 지급률이 70%가 됩니다. 예를 들어 정상 수령액이 월 100만 원이면 60세(1969년생 이후 기준) 조기 수령은 월 70만 원입니다. "
        "감액률은 부양가족연금액을 뺀 노령연금액에 적용되고, 한 번 정해지면 평생 바뀌지 않습니다(국민연금법 제61조·제63조).",
    ),
    (
        "연기연금은 얼마나 오르나요?",
        "정상 지급개시연령부터 1개월 늦출 때마다 0.6%, 1년이면 7.2%가 가산됩니다. 최대 5년(60개월) 늦춰 70세에 받으면 "
        "36%가 올라 지급률이 136%가 됩니다. 월 100만 원이면 월 136만 원입니다. 전부를 연기하거나 50%·60%·70%·80%·90% 중 "
        "일부만 연기할 수도 있습니다(국민연금법 제62조).",
    ),
    (
        "손익분기 나이는 어떻게 계산되나요?",
        "조기·연기로 바뀐 월 연금액과 정상 수령액의 누적액이 같아지는 나이입니다. 정상 수령액이 월 100만 원이고 60세부터 "
        "70%인 70만 원을 받는다면, 60세부터 받은 사람이 65세부터 100만 원 받은 사람을 따라잡는 나이는 (65 − 0.7×60) ÷ (1 − 0.7) "
        "= 약 76.7세, 즉 76세 8개월입니다. 이 나이보다 오래 살면 조기 수령이, 일찍 생을 마치면 정상 수령의 누적액이 더 큽니다.",
    ),
    (
        "조기노령연금을 받다가 소득이 생기면 어떻게 되나요?",
        "조기노령연금은 소득이 있는 업무에 종사하지 않는다는 조건이 있어, 소득이 있는 업무를 시작하면 그 기간 동안 지급이 정지됩니다. "
        "소득 기준은 월평균소득금액이 A값(2026년 3,193,511원)을 넘는지 여부로 판단합니다. 정상 지급개시연령 이후 5년 동안의 "
        "재직자 감액은 2026년 6월 제도 개선으로 A값+200만 원(2026년 5,193,511원)을 넘는 소득에만 적용됩니다.",
    ),
    (
        "내 노령연금 지급개시연령은 몇 살인가요?",
        "출생연도에 따라 다릅니다. 1953~1956년생은 61세, 1957~1960년생은 62세, 1961~1964년생은 63세, 1965~1968년생은 64세, "
        "1969년생 이후는 65세입니다. 조기노령연금은 이 지급개시연령보다 5년 빠른 나이(1969년생 이후는 60세)부터 신청할 수 있습니다.",
    ),
    (
        "부양가족연금도 같이 깎이거나 오르나요?",
        "아니요. 감액률과 가산율은 부양가족연금액을 뺀 노령연금액에만 적용되고 부양가족연금액은 그대로 더해집니다. "
        "또한 연기 가산분은 유족연금액 산정에 반영되지 않는 등 유족연금에 미치는 영향이 있을 수 있습니다.",
    ),
    (
        "이 계산기 결과를 실제 신청 금액으로 써도 되나요?",
        "아니요. 이 계산기는 국민연금공단이 안내하는 감액률·가산율로 만든 참고용 추정치입니다. 실제 금액은 가입기간·평균소득·"
        "물가변동률·세금·건강보험료에 따라 달라지므로, 국민연금공단(1355)이나 나의 연금 조회·'내 연금 알아보기'에서 본인 "
        "예상 연금액을 확인한 뒤 이 계산기에 넣어 비교하세요.",
    ),
]


def _faq_jsonld(faqs: list[tuple[str, str]]) -> dict:
    return {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }


def _breadcrumb_ld(base: str, items: list[tuple[str, str]]) -> dict:
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": base + path}
            for i, (name, path) in enumerate(items)
        ],
    }


def _faq_html(faqs: list[tuple[str, str]]) -> str:
    out = []
    for q, a in faqs:
        out.append(f"<h3>{q}</h3>\n<p>{a}</p>")
    return "\n".join(out)


# ---------------------------------------------------------------------------
# 허브: /calculators/
# ---------------------------------------------------------------------------

def _hub_main(in_article_ad_html: str) -> str:
    tiles = (
        '<div class="hub-grid">'
        '<a class="calc-tile" href="/calculators/net-salary/">'
        '<span class="calc-tile-icon" aria-hidden="true">₩</span>'
        '<span class="calc-tile-kicker">CALCULATOR 01 · 2026</span>'
        '<strong class="calc-tile-title">연봉·월급 실수령액 계산기</strong>'
        '<span class="calc-tile-desc">2026년 4대보험 요율과 국세청 근로소득 간이세액표로 세전 연봉·월급에서 '
        '월 예상 실수령액과 공제 항목별 금액을 계산합니다. 비과세 식대·부양가족 수·자녀 수 반영.</span>'
        '<span class="calc-tile-more">계산해 보기 <span aria-hidden="true">→</span></span>'
        '</a>'
        '<a class="calc-tile" href="/calculators/cert-dday/">'
        '<span class="calc-tile-icon" aria-hidden="true">D-</span>'
        '<span class="calc-tile-kicker">CALCULATOR 02</span>'
        '<strong class="calc-tile-title">자격증 시험 D-day·접수 일정 계산기</strong>'
        '<span class="calc-tile-desc">시험일과 원서접수 마감일을 넣으면 접수 D-day, 시험 D-day, 공부 가능 주수, '
        '일일 권장 공부량을 바로 계산하고 즐겨찾기와 달력에 저장합니다.</span>'
        '<span class="calc-tile-more">계산해 보기 <span aria-hidden="true">→</span></span>'
        '</a>'
        '<a class="calc-tile" href="/calculators/pension-timing/">'
        '<span class="calc-tile-icon" aria-hidden="true">연</span>'
        '<span class="calc-tile-kicker">CALCULATOR 03 · 2027</span>'
        '<strong class="calc-tile-title">국민연금 조기·연기 수령 계산기</strong>'
        '<span class="calc-tile-desc">출생연도와 예상 월 연금액, 수령 시작 나이를 넣으면 조기 감액(연 6%)·연기 가산(연 7.2%)을 '
        '반영한 월 연금액과 손익분기 나이를 계산합니다.</span>'
        '<span class="calc-tile-more">계산해 보기 <span aria-hidden="true">→</span></span>'
        '</a>'
        '</div>'
    )
    main = (
        '<section class="page-head wrap">\n'
        '  <nav class="breadcrumb" aria-label="위치"><a href="/">홈</a><span aria-hidden="true">›</span><span>계산기</span></nav>\n'
        '  <p class="eyebrow">FREE CALCULATORS</p>\n'
        '  <h1>무료 계산기</h1>\n'
        '  <p class="lede">돈이 오가는 계산을 공식 기준으로 바로 해 보는 도구 모음입니다. '
        '입력한 값은 서버로 보내지 않고 브라우저에서만 계산합니다.</p>\n'
        '</section>\n'
        '<section class="section wrap" aria-label="계산기 목록">\n'
        f'  {tiles}\n'
        '</section>\n'
        f'{in_article_ad_html}\n'
        '<section class="section wrap">\n'
        '  <div class="calc-guide prose">\n'
        '    <h2>계산기 기준을 먼저 확인하세요</h2>\n'
        '    <p>실수령액 계산기는 2026년 12월 27일 기준 4대보험 요율(국민연금 근로자 4.75%, 건강보험 3.595%, '
        '장기요양 건강보험료의 13.14%, 고용보험 0.9%)과 국세청 근로소득 간이세액표(2026. 2. 27. 개정)를 씁니다. '
        '계산 결과는 모의 계산 참고용이며 실제 급여명세서·연말정산 결과와 차이가 날 수 있습니다.</p>\n'
        '    <p>자격증 D-day 계산기는 공식 시험 일정을 제공하지 않습니다. 시행기관 공고를 확인해 시험일과 원서접수 마감일을 '
        '직접 입력하면 접수 D-day·시험 D-day·공부 가능 주수·일일 권장 분량을 계산하고, 즐겨찾기는 지금 브라우저에만 저장합니다.</p>\n'
        '    <p>국민연금 조기·연기 수령 계산기는 국민연금공단 안내와 국민연금법 제61조·제62조·제63조의 감액률(1개월 0.5%)·'
        '가산율(1개월 0.6%)과 출생연도별 지급개시연령을 씁니다. 물가변동률·세금·건강보험료는 반영하지 않은 참고용 추정치입니다.</p>\n'
        '    <h2>함께 보면 좋은 글</h2>\n'
        '    <ul>'
        '<li><a href="/posts/national-pension-early-and-deferred-calculation-guide/">국민연금 조기노령연금 감액률과 연기연금 가산율 계산 및 신청 방법</a></li>'
        '<li><a href="/posts/2027-four-insurance-premium-guide/">2027년 4대보험 요율 — 국민연금 5%, 건강보험 동결, 장기요양 13.90%</a></li>'
        '<li><a href="/posts/2027-pension-savings-tax-credit-guide/">연금저축·IRP 900만 원 세액공제, 2027년 청년 16.5%는 누가 받나?</a></li>'
        '<li><a href="/posts/2027-earned-income-tax-credit-guide/">근로장려금·자녀장려금 최대 360만 원, 내 소득으로 받을 수 있을까?</a></li>'
        '<li><a href="/posts/2027-isa-account-tax-guide/">생산적금융 ISA vs 일반 ISA — 2027년 비과세·한도 비교</a></li>'
        '<li><a href="/posts/2027-national-learning-card-guide/">국민내일배움카드 300만 원 받는 법 — 자부담금과 신청 조건</a></li>'
        '<li><a href="/posts/2027-unemployment-benefit-guide/">실업급여 하한 하루 68,480원, 수급 조건과 몇 달 받는지 정리</a></li>'
        '</ul>\n'
        '  </div>\n'
        '</section>'
    )
    return main


# ---------------------------------------------------------------------------
# ① 연봉·월급 실수령액 계산기: /calculators/net-salary/
# ---------------------------------------------------------------------------

def _net_salary_main(site: dict, in_article_ad_html: str) -> str:
    # 서버가 미리 그려 두는 기본 예시 값: 연봉 5,000만 원 · 비과세 20만 원 · 부양가족 1명 · 자녀 0명
    example_rows = (
        "<tr><th scope=\"row\">국민연금</th><td class=\"num\">188,410원</td><td class=\"num\">2,260,920원</td>"
        "<td class=\"basis\">기준소득월액 3,966,667원 × 4.75%</td></tr>"
        "<tr><th scope=\"row\">건강보험</th><td class=\"num\">142,600원</td><td class=\"num\">1,711,200원</td>"
        "<td class=\"basis\">과세 월급 3,966,667원 × 3.595%</td></tr>"
        "<tr><th scope=\"row\">장기요양보험</th><td class=\"num\">18,730원</td><td class=\"num\">224,760원</td>"
        "<td class=\"basis\">건강보험료 142,600원 × 13.14%</td></tr>"
        "<tr><th scope=\"row\">고용보험</th><td class=\"num\">35,700원</td><td class=\"num\">428,400원</td>"
        "<td class=\"basis\">과세 월급 3,966,667원 × 0.9%</td></tr>"
        "<tr><th scope=\"row\">근로소득세</th><td class=\"num\">190,620원</td><td class=\"num\">2,287,440원</td>"
        "<td class=\"basis\">간이세액표(2026.2.27. 개정) · 공제대상가족 1명</td></tr>"
        "<tr><th scope=\"row\">지방소득세</th><td class=\"num\">19,060원</td><td class=\"num\">228,720원</td>"
        "<td class=\"basis\">근로소득세 190,620원 × 10%</td></tr>"
    )
    example_foot = (
        "<tr><th scope=\"row\">공제 합계</th><td class=\"num\">595,120원</td><td class=\"num\">7,141,440원</td>"
        "<td class=\"basis\">4대보험 385,440 + 세금 209,680</td></tr>"
        "<tr><th scope=\"row\">월 예상 실수령액</th><td class=\"num\">3,571,547원</td><td class=\"num\">42,858,564원</td>"
        "<td class=\"basis\">세전 월급 4,166,667 − 공제 595,120</td></tr>"
    )

    main = f'''<section class="page-head wrap">
  <nav class="breadcrumb" aria-label="위치"><a href="/">홈</a><span aria-hidden="true">›</span><a href="/calculators/">계산기</a><span aria-hidden="true">›</span><span>실수령액 계산기</span></nav>
  <p class="eyebrow">CALCULATOR · 2026</p>
  <h1>연봉·월급 실수령액 계산기</h1>
  <p class="lede">2026년 4대보험 요율과 국세청 근로소득 간이세액표로, 세전 연봉·월급에서 국민연금, 건강보험, 장기요양, 고용보험, 소득세, 지방소득세를 뺀 <strong>월 예상 실수령액</strong>과 공제 항목별 금액을 계산합니다.</p>
  <p class="count">기준: 2026년 12월 · 4대보험 2026년 요율(국민연금 상·하한 2026.7~2027.6) · 간이세액표 2026. 2. 27. 개정</p>
</section>

<section class="section wrap calc-layout" aria-label="실수령액 계산">
  <div class="calc-card">
    <h2>급여 조건 입력</h2>
    <p class="calc-card-sub">값을 바꾸면 오른쪽 결과가 바로 다시 계산됩니다.</p>
    <form class="calc-form" id="ns-form" novalidate>
      <fieldset class="seg-field">
        <legend class="calc-label">입력 기준</legend>
        <div class="seg">
          <label class="seg-btn"><input type="radio" name="ns-mode" id="ns-mode-annual" value="annual" checked><span>연봉으로 계산</span></label>
          <label class="seg-btn"><input type="radio" name="ns-mode" id="ns-mode-monthly" value="monthly"><span>월급으로 계산</span></label>
        </div>
      </fieldset>

      <div class="field">
        <label class="calc-label" for="ns-amount" id="ns-amount-label">연봉 (세전)</label>
        <div class="input-wrap">
          <input id="ns-amount" name="amount" type="text" inputmode="numeric" autocomplete="off" value="50,000,000" aria-describedby="ns-amount-help">
          <span class="unit">원</span>
        </div>
        <div class="chips" id="ns-chips-annual" aria-label="연봉 빠른 선택">
          <button type="button" class="chip" data-value="30000000">3,000만</button>
          <button type="button" class="chip" data-value="35000000">3,500만</button>
          <button type="button" class="chip" data-value="40000000">4,000만</button>
          <button type="button" class="chip" data-value="50000000">5,000만</button>
          <button type="button" class="chip" data-value="60000000">6,000만</button>
          <button type="button" class="chip" data-value="80000000">8,000만</button>
          <button type="button" class="chip" data-value="100000000">1억</button>
        </div>
        <div class="chips" id="ns-chips-monthly" aria-label="월급 빠른 선택" hidden>
          <button type="button" class="chip" data-value="2000000">200만</button>
          <button type="button" class="chip" data-value="2500000">250만</button>
          <button type="button" class="chip" data-value="3000000">300만</button>
          <button type="button" class="chip" data-value="4000000">400만</button>
          <button type="button" class="chip" data-value="5000000">500만</button>
          <button type="button" class="chip" data-value="7000000">700만</button>
        </div>
        <p class="field-help" id="ns-amount-help">연봉을 12개월로 나눠 월 세전급여를 계산합니다. (퇴직금 별도 기준)</p>
      </div>

      <div class="field">
        <label class="calc-label" for="ns-nontax">비과세 식대 (월)</label>
        <div class="input-wrap">
          <input id="ns-nontax" name="nontax" type="text" inputmode="numeric" autocomplete="off" value="200,000" aria-describedby="ns-nontax-help">
          <span class="unit">원</span>
        </div>
        <div class="chips" id="ns-chips-nontax" aria-label="비과세 식대 빠른 선택">
          <button type="button" class="chip" data-value="0">없음</button>
          <button type="button" class="chip" data-value="100000">10만</button>
          <button type="button" class="chip" data-value="200000">20만</button>
        </div>
        <p class="field-help" id="ns-nontax-help">식대 비과세 한도는 월 20만 원(연 240만 원)입니다. 자가운전보조금 등 다른 비과세 수당이 있으면 합쳐서 넣으세요.</p>
      </div>

      <div class="form-row">
        <div class="field">
          <label class="calc-label" for="ns-deps">부양가족 수 (본인 포함)</label>
          <div class="input-wrap">
            <select id="ns-deps" name="deps" aria-describedby="ns-deps-help">
              <option value="1" selected>1명 (본인)</option>
              <option value="2">2명</option>
              <option value="3">3명</option>
              <option value="4">4명</option>
              <option value="5">5명</option>
              <option value="6">6명</option>
              <option value="7">7명</option>
              <option value="8">8명</option>
              <option value="9">9명</option>
              <option value="10">10명</option>
              <option value="11">11명</option>
            </select>
          </div>
          <p class="field-help" id="ns-deps-help">기본공제 대상 가족(연 소득 100만 원 이하)을 본인과 함께 셉니다.</p>
        </div>
        <div class="field">
          <label class="calc-label" for="ns-children">8~20세 자녀 수</label>
          <div class="input-wrap">
            <select id="ns-children" name="children" aria-describedby="ns-children-help">
              <option value="0" selected>0명</option>
              <option value="1">1명</option>
              <option value="2">2명</option>
              <option value="3">3명</option>
              <option value="4">4명</option>
              <option value="5">5명</option>
            </select>
          </div>
          <p class="field-help" id="ns-children-help">간이세액표 자녀세액공제: 1명 월 20,830원 · 2명 45,830원 · 3명 이상 45,830원 + 초과 1명당 33,330원</p>
        </div>
      </div>

      <div class="calc-actions">
        <button class="btn" type="submit">계산하기</button>
        <button class="btn btn-line" type="button" id="ns-reset">초기화</button>
      </div>
      <p class="calc-error" id="ns-error" role="alert" hidden>연봉 또는 월급을 1원 이상 입력하세요.</p>
    </form>
  </div>

  <div class="calc-card result-card" aria-live="polite" aria-atomic="false">
    <p class="calc-kicker">월 예상 실수령액</p>
    <p class="calc-big" id="ns-result-monthly">3,571,547원</p>
    <p class="calc-sub"><span id="ns-result-annual">연 예상 실수령액 42,858,564원</span> · <span id="ns-result-rate">공제율 14.3%</span></p>
    <div class="calc-facts">
      <div><span>세전 월급</span><strong id="ns-fact-gross">4,166,667원</strong></div>
      <div><span>과세 월급</span><strong id="ns-fact-taxable">3,966,667원</strong></div>
      <div><span>월 공제 합계</span><strong id="ns-fact-deduct">595,120원</strong></div>
    </div>
    <div class="table-wrap calc-table-wrap">
      <table class="calc-table">
        <caption class="sr-only">월 공제 항목별 금액과 산정 기준</caption>
        <thead>
          <tr><th scope="col">공제 항목</th><th scope="col" class="num">월 공제액</th><th scope="col" class="num">연간 환산</th><th scope="col">산정 기준</th></tr>
        </thead>
        <tbody id="ns-breakdown">{example_rows}</tbody>
        <tfoot id="ns-breakdown-foot">{example_foot}</tfoot>
      </table>
    </div>
    <p class="calc-note" id="ns-result-note">세전 월급 4,166,667원 − 공제 합계 595,120원 = 월 실수령 3,571,547원 (연 42,858,564원)</p>
    <p class="calc-disclaimer">※ 모의 계산 참고용 · 실제 급여명세서와 차이 가능. 비과세 항목·상여금·원천징수 비율(80·100·120%)·연말정산에 따라 금액이 달라집니다.</p>
    <noscript><p class="calc-disclaimer">자바스크립트가 꺼져 있으면 위 값은 연봉 5,000만 원·비과세 20만 원·부양가족 1명 예시입니다.</p></noscript>
  </div>
</section>

{in_article_ad_html}

<section class="section wrap">
  <div class="calc-guide">
    <h2>2026년 4대보험 요율 (근로자 부담분)</h2>
    <p>직장가입자가 매달 급여에서 내는 4대보험료는 2026년 기준 아래와 같습니다. 산재보험은 사업주가 전액 부담하므로 근로자 급여에서 빠지지 않습니다.</p>
    <div class="table-wrap">
      <table>
        <thead><tr><th>항목</th><th>근로자 부담</th><th>사업주 부담</th><th>기준</th></tr></thead>
        <tbody>
          <tr><td>국민연금</td><td>4.75%</td><td>4.75%</td><td>기준소득월액 410,000~6,590,000원 (2026.7.1~2027.6.30)</td></tr>
          <tr><td>건강보험</td><td>3.595%</td><td>3.595%</td><td>비과세를 뺀 보수월액 (총 7.19%, 보수월액 하한 280,667원)</td></tr>
          <tr><td>노인장기요양보험</td><td>건강보험료의 13.14%</td><td>건강보험료의 13.14%</td><td>2026년 보험료율 0.9448%</td></tr>
          <tr><td>고용보험(실업급여)</td><td>0.9%</td><td>0.9%</td><td>사업주는 고용안정·직업능력개발 0.25~0.85% 추가</td></tr>
          <tr><td>산재보험</td><td>없음</td><td>업종별</td><td>전액 사업주 부담</td></tr>
        </tbody>
      </table>
    </div>
    <p>2026년에는 세 항목이 올랐습니다. 국민연금은 9%에서 9.5%로(근로자 4.5%→4.75%), 건강보험은 7.09%에서 7.19%로(근로자 3.545%→3.595%), 노인장기요양보험료율은 건강보험료의 12.95%에서 13.14%로 인상됐습니다. 고용보험(실업급여) 근로자 부담률은 0.9% 그대로입니다. 2027년에는 국민연금 10%(근로자 5%), 장기요양 13.90%로 오를 예정이니 <a href="/posts/2027-four-insurance-premium-guide/">2027년 4대보험 요율 정리</a>도 함께 확인하세요.</p>
    <p>국민연금은 비과세 소득을 뺀 기준소득월액에 4.75%를 곱하되, 기준소득월액이 410,000원보다 적으면 410,000원, 6,590,000원보다 많으면 6,590,000원으로 계산합니다. 그래서 월 과세 급여가 659만 원을 넘으면 국민연금 근로자 부담은 월 313,020원에서 더 늘지 않습니다. 건강보험료는 보수월액의 3.595%, 장기요양보험료는 건강보험료의 13.14%이고, 보수월액이 280,667원 미만이면 건강보험료 하한이 적용돼 근로자 부담이 월 10,080원이 됩니다. 고용보험은 과세 월급의 0.9%입니다. 4대보험료는 원 단위 이하를 절사한 뒤 10원 미만을 버립니다.</p>

    <h2>실수령액 계산 순서</h2>
    <ol>
      <li><strong>월 세전급여</strong> = 연봉 ÷ 12 (월급으로 입력하면 그대로)</li>
      <li><strong>과세 월급</strong> = 월 세전급여 − 비과세(식대 등)</li>
      <li><strong>4대보험</strong> = 국민연금 + 건강보험 + 장기요양보험 + 고용보험 (모두 근로자 부담분)</li>
      <li><strong>근로소득세</strong> = 국세청 근로소득 간이세액표 금액 − 8~20세 자녀 세액공제</li>
      <li><strong>지방소득세</strong> = 근로소득세 × 10% (10원 미만 버림)</li>
      <li><strong>월 예상 실수령액</strong> = 월 세전급여 − (4대보험 + 근로소득세 + 지방소득세)</li>
    </ol>

    <h2>근로소득세는 국세청 간이세액표로 계산합니다</h2>
    <p>회사가 매달 급여에서 원천징수하는 소득세는 소득세법 시행령 [별표 2] <strong>근로소득 간이세액표</strong>(2026. 2. 27. 개정, 2026. 3. 1. 지급분부터 적용)의 월급여액·공제대상가족 수별 금액입니다. 이 계산기는 표의 7,106칸(월급여 770,000~10,000,000원, 가족 1~11명)을 그대로 담아 조회하고, 월급여 1,000만 원을 넘는 구간은 별표 2의 초과 산식으로 계산합니다.</p>
    <p>공제대상가족 수에는 본인과 배우자도 각각 1명으로 봅니다. 8세 이상 20세 이하 자녀가 있으면 별표 2 제3호에 따라 1명 월 20,830원, 2명 월 45,830원, 3명 이상은 45,830원 + 2명 초과 1명당 33,330원을 뺍니다. 간이세액표에는 근로소득공제·기본공제·연금보험료공제·근로소득세액공제와 특별소득공제 일부가 이미 반영되어 있습니다.</p>

    <h2>실제 급여명세서와 달라지는 경우</h2>
    <ul>
      <li><strong>비과세 항목</strong>: 식대는 월 20만 원(연 240만 원)까지 비과세입니다. 2026년에도 한도는 월 20만 원 그대로이며 30만 원 상향은 시행되지 않았습니다. 자가운전보조금·육아수당(6세 이하 자녀 1명당 월 20만 원) 등을 더 받으면 비과세 칸에 합쳐 넣으세요.</li>
      <li><strong>상여금·성과급</strong>: 지급한 달의 과세 급여가 커져 그 달 소득세가 많이 붙습니다. 이 계산기는 12개월 균등 지급(퇴직금 별도) 기준입니다. 퇴직금 포함 계약이면 연봉 ÷ 13으로 계산하세요.</li>
      <li><strong>원천징수 비율</strong>: 회사가 간이세액의 80% 또는 120%를 선택했으면 매달 떼는 소득세가 달라집니다. 차액은 다음 해 연말정산에서 정산됩니다.</li>
      <li><strong>입사·퇴사 달, 보험료 정산</strong>: 한 달을 다 채우지 못했거나 4대보험료 정산분이 붙는 달에는 명세서와 차이가 납니다.</li>
      <li><strong>연말정산</strong>: 매달 뗀 소득세는 미리 내는 세금입니다. 의료비·교육비·연금저축·신용카드 등 공제가 많으면 2월 연말정산에서 돌려받습니다.</li>
    </ul>

    <h2>자주 묻는 질문</h2>
    {_faq_html(NET_SALARY_FAQ)}

    <div class="sources">
      <h2>공식 출처</h2>
      <ul>
        <li><a href="https://www.nps.or.kr/pnsinfo/ntpsklg/getOHAF0038M0.do" target="_blank" rel="noopener noreferrer">국민연금공단 — 국민연금 보험료율·기준소득월액 상·하한액</a></li>
        <li><a href="https://www.4insure.or.kr/pbiz/ntcn/inscSmlCalcView.do" target="_blank" rel="noopener noreferrer">4대사회보험 정보연계센터 — 4대사회보험료 모의계산(2026년 기준)</a></li>
        <li><a href="https://www.4insure.or.kr/pbiz/feii/inscIntroView.do" target="_blank" rel="noopener noreferrer">4대사회보험 정보연계센터 — 직장가입자 보험료 산정</a></li>
        <li><a href="https://law.go.kr/flDownload.do?bylClsCd=110201&amp;flSeq=163623339&amp;gubun=" target="_blank" rel="noopener noreferrer">국가법령정보센터 — 소득세법 시행령 [별표 2] 근로소득 간이세액표(2026. 2. 27. 개정)</a></li>
        <li><a href="https://www.nts.go.kr/nts/cm/cntnts/cntntsView.do?cntntsId=7870&amp;mi=2278" target="_blank" rel="noopener noreferrer">국세청 — 연말정산 세액계산방법</a></li>
      </ul>
    </div>
    <p class="calc-count">기준일 2026-12-27 · 이 페이지는 일반 정보 안내이며 세무·법률 자문이 아닙니다.</p>
  </div>
</section>

<script src="/assets/calculators/salary-tax-table-2026.js" defer></script>
<script src="/assets/calculators/net-salary.js" defer></script>'''
    return main


# ---------------------------------------------------------------------------
# ② 자격증 시험 D-day·접수 일정 계산기: /calculators/cert-dday/
# ---------------------------------------------------------------------------

def _cert_dday_main(site: dict, in_article_ad_html: str) -> str:
    presets = ["정보처리기사", "컴퓨터활용능력 1급", "컴퓨터활용능력 2급", "한국사능력검정시험", "TOEIC", "SQLD", "전기기사", "공인중개사"]
    preset_chips = "".join(f'<button type="button" class="chip" data-name="{name}">{name}</button>' for name in presets)
    hour_chips = "".join(f'<button type="button" class="chip" data-hours="{h}">{h}시간</button>' for h in (20, 40, 60, 100))
    daily_chips = "".join(f'<button type="button" class="chip" data-minutes="{m}">{m}분</button>' for m in (30, 60, 120, 180))

    main = f'''<section class="page-head wrap">
  <nav class="breadcrumb" aria-label="위치"><a href="/">홈</a><span aria-hidden="true">›</span><a href="/calculators/">계산기</a><span aria-hidden="true">›</span><span>자격증 D-day 계산기</span></nav>
  <p class="eyebrow">CALCULATOR · D-DAY</p>
  <h1>자격증 시험 D-day·접수 일정 계산기</h1>
  <p class="lede">정보처리기사·컴활·한국사·토익 등 준비 중인 자격증의 <strong>시험일</strong>과 <strong>원서접수 마감일</strong>을 넣으면 접수 D-day, 시험 D-day, 공부 가능 주수, 일일 권장 공부량을 바로 계산하고 즐겨찾기와 달력에 저장해 줍니다.</p>
  <p class="count">공식 시험 일정은 제공하지 않습니다 · 시행기관 공고를 확인해 직접 입력하세요 · 즐겨찾기는 이 브라우저에만 저장</p>
</section>

<section class="section wrap calc-layout" aria-label="자격증 D-day 계산">
  <div class="calc-card">
    <h2>시험 일정 입력</h2>
    <p class="calc-card-sub">날짜를 바꾸면 오른쪽 D-day와 공부 계획이 바로 다시 계산됩니다.</p>
    <form class="calc-form" id="cd-form" novalidate>
      <div class="field">
        <label class="calc-label" for="cd-name">자격증·시험 이름 <span class="opt">(선택)</span></label>
        <div class="input-wrap">
          <input id="cd-name" name="name" type="text" maxlength="40" placeholder="예: 정보처리기사 필기" autocomplete="off">
        </div>
        <div class="chips" id="cd-presets" aria-label="인기 자격증 이름">
          {preset_chips}
        </div>
        <p class="field-help">이름만 채워 주는 버튼입니다. 시험일·접수일은 시행기관 공고를 확인해 직접 입력하세요.</p>
      </div>

      <div class="form-row">
        <div class="field">
          <label class="calc-label" for="cd-exam">시험일 <span class="req">필수</span></label>
          <div class="input-wrap"><input id="cd-exam" name="exam" type="date"></div>
        </div>
        <div class="field">
          <label class="calc-label" for="cd-reg">원서접수 마감일 <span class="opt">(선택)</span></label>
          <div class="input-wrap"><input id="cd-reg" name="reg" type="date"></div>
        </div>
      </div>

      <div class="field">
        <label class="calc-label" for="cd-start">공부 시작일</label>
        <div class="input-wrap"><input id="cd-start" name="start" type="date"></div>
        <p class="field-help">기본값은 오늘입니다. 미래 날짜를 고르면 그날부터 남은 일수로 계산합니다.</p>
      </div>

      <div class="form-row">
        <div class="field">
          <label class="calc-label" for="cd-hours">목표 총 공부 시간</label>
          <div class="input-wrap">
            <input id="cd-hours" name="hours" type="number" inputmode="numeric" min="0" max="2000" step="1" value="40" data-default="40">
            <span class="unit">시간</span>
          </div>
          <div class="chips" id="cd-hour-chips" aria-label="목표 시간 빠른 선택">{hour_chips}</div>
        </div>
        <div class="field">
          <label class="calc-label" for="cd-daily">하루 공부 가능 시간</label>
          <div class="input-wrap">
            <input id="cd-daily" name="daily" type="number" inputmode="numeric" min="0" max="1440" step="10" value="60" data-default="60">
            <span class="unit">분</span>
          </div>
          <div class="chips" id="cd-daily-chips" aria-label="하루 가능 시간 빠른 선택">{daily_chips}</div>
        </div>
      </div>

      <div class="calc-actions">
        <button class="btn" type="button" id="cd-save">★ 즐겨찾기 저장</button>
        <button class="btn btn-line" type="button" id="cd-reset">초기화</button>
      </div>
      <p class="calc-flash" id="cd-save-msg" role="status" hidden></p>
    </form>
  </div>

  <div class="calc-card result-card" aria-live="polite">
    <p class="calc-kicker">D-DAY 결과</p>
    <div class="dday-hero">
      <div class="dday-box" id="cd-exam-box">
        <span>시험 D-day</span>
        <strong id="cd-exam-dday">—</strong>
        <small id="cd-exam-date">시험일을 입력하세요</small>
      </div>
      <div class="dday-box is-reg" id="cd-reg-box">
        <span>접수 마감 D-day</span>
        <strong id="cd-reg-dday">—</strong>
        <small id="cd-reg-date">접수 마감일을 입력하세요</small>
      </div>
    </div>
    <div class="calc-facts calc-facts-2">
      <div><span>공부 가능 주수</span><strong id="cd-weeks">—</strong><small id="cd-weeks-sub">시험일 미입력</small></div>
      <div><span>일일 권장 분량</span><strong id="cd-daily-needed">—</strong><small id="cd-daily-needed-sub">목표 시간 ÷ 남은 일수</small></div>
    </div>
    <p class="calc-summary" id="cd-summary">시험일을 입력하면 시험 D-day와 공부 계획을 바로 계산합니다.</p>
    <p class="calc-status" id="cd-status" role="alert" hidden></p>
    <p class="calc-hint" id="cd-hint">시험일을 선택하면 결과가 바뀝니다.</p>
    <p class="calc-disclaimer">※ 모의 계산 참고용 · 실제 시험 일정과 접수 기간은 시행기관 공고와 원서접수 사이트에서 확인하세요. 이 계산기는 공식 일정을 제공하지 않습니다.</p>
    <noscript><p class="calc-disclaimer">이 계산기는 자바스크립트가 필요합니다. 브라우저에서 자바스크립트를 켜고 다시 열어 주세요.</p></noscript>
  </div>
</section>

<section class="section wrap calc-subgrid" aria-label="즐겨찾기와 달력">
  <div class="calc-card">
    <div class="saved-head">
      <h2>즐겨찾기 저장</h2>
      <span class="saved-count">이 브라우저에만 저장</span>
    </div>
    <p class="calc-card-sub">시험 일정을 저장해 두면 다음에 열었을 때도 D-day를 계산해 보여줍니다. 서버로 보내지 않고 지금 쓰는 브라우저(localStorage)에만 보관합니다.</p>
    <ul class="saved-list" id="cd-saved-list"></ul>
  </div>
  <div class="calc-card">
    <div class="cal-head">
      <h2 class="cal-title" id="cd-cal-title">달력</h2>
      <div class="cal-nav">
        <button type="button" class="cal-today-btn" id="cd-cal-today">오늘</button>
        <button type="button" id="cd-cal-prev" aria-label="이전 달">‹</button>
        <button type="button" id="cd-cal-next" aria-label="다음 달">›</button>
      </div>
    </div>
    <div class="cal-grid" id="cd-calendar"></div>
    <p class="cal-legend">
      <span><i class="lg-today"></i>오늘</span>
      <span><i class="lg-exam"></i>시험일</span>
      <span><i class="lg-reg"></i>접수 마감일</span>
    </p>
    <p class="field-help">입력한 시험일·접수 마감일과 즐겨찾기에 저장한 일정이 달력에 표시됩니다.</p>
  </div>
</section>

{in_article_ad_html}

<section class="section wrap">
  <div class="calc-guide">
    <h2>사용 방법</h2>
    <ol>
      <li>자격증·시험 이름을 적습니다. 인기 자격증 버튼은 이름만 채워 줍니다.</li>
      <li>시행기관 공고에서 확인한 <strong>시험일</strong>과 <strong>원서접수 마감일</strong>을 고릅니다.</li>
      <li>공부 시작일·목표 총 공부 시간·하루 공부 가능 시간을 넣으면 접수 D-day, 시험 D-day, 공부 가능 주수, 일일 권장 분량이 바로 나옵니다.</li>
      <li>"즐겨찾기 저장"을 누르면 이 브라우저에 저장되고 달력에도 표시됩니다. 필기·실기처럼 일정이 여러 개면 각각 저장하세요.</li>
    </ol>

    <h2>D-day 계산 기준</h2>
    <ul>
      <li><strong>D-day</strong>: 오늘을 기준으로 달력일(주말·공휴일 포함)을 셉니다. 오늘이 그날이면 D-DAY, 지난 날은 D+1처럼 표시합니다.</li>
      <li><strong>접수 D-day</strong>: 원서접수 마감일까지 남은 날입니다. 시험일보다 먼저 오는 경우가 많으니 접수 마감을 먼저 챙기세요.</li>
      <li><strong>공부 가능 주수</strong>: 공부 시작일(오늘 이전이면 오늘)부터 시험일까지 남은 일수 ÷ 7입니다.</li>
      <li><strong>일일 권장 분량</strong>: 목표 총 공부 시간 ÷ 남은 일수(올림)입니다. 하루 공부 가능 시간과 비교해 하루·총 부족분 또는 여유분을 함께 알려줍니다.</li>
    </ul>

    <h2>공식 일정은 시행기관에서 확인하세요</h2>
    <p>자격증 시험 일정과 원서접수 기간은 해마다, 회차마다 바뀝니다. 이 계산기는 확인되지 않은 일정을 지어내지 않고, 시행기관 공고를 보고 직접 입력하는 방식입니다. 아래 공식 사이트에서 최신 공고를 확인하세요.</p>
    <ul>
      <li>국가기술자격(정보처리기사·전기기사·SQLD 등): <a href="https://www.q-net.or.kr" target="_blank" rel="noopener noreferrer">Q-Net 큐넷</a></li>
      <li>컴퓨터활용능력·한국사능력검정시험 외 국가기술자격: <a href="https://license.korcham.net" target="_blank" rel="noopener noreferrer">대한상공회의소 자격평가사업단</a></li>
      <li>한국사능력검정시험: <a href="https://www.historyexam.go.kr" target="_blank" rel="noopener noreferrer">한국사능력검정시험 누리집</a></li>
      <li>TOEIC·TOEIC Speaking: <a href="https://www.toeic.co.kr" target="_blank" rel="noopener noreferrer">TOEIC 공식 사이트</a></li>
      <li>국가자격 종합 안내: <a href="https://www.hrdkorea.or.kr" target="_blank" rel="noopener noreferrer">한국산업인력공단</a></li>
    </ul>

    <h2>자격증 준비 시간을 현실적으로 잡는 법</h2>
    <ul>
      <li><strong>접수 마감을 첫 번째 D-day로</strong> 두세요. 시험 준비를 하다 접수 기간을 놓치는 일이 가장 흔합니다.</li>
      <li>필기와 실기는 일정이 다르므로 이름을 나눠 각각 저장하면 달력에서 한눈에 보입니다.</li>
      <li>목표 공부 시간은 출제 범위와 기출 회차 수를 기준으로 잡고, 하루 가능 시간보다 권장 분량이 크면 목표를 줄이거나 하루 시간을 늘리세요.</li>
      <li>공부 가능 주수는 주말을 포함한 달력일 기준입니다. 주말에 몰아서 할 계획이면 평일 권장량을 따로 계산해 두세요.</li>
    </ul>
    <p>자격증 응시료·학원비가 부담되면 <a href="/posts/2027-national-learning-card-guide/">국민내일배움카드(최대 300만 원)</a>와 <a href="/posts/2027-unemployment-benefit-guide/">실업급여</a> 제도도 함께 확인하세요.</p>

    <h2>자주 묻는 질문</h2>
    {_faq_html(CERT_DDAY_FAQ)}

    <div class="sources">
      <h2>공식 출처</h2>
      <ul>
        <li><a href="https://www.q-net.or.kr" target="_blank" rel="noopener noreferrer">Q-Net 큐넷 — 국가기술자격 시험 일정·원서접수 안내</a></li>
        <li><a href="https://license.korcham.net" target="_blank" rel="noopener noreferrer">대한상공회의소 자격평가사업단 — 컴퓨터활용능력·한국사능력검정시험 등</a></li>
        <li><a href="https://www.historyexam.go.kr" target="_blank" rel="noopener noreferrer">한국사능력검정시험 — 시험 일정·접수 안내</a></li>
        <li><a href="https://www.toeic.co.kr" target="_blank" rel="noopener noreferrer">TOEIC — 정기시험 일정·접수 안내</a></li>
      </ul>
    </div>
    <p class="calc-count">기준일 2026-12-27 · 이 계산기는 공식 시험 일정을 제공하지 않으며, 날짜는 시행기관 공고를 확인해 직접 입력해야 합니다.</p>
  </div>
</section>

<script src="/assets/calculators/cert-dday.js" defer></script>'''
    return main


# ---------------------------------------------------------------------------
# 조립: build.py 에서 호출
# ---------------------------------------------------------------------------

# ③ 국민연금 조기·연기 수령 계산기: /calculators/pension-timing/
# ---------------------------------------------------------------------------

def _pension_timing_main(site: dict, in_article_ad_html: str) -> str:
    age_options = "".join(
        f'<option value="{a}"' + (' selected' if a == 65 else '') + '>' +
        (f'{a}세 — 정상 수령 (100%)' if a == 65 else
         (f'{a}세 — {65 - a}년 조기 ({100 - (65 - a) * 6}%)' if a < 65 else
          f'{a}세 — {a - 65}년 연기 ({100 + (a - 65) * 7.2:.1f}%)')) + '</option>'
        for a in range(60, 71)
    )
    main = f'''<section class="page-head wrap">
  <nav class="breadcrumb" aria-label="위치"><a href="/">홈</a><span aria-hidden="true">›</span><a href="/calculators/">계산기</a><span aria-hidden="true">›</span><span>국민연금 조기·연기 계산기</span></nav>
  <p class="eyebrow">CALCULATOR · 2027</p>
  <h1>국민연금 조기·연기 수령 계산기 — 손익분기 나이</h1>
  <p class="lede">출생연도와 정상 수령 기준 예상 연금액, 수령 시작 나이를 넣으면 <strong>조기노령연금 감액률(1년 6%)</strong>과 <strong>연기연금 가산율(1년 7.2%)</strong>을 반영한 월 연금액, 정상 수령과 누적액이 역전되는 <strong>손익분기 나이</strong>를 계산합니다. 결과는 100% 브라우저에서만 계산합니다.</p>
  <p class="count">근거: 국민연금법 제61조·제62조·제63조 · 국민연금공단 안내 · 기준일 2027-01-01</p>
</section>

<section class="section wrap calc-layout" aria-label="국민연금 수령 시기 계산">
  <div class="calc-card">
    <h2>연금 조건 입력</h2>
    <p class="calc-card-sub">값을 바꾸면 오른쪽 결과와 아래 연령별 표가 바로 다시 계산됩니다.</p>
    <form class="calc-form" id="pt-form" novalidate>
      <div class="form-row">
        <div class="field">
          <label class="calc-label" for="pt-birth">출생연도</label>
          <div class="input-wrap">
            <input id="pt-birth" name="birth" type="number" inputmode="numeric" min="1953" max="2005" step="1" value="1969" aria-describedby="pt-birth-help">
            <span class="unit">년생</span>
          </div>
          <p class="field-help" id="pt-birth-help">출생연도에 따라 정상 지급개시연령(61~65세)이 달라집니다.</p>
        </div>
        <div class="field">
          <label class="calc-label" for="pt-base">정상 수령 기준 월 연금액</label>
          <div class="input-wrap">
            <input id="pt-base" name="base" type="text" inputmode="decimal" autocomplete="off" value="100" aria-describedby="pt-base-help">
            <span class="unit">만 원</span>
          </div>
          <p class="field-help" id="pt-base-help">부양가족연금을 뺀 본인 예상 월 연금액입니다. 국민연금공단 '내 연금 알아보기'에서 확인하세요.</p>
        </div>
      </div>

      <div class="field">
        <label class="calc-label" for="pt-age">수령 시작 나이</label>
        <div class="input-wrap">
          <select id="pt-age" name="age" aria-describedby="pt-age-help">{age_options}</select>
        </div>
        <p class="field-help" id="pt-age-help">정상 지급개시연령보다 최대 5년 빠르게(조기) 또는 최대 5년 늦게(연기) 받을 수 있습니다. 출생연도를 바꾸면 목록이 그 연령 기준으로 다시 바뀝니다.</p>
      </div>

      <div class="field">
        <label class="calc-label" for="pt-compare">누적 수령액을 비교할 나이</label>
        <div class="input-wrap">
          <input id="pt-compare" name="compare" type="number" inputmode="numeric" min="60" max="110" step="1" value="85" aria-describedby="pt-compare-help">
          <span class="unit">세</span>
        </div>
        <p class="field-help" id="pt-compare-help">본인이 생각하는 기대 수명이나 비교하고 싶은 나이를 넣어 보세요. 그 나이까지 받는 누적 연금액을 정상 수령과 비교합니다.</p>
      </div>

      <div class="calc-actions">
        <button class="btn" type="submit">계산하기</button>
        <button class="btn btn-line" type="button" id="pt-reset">초기화</button>
      </div>
      <p class="calc-error" id="pt-error" role="alert" hidden>출생연도는 1953~2005년 사이로 입력하세요.</p>
    </form>
  </div>

  <div class="calc-card result-card" aria-live="polite" aria-atomic="false">
    <p class="calc-kicker">수령 시작 나이의 월 연금액</p>
    <p class="calc-big" id="pt-big">1,000,000원</p>
    <p class="calc-sub" id="pt-sub">65세 정상 수령 · 정상 65세(100%) 기준 · 지급률 100.0%</p>
    <div class="calc-facts calc-facts-2">
      <div><span>지급률</span><strong id="pt-rate">100.0%</strong><small id="pt-rate-sub">감액·가산 없음</small></div>
      <div><span>정상 수령 대비 월 차이</span><strong id="pt-diff">0원</strong><small id="pt-diff-sub">정상 수령과 같음</small></div>
      <div><span>손익분기 나이</span><strong id="pt-be">—</strong><small id="pt-be-sub">정상 수령과 같음</small></div>
      <div><span>85세까지 누적 수령액</span><strong id="pt-cum">2억 4,000만 원</strong><small id="pt-cum-sub">85세까지 · 정상 수령 2억 4,000만 원 대비 0원</small></div>
    </div>
    <p class="calc-note" id="pt-note">출생연도와 수령 시작 나이를 바꾸면 월 연금액과 손익분기 나이가 바로 바뀝니다.</p>
    <div class="table-wrap calc-table-wrap">
      <table class="calc-table">
        <caption class="sr-only">연령별 지급률·월 연금액·손익분기 나이 비교</caption>
        <thead>
          <tr><th scope="col">수령 시작</th><th scope="col">구분</th><th scope="col" class="num">지급률</th><th scope="col" class="num">월 연금액</th><th scope="col" class="num">손익분기</th><th scope="col" class="num">85세까지 누적</th></tr>
        </thead>
        <tbody id="pt-rows">
          <tr><th scope="row">60세</th><td>조기 5년</td><td class="num">70.0%</td><td class="num">700,000원</td><td class="num">76세 8개월</td><td class="num">2억 1,000만 원</td></tr>
          <tr><th scope="row">65세</th><td>정상</td><td class="num">100.0%</td><td class="num">1,000,000원</td><td class="num">—</td><td class="num">2억 4,000만 원</td></tr>
          <tr><th scope="row">70세</th><td>연기 5년</td><td class="num">136.0%</td><td class="num">1,360,000원</td><td class="num">83세 11개월</td><td class="num">2억 4,480만 원</td></tr>
        </tbody>
      </table>
    </div>
    <p class="calc-disclaimer">※ 참고용 추정치입니다. 감액률·가산율은 부양가족연금액을 제외한 노령연금액에 적용되며, 물가변동률·소득 활동에 따른 감액·세금·건강보험료·유족연금 영향은 반영하지 않았습니다. 실제 금액은 국민연금공단(1355)에서 확인하세요.</p>
    <noscript><p class="calc-disclaimer">자바스크립트가 꺼져 있으면 위 표는 1969년생·월 100만 원·정상 65세 기준 예시만 보여 줍니다.</p></noscript>
  </div>
</section>

{in_article_ad_html}

<section class="section wrap">
  <div class="calc-guide">
    <h2>조기 감액·연기 가산, 공식 비율은 이렇습니다</h2>
    <p>국민연금 노령연금은 출생연도별 지급개시연령(61~65세)이 되면 받기 시작합니다. 이를 앞당기는 <strong>조기노령연금</strong>은 1개월 빨리 받을 때마다 0.5%(1년 6%)씩 평생 감액되고, 최대 5년 앞당기면 30%가 깎입니다. 반대로 <strong>연기연금</strong>은 1개월 늦출 때마다 0.6%(1년 7.2%)씩 평생 가산되어, 최대 5년 늦춘 70세 수령이면 36%가 오릅니다.</p>
    <div class="table-wrap">
      <table>
        <thead><tr><th>정상 개시연령 기준</th><th>조기 5년</th><th>조기 3년</th><th>조기 1년</th><th>정상</th><th>연기 1년</th><th>연기 3년</th><th>연기 5년</th></tr></thead>
        <tbody>
          <tr><td>지급률</td><td>70.0%</td><td>82.0%</td><td>94.0%</td><td>100.0%</td><td>107.2%</td><td>121.6%</td><td>136.0%</td></tr>
          <tr><td>월 100만 원 기준</td><td>70만 원</td><td>82만 원</td><td>94만 원</td><td>100만 원</td><td>107.2만 원</td><td>121.6만 원</td><td>136만 원</td></tr>
        </tbody>
      </table>
    </div>

    <h2>손익분기 나이 — 얼마나 오래 살아야 유리한가</h2>
    <p>조기 수령은 일찍 받기 시작하지만 매달 적게 받고, 연기 수령은 늦게 시작하지만 매달 많이 받습니다. 두 선택의 누적 수령액이 같아지는 나이가 <strong>손익분기 나이</strong>입니다. 정상 수령액이 월 100만 원(1969년생 이후 65세 기준)일 때, 60세 조기는 월 70만 원을 받으므로 76세 8개월쯤에 격차가 사라지고, 70세 연기는 월 136만 원을 받으므로 83세 11개월쯤에 격차가 사라집니다. 그 나이보다 오래 살면 조기 수령의 누적액이 더 크고, 일찍 생을 마치면 정상·연기 수령이 유리합니다.</p>
    <p>다만 어느 쪽이 유리한지는 금액만으로 정해지지 않습니다. 조기 수령 중 소득이 있는 업무에 종사하면 지급이 정지될 수 있고, 연기 가산분은 유족연금액에 반영되지 않으며, 연금을 더 받으면 건강보험료와 연금소득세 부담도 달라질 수 있습니다.</p>

    <h2>출생연도별 노령연금 지급개시연령</h2>
    <div class="table-wrap">
      <table>
        <thead><tr><th>출생연도</th><th>1953~1956</th><th>1957~1960</th><th>1961~1964</th><th>1965~1968</th><th>1969년 이후</th></tr></thead>
        <tbody>
          <tr><td>노령연금 개시연령</td><td>61세</td><td>62세</td><td>63세</td><td>64세</td><td>65세</td></tr>
          <tr><td>조기노령연금 개시연령</td><td>56세</td><td>57세</td><td>58세</td><td>59세</td><td>60세</td></tr>
        </tbody>
      </table>
    </div>

    <h2>계산에 넣은 기준</h2>
    <ul>
      <li><strong>조기 감액</strong>: 1개월당 0.5%(연 6%), 최대 60개월 30% 감액</li>
      <li><strong>연기 가산</strong>: 1개월당 0.6%(연 7.2%), 최대 60개월 36% 가산</li>
      <li><strong>적용 범위</strong>: 부양가족연금액을 뺀 노령연금액에 적용. 부양가족연금액은 그대로 더해집니다.</li>
      <li><strong>빠진 항목</strong>: 매년 물가변동률 조정, 정상 개시연령 이후 5년간의 소득활동 감액, 연금소득세·건강보험료, 유족연금 영향</li>
    </ul>

    <h2>자주 묻는 질문</h2>
    {_faq_html(PENSION_FAQ)}

    <div class="sources">
      <h2>공식 출처</h2>
      <ul>
        <li><a href="https://www.nps.or.kr/pnsinfo/ntpsklg/getOHAF0056M0.do?menuId=MN24001118" target="_blank" rel="noopener noreferrer">국민연금공단 — 노령연금의 종류·연기연금·조기노령연금 안내</a></li>
        <li><a href="https://www.npsonair.kr/advantages/3553" target="_blank" rel="noopener noreferrer">국민연금 온에어 — 조기노령연금과 연기연금(감액·가산율 안내)</a></li>
        <li><a href="https://www.law.go.kr/법령/국민연금법" target="_blank" rel="noopener noreferrer">국가법령정보센터 — 국민연금법 제61조·제62조·제63조(조기노령연금·지급 연기·감액)</a></li>
      </ul>
    </div>
    <p class="calc-count">기준일 2027-01-01 · 이 페이지는 일반 정보 안내이며 연금 수급에 대한 공식 자문이 아닙니다. 실제 수령액과 수급 요건은 국민연금공단(1355)에서 확인하세요.</p>
  </div>
</section>

<script src="/assets/calculators/pension-timing.js?v=20270101" defer></script>'''
    return main


# ---------------------------------------------------------------------------
# 페이지 묶음 생성
# ---------------------------------------------------------------------------

def calculator_pages(site: dict, base: str, head_block, page_shell, in_article_ad, esc):
    """(list[(relpath, html)], list[(loc, lastmod, changefreq, priority)]) 반환."""
    client = site["adsense_client"]
    ad_html = in_article_ad(client)

    pages_out: list[tuple[str, str]] = []
    sitemap: list[tuple[str, str, str, str]] = []

    # ---- 허브 /calculators/ ----
    hub_url = f"{base}/calculators/"
    hub_ld = [
        {
            "@type": "CollectionPage",
            "name": f'무료 계산기 — {site["name"]}',
            "url": hub_url,
            "description": "2026년 실수령액 계산기, 자격증 시험 D-day 계산기, 국민연금 조기·연기 수령 손익분기 계산기를 모은 무료 계산기 페이지.",
            "inLanguage": "ko-KR",
            "isPartOf": {"@type": "WebSite", "name": site["name"], "url": base + "/"},
        },
        {
            "@type": "ItemList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "연봉·월급 실수령액 계산기", "url": f"{base}/calculators/net-salary/"},
                {"@type": "ListItem", "position": 2, "name": "자격증 시험 D-day·접수 일정 계산기", "url": f"{base}/calculators/cert-dday/"},
                {"@type": "ListItem", "position": 3, "name": "국민연금 조기·연기 수령 계산기", "url": f"{base}/calculators/pension-timing/"},
            ],
        },
        _breadcrumb_ld(base, [("홈", "/"), ("계산기", "/calculators/")]),
    ]
    hub_head = head_block(
        site,
        title=f'무료 계산기 — 실수령액·자격증 D-day·국민연금 수령 시기 | {site["name"]}',
        description="2026년 연봉·월급 실수령액 계산기, 자격증 시험 D-day 계산기, 국민연금 조기·연기 수령 손익분기 계산기. 4대보험 요율과 국세청 간이세액표로 실수령액을 계산하고, 조기 감액·연기 가산과 손익분기 나이를 바로 확인합니다.",
        canonical=hub_url,
        og_type="website",
        og_image="/assets/images/og-default.jpg",
        jsonld=hub_ld,
    )
    pages_out.append(("calculators/index.html", page_shell(site, head_html=hub_head, active="calculators", main_html=_hub_main(ad_html))))
    sitemap.append((hub_url, CALC_LASTMOD, "weekly", "0.9"))

    # ---- ① 실수령액 계산기 /calculators/net-salary/ ----
    ns_url = f"{base}/calculators/net-salary/"
    ns_ld = [
        {
            "@type": "WebApplication",
            "name": "연봉·월급 실수령액 계산기 (2026)",
            "url": ns_url,
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "Any (웹 브라우저)",
            "browserRequirements": "JavaScript",
            "inLanguage": "ko-KR",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
            "description": "2026년 4대보험 요율(국민연금 4.75%, 건강보험 3.595%, 장기요양 13.14%, 고용보험 0.9%)과 국세청 근로소득 간이세액표로 연봉·월급의 월 예상 실수령액과 공제 항목별 금액을 계산합니다.",
            "publisher": {"@type": "Organization", "name": site["name"], "url": base + "/"},
        },
        _breadcrumb_ld(base, [("홈", "/"), ("계산기", "/calculators/"), ("실수령액 계산기", "/calculators/net-salary/")]),
        _faq_jsonld(NET_SALARY_FAQ),
    ]
    ns_head = head_block(
        site,
        title=f'연봉·월급 실수령액 계산기 (2026) | {site["name"]}',
        description="2026년 4대보험 요율과 국세청 근로소득 간이세액표로 연봉·월급 실수령액을 계산합니다. 비과세 식대 20만 원과 부양가족 수를 넣으면 국민연금·건강보험·장기요양·고용보험·소득세·지방소득세 공제 내역과 월 예상 실수령액이 바로 나옵니다.",
        canonical=ns_url,
        og_type="website",
        og_image="/assets/images/og-default.jpg",
        jsonld=ns_ld,
    )
    pages_out.append(("calculators/net-salary/index.html",
                      page_shell(site, head_html=ns_head, active="calculators", main_html=_net_salary_main(site, ad_html))))
    sitemap.append((ns_url, CALC_LASTMOD, "weekly", "0.9"))

    # ---- ② 자격증 D-day 계산기 /calculators/cert-dday/ ----
    cd_url = f"{base}/calculators/cert-dday/"
    cd_ld = [
        {
            "@type": "WebApplication",
            "name": "자격증 시험 D-day·접수 일정 계산기",
            "url": cd_url,
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "Any (웹 브라우저)",
            "browserRequirements": "JavaScript",
            "inLanguage": "ko-KR",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
            "description": "자격증 시험일과 원서접수 마감일을 입력하면 접수 D-day, 시험 D-day, 공부 가능 주수, 일일 권장 공부량을 계산하고 즐겨찾기(localStorage)와 달력에 저장합니다.",
            "publisher": {"@type": "Organization", "name": site["name"], "url": base + "/"},
        },
        _breadcrumb_ld(base, [("홈", "/"), ("계산기", "/calculators/"), ("자격증 D-day 계산기", "/calculators/cert-dday/")]),
        _faq_jsonld(CERT_DDAY_FAQ),
    ]
    cd_head = head_block(
        site,
        title=f'자격증 시험 D-day·접수 일정 계산기 | {site["name"]}',
        description="정보처리기사·컴활·한국사·토익 등 자격증 시험일과 원서접수 마감일을 넣으면 접수 D-day, 시험 D-day, 공부 가능 주수, 일일 권장 공부량을 바로 계산하고 즐겨찾기와 달력에 저장합니다.",
        canonical=cd_url,
        og_type="website",
        og_image="/assets/images/og-default.jpg",
        jsonld=cd_ld,
    )
    pages_out.append(("calculators/cert-dday/index.html",
                      page_shell(site, head_html=cd_head, active="calculators", main_html=_cert_dday_main(site, ad_html))))
    sitemap.append((cd_url, CALC_LASTMOD, "weekly", "0.9"))

    # ---- ③ 국민연금 조기·연기 수령 계산기 /calculators/pension-timing/ ----
    pt_url = f"{base}/calculators/pension-timing/"
    pt_ld = [
        {
            "@type": "WebApplication",
            "name": "국민연금 조기·연기 수령 계산기 — 손익분기 나이 (2027)",
            "url": pt_url,
            "applicationCategory": "FinanceApplication",
            "operatingSystem": "Any (웹 브라우저)",
            "browserRequirements": "JavaScript",
            "inLanguage": "ko-KR",
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "KRW"},
            "description": "출생연도와 예상 월 연금액, 수령 시작 나이를 넣으면 조기노령연금 감액(1개월 0.5%)·연기연금 가산(1개월 0.6%)을 반영한 월 연금액과 정상 수령 대비 손익분기 나이를 계산합니다.",
            "publisher": {"@type": "Organization", "name": site["name"], "url": base + "/"},
        },
        _breadcrumb_ld(base, [("홈", "/"), ("계산기", "/calculators/"), ("국민연금 조기·연기 계산기", "/calculators/pension-timing/")]),
        _faq_jsonld(PENSION_FAQ),
    ]
    pt_head = head_block(
        site,
        title=f'국민연금 조기·연기 수령 계산기 (손익분기 나이, 2027) | {site["name"]}',
        description="국민연금 조기노령연금 감액률(연 6%)과 연기연금 가산율(연 7.2%)로 수령 시작 나이별 월 연금액과 손익분기 나이를 계산합니다. 출생연도별 지급개시연령과 누적 수령액 비교표 포함.",
        canonical=pt_url,
        og_type="website",
        og_image="/assets/images/og-default.jpg",
        jsonld=pt_ld,
    )
    pages_out.append(("calculators/pension-timing/index.html",
                      page_shell(site, head_html=pt_head, active="calculators", main_html=_pension_timing_main(site, ad_html))))
    sitemap.append((pt_url, CALC_LASTMOD, "weekly", "0.9"))

    return pages_out, sitemap


def home_calc_section() -> str:
    """홈 상단에 넣는 '무료 계산기' 섹션 HTML."""
    return (
        '\n<section class="section wrap" aria-labelledby="calc-title">\n'
        '  <div class="section-head"><h2 id="calc-title">무료 계산기</h2>'
        '<div class="section-links"><a class="section-more" href="/calculators/">계산기 모음 <span aria-hidden="true">→</span></a></div></div>\n'
        '  <div class="calc-grid">'
        '<a class="calc-tile" href="/calculators/net-salary/">'
        '<span class="calc-tile-icon" aria-hidden="true">₩</span>'
        '<span class="calc-tile-kicker">2026 · 4대보험·간이세액표</span>'
        '<strong class="calc-tile-title">연봉·월급 실수령액 계산기</strong>'
        '<span class="calc-tile-desc">세전 연봉·월급에서 4대보험과 소득세를 뺀 월 예상 실수령액과 공제 항목별 금액을 바로 계산합니다.</span>'
        '<span class="calc-tile-more">계산해 보기 <span aria-hidden="true">→</span></span>'
        '</a>'
        '<a class="calc-tile" href="/calculators/cert-dday/">'
        '<span class="calc-tile-icon" aria-hidden="true">D-</span>'
        '<span class="calc-tile-kicker">접수·시험 D-day</span>'
        '<strong class="calc-tile-title">자격증 시험 D-day·접수 일정 계산기</strong>'
        '<span class="calc-tile-desc">시험일·접수 마감일을 넣으면 접수 D-day, 시험 D-day, 공부 가능 주수, 일일 권장 공부량을 계산하고 저장합니다.</span>'
        '<span class="calc-tile-more">계산해 보기 <span aria-hidden="true">→</span></span>'
        '</a>'
        '<a class="calc-tile" href="/calculators/pension-timing/">'
        '<span class="calc-tile-icon" aria-hidden="true">연</span>'
        '<span class="calc-tile-kicker">2027 · 조기 6% 감액·연기 7.2% 가산</span>'
        '<strong class="calc-tile-title">국민연금 조기·연기 수령 계산기</strong>'
        '<span class="calc-tile-desc">출생연도와 예상 월 연금액·수령 나이를 넣으면 월 연금액과 정상 수령 대비 손익분기 나이를 바로 계산합니다.</span>'
        '<span class="calc-tile-more">계산해 보기 <span aria-hidden="true">→</span></span>'
        '</a>'
        '</div>\n'
        '</section>\n'
    )
