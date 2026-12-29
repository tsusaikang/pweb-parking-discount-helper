#!/usr/bin/env node
/*
 * 계산 자동 테스트 — node tools/test-calc.js
 * 가짜 화면과 가짜 시계에서 app.js 를 고치지 않고 그대로 실행해 패널 글자를 검사한다.
 * 실제 사이트에는 접속하지 않는다. Node 내장 모듈만 쓴다.
 */
'use strict';
process.env.TZ = 'Asia/Seoul'; // 날짜가 걸린 계산이 있어 실행하는 컴퓨터의 시간대와 무관하게 한다
const fs = require('fs'), path = require('path'), vm = require('vm'), assert = require('assert');
const SRC = fs.readFileSync(path.join(__dirname, '..', 'app.js'), 'utf8');
const T0 = Date.parse('2026-12-23T14:00:00+09:00');
const noop = () => {};
const flush = () => new Promise((r) => setImmediate(r));

function open({ pathname, win, els, entries = [], reply }) {
  const E = {}, app = { clock: T0, reply };
  const el = (id, o) => { E[id] = Object.assign({ id, style: {}, innerHTML: '', textContent: '', addEventListener: noop }, o); };
  Object.keys(els).forEach((k) => el(k, els[k]));
  class FakeDate extends Date {
    constructor(...a) { if (a.length) super(...a); else super(app.clock); }
    static now() { return app.clock; }
  }
  const w = Object.assign({
    location: { hostname: 'test.pweb.kr', pathname }, Date: FakeDate, encodeURIComponent,
    performance: { timeOrigin: T0 - 3600000, getEntriesByType: () => entries },
    setInterval: (f) => { app.tick = f; return 1; }, clearInterval: () => { app.stopped = true; },
    fetch: async () => ({ ok: true, json: async () => app.reply }),
    document: {
      hidden: false, getElementById: (i) => E[i] || null, querySelector: () => null,
      addEventListener: noop, removeEventListener: noop,
      createElement: () => ({ style: {}, getBoundingClientRect: () => ({ width: 100, left: 0, top: 0 }) }),
      body: { style: {}, textContent: '', appendChild: () =>
        ['head', 'status', 'min', 'x', 'body', 'foot', 'home'].forEach((n) => el('__pk_' + n)) }
    }
  }, win);
  w.window = w;
  vm.runInNewContext(SRC, w);
  app.stopped = false;
  app.win = w; app.els = E;
  app.after = (min) => { app.clock += min * 60000; app.tick(); return app.text(); };
  app.text = () => (E.__pk_status.textContent + ' ' + E.__pk_body.innerHTML).replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
  return app;
}
const NAMES = { 5: 120, 1: 30, 2: 60, 3: 240, 4: 1440 };
const applied = (...ids) => ids.map((id) => ({ discountTypeId: String(id), dc_time: NAMES[id] + '.0', discount_name: 'T' + id }));
const car = (id, min) => ({ id, carNo: 'CAR' + id, incar_min: min });
const pc = (mst, dtl, sel, entries) => open({
  pathname: '/discount/registration', entries, els: { peId: { value: sel } },
  win: { fncDoListMst: noop, fncDetailInfo: noop, dataSetMst: mst, dataSetDtl: dtl }
});
const mobile = (time, parkVisitCar, touch) => open({ // touch: 휴대폰의 좁은 세로 패널로 그린다
  pathname: '/discount/doViewRegistrationDscnt/12/tok/20261223/0', reply: { parkVisitCar },
  els: { differentTime: { value: time }, carNo: { value: 'CAR' } }, win: { fncGoDscnt: noop, matchMedia: () => ({ matches: !!touch }) }
});
const has = (text, ...parts) => parts.forEach((p) => assert(text.includes(p), `"${p}" 이(가) 없음: ${text}`));
const hasNot = (text, p) => assert(!text.includes(p), `"${p}" 이(가) 있으면 안 됨: ${text}`);

const tests = {
  '추천대로 적용하면 경과 31~1500분 전 구간에서 여유 15분 이상'() {
    for (let e = 31; e <= 1500; e++) {
      const m = /적용 후 여유 (?:(\d+)시간 )?(\d+)분/.exec(pc([car(1, e)], [], '1').text());
      assert(m && +(m[1] || 0) * 60 + +m[2] >= 15, `경과 ${e}분`);
    }
  },
  '초과적용 실측 ① 382분: 1시간권 빼고 30분권'() {
    has(pc([car(1, 382)], applied(5, 3, 2), '1').text(), '500원 절약', '1시간권 1장 60분 · 1,000원 ❌ 빼세요', '30분권 1장 30분 · 500원 적용 필요');
  },
  '초과적용 실측 ② 337분: 4시간권 빼고 1시간권 3장+30분권 1장'() {
    has(pc([car(1, 337)], applied(5, 3), '1').text(), '4시간권 1장 240분 · 4,000원 ❌ 빼세요', '1시간권 3장', '30분권 1장');
  },
  '초과적용 실측 ③ 무료 미사용 30분권 3장: 빼고 무료2시간'() {
    has(pc([car(1, 100)], applied(1, 1, 1), '1').text(), '30분권 3장 90분 · 1,500원 ❌ 빼세요', '무료2시간 1장 120분 · 0원 적용 필요');
  },
  '초과적용 실측 ④ 597분 4시간권 2장: 절약 안내 없음'() {
    hasNot(pc([car(1, 597)], applied(5, 3, 3), '1').text(), '절약');
  },
  'PC: 조회 20분 뒤에 선택해도 조회 시각부터 센다'() {
    const a = pc(null, null, '');
    a.win.dataSetMst = [car(1, 140)]; a.after(0);
    a.clock += 20 * 60000; a.win.dataSetDtl = applied(5); a.els.peId.value = '1';
    has(a.after(0), '경과 2시간 40분', '부족 10분');
  },
  'PC: 다른 차를 봤다가 돌아와도 경과가 되돌아가지 않는다'() {
    const a = pc([car(1, 140), car(2, 10)], applied(5), '1');
    has(a.after(12), '경과 2시간 32분');
    a.els.peId.value = '2'; has(a.after(0), '경과 22분');
    a.els.peId.value = '1'; has(a.after(0), '경과 2시간 32분');
  },
  'PC: 다시 조회하면 새 값에서 다시 센다(값이 같아도)'() {
    const a = pc([car(1, 100)], applied(5), '1');
    has(a.after(10), '경과 1시간 50분');
    a.win.dataSetMst = [car(1, 100)]; has(a.after(0), '경과 1시간 40분');
    has(a.after(5), '경과 1시간 45분');
  },
  'PC: 패널을 조회 20분 뒤에 열면 요청 기록의 조회 시각을 쓴다'() {
    const entries = [{ name: 'https://test.pweb.kr/discount/registration/listForDiscount', responseEnd: 40 * 60000 }];
    has(pc([car(1, 140)], applied(5), '1', entries).text(), '경과 2시간 40분', '부족 10분');
  },
  async '무료2시간: 평일 5번·주말 8번은 번호로, 모르는 번호는 이름으로 알아보고 다시 추천하지 않는다'() {
    for (const [id, name] of [['5', '무료2시간(평일)'], ['8', '무료2시간(주말)'], ['8', '이름 바뀜'], ['6', '무료2시간(공휴일)']]) {
      const wk = [{ discountTypeId: id, dc_time: '120.0', discount_name: name }];
      const a = mobile('3시간 20분', wk); await flush();
      for (const t of [pc([car(1, 200)], wk, '1').text(), a.after(0)]) {
        has(t, '부족 50분', '무료2시간 1장 120분 · 0원 ✓ 적용됨', '예상 비용 1,500원');
        hasNot(t, '· 0원 적용 필요');
      }
      hasNot(pc([car(1, 100)], wk.concat(applied(1)), '1').text(), '무료2시간 1장 120분 · 0원 적용 필요');
    }
  },
  '이름이 달라 모르는 권은 무료2시간으로 바꿔 보지 않는다'() {
    const t = pc([car(1, 200)], [{ discountTypeId: '9', dc_time: '60', discount_name: '행사할인' }], '1').text();
    has(t, '커버 1시간 30분', '무료2시간 1장 120분 · 0원 적용 필요');
  },
  async '목록에 없는 할인도 사이트 이름으로 보여 주고 추천에는 쓰지 않는다'() {
    const ptn = [{ discountTypeId: '10', dc_time: '2880.0', discount_name: '행사<b>주말권' }];
    const t = pc([car(1, 1650)], ptn, '1');
    has(t.text(), '0원 완료', '현재 적용된 할인', '1장 2880분 ✓ 적용됨');
    has(t.els.__pk_body.innerHTML, '행사&#60;b&#62;주말권'); // 이름은 글자로만 넣는다
    hasNot(t.text(), 'NaN'); hasNot(t.text(), 'undefined');
    const short = pc([car(1, 3000)], ptn, '1').text();
    has(short, '부족 1시간 30분', '무료2시간 1장 120분 · 0원 적용 필요', '1장 2880분 ✓ 적용됨');
    const a = mobile('27시간 30분', ptn); await flush(); has(a.after(0), '0원', '주말권');
  },
  async '제휴주말권: 입차 다음 날 23:59까지만 0원, 다른 할인권은 더하지도 추천하지도 않는다'() {
    const ptn = { discountTypeId: '10', dc_time: '2880.0', discount_name: '제휴주말권' };
    // 지금은 12/23 14:00. 100분 전 입차 → 12/24 23:59 까지 = 33시간 59분. 1시간권이 있어도 늘지 않는다
    for (const more of [[], applied(2), applied(5, 3)]) {
      const t = pc([car(1, 100)], [ptn].concat(more), '1').text();
      has(t, '33시간 59분 남음', '12/24 23:59 까지', '⚠️ 외부 할인', '합산되지 않습니다');
      hasNot(t, '절약'); hasNot(t, '적용 필요'); hasNot(t, '관리실에 확인');
    }
    // 12/22 00:30 입차 → 12/23 23:59 까지. 48시간으로 세면 더 길게 나온다
    has(pc([car(1, 37.5 * 60)], [ptn], '1').text(), '9시간 59분 남음', '23:59 까지');
    // 12/21 23:00 입차 → 12/22 23:59 까지, 14시간 1분 초과. 무료2시간이 있어도 같다
    for (const more of [[], applied(5)]) {
      const t = pc([car(1, 39 * 60)], [ptn].concat(more), '1').text();
      has(t, '주말권 종료', '14시간 1분 초과', '추천하지 않습니다'); hasNot(t, '적용하세요'); hasNot(t, '예상 비용');
    }
    const m = mobile('1시간 40분', [ptn], true); await flush(); has(m.after(0), '33시간 59분', '⚠️ 외부 할인', '합산 안 됨');
    const o = mobile('39시간 0분', [ptn], true); await flush(); const ot = o.after(0);
    has(ot, '⚠ 종료', '주말권 끝남', '14시간 1분', '초과', '합산 안 됨'); hasNot(ot, '적용하세요');
    hasNot(pc([car(1, 100)], applied(5), '1').text(), '주말권');
  },
  async '목록에 없는 다른 할인: 사이트에 적힌 시간으로 계산하고 외부 할인이라고 안내한다'() {
    const x = { discountTypeId: '11', dc_time: '600.0', discount_name: '행사권', name: '다른<회사' };
    has(pc([car(1, 100)], [x], '1').text(), '8시간 50분 남음', '⚠️ 외부 할인', '사이트에 적힌 10시간 0분으로 계산', '등록: 다른&#60;회사', '관리실에 확인');
    has(pc([car(1, 700)], [x], '1').text(), '⚠️ 외부 할인', '아래 주차권을 적용하세요');
    const m = mobile('1시간 40분', [x], true); await flush(); has(m.after(0), '⚠️ 외부 할인', '실제 시간이 다를 수 있음', '관리실 확인');
    const s = mobile('11시간 40분', [x], true); await flush(); const st = s.after(0);
    has(st, '외부 할인', '적용하세요'); assert(st.indexOf('외부 할인') < st.indexOf('적용하세요'), '주의가 추천보다 먼저여야 함');
    for (const id of [1, 2, 3, 4, 5]) hasNot(pc([car(1, 100)], applied(id).map((a) => Object.assign(a, { name: '다른회사' })), '1').text(), '외부 할인');
    hasNot(pc([car(1, 100)], [x].concat(applied(2)), '1').text(), '절약');
  },
  '패널의 버전·배포일이 설치 페이지 버전 이력 최상단과 같다'() {
    const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
    const top = /class="vtag">v([\d.]+)<\/span><span class="vdate">([\d-]+)</.exec(html);
    assert.strictEqual(/VERSION = '([^']+)'/.exec(SRC)[1], top[1]);
    assert.strictEqual(/RELEASED = '([^']+)'/.exec(SRC)[1], top[2]);
  },
  'PC: 적용 내역이 null 이면 추천하지 않고 기다린다'() {
    const a = pc([car(1, 200)], null, '1');
    has(a.text(), '대기'); hasNot(a.text(), '적용하세요');
    a.win.dataSetDtl = []; has(a.after(0), '아래 주차권을 적용하세요');
  },
  async '모바일: 빈 배열은 할인 없음, 배열·JSON 문자열은 그대로 읽는다'() {
    for (const [reply, want] of [[[], '커버 30분'], [applied(5, 3), '0원 완료'], [JSON.stringify(applied(5, 3)), '0원 완료']]) {
      const a = mobile('4시간 10분', reply); await flush(); has(a.after(0), want);
    }
  },
  async '모바일: 해석 못 하는 응답은 추천 없이 재시도 후 차단'() {
    for (const reply of [null, '', "[{discountTypeId:'3'}]", {}]) {
      const a = mobile('4시간 10분', reply); await flush();
      let t = a.after(0); has(t, '대기'); hasNot(t, '적용하세요');
      a.after(0.1); await flush(); t = a.after(0);
      has(t, '사용 금지'); assert(a.stopped);
    }
  },
  async '모바일: 한 번 실패한 뒤 정상 응답이 오면 이어서 계산한다'() {
    const a = mobile('4시간 10분', null); await flush();
    a.reply = { parkVisitCar: applied(5, 3) }; a.after(0.1); await flush(); has(a.after(0), '0원 완료');
    a.after(0.1);
  }
};

(async () => {
  let failed = 0;
  for (const [name, fn] of Object.entries(tests)) {
    try { await fn(); console.log('✓ ' + name); }
    catch (e) { failed++; console.log('✗ ' + name + '\n    ' + e.message); }
  }
  console.log(failed ? `${failed}개 실패` : `${Object.keys(tests).length}개 모두 통과`);
  process.exitCode = failed ? 1 : 0;
})();
