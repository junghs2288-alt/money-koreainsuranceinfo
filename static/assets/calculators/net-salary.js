/* 생활지원금 노트 — 2026 연봉·월급 실수령액 계산기
   - 4대보험: 국민연금 4.75%(기준소득월액 41만~659만 원, 2026.7~2027.6),
              건강보험 3.595%, 장기요양(건강보험료의 13.14%), 고용보험 0.9% — 모두 근로자 부담분
   - 소득세: 국세청 근로소득 간이세액표(소득세법 시행령 [별표 2], 2026.2.27. 개정) 조회 + 자녀세액공제
   - 지방소득세: 근로소득세 × 10%
   순수 계산 함수는 window.SalaryCalc2026 으로 노출해 단위 테스트에서 그대로 씁니다. */
(function (root) {
  'use strict';

  var RATES = {
    year: 2026,
    asOf: '2026-12-27',
    nps: { employeeRate: 0.0475, totalRate: 0.095, minBase: 410000, maxBase: 6590000, period: '2026.7.1~2027.6.30' },
    health: { employeeRate: 0.03595, totalRate: 0.0719, minBase: 280667, minEmployeePremium: 10080, maxBase: 127725731 },
    ltc: { rateOnHealth: 0.1314 },
    employment: { employeeRate: 0.009 },
    localIncomeTaxRate: 0.10,
    mealAllowanceTaxFreeMonthly: 200000,
    withholdingTableFrom: '2026-03-01'
  };

  function toNumber(v) {
    if (typeof v === 'number') return isFinite(v) ? v : 0;
    var n = Number(String(v == null ? '' : v).replace(/[^0-9.\-]/g, ''));
    return isFinite(n) ? n : 0;
  }

  function clamp(v, lo, hi) { return Math.min(Math.max(v, lo), hi); }

  /* 원 단위 이하 절사 후 10원 미만 버림 (4대보험료·지방소득세는 10원 단위) */
  function floor10(x) { return Math.floor((x + 1e-7) / 10) * 10; }

  var TABLE = root.SALARY_TAX_TABLE_2026 || null;
  var parsedRows = null;

  function getRows() {
    if (parsedRows) return parsedRows;
    if (!TABLE || !TABLE.rows) throw new Error('2026년 간이세액표 데이터가 없습니다.');
    var flat = TABLE.rows.split(',');
    parsedRows = new Array(TABLE.rowCount);
    for (var r = 0; r < TABLE.rowCount; r++) {
      var row = new Array(11);
      for (var c = 0; c < 11; c++) row[c] = parseInt(flat[r * 11 + c], 10) || 0;
      parsedRows[r] = row;
    }
    return parsedRows;
  }

  function rowIndexFor(pay) {
    var t = TABLE.thresholds;
    var idx = 0;
    for (var i = 0; i < t.length; i++) {
      var lo = t[i][0], hi = t[i][1], step = t[i][2];
      if (pay < hi) return idx + Math.floor((pay - lo) / step);
      idx += (hi - lo) / step;
    }
    return idx - 1;
  }

  function rowValue(row, family) {
    if (family <= 11) return row[family - 1];
    var v = row[10] - (row[9] - row[10]) * (family - 11);
    return v > 0 ? v : 0;
  }

  /* 월 과세 급여(비과세 제외)와 공제대상가족 수(본인 포함) → 월 원천징수 소득세(원) */
  function withholdingIncomeTax(taxableMonthly, dependents) {
    var fam = Math.max(1, Math.round(toNumber(dependents) || 1));
    var pay = Math.max(0, Math.round(toNumber(taxableMonthly)));
    if (!TABLE) throw new Error('2026년 간이세액표 데이터가 없습니다.');
    // 표 첫 구간(770,000원) 미만은 0원, 1,060,000원 미만 구간은 별표 2에 "-"(0원)로 적혀 있음
    if (pay < TABLE.thresholds[0][0]) return 0;
    if (pay < 10000000) {
      return rowValue(getRows()[rowIndexFor(pay)], fam);
    }
    var famIdx = fam <= 11 ? fam - 1 : 10;
    var at10 = TABLE.at10m[famIdx];
    if (fam > 11) {
      at10 = at10 - (TABLE.at10m[9] - TABLE.at10m[10]) * (fam - 11);
      if (at10 < 0) at10 = 0;
    }
    if (pay === 10000000) return Math.max(0, at10);
    var extra;
    if (pay <= 14000000) extra = (pay - 10000000) * 0.98 * 0.35 + 25000;
    else if (pay <= 28000000) extra = 1397000 + (pay - 14000000) * 0.98 * 0.38;
    else if (pay <= 30000000) extra = 6610600 + (pay - 28000000) * 0.98 * 0.40;
    else if (pay <= 45000000) extra = 7394600 + (pay - 30000000) * 0.40;
    else if (pay <= 87000000) extra = 13394600 + (pay - 45000000) * 0.42;
    else extra = 31034600 + (pay - 87000000) * 0.45;
    return Math.max(0, floor10(at10 + extra));
  }

  /* 별표 2 제3호 — 8세 이상 20세 이하 자녀 수별 월 세액공제 */
  function childTaxCredit(children) {
    var n = Math.max(0, Math.round(toNumber(children)));
    if (n === 0) return 0;
    var cc = TABLE && TABLE.childCredit ? TABLE.childCredit : { '1': 20830, '2': 45830, base3: 45830, extra: 33330 };
    if (n === 1) return cc['1'];
    if (n === 2) return cc['2'];
    return cc.base3 + (n - 2) * cc.extra;
  }

  function calcNetSalary(input) {
    input = input || {};
    var annual = toNumber(input.annualSalary);
    var monthly = toNumber(input.monthlySalary);
    var useMonthly = input.mode === 'monthly' || (input.mode !== 'annual' && !annual && monthly);
    var grossMonthly, annualSalary;
    if (useMonthly) {
      grossMonthly = Math.round(monthly);
      annualSalary = grossMonthly * 12;
    } else {
      annualSalary = Math.round(annual);
      grossMonthly = Math.round(annualSalary / 12);
    }
    if (!(grossMonthly > 0)) return null;

    var dependents = clamp(Math.round(toNumber(input.dependents) || 1), 1, 20);
    var children = clamp(Math.round(toNumber(input.children) || 0), 0, 20);
    var nonTaxable = clamp(Math.round(toNumber(input.nonTaxableMonthly) || 0), 0, grossMonthly);
    var taxableMonthly = grossMonthly - nonTaxable;

    // 국민연금: 기준소득월액 × 4.75% (41만~659만 원으로 제한)
    var npsBase = clamp(taxableMonthly, RATES.nps.minBase, RATES.nps.maxBase);
    var nps = floor10(npsBase * RATES.nps.employeeRate);

    // 건강보험: 보수월액 × 3.595% (보수월액 하한 280,667원 → 근로자 최소 월 10,080원)
    var hiMin = taxableMonthly < RATES.health.minBase;
    var hiBase = clamp(taxableMonthly, RATES.health.minBase, RATES.health.maxBase);
    var health = hiMin ? RATES.health.minEmployeePremium : floor10(hiBase * RATES.health.employeeRate);

    // 장기요양: 건강보험료(근로자 부담분) × 13.14%
    var ltc = floor10(health * RATES.ltc.rateOnHealth);

    // 고용보험(실업급여): 과세 월급 × 0.9%
    var employment = floor10(taxableMonthly * RATES.employment.employeeRate);

    // 근로소득세(간이세액표) − 자녀세액공제
    var tableTax = withholdingIncomeTax(taxableMonthly, dependents);
    var creditFull = childTaxCredit(children);
    var creditApplied = Math.min(creditFull, tableTax);
    var incomeTax = Math.max(0, tableTax - creditApplied);
    var localIncomeTax = floor10(incomeTax * RATES.localIncomeTaxRate);

    var insuranceTotal = nps + health + ltc + employment;
    var taxTotal = incomeTax + localIncomeTax;
    var totalDeductions = insuranceTotal + taxTotal;
    var netMonthly = grossMonthly - totalDeductions;

    return {
      mode: useMonthly ? 'monthly' : 'annual',
      grossMonthly: grossMonthly,
      annualSalary: annualSalary,
      nonTaxableMonthly: nonTaxable,
      taxableMonthly: taxableMonthly,
      dependents: dependents,
      children: children,
      nps: { base: npsBase, rate: RATES.nps.employeeRate, amount: nps, capped: taxableMonthly > RATES.nps.maxBase, floored: taxableMonthly < RATES.nps.minBase },
      health: { base: hiBase, rate: RATES.health.employeeRate, amount: health, minimumApplied: hiMin },
      ltc: { basis: health, rate: RATES.ltc.rateOnHealth, amount: ltc },
      employment: { base: taxableMonthly, rate: RATES.employment.employeeRate, amount: employment },
      insuranceTotal: insuranceTotal,
      incomeTax: { tableAmount: tableTax, childCredit: creditApplied, amount: incomeTax },
      localIncomeTax: localIncomeTax,
      taxTotal: taxTotal,
      totalDeductions: totalDeductions,
      netMonthly: netMonthly,
      netAnnual: netMonthly * 12,
      effectiveRate: grossMonthly > 0 ? totalDeductions / grossMonthly : 0
    };
  }

  root.SalaryCalc2026 = {
    RATES: RATES,
    calcNetSalary: calcNetSalary,
    withholdingIncomeTax: withholdingIncomeTax,
    childTaxCredit: childTaxCredit,
    floor10: floor10,
    _getRows: getRows
  };

  /* ------------------------------------------------------------------ DOM */
  function fmt(n) { return Math.round(n).toLocaleString('ko-KR'); }
  function fmtWon(n) { return fmt(n) + '원'; }
  function parseAmount(str) {
    var digits = String(str == null ? '' : str).replace(/[^0-9]/g, '');
    return digits ? Math.round(Number(digits)) : 0;
  }

  function initNetSalaryPage() {
    if (typeof document === 'undefined') return;
    var form = document.getElementById('ns-form');
    if (!form || !root.SalaryCalc2026) return;

    var amountEl = document.getElementById('ns-amount');
    var amountLabel = document.getElementById('ns-amount-label');
    var amountHelp = document.getElementById('ns-amount-help');
    var nontaxEl = document.getElementById('ns-nontax');
    var depsEl = document.getElementById('ns-deps');
    var childrenEl = document.getElementById('ns-children');
    var chipsAnnual = document.getElementById('ns-chips-annual');
    var chipsMonthly = document.getElementById('ns-chips-monthly');
    var chipsNontax = document.getElementById('ns-chips-nontax');
    var resetBtn = document.getElementById('ns-reset');

    var outMonthly = document.getElementById('ns-result-monthly');
    var outAnnual = document.getElementById('ns-result-annual');
    var outRate = document.getElementById('ns-result-rate');
    var outGross = document.getElementById('ns-fact-gross');
    var outTaxable = document.getElementById('ns-fact-taxable');
    var outDeduct = document.getElementById('ns-fact-deduct');
    var outBody = document.getElementById('ns-breakdown');
    var outNote = document.getElementById('ns-result-note');
    var outError = document.getElementById('ns-error');
    if (!amountEl || !outMonthly || !outBody) return;

    /* GA4 — 계산기 사용 이벤트(페이지당 1회)와 초기화 이벤트. 실패해도 계산기는 그대로 동작합니다. */
    var useTracked = false;
    var lastResetAt = 0;
    function trackCalc(eventName) {
      try {
        if (typeof gtag === 'function') {
          gtag('event', eventName, { calculator_name: 'net-salary', site_sub: 'money' });
        }
      } catch (e) { /* analytics must never break the calculator */ }
    }
    function trackUse() {
      if (useTracked) return;
      useTracked = true;
      trackCalc('calculator_use');
    }
    function trackReset() {
      var now = Date.now();
      if (now - lastResetAt < 1000) return;
      lastResetAt = now;
      trackCalc('calculator_reset');
    }

    var modeRadios = form.querySelectorAll('input[name="ns-mode"]');
    var mode = 'annual';

    function getMode() {
      for (var i = 0; i < modeRadios.length; i++) if (modeRadios[i].checked) return modeRadios[i].value;
      return 'annual';
    }

    function readInputs() {
      var amount = parseAmount(amountEl.value);
      return {
        mode: mode,
        annualSalary: mode === 'annual' ? amount : 0,
        monthlySalary: mode === 'monthly' ? amount : 0,
        nonTaxableMonthly: parseAmount(nontaxEl ? nontaxEl.value : 0),
        dependents: depsEl ? parseInt(depsEl.value, 10) : 1,
        children: childrenEl ? parseInt(childrenEl.value, 10) : 0
      };
    }

    function noteForNps(r) {
      if (r.nps.capped) return '기준소득월액 상한 6,590,000원 적용 × 4.75%';
      if (r.nps.floored) return '기준소득월액 하한 410,000원 적용 × 4.75%';
      return '기준소득월액 ' + fmtWon(r.nps.base) + ' × 4.75%';
    }

    function row(label, amount, basis, cls) {
      return '<tr' + (cls ? ' class="' + cls + '"' : '') + '><th scope="row">' + label + '</th>' +
        '<td class="num">' + fmtWon(amount) + '</td>' +
        '<td class="num">' + fmtWon(amount * 12) + '</td>' +
        '<td class="basis">' + basis + '</td></tr>';
    }

    function update() {
      var res = root.SalaryCalc2026.calcNetSalary(readInputs());
      if (!res) {
        if (outError) outError.hidden = false;
        outMonthly.textContent = '금액을 입력하세요';
        outAnnual.textContent = '';
        if (outRate) outRate.textContent = '';
        if (outGross) outGross.textContent = '—';
        if (outTaxable) outTaxable.textContent = '—';
        if (outDeduct) outDeduct.textContent = '—';
        outBody.innerHTML = '';
        if (outNote) outNote.textContent = '';
        return false;
      }
      if (outError) outError.hidden = true;

      outMonthly.textContent = fmtWon(res.netMonthly);
      outAnnual.textContent = '연 예상 실수령액 ' + fmtWon(res.netAnnual);
      if (outRate) outRate.textContent = '공제율 ' + (res.effectiveRate * 100).toFixed(1) + '%';
      if (outGross) outGross.textContent = fmtWon(res.grossMonthly);
      if (outTaxable) outTaxable.textContent = fmtWon(res.taxableMonthly);
      if (outDeduct) outDeduct.textContent = fmtWon(res.totalDeductions);

      var taxBasis = '간이세액표(2026.2.27. 개정) · 공제대상가족 ' + res.dependents + '명';
      if (res.taxableMonthly < 1060000) taxBasis = '과세 월급 106만 원 미만 — 간이세액표 0원 구간';
      if (res.incomeTax.childCredit > 0) taxBasis += ' − 자녀세액공제 ' + fmtWon(res.incomeTax.childCredit);
      var rows = '';
      rows += row('국민연금', res.nps.amount, noteForNps(res));
      rows += row('건강보험', res.health.amount,
        res.health.minimumApplied ? '보수월액 하한 적용 — 근로자 최소 월 10,080원' : '과세 월급 ' + fmtWon(res.taxableMonthly) + ' × 3.595%');
      rows += row('장기요양보험', res.ltc.amount, '건강보험료 ' + fmtWon(res.ltc.basis) + ' × 13.14%');
      rows += row('고용보험', res.employment.amount, '과세 월급 ' + fmtWon(res.taxableMonthly) + ' × 0.9%');
      rows += row('근로소득세', res.incomeTax.amount, taxBasis);
      rows += row('지방소득세', res.localIncomeTax, '근로소득세 ' + fmtWon(res.incomeTax.amount) + ' × 10%');
      outBody.innerHTML = rows;

      var foot = document.getElementById('ns-breakdown-foot');
      if (foot) {
        foot.innerHTML =
          '<tr><th scope="row">공제 합계</th><td class="num">' + fmtWon(res.totalDeductions) + '</td>' +
          '<td class="num">' + fmtWon(res.totalDeductions * 12) + '</td>' +
          '<td class="basis">4대보험 ' + fmtWon(res.insuranceTotal) + ' + 세금 ' + fmtWon(res.taxTotal) + '</td></tr>' +
          '<tr><th scope="row">월 예상 실수령액</th><td class="num">' + fmtWon(res.netMonthly) + '</td>' +
          '<td class="num">' + fmtWon(res.netAnnual) + '</td>' +
          '<td class="basis">세전 월급 ' + fmtWon(res.grossMonthly) + ' − 공제 ' + fmtWon(res.totalDeductions) + '</td></tr>';
      }
      if (outNote) {
        outNote.textContent = '세전 월급 ' + fmtWon(res.grossMonthly) + '원 − 공제 합계 ' + fmtWon(res.totalDeductions) +
          '원 = 월 실수령 ' + fmtWon(res.netMonthly) + '원 (연 ' + fmtWon(res.netAnnual) + '원)';
      }
      return true;
    }

    function setMode(next, convert) {
      if (next !== 'annual' && next !== 'monthly') return;
      var prev = mode;
      mode = next;
      if (convert && prev !== next) {
        var v = parseAmount(amountEl.value);
        if (v > 0) {
          amountEl.value = String(next === 'monthly' ? Math.round(v / 12) : v * 12);
        }
      }
      if (amountLabel) amountLabel.textContent = next === 'annual' ? '연봉 (세전)' : '월급 (세전)';
      if (amountHelp) amountHelp.textContent = next === 'annual'
        ? '연봉을 12개월로 나눠 월 세전급여를 계산합니다. (퇴직금 별도 기준)'
        : '월급 × 12를 연봉으로 환산해 계산합니다.';
      if (chipsAnnual) chipsAnnual.hidden = next !== 'annual';
      if (chipsMonthly) chipsMonthly.hidden = next !== 'monthly';
      return update();
    }

    for (var i = 0; i < modeRadios.length; i++) {
      modeRadios[i].addEventListener('change', function () {
        if (setMode(getMode(), true)) trackUse();
      });
    }

    function bindChips(container, onPick) {
      if (!container) return;
      container.addEventListener('click', function (ev) {
        var btn = ev.target.closest ? ev.target.closest('button[data-value]') : null;
        if (!btn) return;
        onPick(btn.getAttribute('data-value'));
      });
    }
    bindChips(chipsAnnual, function (v) { amountEl.value = v; if (update()) trackUse(); });
    bindChips(chipsMonthly, function (v) { amountEl.value = v; if (update()) trackUse(); });
    bindChips(chipsNontax, function (v) { if (nontaxEl) nontaxEl.value = v; if (update()) trackUse(); });

    form.addEventListener('input', function (ev) {
      if (ev.target && ev.target.name === 'ns-mode') return;
      if (update()) trackUse();
    });
    form.addEventListener('submit', function (ev) { ev.preventDefault(); if (update()) trackUse(); });
    amountEl.addEventListener('blur', function () {
      var v = parseAmount(amountEl.value);
      amountEl.value = v ? fmt(v) : '';
    });
    if (nontaxEl) {
      nontaxEl.addEventListener('blur', function () {
        var v = parseAmount(nontaxEl.value);
        nontaxEl.value = v ? fmt(v) : '0';
      });
    }
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        var def = mode === 'annual' ? 50000000 : 4166667;
        amountEl.value = fmt(def);
        if (nontaxEl) nontaxEl.value = '200,000';
        if (depsEl) depsEl.value = '1';
        if (childrenEl) childrenEl.value = '0';
        update();
        trackReset();
      });
    }

    /* 초기 표시: 값이 비어 있으면 연봉 5,000만 원 예시로 시작 */
    if (!amountEl.value) amountEl.value = '50,000,000';
    if (getMode() === 'monthly') { mode = 'monthly'; setMode('monthly', false); } else { setMode('annual', false); }
  }

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initNetSalaryPage);
    else initNetSalaryPage();
  }
})(typeof window !== 'undefined' ? window : globalThis);
