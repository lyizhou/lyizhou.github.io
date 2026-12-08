(function () {
  'use strict';

  var I18N = {
    en: {
      "meta.title": "2ThetaLab · Yiou — AI Agents, Data APIs & Open Source",
      "meta.description": "Yiou (@2thetalab) builds lean AI agent systems, browserless data APIs, MCP servers, and small web tools. Independent builder and computational materials researcher.",
      "a11y.skip": "Skip to content",
      "nav.tools": "Tools",
      "nav.opensource": "Open Source",
      "nav.writing": "Writing",
      "nav.contact": "Contact",
      "hero.eyebrow": "2THETALAB · INDEPENDENT BUILDER",
      "hero.title": "Yiou — Building lean AI agents, data APIs & browser tools.",
      "hero.sub": "Independent AI Agent builder & computational materials researcher. Running multi-model agent systems in production and shipping browserless APIs & micro‑tools from 0 to 1.",
      "hero.cta.tools": "Explore Tools",
      "hero.cta.follow": "Follow @2thetalab",
      "meta.handle.label": "HANDLE",
      "meta.handle.value": "@2thetalab",
      "meta.tools.label": "LIVE TOOLS",
      "meta.tools.value": "5 Shipped",
      "meta.stack.label": "STACK",
      "meta.stack.value": "Multi-Agent · Python · TS",
      "meta.focus.label": "FOCUS",
      "meta.focus.value": "APIs · MCP · Micro-SaaS",
      "tools.index": "01 / TOOLS",
      "tools.title": "Tools & Products",
      "tools.note": "05 LIVE · 03 IN LAB",
      "featured.flag": "FLAGSHIP",
      "featured.badge1": "LIVE",
      "featured.badge2": "APIFY STORE + MCP",
      "featured.name": "Academic Paper & PDF → Markdown API",
      "featured.desc": "Extracts dual-column ArXiv, DOI & PubMed papers into clean Markdown with preserved tables, RAG-ready chunks, and Crossref-verified BibTeX. Works as an API or MCP server.",
      "featured.cta": "Try on Apify",
      "featured.specs": "SPECS",
      "featured.spec1": "5.32s avg",
      "featured.spec2": "$5 / 1k PDFs",
      "featured.spec3": "$0 on fail",
      "featured.spec4": "$5/mo free Apify credit",
      "tool1.badge": "LIVE · APIFY STORE",
      "tool1.name": "Shopify Store Intelligence API",
      "tool1.metric": "Zero-proxy · 42 App fingerprints · $2 / 1k products",
      "tool1.desc": "Browserless Shopify intelligence for any public store: full catalog & variant stock levels, price-change diffs, and tech-stack detection without proxies or CAPTCHAs.",
      "tool1.cta": "Open Actor",
      "tool2.badge": "LIVE · APIFY + RAPIDAPI",
      "tool2.name": "Bilibili Scraper API",
      "tool2.metric": "Zero-proxy · Search / Comments / Danmaku · $4 / 1k",
      "tool2.desc": "Browserless Bilibili data extraction covering keyword search, video metadata, comments, danmaku, subtitles, and creator profiles for LLM & research workflows.",
      "tool3.badge": "CHROME MV3 · EARLY ACCESS",
      "tool3.name": "ShopPulse — Shopify X-Ray Extension",
      "tool3.metric": "Minimal permissions · CSV Export · 30m Diff Alerts",
      "tool3.desc": "Lightweight Chrome extension that inspects any Shopify storefront in one click: 40+ detected apps, clean CSV export, and automated background price & restock alerts.",
      "tool3.cta": "Visit Site",
      "tool4.badge": "LIVE · WEB",
      "tool4.name": "BuyWise",
      "tool4.metric": "Decision helper · Pre-purchase compare",
      "tool4.desc": "Minimalist pre-purchase comparison and buying-decision landing tool built for faster, calmer shopping choices.",
      "tool4.cta": "Visit Site",
      "tool5.badge": "SERVICE · OPEN FOR BOOKINGS",
      "tool5.name": "2ThetaLab Studio — Commercial Video",
      "tool5.metric": "24h turnaround · 15s / 30s / monthly · From $149",
      "tool5.desc": "Product commercials and launch films produced end-to-end: consistent pack geometry, native sound design, English voiceover, and crisp vector end-cards. Three transparent USD packages from $149, delivered in 24–48 hours.",
      "tool5.side": "NEW · STUDIO",
      "tool5.price": "From $149",
      "tool5.cta": "Open Studio",
      "tool5.note": "REAL 15s DEMO INSIDE",
      "lab.label": "IN PROGRESS",
      "lab.note": "NO PUBLIC LINKS",
      "opensource.index": "02 / OPEN SOURCE",
      "opensource.title": "Open Source",
      "opensource.note": "05 PUBLIC REPOSITORIES",
      "filter.all": "All (5)",
      "filter.original": "Original (4)",
      "filter.fork": "Fork (1)",
      "badge.original": "ORIGINAL",
      "badge.fork": "FORK",
      "common.live": "Live",
      "repo1.desc": "Personal engineering & research blog built with Astro.",
      "repo2.desc": "Official product site, pricing, and compliance pages for ShopPulse Chrome extension.",
      "repo3.desc": "Landing page and assets for BuyWise pre-purchase comparison tool.",
      "repo4.desc": "Curated AI coding agent rules and operational guidelines.",
      "repo5.desc": "Fork of openusage.ai — open-source tracker for AI & SaaS subscription usage.",
      "writing.index": "03 / WRITING",
      "writing.title": "Writing",
      "writing.note": "X LONG-FORM · ENGINEERING NOTES",
      "writing.channel.x": "X LONG-FORM",
      "writing.channel.blog": "ASTRO BLOG",
      "writing1.title": "4-Tier Multi-Vendor AI Agent Model Routing Matrix",
      "writing1.sum": "A field guide to splitting agent work across four capability tiers and three model vendors.",
      "writing2.title": "Orca + T3 Code Two-Layer Agent Architecture Upgrade",
      "writing2.sum": "Notes on moving orchestration to a two-layer Orca + T3 Code setup.",
      "writing3.title": "2ThetaLab Engineering & Research Notes",
      "writing3.sum": "Long-form engineering write-ups, agent architecture notes, and research logs.",
      "contact.index": "04 / CONTACT",
      "contact.title": "Contact",
      "contact.note": "OPEN TO SELECT PROJECTS",
      "contact.eyebrow": "OPEN COLLABORATIONS",
      "contact.note.text": "Open to collaborations on AI agent tooling, data APIs, custom scrapers, MCP servers, and indie product partnerships.",
      "contact.label": "ELSEWHERE",
      "contact.apify": "Apify Store",
      "contact.copy": "Copy Email",
      "contact.copied": "Copied ✓",
      "footer.copy": "© 2026 2ThetaLab · Yiou",
      "footer.built": "Built without frameworks. Served statically via GitHub Pages."
    },
    zh: {
      "meta.title": "2ThetaLab · Yiou — AI Agent、数据 API 与开源",
      "meta.description": "Yiou（@2thetalab）构建轻量 AI Agent 系统、无头数据 API、MCP 服务与实用小工具。独立开发者、计算材料研究者。",
      "a11y.skip": "跳到主要内容",
      "nav.tools": "工具",
      "nav.opensource": "开源",
      "nav.writing": "写作",
      "nav.contact": "联系",
      "hero.eyebrow": "2THETALAB · 独立开发者",
      "hero.title": "Yiou — 构建轻量级 AI Agent、商业数据 API 与实用工具。",
      "hero.sub": "AI Agent 独立开发者与计算材料研究者。长期实战多模型 Agent 协作系统，专注把无头数据 API、浏览器插件与小工具从 0 做到 1。",
      "hero.cta.tools": "浏览工具",
      "hero.cta.follow": "关注 @2thetalab",
      "meta.handle.label": "标识",
      "meta.handle.value": "@2thetalab",
      "meta.tools.label": "在线工具",
      "meta.tools.value": "已上线 5 个",
      "meta.stack.label": "技术栈",
      "meta.stack.value": "多 Agent · Python · TS",
      "meta.focus.label": "方向",
      "meta.focus.value": "API · MCP · 微 SaaS",
      "tools.index": "01 / 工具",
      "tools.title": "工具与产品",
      "tools.note": "05 已上线 · 03 在研",
      "featured.flag": "旗舰",
      "featured.badge1": "线上",
      "featured.badge2": "APIFY 商店 + MCP",
      "featured.name": "学术论文与 PDF → Markdown API",
      "featured.desc": "5.32 秒将双栏 ArXiv / DOI / PubMed 学术论文转为高保真 Markdown，完整保留表格、RAG 分块与 Crossref 实核 BibTeX，支持 API 与 MCP 直连；Apify 免费号每月送 $5 可试跑约千篇。",
      "featured.cta": "在 Apify 试用",
      "featured.specs": "规格",
      "featured.spec1": "平均 5.32 秒",
      "featured.spec2": "$5 / 千篇 PDF",
      "featured.spec3": "失败 $0",
      "featured.spec4": "Apify 免费号每月 $5 额度",
      "tool1.badge": "线上 · APIFY 商店",
      "tool1.name": "Shopify 店铺情报 API",
      "tool1.metric": "零代理 · 42 款 App 指纹 · $2 / 千件商品",
      "tool1.desc": "零代理无头抓取任意公开 Shopify 店铺：全量商品与 SKU 库存、价格/库存变动监控与 42 款主流 App 技术栈识别，无验证码直出结构化 JSON。",
      "tool1.cta": "打开 Actor",
      "tool2.badge": "线上 · APIFY + RAPIDAPI",
      "tool2.name": "Bilibili 数据抓取 API",
      "tool2.metric": "零代理 · 搜索 / 评论 / 弹幕 · $4 / 千次",
      "tool2.desc": "免代理 B 站全链路数据接口，覆盖关键词搜索、视频详情、评论、弹幕、字幕与 UP 主画像，专为 LLM 与数据工作流输出干净 JSON。",
      "tool3.badge": "CHROME MV3 · 抢先体验",
      "tool3.name": "ShopPulse — Shopify 透视插件",
      "tool3.metric": "最小权限 · CSV 导出 · 30 分钟变动告警",
      "tool3.desc": "轻量 Chrome 插件，一键透视 Shopify 店铺技术栈（40+ App 识别）、导出商品 CSV，并支持后台每 30 分钟价格与补货变动告警。",
      "tool3.cta": "访问站点",
      "tool4.badge": "线上 · WEB",
      "tool4.name": "BuyWise",
      "tool4.metric": "决策辅助 · 买前比价",
      "tool4.desc": "面向理性消费决策的极简买前比价与选购辅助工具页面。",
      "tool4.cta": "访问站点",
      "tool5.badge": "服务 · 开放预约",
      "tool5.name": "2ThetaLab Studio — 商业视频",
      "tool5.metric": "24 小时交付 · 15 秒 / 30 秒 / 月度套餐 · $149 起",
      "tool5.desc": "端到端制作产品广告与发布片：稳定的包装几何一致性、原生音效设计、英文配音与清晰矢量片尾卡。三档透明美元报价，$149 起，24–48 小时交付。",
      "tool5.side": "新 · STUDIO",
      "tool5.price": "$149 起",
      "tool5.cta": "进入 Studio",
      "tool5.note": "内含真实 15 秒样片",
      "lab.label": "实验室在研",
      "lab.note": "暂未公开",
      "opensource.index": "02 / 开源",
      "opensource.title": "开源项目",
      "opensource.note": "05 个公开仓库",
      "filter.all": "全部 (5)",
      "filter.original": "原创 (4)",
      "filter.fork": "复刻 (1)",
      "badge.original": "原创",
      "badge.fork": "复刻",
      "common.live": "线上",
      "repo1.desc": "使用 Astro 构建的个人工程与研究博客。",
      "repo2.desc": "ShopPulse Chrome 插件的产品站、定价与合规页面。",
      "repo3.desc": "BuyWise 买前比价工具的落地页与素材。",
      "repo4.desc": "精选的 AI 编程 Agent 规则与操作指南。",
      "repo5.desc": "openusage.ai 的复刻版——开源追踪 AI 与 SaaS 订阅用量。",
      "writing.index": "03 / 写作",
      "writing.title": "写作",
      "writing.note": "X 长文 · 工程笔记",
      "writing.channel.x": "X 长文",
      "writing.channel.blog": "ASTRO 博客",
      "writing1.title": "4 档三厂多 Agent 模型路由表",
      "writing1.sum": "关于把 Agent 工作拆分到四个能力档位与三家模型厂商的实践笔记。",
      "writing2.title": "Orca + T3 Code 两层架构升级实录",
      "writing2.sum": "把编排层迁到 Orca + T3 Code 两层架构后的变化记录。",
      "writing3.title": "2ThetaLab 工程与研究博客",
      "writing3.sum": "长篇工程实录、Agent 架构笔记与研究日志。",
      "contact.index": "04 / 联系",
      "contact.title": "联系",
      "contact.note": "开放部分合作",
      "contact.eyebrow": "开放合作",
      "contact.note.text": "开放 AI Agent 工具、数据 API、定制爬虫、MCP 服务与独立产品方向的合作。",
      "contact.label": "其他入口",
      "contact.apify": "Apify 商店",
      "contact.copy": "复制邮箱",
      "contact.copied": "已复制 ✓",
      "footer.copy": "© 2026 2ThetaLab · Yiou",
      "footer.built": "无框架构建，由 GitHub Pages 静态托管。"
    }
  };

  var SUPPORTED = ['en', 'zh'];
  var currentLang = 'en';

  function detectLang() {
    var query = null;
    try {
      query = new URLSearchParams(window.location.search).get('lang');
    } catch (err) {}
    if (query === 'zh' || query === 'en') return query;
    try {
      var stored = localStorage.getItem('2thetalab_lang');
      if (stored === 'zh' || stored === 'en') return stored;
    } catch (err) {}
    return 'en';
  }

  function setMeta(attribute, name, content) {
    var node = document.querySelector('meta[' + attribute + '="' + name + '"]');
    if (node && content) node.setAttribute('content', content);
  }

  function applyLang(lang, persist) {
    if (SUPPORTED.indexOf(lang) === -1) lang = 'en';
    currentLang = lang;
    var dict = I18N[lang];

    document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.documentElement.setAttribute('data-lang', lang);

    document.querySelectorAll('[data-i18n]').forEach(function (node) {
      var key = node.getAttribute('data-i18n');
      var value = dict[key];
      if (typeof value === 'string') node.textContent = value;
    });

    document.title = dict['meta.title'];
    setMeta('name', 'description', dict['meta.description']);
    setMeta('property', 'og:title', dict['meta.title']);
    setMeta('property', 'og:description', dict['meta.description']);
    setMeta('name', 'twitter:title', dict['meta.title']);
    setMeta('name', 'twitter:description', dict['meta.description']);

    document.querySelectorAll('[data-lang-btn]').forEach(function (button) {
      button.setAttribute('aria-pressed', String(button.getAttribute('data-lang-btn') === lang));
    });

    var copyButton = document.querySelector('[data-copy-email]');
    if (copyButton) {
      copyButton.classList.remove('is-copied');
      var copyLabel = copyButton.querySelector('.copy-label');
      if (copyLabel) copyLabel.textContent = dict['contact.copy'];
      var copyStatus = copyButton.parentNode.querySelector('[data-copy-status]');
      if (copyStatus) copyStatus.textContent = '';
    }

    if (persist) {
      try {
        localStorage.setItem('2thetalab_lang', lang);
      } catch (err) {}
    }

    document.documentElement.classList.remove('i18n-boot');
  }

  function legacyCopy(text) {
    var area = document.createElement('textarea');
    area.value = text;
    area.setAttribute('readonly', '');
    area.style.position = 'fixed';
    area.style.top = '-1000px';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    var ok = false;
    try {
      ok = document.execCommand('copy');
    } catch (err) {}
    document.body.removeChild(area);
    return ok;
  }

  function initLanguage() {
    applyLang(detectLang(), true);

    document.querySelectorAll('[data-lang-btn]').forEach(function (button) {
      button.addEventListener('click', function () {
        var lang = button.getAttribute('data-lang-btn');
        if (lang && lang !== currentLang) applyLang(lang, true);
      });
    });
  }

  function initFilters() {
    var buttons = Array.prototype.slice.call(document.querySelectorAll('[data-filter]'));
    var rows = Array.prototype.slice.call(document.querySelectorAll('.repo-row'));

    buttons.forEach(function (button) {
      button.addEventListener('click', function () {
        var filter = button.getAttribute('data-filter');
        buttons.forEach(function (item) {
          var active = item === button;
          item.classList.toggle('is-active', active);
          item.setAttribute('aria-pressed', String(active));
        });
        rows.forEach(function (row) {
          row.hidden = filter !== 'all' && row.getAttribute('data-kind') !== filter;
        });
      });
    });
  }

  function initCopyEmail() {
    var button = document.querySelector('[data-copy-email]');
    if (!button) return;

    button.addEventListener('click', function () {
      var email = button.getAttribute('data-copy-email');
      var label = button.querySelector('.copy-label');
      var status = button.parentNode.querySelector('[data-copy-status]');
      var timer = null;

      function showCopied() {
        button.classList.add('is-copied');
        if (label) label.textContent = I18N[currentLang]['contact.copied'];
        if (status) status.textContent = I18N[currentLang]['contact.copied'];
        window.clearTimeout(timer);
        timer = window.setTimeout(function () {
          button.classList.remove('is-copied');
          if (label) label.textContent = I18N[currentLang]['contact.copy'];
          if (status) status.textContent = '';
        }, 1800);
      }

      function copyWithClipboard() {
        if (navigator.clipboard && window.isSecureContext) {
          navigator.clipboard.writeText(email).then(showCopied, function () {
            if (legacyCopy(email)) {
              showCopied();
            } else {
              window.location.href = 'mailto:' + email;
            }
          });
        } else if (legacyCopy(email)) {
          showCopied();
        } else {
          window.location.href = 'mailto:' + email;
        }
      }

      copyWithClipboard();
    });
  }

  initLanguage();
  initFilters();
  initCopyEmail();
}());
