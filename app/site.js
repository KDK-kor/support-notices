"use strict";

const states = {
  open: "접수 중", soon: "접수 예정", closed: "마감", unknown: "원문 확인",
};

function deadline(value) {
  if (!value) return Infinity;
  return Date.parse(value.includes("T") ? value + ":00+09:00" : value + "T23:59:59.999+09:00");
}

function statusFor(row, now = Date.now()) {
  if (!row.end) return "unknown";
  if (now > deadline(row.end)) return "closed";
  if (!row.start) return "unknown";
  const start = Date.parse((row.start.includes("T") ? row.start + ":00" : row.start + "T00:00:00") + "+09:00");
  return now < start ? "soon" : "open";
}

const byId = id => document.getElementById(id);
const read = id => JSON.parse(byId(id).textContent);
const valueOrUnknown = value => value || "원문 확인";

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

const AD_EVERY = 5;
const AD_MAX = 3;
const MOBILE = "(max-width: 767px)";

// 목록 사이 광고 위치: 첫 광고는 처음 5건 뒤(5건 이하면 목록 끝), 이후 5건마다 최대 3개.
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

function card(row, now) {
  const detail = "notices/" + row.id + "/";
  const status = statusFor(row, now);
  const article = tag("article", "", "notice-card");
  const main = tag("div", "", "notice-main");
  const chips = tag("div", "", "chips");
  chips.append(tag("span", states[status], "pill " + status));
  for (const field of row.fields.split("|")) chips.append(tag("span", field, "chip"));
  if (row.source === "demo") chips.append(tag("span", "개발용 가상 공고", "chip demo-chip"));
  const heading = tag("h3");
  heading.append(link(row.title, detail));
  const organization = tag("p", row.organization, "organization");
  const facts = tag("dl", "", "card-facts");
  for (const [name, value] of [
    ["신청 자격", valueOrUnknown(row.eligibility)],
    ["신청 가능 지역", valueOrUnknown(row.regions.replaceAll("|", " · "))],
  ]) {
    const group = tag("div");
    group.append(tag("dt", name), tag("dd", value));
    facts.append(group);
  }
  main.append(chips, heading, organization, facts);
  const side = tag("div", "", "notice-side");
  const date = tag("div", "", "card-date");
  date.append(tag("span", "접수 마감"));
  if (row.end) {
    const time = tag("time", row.end.replace("T", " "));
    time.dateTime = row.end;
    date.append(time);
    if (status === "open") {
      const days = Math.round((Date.parse(row.end.slice(0, 10)) -
        Date.parse(new Date(now + 9 * 3600000).toISOString().slice(0, 10))) / 86400000);
      date.append(tag("span", days === 0 ? "오늘 마감" : "D−" + days, "countdown"));
    }
  } else {
    date.append(tag("strong", "원문 확인"));
  }
  side.append(date, link("공식 공고 보기", row.official_url, "button primary", true),
    link("공고 상세", detail, "detail-link"));
  article.append(main, side);
  return article;
}

function matchesRegion(row, region) {
  const regions = row.regions.split("|");
  return !region || regions.includes(region) || (region === "전북" && regions.includes("군산"));
}

function home() {
  const records = read("notices");
  const search = byId("search");
  const field = byId("field");
  const region = byId("region");
  const state = byId("status");
  const results = byId("results");
  const form = byId("filters");
  const ads = startAds();
  const chunks = [];
  const feedAds = [];
  for (let index = 0; index <= AD_MAX; index++) {
    const chunk = tag("div", "", "result-chunk");
    chunks.push(chunk);
    results.append(chunk);
    if (index < AD_MAX) {
      const place = tag("div", "", "feed-ad");
      place.hidden = true;
      feedAds.push(place);
      results.append(place);
    }
  }

  function render() {
    const now = Date.now();
    const terms = search.value.normalize("NFC").trim().toLowerCase().split(/\s+/).filter(Boolean);
    const matches = records.filter(row => {
      const searchable = [row.title, row.organization, row.fields, row.eligibility, row.regions]
        .join(" ").normalize("NFC").toLowerCase();
      return terms.every(term => searchable.includes(term)) &&
        (!field.value || row.fields.split("|").includes(field.value)) &&
        matchesRegion(row, region.value) && (!state.value || statusFor(row, now) === state.value);
    }).sort((a, b) => {
      const left = deadline(a.end);
      const right = deadline(b.end);
      return left === right ? a.title.localeCompare(b.title, "ko") : left - right;
    });
    byId("result-count").textContent = matches.length + "건";
    for (const chunk of chunks) chunk.replaceChildren();
    if (matches.length) {
      chunks.forEach((chunk, index) => {
        const from = index * AD_EVERY;
        const to = index === AD_MAX ? matches.length : from + AD_EVERY;
        chunk.append(...matches.slice(from, to).map(row => card(row, now)));
      });
    } else {
      const empty = tag("div", "", "empty");
      empty.append(tag("div", "", "empty-icon"),
        tag("h3", "조건에 맞는 공고가 없어요"),
        tag("p", "검색어를 바꾸거나 전체 상태에서 다른 공고를 확인해 보세요."));
      const all = tag("button", "전체 상태 보기", "button secondary");
      all.type = "button";
      all.addEventListener("click", () => {
        search.value = field.value = region.value = state.value = "";
        render();
        byId("results-title").setAttribute("tabindex", "-1");
        byId("results-title").focus();
      });
      empty.append(all);
      chunks[0].append(empty);
    }
    feedAdsVisible(matches.length).forEach((visible, index) => showAd(feedAds[index], visible, ads));
    limitVignette(results);
  }

  form.addEventListener("submit", event => { event.preventDefault(); render(); });
  search.addEventListener("input", render);
  for (const select of [field, region, state]) select.addEventListener("change", render);
  form.addEventListener("reset", () => setTimeout(render));
  observeClock(records, render);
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

if (typeof module !== "undefined") {
  module.exports = { statusFor, deadline, matchesRegion, feedAdsVisible };
} else if (document.body.dataset.page === "home") {
  home();
} else if (document.body.dataset.page === "detail") {
  const notice = read("notice");
  observeClock([notice], () => {
    const status = statusFor(notice);
    const pill = byId("detail-status");
    pill.textContent = states[status];
    pill.className = "pill " + status;
    pill.hidden = false;
  });
  showAd(byId("ad-placement"), true, startAds());
}
