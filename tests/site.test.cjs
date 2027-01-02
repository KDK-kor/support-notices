const { test } = require("node:test");
const assert = require("node:assert/strict");
const { statusFor, deadline, matchesRegion, matchesState, feedAdsVisible, daysLeft, isUrgent, isNew, deadlineLabel, matchesAudience, withPartners } = require("../app/site.js");

test("신청 가능은 마감일을 모르는 공고까지 포함하고 마감된 공고는 뺀다", () => {
  const now = Date.parse("2026-12-15T01:00:00Z");
  assert.equal(matchesState({ start: "2026-12-01", end: "2026-12-20" }, "active", now), true);
  assert.equal(matchesState({ start: "2026-12-20", end: "2026-12-30" }, "active", now), true);
  assert.equal(matchesState({ start: "", end: "" }, "active", now), true);
  assert.equal(matchesState({ start: "2026-12-01", end: "2026-12-10" }, "active", now), false);
  assert.equal(matchesState({ start: "", end: "" }, "open", now), false);
  assert.equal(matchesState({ start: "2026-12-01", end: "2026-12-10" }, "", now), true);
});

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

test("목록 사이 광고는 6건마다 최대 3개만 둔다", () => {
  assert.deepEqual(feedAdsVisible(0), [false, false, false]);
  assert.deepEqual(feedAdsVisible(2), [true, false, false]);
  assert.deepEqual(feedAdsVisible(12), [true, false, false]);
  assert.deepEqual(feedAdsVisible(13), [true, true, false]);
  assert.deepEqual(feedAdsVisible(40), [true, true, true]);
});

test("마감 임박은 접수 중이고 7일 안에 마감하는 공고다", () => {
  const now = Date.parse("2026-12-15T01:00:00Z"); // 한국 시간 12월 15일 10시
  const row = { start: "2026-12-01", end: "2026-12-22" };
  assert.equal(daysLeft(row, now), 7);
  assert.equal(isUrgent(row, now), true);
  assert.equal(isUrgent({ ...row, end: "2026-12-23" }, now), false);
  assert.equal(isUrgent({ ...row, start: "2026-12-20" }, now), false);
  assert.equal(daysLeft({ end: "" }, now), Infinity);
});

test("마감일은 올해면 연도를 생략해 보여 준다", () => {
  const now = Date.parse("2026-12-15T01:00:00Z");
  assert.equal(deadlineLabel("2026-12-17T18:00", now), "12월 17일 18:00 마감");
  assert.equal(deadlineLabel("2027-01-05", now), "2027년 1월 5일 마감");
  assert.equal(deadlineLabel("", now), "마감일 원문 확인");
  assert.equal(deadlineLabel("", now, "모집이 차면 마감"), "모집이 차면 마감");
});

test("NEW는 사이트에 처음 올라온 지 3일 안의 공고다", () => {
  const now = Date.parse("2026-12-15T09:00:00+09:00");
  assert.equal(isNew({ added_on: "2026-12-13" }, now), true);
  assert.equal(isNew({ added_on: "2026-12-12" }, now), false);
  assert.equal(isNew({ checked_on: "2026-12-15" }, now), true);
  assert.equal(isNew({}, now), false);
});

test("참가 대상을 고르면 누구나 참가하는 공모전도 함께 보인다", () => {
  assert.equal(matchesAudience({ audience: "누구나" }, "어린이"), true);
  assert.equal(matchesAudience({ audience: "청소년|성인" }, "청소년"), true);
  assert.equal(matchesAudience({ audience: "대학생" }, "어린이"), false);
  assert.equal(matchesAudience({ audience: "" }, ""), true);
  assert.equal(matchesAudience({ audience: "" }, "성인"), false);
});

test("시작일을 모르는 공고와 공모전도 마감 전이면 접수 중이다", () => {
  const now = Date.parse("2026-12-16T01:00:00Z");
  assert.equal(statusFor({ path: "contests", start: "", end: "2026-12-30" }, now), "open");
  assert.equal(statusFor({ start: "", end: "2026-12-30" }, now), "open");
});

test("제휴 광고는 공고 4건 뒤, 이후 8건마다 하나씩 들어간다", () => {
  const cards = Array.from({ length: 30 }, (_, index) => index);
  const items = withPartners(cards, ["A", "B", "C"]);
  assert.deepEqual(["A", "B", "C"].map(ad => items.indexOf(ad)), [4, 13, 22]);
  assert.equal(items.length, 33);
  assert.deepEqual(withPartners([1, 2], ["A", "B"]), [1, 2, "A"]);
  assert.deepEqual(withPartners([], ["A"]), []);
});
