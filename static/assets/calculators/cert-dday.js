/* 생활지원금 노트 — 자격증 시험 D-day · 접수 일정 계산기
   - 시험일·원서접수 마감일·공부 시작일·목표 공부 시간을 넣으면
     접수 D-day, 시험 D-day, 공부 가능 주수, 일일 권장 분량을 계산합니다.
   - 공식 시험 일정은 제공하지 않습니다(시행기관 공고를 직접 확인해 입력).
   - 즐겨찾기는 브라우저 localStorage 에만 저장되며 서버로 보내지 않습니다. */
(function (root) {
  'use strict';

  var DAY_MS = 86400000;
  var STORAGE_KEY = 'money_cert_dday_v1';
  var WEEKDAYS = ['일', '월', '화', '수', '목', '금', '토'];

  function pad2(n) { return (n < 10 ? '0' : '') + n; }

  function parseISO(s) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(s == null ? '' : s).trim());
    if (!m) return null;
    var y = Number(m[1]), mo = Number(m[2]), d = Number(m[3]);
    var t = new Date(Date.UTC(y, mo - 1, d));
    if (t.getUTCFullYear() !== y || t.getUTCMonth() !== mo - 1 || t.getUTCDate() !== d) return null;
    return { y: y, m: mo, d: d };
  }

  function toUTC(s) {
    var p = parseISO(s);
    return p ? Date.UTC(p.y, p.m - 1, p.d) : null;
  }

  function todayISO(date) {
    var d = date || new Date();
    return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate());
  }

  function daysBetween(fromISO, toISOStr) {
    var a = toUTC(fromISO), b = toUTC(toISOStr);
    if (a === null || b === null) return null;
    return Math.round((b - a) / DAY_MS);
  }

  function weekdayOf(iso) {
    var t = toUTC(iso);
    return t === null ? null : new Date(t).getUTCDay();
  }

  /* 2027-02-28 -> "2027.02.28 (일)" */
  function formatDateKo(iso) {
    var p = parseISO(iso);
    if (!p) return '';
    return p.y + '.' + pad2(p.m) + '.' + pad2(p.d) + ' (' + WEEKDAYS[weekdayOf(iso)] + ')';
  }

  function ddayLabel(diff) {
    if (diff === null || diff === undefined || !isFinite(diff)) return '—';
    if (diff === 0) return 'D-DAY';
    if (diff > 0) return 'D-' + diff;
    return 'D+' + (-diff);
  }

  /* 핵심 계산: 모든 입력은 문자열(YYYY-MM-DD)·숫자, todayISO 로 기준일 고정 가능 */
  function calcCert(input) {
    input = input || {};
    var today = parseISO(input.todayISO) ? input.todayISO : todayISO();
    var examDate = parseISO(input.examDate) ? input.examDate : '';
    var regDeadline = parseISO(input.regDeadline) ? input.regDeadline : '';
    var startDate = parseISO(input.startDate) ? input.startDate : today;
    var totalHours = Math.max(0, Number(input.totalHours) || 0);
    var dailyMinutesAvail = Math.max(0, Number(input.dailyMinutes) || 0);

    var examDiff = examDate ? daysBetween(today, examDate) : null;
    var regDiff = regDeadline ? daysBetween(today, regDeadline) : null;
    var startAhead = daysBetween(today, startDate);
    var effectiveStart = (startAhead !== null && startAhead > 0) ? startDate : today;

    var studyDays = null;
    var studyWeeks = null;
    if (examDate) {
      studyDays = Math.max(0, daysBetween(effectiveStart, examDate));
      studyWeeks = Math.round((studyDays / 7) * 10) / 10;
    }

    var totalMinutes = Math.round(totalHours * 60);
    var dailyNeeded = null;
    if (studyDays !== null && examDiff !== null && examDiff >= 0) {
      dailyNeeded = studyDays > 0 ? Math.ceil(totalMinutes / studyDays) : totalMinutes;
    }

    var totalCapacity = (studyDays !== null && examDiff !== null && examDiff >= 0) ? dailyMinutesAvail * studyDays : null;
    var totalGap = totalCapacity !== null ? totalCapacity - totalMinutes : null; // + 여유, - 부족
    var dailyGap = dailyNeeded !== null ? dailyMinutesAvail - dailyNeeded : null;

    return {
      today: today,
      examDate: examDate,
      regDeadline: regDeadline,
      startDate: startDate,
      effectiveStart: effectiveStart,
      examDiff: examDiff,
      examLabel: ddayLabel(examDiff),
      regDiff: regDiff,
      regLabel: ddayLabel(regDiff),
      examPast: examDiff !== null && examDiff < 0,
      examToday: examDiff === 0,
      regPast: regDiff !== null && regDiff < 0,
      regToday: regDiff === 0,
      studyDays: studyDays,
      studyWeeks: studyWeeks,
      totalHours: totalHours,
      totalMinutes: totalMinutes,
      dailyMinutesAvail: dailyMinutesAvail,
      dailyNeeded: dailyNeeded,
      dailyGap: dailyGap,
      totalCapacity: totalCapacity,
      totalGap: totalGap,
      canFinish: totalGap !== null ? totalGap >= 0 : null,
      valid: !!examDate
    };
  }

  root.CertDdayCalc = {
    STORAGE_KEY: STORAGE_KEY,
    parseISO: parseISO,
    todayISO: todayISO,
    daysBetween: daysBetween,
    weekdayOf: weekdayOf,
    formatDateKo: formatDateKo,
    ddayLabel: ddayLabel,
    calcCert: calcCert
  };

  /* ------------------------------------------------------------------ DOM */
  function fmt(n) { return Math.round(n).toLocaleString('ko-KR'); }
  function fmtMinutes(min) {
    if (min === null || min === undefined || !isFinite(min)) return '—';
    min = Math.round(min);
    if (min < 60) return min + '분';
    var h = Math.floor(min / 60), m = min % 60;
    if (h >= 24) {
      var d = Math.floor(h / 24), rh = h % 24;
      return (m === 0 && rh === 0) ? d + '일' : d + '일 ' + (rh ? rh + '시간 ' : '') + (m ? m + '분' : '');
    }
    return m === 0 ? h + '시간' : h + '시간 ' + m + '분';
  }

  function loadSaved() {
    try {
      var raw = root.localStorage ? root.localStorage.getItem(STORAGE_KEY) : null;
      var arr = raw ? JSON.parse(raw) : [];
      return Array.isArray(arr) ? arr.filter(function (x) { return x && x.examDate; }) : [];
    } catch (e) { return []; }
  }

  function persistSaved(list) {
    try {
      if (root.localStorage) root.localStorage.setItem(STORAGE_KEY, JSON.stringify(list));
      return true;
    } catch (e) { return false; }
  }

  function makeId() {
    return 'c' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
  }

  function initCertDdayPage() {
    if (typeof document === 'undefined') return;
    var form = document.getElementById('cd-form');
    if (!form) return;

    var nameEl = document.getElementById('cd-name');
    var examEl = document.getElementById('cd-exam');
    var regEl = document.getElementById('cd-reg');
    var startEl = document.getElementById('cd-start');
    var hoursEl = document.getElementById('cd-hours');
    var dailyEl = document.getElementById('cd-daily');
    var saveBtn = document.getElementById('cd-save');
    var resetBtn = document.getElementById('cd-reset');
    var saveMsg = document.getElementById('cd-save-msg');
    var hintEl = document.getElementById('cd-hint');

    var outExam = document.getElementById('cd-exam-dday');
    var outExamDate = document.getElementById('cd-exam-date');
    var outReg = document.getElementById('cd-reg-dday');
    var outRegDate = document.getElementById('cd-reg-date');
    var outExamBox = document.getElementById('cd-exam-box');
    var outRegBox = document.getElementById('cd-reg-box');
    var outWeeks = document.getElementById('cd-weeks');
    var outWeeksSub = document.getElementById('cd-weeks-sub');
    var outNeeded = document.getElementById('cd-daily-needed');
    var outNeededSub = document.getElementById('cd-daily-needed-sub');
    var outSummary = document.getElementById('cd-summary');
    var outStatus = document.getElementById('cd-status');
    var savedListEl = document.getElementById('cd-saved-list');
    var calTitleEl = document.getElementById('cd-cal-title');
    var calGridEl = document.getElementById('cd-calendar');
    var calPrev = document.getElementById('cd-cal-prev');
    var calNext = document.getElementById('cd-cal-next');
    var calToday = document.getElementById('cd-cal-today');
    if (!examEl || !outExam || !outReg) return;

    /* GA4 — 계산기 사용 이벤트(페이지당 1회)와 초기화 이벤트. 실패해도 계산기는 그대로 동작합니다. */
    var useTracked = false;
    var lastResetAt = 0;
    function trackCalc(eventName) {
      try {
        if (typeof gtag === 'function') {
          gtag('event', eventName, { calculator_name: 'cert-dday', site_sub: 'money' });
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

    var today = todayISO();
    var editingId = null;
    var saved = loadSaved();
    var calY, calM;

    var tp = parseISO(today);
    calY = tp.y; calM = tp.m - 1;

    /* 주소 파라미터로 미리 채우기: ?name=정보처리기사&exam=2027-02-28&reg=2027-02-10 */
    try {
      var params = new URLSearchParams(root.location ? root.location.search : '');
      if (params.get('name') && nameEl && !nameEl.value) nameEl.value = params.get('name').slice(0, 40);
      if (parseISO(params.get('exam')) && !examEl.value) examEl.value = params.get('exam');
      if (parseISO(params.get('reg')) && regEl && !regEl.value) regEl.value = params.get('reg');
      if (parseISO(params.get('start')) && startEl && !startEl.value) startEl.value = params.get('start');
      if (params.get('hours') && hoursEl && !hoursEl.value) hoursEl.value = params.get('hours');
      if (params.get('daily') && dailyEl && !dailyEl.value) dailyEl.value = params.get('daily');
    } catch (e) { /* ignore */ }

    if (startEl && !startEl.value) startEl.value = today;
    if (examEl && examEl.min === '') examEl.min = '';
    calY = calY; calM = calM;

    function readInputs() {
      return {
        name: nameEl ? nameEl.value.trim() : '',
        examDate: examEl.value || '',
        regDeadline: regEl ? regEl.value || '' : '',
        startDate: startEl ? startEl.value || today : today,
        totalHours: hoursEl ? Number(hoursEl.value) || 0 : 0,
        dailyMinutes: dailyEl ? Number(dailyEl.value) || 0 : 0,
        todayISO: today
      };
    }

    function setClassBox(box, state) {
      if (!box) return;
      box.classList.remove('is-past', 'is-today');
      if (state === 'past') box.classList.add('is-past');
      if (state === 'today') box.classList.add('is-today');
    }

    function update() {
      var inp = readInputs();
      var c = calcCert(inp);

      // 시험 D-day
      outExam.textContent = c.examDiff === null ? '—' : c.examLabel;
      if (outExamDate) outExamDate.textContent = c.examDate ? formatDateKo(c.examDate) : '시험일을 입력하세요';
      setClassBox(outExamBox, c.examPast ? 'past' : (c.examToday ? 'today' : ''));

      // 접수 D-day
      outReg.textContent = c.regDiff === null ? '—' : c.regLabel;
      if (outRegDate) {
        outRegDate.textContent = c.regDeadline
          ? formatDateKo(c.regDeadline) + (c.regPast ? ' · 마감 지남' : (c.regToday ? ' · 오늘 마감' : ''))
          : '접수 마감일을 입력하세요';
      }
      setClassBox(outRegBox, c.regPast ? 'past' : (c.regToday ? 'today' : ''));

      // 공부 가능 주수
      if (outWeeks) outWeeks.textContent = c.studyWeeks === null ? '—' : c.studyWeeks.toFixed(1) + '주';
      if (outWeeksSub) outWeeksSub.textContent = c.studyDays === null ? '시험일 미입력' : '공부 가능 ' + fmt(c.studyDays) + '일';

      // 일일 권장 분량
      if (outNeeded) outNeeded.textContent = c.dailyNeeded === null ? '—' : fmtMinutes(c.dailyNeeded) + '/일';
      if (outNeededSub) {
        if (c.dailyNeeded === null) outNeededSub.textContent = c.examPast ? '시험일이 지났습니다' : '시험일을 입력하세요';
        else outNeededSub.textContent = '목표 ' + fmt(c.totalHours) + '시간 ÷ ' + fmt(c.studyDays || 1) + '일';
      }

      // 요약 문장
      if (outSummary) {
        var parts = [];
        if (c.examDiff === null) {
          parts.push('시험일을 입력하면 시험 D-day와 공부 계획을 바로 계산합니다.');
        } else if (c.examPast) {
          parts.push('시험일(' + formatDateKo(c.examDate) + ')이 ' + (-c.examDiff) + '일 지났습니다. 다음 시험일로 다시 계산해 보세요.');
        } else if (c.examToday) {
          parts.push('오늘이 시험일(D-DAY)입니다. 목표 ' + fmt(c.totalHours) + '시간 중 남은 공부를 오늘 마무리하세요.');
        } else {
          parts.push('오늘(' + formatDateKo(today) + ')부터 시험일(' + formatDateKo(c.examDate) + ')까지 ' + c.examDiff + '일 남았습니다.');
          if (c.dailyNeeded !== null && c.totalMinutes > 0) {
            var needTxt = '목표 ' + fmt(c.totalHours) + '시간이면 하루 ' + fmtMinutes(c.dailyNeeded) + '이 필요합니다.';
            if (c.dailyMinutesAvail > 0) {
              if (c.dailyGap >= 0) {
                needTxt += ' 하루 ' + fmtMinutes(c.dailyMinutesAvail) + '을 쓸 수 있으니 ' +
                  (c.totalGap >= 0 ? '총 ' + fmtMinutes(c.totalGap) + ' 여유' : '') + '가 있습니다.';
              } else {
                needTxt += ' 하루 ' + fmtMinutes(c.dailyMinutesAvail) + ' 가능하니 하루 ' + fmtMinutes(-c.dailyGap) +
                  ', 총 ' + fmtMinutes(-c.totalGap) + ' 부족합니다. 하루 시간을 늘리거나 목표를 조정하세요.';
              }
            }
            parts.push(needTxt);
          }
        }
        if (c.regDiff !== null) {
          if (c.regPast) parts.push('원서접수 마감일(' + formatDateKo(c.regDeadline) + ')은 ' + (-c.regDiff) + '일 지났습니다. 추가 접수 일정을 확인하세요.');
          else if (c.regToday) parts.push('오늘이 원서접수 마감일입니다. 오늘 안에 접수하세요.');
          else parts.push('원서접수 마감까지 ' + c.regDiff + '일 남았습니다.');
        }
        outSummary.textContent = parts.join(' ');
      }

      // 상태 경고
      var warns = [];
      if (c.examDate && c.regDeadline && daysBetween(c.regDeadline, c.examDate) !== null && daysBetween(c.regDeadline, c.examDate) < 0) {
        warns.push('원서접수 마감일이 시험일보다 늦습니다. 날짜를 다시 확인하세요.');
      }
      if (examEl && startEl && startEl.value && examEl.value && daysBetween(startEl.value, examEl.value) !== null && daysBetween(startEl.value, examEl.value) < 0) {
        warns.push('공부 시작일이 시험일보다 늦습니다.');
      }
      if (examEl && hoursEl && (Number(hoursEl.value) || 0) <= 0) warns.push('목표 공부 시간을 1시간 이상 입력하세요.');
      if (outStatus) {
        outStatus.textContent = warns.join(' ');
        outStatus.hidden = warns.length === 0;
      }
      if (hintEl) {
        var nm = inp.name || '내 일정';
        hintEl.textContent = inp.examDate ? nm + ' · 시험 ' + c.examLabel + ' · 접수 ' + c.regLabel : '시험일을 선택하면 오른쪽 결과가 바뀝니다.';
      }

      renderCalendar();
      return c.valid;
    }

    /* ---- 즐겨찾기 ---- */
    function sortedSaved() {
      return saved.slice().sort(function (a, b) {
        var ae = a.examDate || '9999', be = b.examDate || '9999';
        if (ae !== be) return ae < be ? -1 : 1;
        return (a.createdAt || 0) - (b.createdAt || 0);
      });
    }

    function badge(text, cls) {
      var s = document.createElement('span');
      s.className = 'dbadge' + (cls ? ' ' + cls : '');
      s.textContent = text;
      return s;
    }

    function renderSaved() {
      if (!savedListEl) return;
      while (savedListEl.firstChild) savedListEl.removeChild(savedListEl.firstChild);
      var items = sortedSaved();
      if (!items.length) {
        var empty = document.createElement('li');
        empty.className = 'saved-empty';
        empty.textContent = '저장한 일정이 없습니다. 시험일을 넣고 "즐겨찾기 저장"을 누르면 이 브라우저에만 기억합니다.';
        savedListEl.appendChild(empty);
        return;
      }
      items.forEach(function (it) {
        var c = calcCert({ examDate: it.examDate, regDeadline: it.regDeadline, startDate: it.startDate, totalHours: it.totalHours, dailyMinutes: it.dailyMinutes, todayISO: today });
        var li = document.createElement('li');
        li.className = 'saved-item';

        var top = document.createElement('div');
        top.className = 'saved-item-top';
        var nm = document.createElement('span');
        nm.className = 'saved-name';
        nm.textContent = it.name || '이름 없는 일정';
        top.appendChild(nm);

        var badges = document.createElement('span');
        badges.className = 'saved-badges';
        badges.appendChild(badge('시험 ' + c.examLabel, c.examPast ? 'past' : ''));
        if (it.regDeadline) badges.appendChild(badge('접수 ' + c.regLabel, c.regPast ? 'past' : 'reg'));
        top.appendChild(badges);
        li.appendChild(top);

        var meta = document.createElement('div');
        meta.className = 'saved-meta';
        var metaParts = ['시험일 ' + formatDateKo(it.examDate)];
        if (it.regDeadline) metaParts.push('접수 마감 ' + formatDateKo(it.regDeadline));
        if (c.studyWeeks !== null) metaParts.push('공부 ' + c.studyWeeks.toFixed(1) + '주');
        if (c.dailyNeeded !== null) metaParts.push('하루 ' + fmtMinutes(c.dailyNeeded));
        metaParts.push('목표 ' + fmt(it.totalHours || 0) + '시간');
        meta.textContent = metaParts.join(' · ');
        li.appendChild(meta);

        var actions = document.createElement('div');
        actions.className = 'saved-actions';
        var loadBtn = document.createElement('button');
        loadBtn.type = 'button';
        loadBtn.setAttribute('data-action', 'load');
        loadBtn.setAttribute('data-id', it.id);
        loadBtn.textContent = '불러오기';
        var delBtn = document.createElement('button');
        delBtn.type = 'button';
        delBtn.setAttribute('data-action', 'delete');
        delBtn.setAttribute('data-id', it.id);
        delBtn.setAttribute('aria-label', (it.name || '일정') + ' 삭제');
        delBtn.textContent = '삭제';
        actions.appendChild(loadBtn);
        actions.appendChild(delBtn);
        li.appendChild(actions);

        savedListEl.appendChild(li);
      });
    }

    function flash(msg) {
      if (!saveMsg) return;
      saveMsg.textContent = msg;
      saveMsg.hidden = !msg;
      if (msg) {
        root.clearTimeout(flash._t);
        flash._t = root.setTimeout(function () { saveMsg.hidden = true; }, 3500);
      }
    }

    function doSave() {
      var inp = readInputs();
      if (!parseISO(inp.examDate)) {
        flash('시험일을 먼저 입력해 주세요.');
        examEl.focus();
        return;
      }
      trackUse();
      var item = {
        id: editingId || makeId(),
        name: inp.name.slice(0, 40),
        examDate: inp.examDate,
        regDeadline: inp.regDeadline || '',
        startDate: inp.startDate || today,
        totalHours: Math.max(0, Number(inp.totalHours) || 0),
        dailyMinutes: Math.max(0, Number(inp.dailyMinutes) || 0),
        createdAt: Date.now()
      };
      var idx = -1;
      for (var i = 0; i < saved.length; i++) if (saved[i].id === item.id) { idx = i; break; }
      if (idx >= 0) { item.createdAt = saved[idx].createdAt || Date.now(); saved[idx] = item; }
      else {
        if (saved.length >= 30) saved.shift();
        saved.push(item);
      }
      // 저장한 뒤에는 새 일정을 다시 추가할 수 있게 편집 상태를 풉니다.
      editingId = null;
      updateSaveButtonLabel();
      var ok = persistSaved(saved);
      renderSaved();
      focusCalendarOn(item.examDate);
      renderCalendar();
      flash(ok ? '즐겨찾기에 저장했습니다. (이 브라우저에만 보관)' : '저장하지 못했습니다. 브라우저 저장 공간을 확인해 주세요.');
    }

    function updateSaveButtonLabel() {
      if (!saveBtn) return;
      saveBtn.textContent = editingId ? '★ 변경 저장' : '★ 즐겨찾기 저장';
    }

    if (savedListEl) {
      savedListEl.addEventListener('click', function (ev) {
        var btn = ev.target.closest ? ev.target.closest('button[data-action]') : null;
        if (!btn) return;
        var id = btn.getAttribute('data-id');
        var action = btn.getAttribute('data-action');
        if (action === 'delete') {
          saved = saved.filter(function (x) { return x.id !== id; });
          if (editingId === id) editingId = null;
          updateSaveButtonLabel();
          persistSaved(saved);
          renderSaved();
          renderCalendar();
          flash('삭제했습니다.');
        } else if (action === 'load') {
          for (var i = 0; i < saved.length; i++) {
            if (saved[i].id === id) {
              var it = saved[i];
              if (nameEl) nameEl.value = it.name || '';
              examEl.value = it.examDate || '';
              if (regEl) regEl.value = it.regDeadline || '';
              if (startEl) startEl.value = it.startDate || today;
              if (hoursEl) hoursEl.value = it.totalHours || '';
              if (dailyEl) dailyEl.value = it.dailyMinutes || '';
              editingId = it.id;
              updateSaveButtonLabel();
              if (update()) trackUse();
              flash('일정을 불러왔습니다. 내용을 고치고 "변경 저장"을 누르면 이 일정이 바뀝니다.');
              if (form.scrollIntoView) form.scrollIntoView({ behavior: 'smooth', block: 'start' });
              break;
            }
          }
        }
      });
    }

    function focusCalendarOn(iso) {
      var p = parseISO(iso);
      if (!p) return;
      calY = p.y; calM = p.m - 1;
    }

    /* ---- 달력 ---- */
    function eventSets() {
      var examDates = {}, regDates = {};
      var c = readInputs();
      if (parseISO(c.examDate)) examDates[c.examDate] = true;
      if (parseISO(c.regDeadline)) regDates[c.regDeadline] = true;
      saved.forEach(function (it) {
        if (parseISO(it.examDate)) examDates[it.examDate] = true;
        if (parseISO(it.regDeadline)) regDates[it.regDeadline] = true;
      });
      return { exam: examDates, reg: regDates };
    }

    function renderCalendar() {
      if (!calGridEl) return;
      var ev = eventSets();
      if (calTitleEl) calTitleEl.textContent = calY + '년 ' + (calM + 1) + '월';
      while (calGridEl.firstChild) calGridEl.removeChild(calGridEl.firstChild);

      var dows = ['일', '월', '화', '수', '목', '금', '토'];
      dows.forEach(function (d, i) {
        var h = document.createElement('div');
        h.className = 'cal-dow' + (i === 0 ? ' sun' : (i === 6 ? ' sat' : ''));
        h.textContent = d;
        calGridEl.appendChild(h);
      });

      var first = new Date(Date.UTC(calY, calM, 1));
      var startDow = first.getUTCDay();
      var daysInMonth = new Date(Date.UTC(calY, calM + 1, 0)).getUTCDate();
      var totalCells = Math.ceil((startDow + daysInMonth) / 7) * 7;

      for (var i = 0; i < totalCells; i++) {
        var cell = document.createElement('div');
        var dayNum = i - startDow + 1;
        if (dayNum < 1 || dayNum > daysInMonth) {
          cell.className = 'cal-day is-empty';
          cell.setAttribute('aria-hidden', 'true');
          calGridEl.appendChild(cell);
          continue;
        }
        var iso = calY + '-' + pad2(calM + 1) + '-' + pad2(dayNum);
        var cls = 'cal-day';
        if (iso === today) cls += ' is-today';
        var isExam = !!ev.exam[iso];
        var isReg = !!ev.reg[iso];
        if (isExam) cls += ' is-exam';
        if (isReg) cls += ' is-reg';
        cell.className = cls;
        var num = document.createElement('span');
        num.textContent = String(dayNum);
        cell.appendChild(num);
        if (isExam || isReg) {
          var tag = document.createElement('span');
          tag.className = 'cal-tag';
          tag.textContent = isExam ? '시험' : '접수';
          cell.appendChild(tag);
        }
        cell.setAttribute('aria-label', (calM + 1) + '월 ' + dayNum + '일' +
          (iso === today ? ' 오늘' : '') + (isExam ? ' 시험일' : '') + (isReg ? ' 접수 마감일' : ''));
        calGridEl.appendChild(cell);
      }
    }

    if (calPrev) calPrev.addEventListener('click', function () { calM -= 1; if (calM < 0) { calM = 11; calY -= 1; } renderCalendar(); });
    if (calNext) calNext.addEventListener('click', function () { calM += 1; if (calM > 11) { calM = 0; calY += 1; } renderCalendar(); });
    if (calToday) calToday.addEventListener('click', function () {
      var p = parseISO(today); calY = p.y; calM = p.m - 1; renderCalendar();
    });

    /* ---- 빠른 이름 칩 / 시간 칩 ---- */
    var presets = document.getElementById('cd-presets');
    if (presets) {
      presets.addEventListener('click', function (ev) {
        var btn = ev.target.closest ? ev.target.closest('button[data-name]') : null;
        if (!btn) return;
        if (nameEl) nameEl.value = btn.getAttribute('data-name');
        if (update()) trackUse();
      });
    }
    var hourChips = document.getElementById('cd-hour-chips');
    if (hourChips) {
      hourChips.addEventListener('click', function (ev) {
        var btn = ev.target.closest ? ev.target.closest('button[data-hours]') : null;
        if (!btn) return;
        if (hoursEl) hoursEl.value = btn.getAttribute('data-hours');
        if (update()) trackUse();
      });
    }
    var dailyChips = document.getElementById('cd-daily-chips');
    if (dailyChips) {
      dailyChips.addEventListener('click', function (ev) {
        var btn = ev.target.closest ? ev.target.closest('button[data-minutes]') : null;
        if (!btn) return;
        if (dailyEl) dailyEl.value = btn.getAttribute('data-minutes');
        if (update()) trackUse();
      });
    }

    form.addEventListener('input', function (ev) {
      if (ev.target === examEl || ev.target === regEl) { /* keep editingId */ }
      if (update()) trackUse();
    });
    form.addEventListener('submit', function (ev) { ev.preventDefault(); doSave(); });
    if (saveBtn) saveBtn.addEventListener('click', doSave);
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        editingId = null;
        updateSaveButtonLabel();
        if (nameEl) nameEl.value = '';
        examEl.value = '';
        if (regEl) regEl.value = '';
        if (startEl) startEl.value = today;
        if (hoursEl) hoursEl.value = hoursEl.getAttribute('data-default') || '40';
        if (dailyEl) dailyEl.value = dailyEl.getAttribute('data-default') || '60';
        update();
        trackReset();
        flash('입력을 비웠습니다.');
      });
    }

    renderSaved();
    update();
    // 처음 열었을 때 가장 가까운 예정 시험이 있으면 그 달을 달력에 보여줍니다.
    (function () {
      var ahead = [];
      saved.forEach(function (it) {
        var d = daysBetween(today, it.examDate);
        if (d !== null && d >= 0) ahead.push({ iso: it.examDate, d: d });
      });
      if (ahead.length) {
        ahead.sort(function (a, b) { return a.d - b.d; });
        focusCalendarOn(ahead[0].iso);
        renderCalendar();
      }
    })();
  }

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', initCertDdayPage);
    else initCertDdayPage();
  }
})(typeof window !== 'undefined' ? window : globalThis);
