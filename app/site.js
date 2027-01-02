"use strict";

const states = {
  open: "접수 중", soon: "접수 예정", closed: "마감", unknown: "마감일 확인",
};

function deadline(value) {
  if (!value) return Infinity;
  return Date.parse(value.includes("T") ? value + ":00+09:00" : value + "T23:59:59.999+09:00");
}

function statusFor(row, now = Date.now()) {
  if (!row.end) return "unknown";
  if (now > deadline(row.end)) return "closed";
  // 게시된 뒤에 올리므로 마감일만 알고 시작일을 모르면 접수 중으로 본다.
  if (!row.start) return "open";
  const start = Date.parse((row.start.includes("T") ? row.start + ":00" : row.start + "T00:00:00") + "+09:00");
  return now < start ? "soon" : "open";
}

const byId = id => document.getElementById(id);
const read = id => JSON.parse(byId(id).textContent);
const siteBase = () => document.body.dataset.base || "";

function tag(name, text = "", className = "") {
  const node = document.createElement(name);
  if (text) node.textContent = text;
  if (className) node.className = className;
  return node;
}

function link(label, url, className, external = false) {
  const anchor = tag("a", label, className);
  anchor.href = url;
  if (external) {
    anchor.target = "_blank";
    anchor.rel = "noopener noreferrer";
  }
  return anchor;
}

const AD_EVERY = 6;
const AD_MAX = 3;
const MOBILE = "(max-width: 767px)";

// 목록 사이 광고 위치: 첫 광고는 처음 6건 뒤(6건 이하면 목록 끝), 이후 6건마다 최대 3개.
// 6건은 카드 3열·2열 격자에서 줄이 딱 맞게 끝나는 수다.
function feedAdsVisible(count, max = AD_MAX, every = AD_EVERY) {
  return Array.from({ length: max }, (_, index) =>
    count > 0 && (index === 0 || count > (index + 1) * every));
}

function adConfig() {
  const node = byId("ads");
  return node ? JSON.parse(node.textContent) : null;
}

function loadAdScript(config, onLoad) {
  let loader = byId("adsense-loader");
  if (!loader) {
    loader = tag("script");
    loader.id = "adsense-loader";
    loader.async = true;
    loader.crossOrigin = "anonymous";
    loader.addEventListener("load", () => { loader.dataset.loaded = "true"; }, { once: true });
    loader.src = "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=" +
      encodeURIComponent(config.publisher);
    document.head.append(loader);
  }
  if (!onLoad) return loader;
  if (loader.dataset.loaded) onLoad();
  else loader.addEventListener("load", onLoad, { once: true });
  return loader;
}

// 한 위치에는 광고 단위를 한 번만 요청한다. 필터를 바꿔도 다시 요청하지 않는다.
function fillAd(place, config) {
  if (place.dataset.filled) return;
  place.dataset.filled = "true";
  const unit = tag("ins", "", "adsbygoogle");
  unit.style.display = "block";
  unit.dataset.adClient = config.publisher;
  unit.dataset.adSlot = config.slot;
  unit.dataset.adFormat = "auto";
  unit.dataset.fullWidthResponsive = "true";
  place.append(unit);
  loadAdScript(config, () => {
    if (unit.isConnected) (window.adsbygoogle = window.adsbygoogle || []).push({});
  }).addEventListener("error", () => { place.replaceChildren(); place.hidden = true; }, { once: true });
}

function showAd(place, visible, config) {
  if (!place) return;
  place.hidden = !(visible && config && config.units);
  if (!place.hidden) fillAd(place, config);
}

// 전면 광고는 애드센스의 자동 광고 설정을 따른다. 모바일 화면이 아니면 사이트 안 링크에서 띄우지 않는다.
function limitVignette(root = document) {
  if (window.matchMedia(MOBILE).matches) return;
  for (const anchor of root.querySelectorAll("a[href]")) anchor.dataset.googleVignette = "false";
}

function startAds() {
  const config = adConfig();
  if (!config) return null;
  limitVignette();
  loadAdScript(config);
  return config;
}

const URGENT_DAYS = 7;
const NEW_DAYS = 3;
const koreanDay = now => Date.parse(new Date(now + 9 * 3600000).toISOString().slice(0, 10));

// 한국 날짜 기준으로 마감까지 남은 날 수.
function daysLeft(row, now = Date.now()) {
  if (!row.end) return Infinity;
  return Math.round((Date.parse(row.end.slice(0, 10)) - koreanDay(now)) / 86400000);
}

function isUrgent(row, now = Date.now()) {
  return statusFor(row, now) === "open" && daysLeft(row, now) <= URGENT_DAYS;
}

// 이 사이트에 처음 올라온 지 3일이 안 된 공고.
function isNew(row, now = Date.now()) {
  const added = row.added_on || row.checked_on;
  return Boolean(added) && (koreanDay(now) - Date.parse(added)) / 86400000 < NEW_DAYS;
}

function deadlineLabel(end, now = Date.now(), note = "") {
  if (!end) return note || "마감일 원문 확인";
  const [date, time] = end.split("T");
  const [year, month, day] = date.split("-").map(Number);
  const thisYear = new Date(now + 9 * 3600000).getUTCFullYear();
  return (year === thisYear ? "" : year + "년 ") + month + "월 " + day + "일" + (time ? " " + time : "") + " 마감";
}

// 찜한 공고: 로그인 없이 이 기기의 브라우저에만 저장한다.
// 공모전은 공고와 따로 저장해 찜 개수가 섞이지 않게 한다.
const isContest = () => document.body.dataset.page.startsWith("contest");
const savedKey = () => "support-notices:" + (isContest() ? "saved-contests" : "saved");

function savedIds() {
  try {
    const value = JSON.parse(localStorage.getItem(savedKey()) || "[]");
    return new Set(Array.isArray(value) ? value.filter(item => typeof item === "string") : []);
  } catch (error) {
    return new Set();
  }
}

function toggleSaved(id) {
  const saved = savedIds();
  if (saved.has(id)) saved.delete(id);
  else saved.add(id);
  try {
    localStorage.setItem(savedKey(), JSON.stringify([...saved]));
  } catch (error) {
    // 저장소를 쓸 수 없는 브라우저(사생활 보호 모드 등)에서는 이번 화면에서만 반영된다.
  }
  return saved.has(id);
}

function saveButton(row, onChange) {
  const button = tag("button", "", "save");
  button.type = "button";
  const paint = on => {
    button.textContent = on ? "♥" : "♡";
    button.setAttribute("aria-pressed", String(on));
    button.setAttribute("aria-label", (on ? "찜 해제: " : "찜하기: ") + row.title);
  };
  paint(savedIds().has(row.id));
  button.addEventListener("click", () => {
    paint(toggleSaved(row.id));
    if (onChange) onChange();
  });
  return button;
}

function badge(row, status, now) {
  if (status !== "open") {
    const text = status === "unknown" && row.end_note ? "모집 중" : states[status];
    return tag("span", text, "badge " + status);
  }
  const days = daysLeft(row, now);
  return tag("span", days === 0 ? "오늘 마감" : "D-" + days, "badge open" + (days <= 3 ? " urgent" : ""));
}

function card(row, now, onSave) {
  const status = statusFor(row, now);
  const article = tag("article", "", "notice-card " + status);
  const top = tag("div", "", "card-top");
  if (isNew(row, now)) top.append(tag("span", "NEW", "new-tag"));
  top.append(tag("span", row.fields.split("|").join(" · "), "card-field"));
  if (row.source === "demo") top.append(tag("span", "가상", "badge demo"));
  top.append(badge(row, status, now), saveButton(row, onSave));
  const heading = tag("h3");
  heading.append(link(row.title, siteBase() + (row.path || "notices") + "/" + row.id + "/", "card-link"));
  const regions = row.regions.split("|").filter(Boolean).join(" · ");
  const meta = tag("p", [row.organization, regions].filter(Boolean).join(" · "), "card-meta");
  const foot = tag("p", "", "card-foot");
  foot.append(tag("span", deadlineLabel(row.end, now, row.end_note), "card-deadline"));
  if (row.amount) foot.append(tag("span", row.amount, "card-amount"));
  article.append(top, heading, meta, foot);
  return article;
}

// "신청 가능"은 마감이 지나지 않은 공고 전부다. 마감일을 모르는 공고도 포함한다.
function matchesState(row, state, now = Date.now()) {
  const status = statusFor(row, now);
  return !state || (state === "active" ? status !== "closed" : status === state);
}

function matchesRegion(row, region) {
  const regions = row.regions.split("|");
  return !region || regions.includes(region) || (region === "전북" && regions.includes("군산"));
}

// 참가 대상: 제한이 없는 "누구나" 공모전은 어떤 대상을 골라도 보여 준다.
function matchesAudience(row, audience) {
  const values = (row.audience || "").split("|");
  return !audience || values.includes("누구나") || values.includes(audience);
}

function byDeadline(a, b) {
  const left = deadline(a.end);
  const right = deadline(b.end);
  return left === right ? a.title.localeCompare(b.title, "ko") : left - right;
}

// 제휴 광고 위치: 공고 4건 뒤에 첫 광고, 이후 공고 8건마다 하나. 공고가 4건보다 적으면 끝에 하나만 둔다.
function withPartners(cards, ads, first = 4, every = 8) {
  const items = [];
  let used = 0;
  cards.forEach((item, index) => {
    items.push(item);
    const count = index + 1;
    if (used < ads.length && count >= first && (count - first) % every === 0) items.push(ads[used++]);
  });
  if (!used && cards.length && ads.length) items.push(ads[0]);
  return items;
}

// 공고 카드 목록. 6건마다 광고 자리를 두고, 미리 넣어 둔 HTML 카드는 지우고 다시 그린다.
function feed(results, ads) {
  results.replaceChildren();
  const chunks = [];
  const places = [];
  for (let index = 0; index <= AD_MAX; index++) {
    const chunk = tag("div", "", "result-chunk");
    chunks.push(chunk);
    results.append(chunk);
    if (index < AD_MAX) {
      const place = tag("div", "", "feed-ad");
      place.hidden = true;
      places.push(place);
      results.append(place);
    }
  }
  // 제휴 광고를 공고 카드 사이에 넣는다(자바스크립트가 꺼져 있으면 목록 아래에 그대로 둔다).
  const partners = Array.from(document.querySelectorAll(".partner-ad"));
  for (const partner of partners) partner.remove();
  return (rows, now, empty, onSave) => {
    for (const chunk of chunks) chunk.replaceChildren();
    if (rows.length) {
      const wide = window.matchMedia("(min-width: 768px)").matches;
      const shown = partners.filter(ad => !ad.hidden && !(wide && ad.classList.contains("mobile-only")));
      const items = withPartners(rows.map(row => card(row, now, onSave)), shown);
      chunks.forEach((chunk, index) => {
        const from = index * AD_EVERY;
        const to = index === AD_MAX ? items.length : from + AD_EVERY;
        chunk.append(...items.slice(from, to));
      });
    } else if (empty) {
      chunks[0].append(empty);
    }
    feedAdsVisible(rows.length).forEach((visible, index) => showAd(places[index], visible, ads));
    limitVignette(results);
  };
}

function emptyState(title, text, action, onClick) {
  const empty = tag("div", "", "empty");
  empty.append(tag("div", "", "empty-icon"), tag("h3", title), tag("p", text));
  if (action) {
    const button = tag("button", action, "button secondary");
    button.type = "button";
    button.addEventListener("click", onClick);
    empty.append(button);
  }
  return empty;
}

function pressed(button) {
  return button.getAttribute("aria-pressed") === "true";
}

// 홈과 공모전 목록이 함께 쓴다. 공모전에는 지역·접수 상태 대신 참가 대상과 복지·공익 주제가 있다.
function home() {
  const records = read("notices");
  const noun = isContest() ? "공모전" : "공고";
  const audience = byId("audience");
  const welfare = byId("welfare");
  const search = byId("search");
  const region = byId("region");
  const state = byId("status");
  const sort = byId("sort");
  const urgent = byId("urgent");
  const savedOnly = byId("saved-only");
  const topics = Array.from(document.querySelectorAll("#topics [data-field]"));
  const form = byId("filters");
  const draw = feed(byId("results"), startAds());
  let field = "";
  if (new URLSearchParams(location.search).get("saved") === "1") savedOnly.setAttribute("aria-pressed", "true");

  function setField(value) {
    field = value;
    for (const button of topics) button.setAttribute("aria-pressed", String(button.dataset.field === value));
  }

  function clearToggles() {
    setField("");
    urgent.setAttribute("aria-pressed", "false");
    if (welfare) welfare.setAttribute("aria-pressed", "false");
    savedOnly.setAttribute("aria-pressed", "false");
  }

  function render() {
    const now = Date.now();
    const saved = savedIds();
    const terms = search.value.normalize("NFC").trim().toLowerCase().split(/\s+/).filter(Boolean);
    const matches = records.filter(row => {
      const searchable = [row.title, row.organization, row.fields, row.eligibility, row.regions]
        .join(" ").normalize("NFC").toLowerCase();
      return terms.every(term => searchable.includes(term)) &&
        (!field || row.fields.split("|").includes(field)) &&
        // 홈에는 지난 공고를 보여 주지 않는다. 지난 공고는 분야·지역 페이지 아래에만 흐리게 보인다.
        statusFor(row, now) !== "closed" &&
        (!region || matchesRegion(row, region.value)) && (!state || matchesState(row, state.value, now)) &&
        (!audience || matchesAudience(row, audience.value)) &&
        (!welfare || !pressed(welfare) || row.welfare === "yes") &&
        (!pressed(urgent) || isUrgent(row, now)) && (!pressed(savedOnly) || saved.has(row.id));
    }).sort((a, b) => {
      const left = a.added_on || a.checked_on;
      const right = b.added_on || b.checked_on;
      if (sort.value === "recent" && left !== right) return right.localeCompare(left);
      return byDeadline(a, b);
    });
    byId("open-count").textContent = records.filter(row => matchesState(row, "active", now)).length + "건";
    byId("result-count").textContent = matches.length + "건";
    byId("saved-count").textContent = saved.size ? String(saved.size) : "";
    const empty = pressed(savedOnly) && !saved.size
      ? emptyState("찜한 " + noun + (isContest() ? "이" : "가") + " 없어요", "카드의 ♡를 누르면 이 기기에 저장돼요.", "전체 " + noun + " 보기", () => {
        clearToggles();
        render();
      })
      : emptyState("조건에 맞는 " + noun + (isContest() ? "이" : "가") + " 없어요", "검색어나 조건을 바꿔 보세요.", "전체 " + noun + " 보기", () => {
        form.reset();
        clearToggles();
        if (state) state.value = "active";
        render();
        byId("results-title").setAttribute("tabindex", "-1");
        byId("results-title").focus();
      });
    draw(matches, now, empty, () => { if (pressed(savedOnly)) render(); else byId("saved-count").textContent = savedIds().size || ""; });
  }

  for (const button of topics) button.addEventListener("click", () => { setField(button.dataset.field); render(); });
  for (const button of [urgent, savedOnly, welfare].filter(Boolean)) {
    button.addEventListener("click", () => {
      button.setAttribute("aria-pressed", String(!pressed(button)));
      render();
    });
  }
  form.addEventListener("submit", event => { event.preventDefault(); render(); });
  search.addEventListener("input", render);
  for (const select of [region, state, audience, sort].filter(Boolean)) select.addEventListener("change", render);
  form.addEventListener("reset", () => setTimeout(() => {
    clearToggles();
    render();
  }));
  observeClock(records, render);
}

// 분야·지역 모아보기: 빌드할 때 넣은 카드를 지금 시각 기준으로 다시 그린다(마감된 공고는 뺀다).
// 분야·지역 모아보기: 신청 가능한 공고는 위에, 마감된 공고는 아래 "지난 공고"에 흐리게 보여 준다.
// 빌드한 뒤 마감 시각이 지난 공고도 지금 시각 기준으로 아래로 옮긴다.
function listPage() {
  const records = read("notices");
  const draw = feed(byId("results"), startAds());
  const past = byId("past");
  const pastResults = byId("past-results");
  observeClock(records, () => {
    const now = Date.now();
    const rows = records.filter(row => matchesState(row, "active", now)).sort(byDeadline);
    const closed = records.filter(row => statusFor(row, now) === "closed")
      .sort((a, b) => b.end.localeCompare(a.end));
    byId("open-count").textContent = rows.length + "건";
    byId("result-count").textContent = rows.length + "건";
    draw(rows, now, emptyState("지금 신청할 수 있는 공고가 없어요",
      "아래 지난 공고를 참고하거나 다른 분야·지역을 둘러보세요."));
    if (past) {
      past.hidden = !closed.length;
      byId("past-count").textContent = closed.length + "건";
      pastResults.replaceChildren(...closed.map(row => card(row, now)));
    }
  });
}

function say(message) {
  const status = byId("tool-status");
  if (status) status.textContent = message;
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch (error) {
    return false;
  }
}

function detailTools(notice) {
  const save = document.querySelector("[data-save]");
  if (save) {
    const paint = on => {
      save.textContent = on ? (isContest() ? "♥ 찜한 공모전" : "♥ 찜한 공고") : "♡ 찜하기";
      save.setAttribute("aria-pressed", String(on));
    };
    paint(savedIds().has(notice.id));
    save.hidden = false;
    save.addEventListener("click", () => {
      const on = toggleSaved(notice.id);
      paint(on);
      say(on ? "이 기기에 찜해 두었어요. " + (isContest() ? "공모전 목록의 '찜한 공모전'" : "위쪽 '찜한 공고'") + "에서 다시 볼 수 있어요." : "찜을 해제했어요.");
    });
  }
  const share = document.querySelector("[data-share]");
  if (share && navigator.share) {
    share.hidden = false;
    share.addEventListener("click", () => {
      navigator.share({ title: notice.title, url: location.href }).catch(() => {});
    });
  }
  const copy = document.querySelector("[data-copy-link]");
  if (copy && navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener("click", async () => {
      say(await copyText(location.href) ? "링크를 복사했어요. 대화방에 붙여 넣어 공유하세요." : "복사하지 못했어요. 주소창의 주소를 복사해 주세요.");
    });
  }
}

function copyButtons() {
  for (const button of document.querySelectorAll("[data-copy]")) {
    button.addEventListener("click", async () => {
      const source = byId(button.dataset.copy);
      const done = await copyText(source.value);
      if (!done) source.select();
      button.textContent = done ? "복사했어요" : "글을 선택했어요. 복사해 주세요";
    });
  }
}

function observeClock(records, render) {
  let timer;
  function refresh() {
    clearTimeout(timer);
    render();
    const now = Date.now();
    // Refresh at the earliest opening, closing or Korean midnight, including on return to a background tab.
    let next = Math.floor((now + 9 * 3600000) / 86400000) * 86400000 + 15 * 3600000;
    for (const row of records) {
      const start = row.start && Date.parse(
        (row.start.includes("T") ? row.start + ":00" : row.start + "T00:00:00") + "+09:00");
      for (const time of [start, deadline(row.end) + 1]) {
        if (time > now && time < next) next = time;
      }
    }
    timer = setTimeout(refresh, Math.max(1, next - Date.now()));
  }
  document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
  refresh();
}

// 앱처럼 설치하기: 오프라인용 서비스 워커를 등록하고, 브라우저가 설치를 허용하면 "앱 설치" 버튼을 보여 준다.
function installable() {
  if ("serviceWorker" in navigator && (location.protocol === "https:" || location.hostname === "localhost")) {
    navigator.serviceWorker.register(siteBase() + "sw.js").catch(() => {});
  }
  const button = byId("install-app");
  if (!button) return;
  let prompt = null;
  window.addEventListener("beforeinstallprompt", event => {
    event.preventDefault();
    prompt = event;
    button.hidden = false;
  });
  button.addEventListener("click", async () => {
    if (!prompt) return;
    prompt.prompt();
    await prompt.userChoice.catch(() => null);
    prompt = null;
    button.hidden = true;
  });
  window.addEventListener("appinstalled", () => { button.hidden = true; });
}

// 기간이 끝난 제휴 광고는 다음 빌드 전이라도 숨긴다.
function hideEndedPartnerAds() {
  document.querySelectorAll(".partner-ad[data-end]").forEach(ad => {
    const end = ad.dataset.end;
    if (end && Date.now() > new Date(end + "T23:59:59+09:00").getTime()) ad.hidden = true;
  });
}

if (typeof module === "undefined") {
  installable();
  hideEndedPartnerAds();
}

if (typeof module !== "undefined") {
  module.exports = {
    statusFor, deadline, matchesRegion, matchesState, feedAdsVisible, daysLeft, isUrgent, isNew, deadlineLabel, matchesAudience, withPartners,
  };
} else if (document.body.dataset.page === "home" || document.body.dataset.page === "contests") {
  home();
} else if (document.body.dataset.page === "list") {
  listPage();
} else if (document.body.dataset.page === "weekly") {
  copyButtons();
  startAds();
} else if (document.body.dataset.page === "detail" || document.body.dataset.page === "contest") {
  const notice = read("notice");
  observeClock([notice], () => {
    const status = statusFor(notice);
    const pill = byId("detail-status");
    pill.textContent = states[status];
    pill.className = "pill " + status;
    pill.hidden = false;
  });
  detailTools(notice);
  if (byId("ad-placement")) showAd(byId("ad-placement"), true, startAds());
}
