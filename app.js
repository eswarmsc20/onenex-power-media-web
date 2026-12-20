// ONENEX POWER MEDIA WORKS — 10-Slide Auto-Scrolling Portal Engine (No Maps on Home)

(function () {
  const DATA = window.ONENEX_DATA;
  const BASE_ARTICLES = DATA.articles.slice();
  const LIVE_BY_LANG = { en: [], te: [], hi: [], or: [] };

  function L(obj, fallback = "") {
    if (!obj) return fallback;
    return obj[state.lang] || obj.en || fallback;
  }

  const FALLBACK_PHOTOS = {
    politics: "assets/onair-banner.jpg",
    andhra: "assets/onair-banner.jpg",
    telangana: "assets/onair-banner.jpg",
    world: "https://images.unsplash.com/photo-1526778548025-fa2f459cd5c1?auto=format&fit=crop&w=900&q=80",
    business: "https://images.unsplash.com/photo-1611974789855-9c2a0a7236a3?auto=format&fit=crop&w=900&q=80",
    sports: "https://images.unsplash.com/photo-1531415074968-036ba1b575da?auto=format&fit=crop&w=900&q=80",
    cinema: "https://images.unsplash.com/photo-1489599849927-2ee91cede3ba?auto=format&fit=crop&w=900&q=80",
    crime: "https://images.unsplash.com/photo-1453873531674-2151bcd01707?auto=format&fit=crop&w=900&q=80",
    astrology: "https://images.unsplash.com/photo-1532968961962-8a0cb3a2d4f5?auto=format&fit=crop&w=900&q=80",
    results: "https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=900&q=80"
  };

  function getArticlePhoto(art) {
    return art.image || FALLBACK_PHOTOS[art.category] || FALLBACK_PHOTOS.politics;
  }

  function getActivePool() {
    const live = LIVE_BY_LANG[state.lang] || [];
    return [...live, ...BASE_ARTICLES];
  }

  const state = {
    lang: "en",
    activeCategory: "home",
    selectedCountry: "all",
    selectedState: "all",
    selectedDistrict: "all",
    selectedRegion: "all",
    searchQuery: "",
    tickerIdx: 0,
    heroIdx: 0,
    heroPaused: false,
    miniIdx: 0,
    currentArticle: null
  };

  // DOM refs
  const tickerEl = document.getElementById("ticker-text");
  const newsGrid = document.getElementById("news-grid");
  const feedHeading = document.getElementById("feed-heading");
  const feedCount = document.getElementById("feed-count");
  const activeFilterLabel = document.getElementById("active-filter-label");
  const indiaFilterBar = document.getElementById("india-filter-bar");
  const worldFilterBar = document.getElementById("world-filter-bar");
  const selectState = document.getElementById("select-state");
  const selectDistrict = document.getElementById("select-district");
  const selectRegion = document.getElementById("select-region");
  const indiaBreadcrumb = document.getElementById("india-breadcrumb");
  const stateQuickPills = document.getElementById("state-quick-pills");
  const countryQuickPills = document.getElementById("country-quick-pills");
  const heroCarouselBox = document.getElementById("hero-carousel");
  const carouselSlidesEl = document.getElementById("carousel-slides");
  const carouselDotsEl = document.getElementById("carousel-dots");
  const carouselCaptionEl = document.getElementById("carousel-caption");
  const middleUpdatesList = document.getElementById("middle-updates-list");
  const sidebarNewsList = document.getElementById("sidebar-news-list");
  const miniCarouselBody = document.getElementById("mini-carousel-body");
  const miniCounter = document.getElementById("mini-counter");
  const searchInput = document.getElementById("search-input");

  const HERO_COUNT = 10;
  const MINI_COUNT = 5;

  function t() {
    return DATA.i18n[state.lang] || DATA.i18n.en;
  }

  function updateTranslations() {
    document.body.classList.toggle("lang-te", state.lang === "te");
    document.body.classList.toggle("lang-hi", state.lang === "hi");
    document.body.classList.toggle("lang-or", state.lang === "or");
    document.documentElement.lang = state.lang;
    const tr = t();
    document.getElementById("t-trending").textContent = tr.trending;
    document.getElementById("t-brand-sub").textContent = tr.brandSub;
    document.getElementById("t-act-latest").textContent = tr.latest;
    document.getElementById("t-act-breaking").textContent = tr.breaking;
    document.getElementById("t-act-live").textContent = tr.liveTv;
    document.getElementById("t-act-epaper").textContent = tr.ePaper;
    searchInput.placeholder = tr.searchPlaceholder;
    document.getElementById("lbl-state").textContent = tr.stateLabel;
    document.getElementById("lbl-district").textContent = tr.districtLabel;
    document.getElementById("lbl-region").textContent = tr.regionLabel;
    document.getElementById("reset-india-btn").textContent = tr.resetFilter;
    document.getElementById("reset-world-btn").textContent = tr.allCountries;
    document.getElementById("t-middle-title").textContent = tr.latest;
    document.getElementById("t-district-widget").textContent = tr.districtWidgetTitle;
    document.getElementById("t-follow-widget").textContent = tr.followTitle;
    document.getElementById("t-share").textContent = tr.shareText;
    document.getElementById("t-dont-miss").textContent =
      state.lang === "te" ? "ఇవి చదివారా" : state.lang === "hi" ? "इन्हें भी पढ़ें" : state.lang === "or" ? "ଏହା ପଢ଼ିଛନ୍ତି କି" : "Don't Miss";

    const dates = {
      en: "Sunday, December 20, 2026",
      te: "ఆదివారం, డిసెంబర్ 20, 2026",
      hi: "रविवार, 20 दिसंबर 2026",
      or: "ରବିବାର, ଡିସେମ୍ବର ୨୦, ୨୦୨୬"
    };
    const dateEl = document.getElementById("live-date");
    if (dateEl && !dateEl.textContent.includes("Auto-Updated")) {
      dateEl.textContent = dates[state.lang] || dates.en;
    }

    document.querySelectorAll("[data-nav]").forEach((el) => {
      const key = el.getAttribute("data-nav");
      if (key === "india") {
        el.textContent = state.lang === "te" ? "జాతీయం (రాష్ట్రాలు)" : state.lang === "hi" ? "भारत (राज्य)" : state.lang === "or" ? "ଭାରତ (ରାଜ୍ୟ)" : "India (States)";
      } else if (tr.nav[key]) {
        el.textContent = tr.nav[key];
      }
    });

    document.querySelectorAll(".lang-btn").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-lang") === state.lang);
    });

    updateTicker();
  }

  function updateTicker() {
    const list = DATA.tickers[state.lang] || DATA.tickers.en;
    tickerEl.textContent = list.join("   ★   ");
  }

  // --- 10-SLIDE AUTOMATIC SCROLLING HERO CAROUSEL ---
  function getHeroItems() {
    return getActivePool().slice(0, HERO_COUNT);
  }

  function renderHeroCarousel() {
    const showHero = state.activeCategory === "home" && !state.searchQuery.trim();
    heroCarouselBox.style.display = showHero ? "block" : "none";
    if (!showHero) return;

    const items = getHeroItems();
    carouselSlidesEl.innerHTML = "";
    carouselDotsEl.innerHTML = "";

    items.forEach((art, idx) => {
      const slide = document.createElement("div");
      slide.className = `carousel-slide ${idx === state.heroIdx ? "active" : ""}`;
      slide.style.backgroundImage = `url('${getArticlePhoto(art)}')`;
      slide.style.backgroundColor = art.accent || "#0f172a";
      slide.onclick = () => openModal(art);

      const loc = art.scope === "world"
        ? (L(DATA.worldCountries.find((c) => c.id === art.country)?.name, "World"))
        : [art.district, art.region].filter(Boolean).join(" • ");

      slide.innerHTML = `
        <div class="slide-top">
          <span class="slide-badge">${L(art.tag)}${loc ? " • " + loc : ""}</span>
          <span class="slide-counter">${idx + 1}/${items.length}</span>
        </div>
        <div class="slide-bottom">
          <div class="slide-headline">${L(art.title)}</div>
          <div class="slide-summary">${L(art.summary)}</div>
        </div>
      `;
      carouselSlidesEl.appendChild(slide);

      const dot = document.createElement("button");
      dot.className = `c-dot ${idx === state.heroIdx ? "active" : ""}`;
      dot.setAttribute("aria-label", `Slide ${idx + 1}`);
      dot.onclick = (e) => {
        e.stopPropagation();
        state.heroIdx = idx;
        updateHeroActive();
      };
      carouselDotsEl.appendChild(dot);
    });

    carouselCaptionEl.textContent = L(items[state.heroIdx]?.title);
  }

  function updateHeroActive() {
    const items = getHeroItems();
    const slides = carouselSlidesEl.querySelectorAll(".carousel-slide");
    const dots = carouselDotsEl.querySelectorAll(".c-dot");
    slides.forEach((s, i) => s.classList.toggle("active", i === state.heroIdx));
    dots.forEach((d, i) => d.classList.toggle("active", i === state.heroIdx));
    if (items[state.heroIdx]) {
      carouselCaptionEl.textContent = L(items[state.heroIdx].title);
    }
  }

  // Auto-scroll 10 hero updates every 4 seconds
  setInterval(() => {
    if (!state.heroPaused && state.activeCategory === "home" && !state.searchQuery.trim()) {
      state.heroIdx = (state.heroIdx + 1) % HERO_COUNT;
      updateHeroActive();
    }
  }, 4000);

  // Auto-scroll right-side "Don't Miss" (1/5) every 6 seconds
  setInterval(() => {
    state.miniIdx = (state.miniIdx + 1) % MINI_COUNT;
    renderMiniCarousel();
  }, 6000);

  // --- COMPACT GEO FILTER BARS (NO MAPS) ---
  function renderGeoBars() {
    const tr = t();
    const showIndia = ["india", "andhra", "telangana"].includes(state.activeCategory);
    const showWorld = state.activeCategory === "world";

    indiaFilterBar.style.display = showIndia ? "block" : "none";
    worldFilterBar.style.display = showWorld ? "block" : "none";

    if (showIndia) {
      selectState.innerHTML = `<option value="all">${tr.allIndia} (${tr.allStates})</option>`;
      DATA.indiaStates.forEach((st) => {
        const opt = document.createElement("option");
        opt.value = st.id;
        opt.textContent = L(st.name);
        if (state.selectedState === st.id) opt.selected = true;
        selectState.appendChild(opt);
      });

      const activeStObj = DATA.indiaStates.find((s) => s.id === state.selectedState);
      selectDistrict.innerHTML = `<option value="all">${tr.allDistricts}</option>`;
      if (activeStObj) {
        activeStObj.districts.forEach((d) => {
          const opt = document.createElement("option");
          opt.value = d;
          opt.textContent = d;
          if (state.selectedDistrict === d) opt.selected = true;
          selectDistrict.appendChild(opt);
        });
        selectDistrict.disabled = false;
      } else {
        selectDistrict.disabled = true;
      }

      selectRegion.innerHTML = `<option value="all">${tr.allRegions}</option>`;
      if (activeStObj) {
        activeStObj.regions.forEach((r) => {
          const opt = document.createElement("option");
          opt.value = r;
          opt.textContent = r;
          if (state.selectedRegion === r) opt.selected = true;
          selectRegion.appendChild(opt);
        });
        selectRegion.disabled = false;
      } else {
        selectRegion.disabled = true;
      }

      const parts = [tr.allIndia];
      if (activeStObj) parts.push(L(activeStObj.name));
      if (state.selectedDistrict !== "all") parts.push(state.selectedDistrict);
      if (state.selectedRegion !== "all") parts.push(state.selectedRegion);
      indiaBreadcrumb.textContent = parts.join(" → ");

      stateQuickPills.innerHTML = "";
      const allPill = document.createElement("button");
      allPill.className = `geo-pill ${state.selectedState === "all" ? "active" : ""}`;
      allPill.textContent = `🇮🇳 ${tr.allIndia}`;
      allPill.onclick = () => selectIndiaState("all");
      stateQuickPills.appendChild(allPill);

      DATA.indiaStates.forEach((st) => {
        const btn = document.createElement("button");
        btn.className = `geo-pill ${state.selectedState === st.id ? "active" : ""}`;
        btn.textContent = L(st.name);
        btn.onclick = () => selectIndiaState(st.id);
        stateQuickPills.appendChild(btn);
      });
    }

    if (showWorld) {
      countryQuickPills.innerHTML = "";
      const allBtn = document.createElement("button");
      allBtn.className = `geo-pill ${state.selectedCountry === "all" ? "active" : ""}`;
      allBtn.textContent = `🌍 ${tr.allCountries}`;
      allBtn.onclick = () => selectWorldCountry("all");
      countryQuickPills.appendChild(allBtn);

      DATA.worldCountries.forEach((c) => {
        const btn = document.createElement("button");
        btn.className = `geo-pill ${state.selectedCountry === c.id ? "active" : ""}`;
        btn.textContent = `${c.flag} ${L(c.name)}`;
        btn.onclick = () => selectWorldCountry(c.id);
        countryQuickPills.appendChild(btn);
      });
    }
  }

  function selectIndiaState(stId) {
    state.activeCategory = "india";
    state.selectedState = stId;
    state.selectedDistrict = "all";
    state.selectedRegion = "all";
    syncNavActive("india");
    renderAll();
  }

  function selectWorldCountry(countryId) {
    state.activeCategory = "world";
    state.selectedCountry = countryId;
    syncNavActive("world");
    renderAll();
  }

  function syncNavActive(cat) {
    document.querySelectorAll(".nav-item, .more-item").forEach((b) => {
      b.classList.toggle("active", b.getAttribute("data-cat") === cat);
    });
  }

  function getFilteredArticles() {
    let list = getActivePool();
    const q = state.searchQuery.trim().toLowerCase();

    if (q) {
      return list.filter((a) => {
        const hay = `${a.title.en} ${a.title.te} ${a.title.hi} ${a.summary.en} ${a.district || ""} ${a.region || ""} ${a.state || ""} ${a.country || ""}`.toLowerCase();
        return hay.includes(q);
      });
    }

    if (state.activeCategory === "world") {
      list = list.filter((a) => a.scope === "world");
      if (state.selectedCountry !== "all") list = list.filter((a) => a.country === state.selectedCountry);
    } else if (["india", "andhra", "telangana"].includes(state.activeCategory)) {
      list = list.filter((a) => a.scope === "india");
      if (state.selectedState !== "all") list = list.filter((a) => a.state === state.selectedState);
      if (state.selectedDistrict !== "all") list = list.filter((a) => a.district === state.selectedDistrict);
      if (state.selectedRegion !== "all") list = list.filter((a) => a.region === state.selectedRegion);
    } else if (state.activeCategory === "videos") {
      list = list.filter((a) => a.isVideo);
    } else if (state.activeCategory === "breaking") {
      list = list.slice(0, 10);
    } else if (state.activeCategory === "photos" || state.activeCategory === "weekend") {
      list = list.filter((a) => a.category === state.activeCategory || a.category === "cinema" || a.category === "exclusives");
    } else if (state.activeCategory === "calendar") {
      list = list.filter((a) => a.category === "astrology" || a.category === "calendar");
    } else if (!["home", "latest"].includes(state.activeCategory)) {
      list = list.filter((a) => a.category === state.activeCategory);
    }

    return list;
  }

  function renderNewsFeed() {
    const tr = t();
    let items = getFilteredArticles();
    let fallbackNote = false;

    if (items.length === 0) {
      fallbackNote = true;
      items = getActivePool().filter((a) => a.scope === (state.activeCategory === "world" ? "world" : "india")).slice(0, 6);
    }

    feedHeading.textContent = tr.nav[state.activeCategory] || tr.nav.latest;
    feedCount.textContent = items.length;
    activeFilterLabel.textContent = state.searchQuery.trim() ? `🔍 "${state.searchQuery.trim()}"` : "";

    newsGrid.innerHTML = "";
    if (fallbackNote) {
      const notice = document.createElement("div");
      notice.style.cssText = "grid-column: 1 / -1; background:#fff7ed; color:#9a3412; border:1px solid #fed7aa; padding:8px 12px; border-radius:7px; font-size:0.8rem; font-weight:600;";
      notice.textContent = tr.noStories;
      newsGrid.appendChild(notice);
    }

    items.forEach((art) => {
      const card = document.createElement("article");
      card.className = "news-card";
      card.onclick = () => openModal(art);

      const locText = art.scope === "world"
        ? L(DATA.worldCountries.find((c) => c.id === art.country)?.name, "World")
        : (art.district || L(art.tag));

      card.innerHTML = `
        <div class="news-thumb" style="background-image: url('${getArticlePhoto(art)}'); background-color: ${art.accent || '#0f172a'};">
          <span class="thumb-badge">${L(art.tag)}</span>
          <span class="thumb-loc">${locText}</span>
          ${art.isVideo ? '<span class="video-play">▶</span>' : ''}
        </div>
        <div class="news-body">
          <h3>${L(art.title)} <span class="news-time">[${art.time}]</span></h3>
          <p class="news-summary">${L(art.summary)}</p>
        </div>
      `;
      newsGrid.appendChild(card);
    });
  }

  function renderMiddleUpdates() {
    middleUpdatesList.innerHTML = "";
    getActivePool().slice(0, 11).forEach((art, idx) => {
      const li = document.createElement("li");
      li.className = "update-item";
      li.onclick = () => openModal(art);
      const isLive = idx === 0 || idx === 4;
      li.innerHTML = `
        <span class="sq-bullet"></span>
        <h4>${isLive ? '<span class="live-tag">● LIVE:</span>' : ""}${L(art.title)}</h4>
      `;
      middleUpdatesList.appendChild(li);
    });
  }

  function renderSidebarNews() {
    sidebarNewsList.innerHTML = "";
    const regionalPool = state.lang === "or"
      ? getActivePool().filter((a) => a.state === "OD" || a.state === "AP")
      : getActivePool().filter((a) => a.state === "AP" || a.state === "TG" || a.state === "OD");
    regionalPool.slice(0, 5).forEach((art) => {
      const row = document.createElement("div");
      row.className = "mini-item";
      row.onclick = () => openModal(art);
      row.innerHTML = `
        <div>
          <h4>${L(art.title)}</h4>
          <div class="mini-sub">${art.district || L(art.tag)} &bull; ${art.time}</div>
        </div>
      `;
      sidebarNewsList.appendChild(row);
    });
  }

  function renderMiniCarousel() {
    const picks = getActivePool().filter((a) => a.scope === "world" || a.isVideo).slice(0, MINI_COUNT);
    const art = picks[state.miniIdx % picks.length];
    if (!art) return;
    miniCounter.textContent = `${(state.miniIdx % picks.length) + 1}/${picks.length}`;
    miniCarouselBody.onclick = () => openModal(art);
    miniCarouselBody.innerHTML = `
      <div class="mini-card-visual" style="background-image: linear-gradient(180deg, rgba(15,23,42,0.3) 0%, rgba(15,23,42,0.85) 100%), url('${getArticlePhoto(art)}'); background-size:cover; background-position:center;">
        <span class="thumb-badge">${L(art.tag)}</span>
        <div style="font-size:0.78rem; font-weight:700;">🕒 ${art.time}</div>
      </div>
      <div style="font-size:0.86rem; font-weight:800; color:var(--primary); line-height:1.34;">${L(art.title)}</div>
    `;
  }

  function openModal(art) {
    state.currentArticle = art;
    const modal = document.getElementById("article-modal");
    const photoEl = document.getElementById("modal-photo");
    photoEl.src = getArticlePhoto(art);
    photoEl.onerror = () => { photoEl.src = FALLBACK_PHOTOS[art.category] || FALLBACK_PHOTOS.politics; };

    document.getElementById("modal-tag").textContent = L(art.tag);
    document.getElementById("modal-title").textContent = L(art.title);
    const metaParts = [`🕒 ${art.time}`, art.source ? `Source: ${art.source}` : "ONENEX POWER MEDIA DESK"];
    if (art.district) metaParts.push(`📍 ${art.district}${art.region ? " (" + art.region + ")" : ""}`);
    document.getElementById("modal-meta").textContent = metaParts.join("  •  ");

    const bodyEl = document.getElementById("modal-body");
    bodyEl.innerHTML = "";
    const rawBody = L(art.body) || L(art.summary) || "";
    const paras = rawBody.split(/\n\n+/).filter(Boolean);
    if (paras.length === 1) {
      if (state.lang === "te") {
        paras.push("ఈ వార్తకు సంబంధించిన మరిన్ని వివరాలు, అధికారుల స్పందన మరియు తాజా అప్‌డేట్స్ కోసం వనెక్స్ పవర్ మీడియా (Onenex Power Media) న్యూస్ డెస్క్ నిరంతరం పర్యవేక్షిస్తోంది.");
      } else if (state.lang === "hi") {
        paras.push("इस खबर से जुड़े ताज़ा अपडेट्स और विस्तृत विश्लेषण के लिए वननेक्स पावर मीडिया (Onenex Power Media) न्यूज़ डेस्क लगातार नज़र बनाए हुए है।");
      } else if (state.lang === "or") {
        paras.push("ଏହି ଖବର ସମ୍ପର୍କିତ ଅଧିକ ବିବରଣୀ ଏବଂ ତାଜା ଅପଡେଟ୍ ପାଇଁ ୱନନେକ୍ସ ପାୱାର ମିଡିଆ (Onenex Power Media) ନ୍ୟୁଜ୍ ଡେସ୍କ ନିରନ୍ତର ନଜର ରଖିଛି।");
      } else {
        paras.push("The Onenex Power Media News Desk is tracking further developments, official statements, and regional impact on this story across English, Telugu, Hindi, and Odia.");
      }
    }
    paras.forEach((pText) => {
      const p = document.createElement("p");
      p.textContent = pText;
      bodyEl.appendChild(p);
    });

    const sourceBar = document.getElementById("modal-source-bar");
    const srcLabel = art.source || "Onenex Power Media News Desk";
    sourceBar.innerHTML = `<span><strong>${state.lang === "te" ? "మూలం (Source):" : state.lang === "hi" ? "स्रोत (Source):" : state.lang === "or" ? "ଉତ୍ସ (Source):" : "Source:"}</strong> ${srcLabel}</span>` +
      (art.sourceUrl ? `<a href="${art.sourceUrl}" target="_blank" rel="noopener" style="color:var(--primary); font-weight:800; text-decoration:underline;">${state.lang === "te" ? "పూర్తి సోర్స్ వార్త చూడండి ↗" : state.lang === "hi" ? "मूल खबर पढ़ें ↗" : state.lang === "or" ? "ସମ୍ପୂର୍ଣ୍ଣ ଖବର ପଢ଼ନ୍ତୁ ↗" : "Read Original Source ↗"}</a>` : "");

    modal.classList.add("open");
  }

  function getStoryShareUrl(art) {
    const base = window.location.origin && window.location.origin.startsWith("http")
      ? `${window.location.origin}${window.location.pathname}`
      : "https://eswarmsc20.github.io/onenex-power-media-web/";
    return `${base}?story=${encodeURIComponent(art.id)}&lang=${state.lang}`;
  }

  function buildBrandedShareText(art) {
    const readMoreLabel = state.lang === "te"
      ? "👉 పూర్తి వార్త చదవండి:"
      : state.lang === "hi"
      ? "👉 पूरी खबर पढ़ें:"
      : state.lang === "or"
      ? "👉 ସମ୍ପୂର୍ଣ୍ଣ ଖବର ପଢ଼ନ୍ତୁ:"
      : "👉 Read Full Story:";
    const shareUrl = getStoryShareUrl(art);
    return (
      `🔴 *ONENEX POWER MEDIA WORKS*\n` +
      `━━━━━━━━━━━━━━━\n` +
      `📰 *${L(art.title)}*\n\n` +
      `${L(art.summary)}\n\n` +
      `${readMoreLabel}\n${shareUrl}\n\n` +
      `📺 YouTube: @OnenexPowerMedia\n` +
      `🌐 Web: onenexpowermedia.com`
    );
  }

  window.shareArticle = function (platform) {
    if (!state.currentArticle) return;
    const art = state.currentArticle;
    const brandedText = buildBrandedShareText(art);
    const shareUrl = getStoryShareUrl(art);

    if (platform === "whatsapp") {
      window.open(`https://wa.me/?text=${encodeURIComponent(brandedText)}`, "_blank");
    } else if (platform === "facebook") {
      window.open(`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(shareUrl)}&quote=${encodeURIComponent("ONENEX POWER MEDIA WORKS — " + art.title[state.lang])}`, "_blank");
    } else if (platform === "x") {
      const tweet = `🔴 ONENEX POWER MEDIA | ${art.title[state.lang]}`;
      window.open(`https://twitter.com/intent/tweet?text=${encodeURIComponent(tweet)}&url=${encodeURIComponent(shareUrl)}`, "_blank");
    } else if (platform === "copy") {
      navigator.clipboard.writeText(brandedText).then(() => {
        const btn = document.getElementById("btn-copy-share");
        if (btn) {
          const orig = btn.textContent;
          btn.textContent = "✅ Copied!";
          setTimeout(() => { btn.textContent = orig; }, 1800);
        }
      });
    }
  };

  // Helper: Load same-origin image safely without tainting canvas
  function loadCanvasImg(src) {
    return new Promise((resolve) => {
      if (window.location.protocol === "file:") {
        resolve(null); // Avoid file:// canvas taint SecurityError
        return;
      }
      const img = new Image();
      img.onload = () => resolve(img);
      img.onerror = () => resolve(null);
      img.src = src;
    });
  }

  // Wrap text into array of lines for dynamic full-article height measurement
  function wrapCanvasText(ctx, text, maxW) {
    const words = (text || "").split(/\s+/).filter(Boolean);
    const lines = [];
    let line = "";
    for (let i = 0; i < words.length; i++) {
      const test = line ? line + " " + words[i] : words[i];
      if (ctx.measureText(test).width > maxW && line) {
        lines.push(line);
        line = words[i];
      } else {
        line = test;
      }
    }
    if (line) lines.push(line);
    return lines;
  }

  // Generate FULL ARTICLE Newspaper-Grade Branded PNG (100% Bulletproof on Local, Live & Mobile)
  window.shareFullArticleImage = async function (useNativeShare, btnEl) {
    if (!state.currentArticle) return;
    const origLabel = btnEl ? btnEl.textContent : "";
    if (btnEl) btnEl.textContent = "⏳ Creating...";

    try {
      const art = state.currentArticle;
      const W = 1080;
      const PAD = 64;
      const CONTENT_W = W - PAD * 2;
      const fontFamily = state.lang === "te"
        ? "'Noto Sans Telugu', 'Nirmala UI', sans-serif"
        : state.lang === "hi"
        ? "'Noto Sans Devanagari', 'Nirmala UI', sans-serif"
        : state.lang === "or"
        ? "'Noto Sans Oriya', 'Nirmala UI', sans-serif"
        : "'Segoe UI', system-ui, sans-serif";

      const rawBody = L(art.body) || L(art.summary) || "";
      const paras = rawBody.split(/\n\n+/).filter(Boolean);
      if (paras.length === 1) {
        if (state.lang === "te") {
          paras.push("ఈ వార్తకు సంబంధించిన మరిన్ని వివరాలు, అధికారుల స్పందన మరియు తాజా అప్‌డేట్స్ కోసం వనెక్స్ పవర్ మీడియా (Onenex Power Media) న్యూస్ డెస్క్ నిరంతరం పర్యవేక్షిస్తోంది.");
        } else if (state.lang === "hi") {
          paras.push("इस खबर से जुड़े ताज़ा अपडेट्स और विस्तृत विश्लेषण के लिए वननेक्स पावर मीडिया (Onenex Power Media) न्यूज़ डेस्क लगातार नज़र बनाए हुए है।");
        } else if (state.lang === "or") {
          paras.push("ଏହି ଖବର ସମ୍ପର୍କିତ ଅଧିକ ବିବରଣୀ ଏବଂ ତାଜା ଅପଡେଟ୍ ପାଇଁ ୱନନେକ୍ସ ପାୱାର ମିଡିଆ (Onenex Power Media) ନ୍ୟୁଜ୍ ଡେସ୍କ ନିରନ୍ତର ନଜର ରଖିଛି।");
        } else {
          paras.push("The Onenex Power Media News Desk is tracking further developments, official statements, and regional impact on this story across English, Telugu, Hindi, and Odia.");
        }
      }

      const [logoImg, bannerImg] = await Promise.all([
        loadCanvasImg("assets/onenex-logo.png"),
        loadCanvasImg("assets/onair-banner.jpg")
      ]);

      const mCanvas = document.createElement("canvas");
      const mCtx = mCanvas.getContext("2d");
      mCtx.font = `800 46px ${fontFamily}`;
      const titleLines = wrapCanvasText(mCtx, L(art.title), CONTENT_W);
      mCtx.font = `500 32px ${fontFamily}`;
      const paraBlocks = paras.map((p) => wrapCanvasText(mCtx, p, CONTENT_W));

      const HEADER_H = 160;
      const HERO_H = 240;
      const TITLE_BLOCK_H = 44 + titleLines.length * 64 + 44;
      const BODY_H = paraBlocks.reduce((acc, lines) => acc + lines.length * 52 + 34, 24);
      const FOOTER_H = 175;
      const TOTAL_H = Math.max(1320, HEADER_H + HERO_H + TITLE_BLOCK_H + BODY_H + FOOTER_H);

      const canvas = document.createElement("canvas");
      canvas.width = W;
      canvas.height = TOTAL_H;
      const ctx = canvas.getContext("2d");

      ctx.fillStyle = "#ffffff";
      ctx.fillRect(0, 0, W, TOTAL_H);

      const headGrad = ctx.createLinearGradient(0, 0, W, 0);
      headGrad.addColorStop(0, "#072863");
      headGrad.addColorStop(1, "#0b3d91");
      ctx.fillStyle = headGrad;
      ctx.fillRect(0, 0, W, HEADER_H);
      ctx.fillStyle = "#16a34a";
      ctx.fillRect(0, HEADER_H - 8, W, 8);

      // Brand Emblem (real logo on http/https, crisp vector badge fallback)
      ctx.save();
      ctx.beginPath();
      ctx.arc(106, 78, 50, 0, Math.PI * 2);
      ctx.closePath();
      ctx.fillStyle = "#ffffff";
      ctx.fill();
      if (logoImg) {
        ctx.clip();
        ctx.drawImage(logoImg, 56, 28, 100, 100);
      } else {
        ctx.fillStyle = "#16a34a";
        ctx.font = "900 34px 'Segoe UI', sans-serif";
        ctx.textAlign = "center";
        ctx.fillText("ONX", 106, 90);
        ctx.textAlign = "left";
      }
      ctx.restore();

      ctx.fillStyle = "#4ade80";
      ctx.font = "900 44px 'Segoe UI', sans-serif";
      ctx.fillText("ONENEX", 178, 72);
      ctx.fillStyle = "#ffffff";
      ctx.fillText("POWER MEDIA WORKS", 368, 72);
      ctx.fillStyle = "#cbd5e1";
      ctx.font = `700 22px ${fontFamily}`;
      ctx.fillText("NATIONAL DIGITAL NEWS NETWORK  •  ENGLISH • తెలుగు • हिन्दी", 178, 114);

      let y = HEADER_H;
      const heroGrad = ctx.createLinearGradient(0, y, W, y + HERO_H);
      heroGrad.addColorStop(0, "#0b3d91");
      heroGrad.addColorStop(1, "#052e16");
      ctx.fillStyle = heroGrad;
      ctx.fillRect(0, y, W, HERO_H);
      if (bannerImg) {
        ctx.save();
        ctx.globalAlpha = 0.42;
        ctx.drawImage(bannerImg, 0, y, W, HERO_H);
        ctx.restore();
      }

      const tagTxt = (L(art.tag) || "BREAKING NEWS").toUpperCase();
      ctx.font = `800 24px ${fontFamily}`;
      const tagW = Math.min(480, ctx.measureText(tagTxt).width + 64);
      ctx.fillStyle = "#16a34a";
      ctx.fillRect(PAD, y + 32, tagW, 46);
      ctx.fillStyle = "#ffffff";
      ctx.fillText("● " + tagTxt, PAD + 18, y + 63);

      const locLine = [`🕒 ${art.time}`, art.district ? `📍 ${art.district}` : "ONENEX DESK"].join("   •   ");
      ctx.fillStyle = "#e2e8f0";
      ctx.font = `700 24px ${fontFamily}`;
      ctx.fillText(locLine, PAD, y + HERO_H - 28);

      y += HERO_H + 56;
      ctx.fillStyle = "#0b3d91";
      ctx.font = `800 46px ${fontFamily}`;
      titleLines.forEach((line) => {
        ctx.fillText(line, PAD, y);
        y += 64;
      });

      ctx.fillStyle = "#16a34a";
      ctx.fillRect(PAD, y - 22, 170, 6);
      y += 30;

      ctx.fillStyle = "#1e293b";
      ctx.font = `500 32px ${fontFamily}`;
      paraBlocks.forEach((lines) => {
        lines.forEach((line) => {
          ctx.fillText(line, PAD, y);
          y += 52;
        });
        y += 30;
      });

      const fy = TOTAL_H - FOOTER_H;
      ctx.fillStyle = "#072863";
      ctx.fillRect(0, fy, W, FOOTER_H);
      ctx.fillStyle = "#16a34a";
      ctx.fillRect(0, fy, W, 8);

      ctx.fillStyle = "#ffffff";
      ctx.font = "800 30px 'Segoe UI', sans-serif";
      ctx.fillText("ONENEX POWER MEDIA WORKS  •  onenexpowermedia.com", PAD, fy + 66);
      ctx.fillStyle = "#86efac";
      ctx.font = "700 25px 'Segoe UI', sans-serif";
      ctx.fillText("▶ YouTube: @OnenexPowerMedia   |   📘 Facebook   |   📸 Instagram", PAD, fy + 114);
      ctx.fillStyle = "#94a3b8";
      ctx.font = `600 21px ${fontFamily}`;
      ctx.fillText(`Source: ${art.source || "Onenex Power Media Desk"}`, PAD, fy + 152);

      const fileName = `Onenex_Power_Media_${Date.now()}.png`;
      const dataUrl = canvas.toDataURL("image/png");

      // Native mobile share with PNG file if supported
      if (useNativeShare && navigator.share && typeof File !== "undefined") {
        try {
          const res = await fetch(dataUrl);
          const blob = await res.blob();
          const file = new File([blob], fileName, { type: "image/png" });
          if (navigator.canShare && navigator.canShare({ files: [file] })) {
            await navigator.share({
              files: [file],
              title: `ONENEX POWER MEDIA — ${art.title[state.lang]}`
            });
            if (btnEl) { btnEl.textContent = "✅ Shared!"; setTimeout(() => { btnEl.textContent = origLabel; }, 1800); }
            return;
          }
        } catch (err) {
          // Fall through to reliable direct download
        }
      }

      // Reliable direct PNG download (works on desktop & mobile browsers)
      const a = document.createElement("a");
      a.href = dataUrl;
      a.download = fileName;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);

      if (btnEl) { btnEl.textContent = "✅ Downloaded!"; setTimeout(() => { btnEl.textContent = origLabel; }, 2000); }
    } catch (err) {
      console.error("Image export error:", err);
      if (btnEl) { btnEl.textContent = "⚠️ Retry"; setTimeout(() => { btnEl.textContent = origLabel; }, 2000); }
    }
  };

  function renderAll() {
    updateTranslations();
    renderGeoBars();
    renderHeroCarousel();
    renderNewsFeed();
    renderMiddleUpdates();
    renderSidebarNews();
    renderMiniCarousel();
  }

  // Event Listeners
  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.lang = btn.getAttribute("data-lang");
      try { localStorage.setItem("onenex_user_lang", state.lang); } catch (e) {}
      document.querySelectorAll(".lang-btn").forEach((b) => b.classList.toggle("active", b === btn));
      renderAll();
    });
  });

  document.getElementById("theme-toggle").addEventListener("click", () => {
    document.body.classList.toggle("dark");
    document.getElementById("theme-toggle").textContent = document.body.classList.contains("dark") ? "☀️" : "🌙";
  });

  document.getElementById("brand-home").addEventListener("click", () => {
    state.activeCategory = "home";
    state.searchQuery = "";
    searchInput.value = "";
    syncNavActive("home");
    renderAll();
  });

  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cat = btn.getAttribute("data-cat");
      state.activeCategory = cat;
      state.searchQuery = "";
      searchInput.value = "";
      if (cat === "andhra") {
        state.selectedState = "AP";
        state.selectedDistrict = "all";
        state.selectedRegion = "all";
      } else if (cat === "telangana") {
        state.selectedState = "TG";
        state.selectedDistrict = "all";
        state.selectedRegion = "all";
      } else if (cat === "india") {
        state.selectedState = "all";
        state.selectedDistrict = "all";
        state.selectedRegion = "all";
      }
      syncNavActive(cat);
      renderAll();
    });
  });

  // More ("ఇంకా..") dropdown toggle & item clicks
  const navMoreWrap = document.getElementById("nav-more-wrap");
  const navMoreBtn = document.getElementById("nav-more-btn");
  if (navMoreBtn && navMoreWrap) {
    navMoreBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      navMoreWrap.classList.toggle("open");
    });
    document.addEventListener("click", (e) => {
      if (!navMoreWrap.contains(e.target)) navMoreWrap.classList.remove("open");
    });
  }

  document.querySelectorAll(".more-item").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cat = btn.getAttribute("data-cat");
      state.activeCategory = cat;
      state.searchQuery = "";
      searchInput.value = "";
      if (navMoreWrap) navMoreWrap.classList.remove("open");
      syncNavActive(cat);
      renderAll();
    });
  });

  document.querySelectorAll("[data-quick]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cat = btn.getAttribute("data-quick");
      state.activeCategory = cat;
      syncNavActive(cat);
      renderAll();
    });
  });

  // Hero Carousel controls
  document.getElementById("car-prev").addEventListener("click", (e) => {
    e.stopPropagation();
    state.heroIdx = (state.heroIdx - 1 + HERO_COUNT) % HERO_COUNT;
    updateHeroActive();
  });
  document.getElementById("car-next").addEventListener("click", (e) => {
    e.stopPropagation();
    state.heroIdx = (state.heroIdx + 1) % HERO_COUNT;
    updateHeroActive();
  });
  heroCarouselBox.addEventListener("mouseenter", () => { state.heroPaused = true; });
  heroCarouselBox.addEventListener("mouseleave", () => { state.heroPaused = false; });

  // Touch swipe support on mobile for 10-slide hero carousel
  let touchStartX = 0;
  heroCarouselBox.addEventListener("touchstart", (e) => {
    touchStartX = e.changedTouches[0].screenX;
    state.heroPaused = true;
  }, { passive: true });
  heroCarouselBox.addEventListener("touchend", (e) => {
    const diff = e.changedTouches[0].screenX - touchStartX;
    if (Math.abs(diff) > 40) {
      state.heroIdx = diff < 0
        ? (state.heroIdx + 1) % HERO_COUNT
        : (state.heroIdx - 1 + HERO_COUNT) % HERO_COUNT;
      updateHeroActive();
    }
    setTimeout(() => { state.heroPaused = false; }, 2500);
  }, { passive: true });

  // Mini carousel controls
  document.getElementById("mini-prev").addEventListener("click", () => {
    state.miniIdx = (state.miniIdx - 1 + MINI_COUNT) % MINI_COUNT;
    renderMiniCarousel();
  });
  document.getElementById("mini-next").addEventListener("click", () => {
    state.miniIdx = (state.miniIdx + 1) % MINI_COUNT;
    renderMiniCarousel();
  });

  // Quick sidebar buttons
  document.getElementById("btn-quick-ap").addEventListener("click", () => selectIndiaState("AP"));
  document.getElementById("btn-quick-tg").addEventListener("click", () => selectIndiaState("TG"));
  const quickOd = document.getElementById("btn-quick-od");
  if (quickOd) quickOd.addEventListener("click", () => selectIndiaState("OD"));
  document.getElementById("btn-quick-world").addEventListener("click", () => selectWorldCountry("all"));

  selectState.addEventListener("change", (e) => selectIndiaState(e.target.value));
  selectDistrict.addEventListener("change", (e) => {
    state.selectedDistrict = e.target.value;
    renderAll();
  });
  selectRegion.addEventListener("change", (e) => {
    state.selectedRegion = e.target.value;
    renderAll();
  });
  document.getElementById("reset-india-btn").addEventListener("click", () => selectIndiaState("all"));
  document.getElementById("reset-world-btn").addEventListener("click", () => selectWorldCountry("all"));

  searchInput.addEventListener("input", (e) => {
    state.searchQuery = e.target.value;
    renderAll();
  });

  const modalCard = document.getElementById("modal-card");
  const modal916Btn = document.getElementById("modal-916-btn");
  if (modal916Btn && modalCard) {
    modal916Btn.addEventListener("click", () => {
      const is916 = modalCard.classList.toggle("vertical-916");
      modal916Btn.textContent = is916 ? "📰 Full View" : "📱 9:16 View";
    });
  }

  document.getElementById("modal-close").addEventListener("click", () => {
    document.getElementById("article-modal").classList.remove("open");
  });
  document.getElementById("article-modal").addEventListener("click", (e) => {
    if (e.target.id === "article-modal") document.getElementById("article-modal").classList.remove("open");
  });

  // Load auto-updated trilingual live RSS feed if available
  async function loadLiveNewsFeed() {
    try {
      const resp = await fetch(`./news-live.json?t=${Date.now()}`);
      if (!resp.ok) return;
      const live = await resp.json();
      if (live.articlesByLang) {
        LIVE_BY_LANG.en = live.articlesByLang.en || [];
        LIVE_BY_LANG.te = live.articlesByLang.te || [];
        LIVE_BY_LANG.hi = live.articlesByLang.hi || [];
        LIVE_BY_LANG.or = live.articlesByLang.or || [];
      } else if (Array.isArray(live.articles)) {
        LIVE_BY_LANG.en = live.articles;
      }
      if (live.tickers) {
        if (live.tickers.en && live.tickers.en.length) DATA.tickers.en = [...live.tickers.en, ...DATA.tickers.en];
        if (live.tickers.te && live.tickers.te.length) DATA.tickers.te = [...live.tickers.te, ...DATA.tickers.te];
        if (live.tickers.hi && live.tickers.hi.length) DATA.tickers.hi = [...live.tickers.hi, ...DATA.tickers.hi];
        if (live.tickers.or && live.tickers.or.length) DATA.tickers.or = [...live.tickers.or, ...DATA.tickers.or];
      }
      if (live.updatedAt) {
        const dateEl = document.getElementById("live-date");
        if (dateEl) dateEl.textContent = `🟢 Auto-Updated: ${live.updatedAt}`;
      }
      renderAll();
      checkDeepLinkStory();
    } catch (e) {
      checkDeepLinkStory();
    }
  }

  // Automatic Location-Based Language Detection (AP/TS -> Telugu, Odisha -> Odia, Hindi Belt -> Hindi, Others -> English)
  async function autoDetectLanguageByLocation() {
    const params = new URLSearchParams(window.location.search);
    if (params.get("lang")) return; // URL param takes top priority

    try {
      const saved = localStorage.getItem("onenex_user_lang");
      if (saved && ["en", "te", "hi", "or"].includes(saved)) {
        state.lang = saved;
        renderAll();
        return;
      }
    } catch (e) {}

    const mapRegionToLang = (regionStr, countryCode) => {
      const r = (regionStr || "").toLowerCase();
      if (r.includes("andhra") || r.includes("telangana")) return "te";
      if (r.includes("odisha") || r.includes("orissa")) return "or";
      const hindiStates = ["uttar pradesh", "bihar", "madhya pradesh", "rajasthan", "delhi", "haryana", "jharkhand", "chhattisgarh", "uttarakhand", "himachal", "chandigarh"];
      if (hindiStates.some((hs) => r.includes(hs))) return "hi";
      return "en";
    };

    const endpoints = ["https://ipwho.is/", "https://ipapi.co/json/"];
    for (const url of endpoints) {
      try {
        const resp = await fetch(url);
        if (!resp.ok) continue;
        const geo = await resp.json();
        const region = geo.region || geo.region_name || "";
        const country = geo.country_code || "";
        if (!region && !country) continue;

        const detected = mapRegionToLang(region, country);
        state.lang = detected;
        const badge = document.getElementById("geo-lang-badge");
        if (badge && region) {
          badge.textContent = `📍 ${region}`;
          badge.style.display = "inline";
        }
        renderAll();
        return;
      } catch (e) {
        // Try next geolocation endpoint
      }
    }
  }

  function checkDeepLinkStory() {
    const params = new URLSearchParams(window.location.search);
    const storyId = params.get("story");
    const langParam = params.get("lang");
    if (langParam && ["en", "te", "hi", "or"].includes(langParam) && state.lang !== langParam) {
      state.lang = langParam;
      renderAll();
    }
    if (storyId) {
      const found = getActivePool().find((a) => a.id === storyId);
      if (found) openModal(found);
    }
  }

  renderAll();
  autoDetectLanguageByLocation();
  loadLiveNewsFeed();
})();
