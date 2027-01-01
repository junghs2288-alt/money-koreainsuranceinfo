/* 생활지원금 노트 — 국민연금 조기·연기 수령 손익분기 계산기 (2027)
   - 조기노령연금: 1개월 당 0.5%(연 6%) 감액, 최대 5년(60개월) 30% 감액 (국민연금법 제61조·제63조)
   - 연기연금: 1개월 당 0.6%(연 7.2%) 가산, 최대 5년(60개월) 36% 가산 (국민연금법 제62조)
   - 노령연금 지급개시연령(출생연도별): 1953~56년생 61세, 1957~60년생 62세,
     1961~64년생 63세, 1965~68년생 64세, 1969년생 이후 65세 (국민연금법 부칙 제8조)
   - 부양가족연금액은 감액·가산 대상에서 제외하며, 물가변동률·세금·건강보험료는 반영하지 않습니다.
   순수 계산 함수는 window.PensionTiming 으로 노출해 단위 테스트에서 그대로 씁니다. */
(function (root) {
  'use strict';

  var RULES = {
    asOf: '2027-01-01',
    earlyPerMonth: 0.005,   /* 조기 1개월당 0.5% 감액 */
    latePerMonth: 0.006,    /* 연기 1개월당 0.6% 가산 */
    maxMonths: 60           /* 최대 5년 */
  };

  function normalAgeFor(birthYear) {
    var y = Number(birthYear);
    if (!isFinite(y) || y < 1900) return 65;
    if (y <= 1952) return 60;
    if (y <= 1956) return 61;
    if (y <= 1960) return 62;
    if (y <= 1964) return 63;
    if (y <= 1968) return 64;
    return 65;
  }

  function toNumber(v) {
    if (typeof v === 'number') return isFinite(v) ? v : 0;
    var n = Number(String(v == null ? '' : v).replace(/[^0-9.\-]/g, ''));
    return isFinite(n) ? n : 0;
  }

  function round1(x) { return Math.round(x * 10) / 10; }

  /* 지급률: 정상 개시연령 대비 배수 (예: 60세 조기 = 0.7, 70세 연기 = 1.36) */
  function rateFor(startAge, normalAge) {
    var months = Math.round((startAge - normalAge) * 12);
    if (months > RULES.maxMonths) months = RULES.maxMonths;
    if (months < -RULES.maxMonths) months = -RULES.maxMonths;
    if (months === 0) return { rate: 1, months: 0, kind: 'normal' };
    if (months < 0) return { rate: 1 + RULES.earlyPerMonth * months, months: months, kind: 'early' };
    return { rate: 1 + RULES.latePerMonth * months, months: months, kind: 'late' };
  }

  /* 정상 수령 대비 누적 수령액이 같아지는 나이(년, 소수) */
  function breakEvenAge(startAge, normalAge, rate) {
    if (!(rate > 0) || rate === 1) return null;
    var x;
    if (startAge < normalAge) {
      x = (normalAge - rate * startAge) / (1 - rate);
    } else {
      x = (rate * startAge - normalAge) / (rate - 1);
    }
    return x;
  }

  function fmtAgeMonths(years) {
    if (years === null || years === undefined || !isFinite(years)) return '';
    var totalMonths = Math.round(years * 12);
    var y = Math.floor(totalMonths / 12);
    var m = totalMonths % 12;
    return y + '세' + (m > 0 ? ' ' + m + '개월' : '');
  }

  /* 누적 수령액(원): startAge 부터 compareAge 까지 매월 (compareAge-startAge)*12 회 */
  function cumulative(baseMonthly, rate, startAge, compareAge) {
    var months = Math.max(0, Math.round((compareAge - startAge) * 12));
    return baseMonthly * rate * months;
  }

  function calcPension(input) {
    input = input || {};
    var birthYear = Math.round(toNumber(input.birthYear) || 1969);
    var normalAge = normalAgeFor(birthYear);
    var baseMan = Math.max(0, toNumber(input.baseMonthly));
    var startAge = Math.round(toNumber(input.startAge) || normalAge);
    var minAge = normalAge - 5;
    var maxAge = normalAge + 5;
    if (startAge < minAge) startAge = minAge;
    if (startAge > maxAge) startAge = maxAge;
    var compareAge = Math.round(toNumber(input.compareAge) || 85);
    if (compareAge < 60) compareAge = 60;
    if (compareAge > 110) compareAge = 110;

    var rr = rateFor(startAge, normalAge);
    var rate = rr.rate;
    var monthly = baseMan * rate;
    var diff = monthly - baseMan;
    var be = breakEvenAge(startAge, normalAge, rate);
    var cumMine = cumulative(baseMan, rate, startAge, compareAge);
    var cumNormal = cumulative(baseMan, 1, normalAge, compareAge);
    var cumDiff = cumMine - cumNormal;

    var rows = [];
    for (var a = minAge; a <= maxAge; a++) {
      var r = rateFor(a, normalAge);
      var beRow = breakEvenAge(a, normalAge, r.rate);
      rows.push({
        age: a, kind: r.kind, rate: r.rate,
        monthly: baseMan * r.rate,
        breakEven: beRow,
        cumToCompare: cumulative(baseMan, r.rate, a, compareAge)
      });
    }

    return {
      birthYear: birthYear, normalAge: normalAge, minAge: minAge, maxAge: maxAge,
      baseMonthly: baseMan, startAge: startAge, compareAge: compareAge,
      kind: rr.kind, months: rr.months, rate: rate,
      monthly: monthly, monthlyDiff: diff,
      breakEven: be, breakEvenText: be === null ? '' : fmtAgeMonths(be),
      cumMine: cumMine, cumNormal: cumNormal, cumDiff: cumDiff,
      rows: rows
    };
  }

  /* ---------------- DOM ---------------- */
  function wonStr(manWon) {
    /* 만원 단위 -> 원 단위 문자열 (소수점 버림) */
    var won = Math.round(manWon * 10000);
    return String(won).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '원';
  }

  function manWonStr(v) {
    var r = Math.round(v * 10) / 10;
    var s = Math.abs(r - Math.round(r)) < 1e-9 ? String(Math.round(r)) : r.toFixed(1);
    return s.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '만 원';
  }

  /* 만원 단위 -> '2억 4,000만 원' 처럼 읽기 쉬운 표기 */
  function bigWonStr(man) {
    var neg = man < 0;
    man = Math.abs(man);
    var eok = Math.floor(man / 10000 + 1e-9);
    var rem = Math.round((man - eok * 10000) * 10) / 10;
    var s;
    if (eok > 0 && rem > 0) s = eok + '억 ' + manWonStr(rem);
    else if (eok > 0) s = eok + '억 원';
    else s = manWonStr(rem);
    return (neg ? '−' : '') + s;
  }

  function pctStr(rate) {
    return (Math.round(rate * 1000) / 10).toFixed(1) + '%';
  }

  function initDom() {
    var form = document.getElementById('pt-form');
    if (!form) return;
    var birthEl = document.getElementById('pt-birth');
    var baseEl = document.getElementById('pt-base');
    var ageEl = document.getElementById('pt-age');
    var compareEl = document.getElementById('pt-compare');
    var errEl = document.getElementById('pt-error');

    var outBig = document.getElementById('pt-big');
    var outSub = document.getElementById('pt-sub');
    var outRate = document.getElementById('pt-rate');
    var outRateSub = document.getElementById('pt-rate-sub');
    var outDiff = document.getElementById('pt-diff');
    var outDiffSub = document.getElementById('pt-diff-sub');
    var outBe = document.getElementById('pt-be');
    var outBeSub = document.getElementById('pt-be-sub');
    var outCum = document.getElementById('pt-cum');
    var outCumSub = document.getElementById('pt-cum-sub');
    var outNote = document.getElementById('pt-note');
    var outRows = document.getElementById('pt-rows');
    var outBaseLabel = document.getElementById('pt-base-label');

    var useTracked = false;
    var lastResetAt = 0;
    function trackCalc(eventName) {
      try {
        if (typeof gtag === 'function') {
          gtag('event', eventName, { calculator_name: 'pension-timing', site_sub: 'money' });
        }
      } catch (e) { /* analytics must never break the calculator */ }
    }
    function trackUse() { if (useTracked) return; useTracked = true; trackCalc('calculator_use'); }
    function trackReset() {
      var now = Date.now();
      if (now - lastResetAt < 1000) return;
      lastResetAt = now;
      trackCalc('calculator_reset');
    }

    /* 주소 파라미터: ?birth=1969&base=100&age=62&compare=85 */
    try {
      var params = new URLSearchParams(root.location ? root.location.search : '');
      if (params.get('birth')) birthEl.value = params.get('birth');
      if (params.get('base')) baseEl.value = params.get('base');
      if (params.get('compare')) compareEl.value = params.get('compare');
    } catch (e) { /* ignore */ }

    function buildAgeOptions(normalAge, selected) {
      var html = '';
      for (var a = normalAge - 5; a <= normalAge + 5; a++) {
        var label;
        if (a === normalAge) label = a + '세 — 정상 수령 (100%)';
        else if (a < normalAge) label = a + '세 — ' + (normalAge - a) + '년 조기 (' + (100 - (normalAge - a) * 6) + '%)';
        else label = a + '세 — ' + (a - normalAge) + '년 연기 (' + (100 + (a - normalAge) * 7.2).toFixed(1) + '%)';
        html += '<option value="' + a + '"' + (a === selected ? ' selected' : '') + '>' + label + '</option>';
      }
      ageEl.innerHTML = html;
    }

    var initialAge = null;
    try {
      var p2 = new URLSearchParams(root.location ? root.location.search : '');
      if (p2.get('age')) initialAge = Math.round(toNumber(p2.get('age')));
    } catch (e) { /* ignore */ }
    var startedAge = initialAge || normalAgeFor(toNumber(birthEl.value));

    function rebuildAges() {
      var normal = normalAgeFor(toNumber(birthEl.value));
      var cur = Math.round(toNumber(ageEl.value));
      if (!cur) cur = normal;
      if (cur < normal - 5) cur = normal - 5;
      if (cur > normal + 5) cur = normal + 5;
      if (ageEl.options.length !== 11) buildAgeOptions(normal, cur);
      else {
        /* 출생연도가 바뀌면 옵션 라벨(나이)을 다시 채웁니다 */
        var prev = cur;
        for (var i = 0; i < ageEl.options.length; i++) {
          var a = normal - 5 + i;
          var opt = ageEl.options[i];
          opt.value = a;
          opt.textContent = (a === normal) ? a + '세 — 정상 수령 (100%)' :
            (a < normal ? a + '세 — ' + (normal - a) + '년 조기 (' + (100 - (normal - a) * 6) + '%)'
                       : a + '세 — ' + (a - normal) + '년 연기 (' + (100 + (a - normal) * 7.2).toFixed(1) + '%)');
        }
        ageEl.value = String(prev);
      }
    }

    function render() {
      var birth = Math.round(toNumber(birthEl.value));
      if (birth < 1953 || birth > 2005) {
        if (errEl) { errEl.hidden = false; errEl.textContent = '출생연도는 1953~2005년 사이로 입력하세요.'; }
        return false;
      }
      if (errEl) errEl.hidden = true;
      var base = toNumber(baseEl.value);
      if (base < 0) base = 0;
      if (ageEl.options.length !== 11) buildAgeOptions(normalAgeFor(birth), normalAgeFor(birth));

      var r = calcPension({
        birthYear: birth, baseMonthly: base,
        startAge: toNumber(ageEl.value), compareAge: toNumber(compareEl.value)
      });

      if (outBig) outBig.textContent = wonStr(r.monthly);
      if (outSub) {
        var kindLabel = r.kind === 'early' ? '조기 수령' : (r.kind === 'late' ? '연기 수령' : '정상 수령');
        outSub.textContent = r.startAge + '세 ' + kindLabel + ' · 정상 ' + r.normalAge + '세(100%) 기준 · 지급률 ' + pctStr(r.rate);
      }
      if (outRate) outRate.textContent = pctStr(r.rate);
      if (outRateSub) outRateSub.textContent = r.kind === 'early' ? '1년당 6% 감액 (최대 30%)' : (r.kind === 'late' ? '1년당 7.2% 가산 (최대 36%)' : '감액·가산 없음');
      if (outDiff) {
        var sign = r.monthlyDiff > 0 ? '+' : (r.monthlyDiff < 0 ? '−' : '');
        outDiff.textContent = sign + wonStr(Math.abs(r.monthlyDiff));
      }
      if (outDiffSub) outDiffSub.textContent = r.monthlyDiff === 0 ? '정상 수령과 같음' : '월 기준 정상 수령 대비';
      if (outBe) outBe.textContent = r.breakEvenText || '—';
      if (outBeSub) outBeSub.textContent = r.breakEvenText ? '정상 수령 누적액을 따라잡는 나이' : '정상 수령과 같음';
      if (outCum) outCum.textContent = bigWonStr(r.cumMine);
      if (outCumSub) {
        var sign2 = r.cumDiff > 0 ? '+' : (r.cumDiff < 0 ? '−' : '');
        outCumSub.textContent = r.compareAge + '세까지 · 정상 수령 ' + bigWonStr(r.cumNormal) + ' 대비 ' + sign2 + bigWonStr(Math.abs(r.cumDiff));
      }
      if (outBaseLabel) outBaseLabel.textContent = r.normalAge + '세 정상 수령 기준';
      if (outNote) {
        outNote.textContent = '예: ' + r.birthYear + '년생은 ' + r.normalAge + '세가 정상 수령 나이입니다. ' + r.startAge + '세부터 받으면 월 ' +
          manWonStr(r.monthly) + '을 ' + r.compareAge + '세까지 ' + bigWonStr(r.cumMine) + ' 받습니다. ' +
          (r.breakEvenText ? '정상 수령(' + manWonStr(r.baseMonthly) + ')과 누적액이 같아지는 나이는 ' + r.breakEvenText + '입니다.' : '정상 수령과 월 금액이 같습니다.');
      }
      if (outRows) {
        var html = '';
        r.rows.forEach(function (row) {
          var label = row.kind === 'early' ? '조기 ' + (r.normalAge - row.age) + '년' : (row.kind === 'late' ? '연기 ' + (row.age - r.normalAge) + '년' : '정상');
          var cls = row.age === r.startAge ? ' class="is-current"' : '';
          html += '<tr' + cls + '><th scope="row">' + row.age + '세</th><td>' + label + '</td>' +
            '<td class="num">' + pctStr(row.rate) + '</td>' +
            '<td class="num">' + wonStr(row.monthly) + '</td>' +
            '<td class="num">' + (row.breakEven ? fmtAgeMonths(row.breakEven) : '—') + '</td>' +
            '<td class="num">' + bigWonStr(row.cumToCompare) + '</td></tr>';
        });
        outRows.innerHTML = html;
      }
      return r;
    }

    birthEl.addEventListener('input', function () {
      var normal = normalAgeFor(toNumber(birthEl.value));
      if (normal >= 60 && normal <= 65) {
        /* 새 정상 나이 기준으로 선택 나이를 유지/보정 */
        var cur = Math.round(toNumber(ageEl.value));
        var off = cur ? cur - normalAgeFor(lastBirth) : 0;
        if (!isFinite(off)) off = 0;
        lastBirth = Math.round(toNumber(birthEl.value));
        rebuildAges();
        ageEl.value = String(Math.min(normal + 5, Math.max(normal - 5, normal + off)));
      }
      if (render()) trackUse();
    });
    var lastBirth = Math.round(toNumber(birthEl.value));

    form.addEventListener('submit', function (e) { e.preventDefault(); if (render()) trackUse(); });
    form.addEventListener('change', function () { if (render()) trackUse(); });

    var resetEl = document.getElementById('pt-reset');
    if (resetEl) {
      resetEl.addEventListener('click', function () {
        birthEl.value = '1969';
        baseEl.value = '100';
        compareEl.value = '85';
        lastBirth = 1969;
        buildAgeOptions(normalAgeFor(1969), 65);
        render();
        trackReset();
      });
    }

    /* 초기: 출생연도에 맞는 나이 옵션을 다시 채우고, ?age 가 없으면 정상 나이를 선택합니다 */
    rebuildAges();
    var normalInit = normalAgeFor(toNumber(birthEl.value));
    if (initialAge && initialAge >= normalInit - 5 && initialAge <= normalInit + 5) {
      ageEl.value = String(initialAge);
    } else {
      ageEl.value = String(normalInit);
    }
    render();
  }

  var api = {
    RULES: RULES,
    normalAgeFor: normalAgeFor,
    rateFor: rateFor,
    breakEvenAge: breakEvenAge,
    fmtAgeMonths: fmtAgeMonths,
    calcPension: calcPension,
    cumulative: cumulative
  };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  root.PensionTiming = api;

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initDom);
    else initDom();
  }
})(typeof window !== 'undefined' ? window : this);
