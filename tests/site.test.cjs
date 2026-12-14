const { test } = require("node:test");
const assert = require("node:assert/strict");
const { statusFor, deadline, matchesRegion, feedAdsVisible } = require("../app/site.js");

test("접수 상태를 한국 시간에 맞춰 바꾼다", () => {
  const row = { start: "2026-12-10T09:00", end: "2026-12-10T18:00" };
  assert.equal(statusFor(row, Date.parse("2026-12-09T23:59:59Z")), "soon");
  assert.equal(statusFor(row, Date.parse("2026-12-10T00:00:00Z")), "open");
  assert.equal(statusFor(row, Date.parse("2026-12-10T09:00:00.001Z")), "closed");
  assert.equal(statusFor({ ...row, end: "" }, Date.parse("2026-12-11T00:00:00Z")), "unknown");
  assert.equal(deadline("2026-12-10"), Date.parse("2026-12-10T14:59:59.999Z"));
});

test("전북 필터에서 군산 공고를 포함한다", () => {
  assert.equal(matchesRegion({ regions: "군산" }, "전북"), true);
  assert.equal(matchesRegion({ regions: "전국" }, "전북"), false);
  assert.equal(matchesRegion({ regions: "" }, "군산"), false);
});

test("목록 사이 광고는 5건마다 최대 3개만 둔다", () => {
  assert.deepEqual(feedAdsVisible(0), [false, false, false]);
  assert.deepEqual(feedAdsVisible(2), [true, false, false]);
  assert.deepEqual(feedAdsVisible(10), [true, false, false]);
  assert.deepEqual(feedAdsVisible(11), [true, true, false]);
  assert.deepEqual(feedAdsVisible(40), [true, true, true]);
});
