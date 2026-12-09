(function () {
  'use strict';

  var I18N = {
    en: {
      "meta.title": "2ThetaLab Studio — Weekly AI Ad Creative for DTC Brands",
      "meta.description": "Productized AI ad creative for overseas DTC brands: a $299 test pack, a $1,490/mo Growth retainer, and a $2,990/mo Scale retainer. 9:16 + 16:9, 48h turnaround, and a real 15s NOIR PRESSO demo.",
      "a11y.skip": "Skip navigation",
      "nav.showreel": "Showreel",
      "nav.pricing": "Pricing",
      "nav.velocity": "Velocity",
      "nav.process": "Process",
      "nav.book": "Book",
      "hero.eyebrow": "2THETALAB STUDIO · DTC AD CREATIVE",
      "hero.title": "Weekly ad hooks. No $10k studio shoot.",
      "hero.sub": "A productized AI ad-creative retainer for overseas DTC brands: 3 fresh hooks a week, 48-hour turnaround, and every export ready for Meta, TikTok, Reels, and Shopify.",
      "hero.line": "Start with a $299 test pack. Move into a monthly retainer once a hook proves itself.",
      "hero.cta.watch": "Watch the 15s Film",
      "hero.cta.book": "See Retainer Tiers ($299+)",
      "meta.turnaround.label": "TURNAROUND",
      "meta.turnaround.value": "48h Retainer · 72h Test Pack",
      "meta.formats.label": "DELIVERABLES",
      "meta.formats.value": "9:16 + 16:9 MP4",
      "meta.start.label": "STARTING AT",
      "meta.start.value": "$299 / Test Pack",
      "meta.cadence.label": "CADENCE",
      "meta.cadence.value": "3 Hooks / Week",
      "showreel.index": "01 / SHOWREEL",
      "showreel.title": "NOIR PRESSO — 15s Commercial",
      "showreel.note": "REAL DEMO · 3 HOOKS · SOUND ON",
      "stage.left": "NOIR PRESSO · 15.1s · PRODUCT AD",
      "stage.right": "PLAY WITH SOUND",
      "stage.fallback": "Your browser does not support HTML5 video.",
      "stage.download": "Download the MP4",
      "video.label": "NOIR PRESSO 15-second product commercial",
      "spec.client.label": "CLIENT",
      "spec.client.value": "NOIR PRESSO (DEMO)",
      "spec.runtime.label": "RUNTIME",
      "spec.runtime.value": "15.1 Seconds",
      "spec.format.label": "FORMAT",
      "spec.format.value": "1280×720 · 24fps",
      "spec.delivery.label": "DELIVERY",
      "spec.delivery.value": "H.264 MP4 + AAC",
      "showreel.caption": "A complete 15-second product ad: espresso macro, alpine lifestyle, and a vector logo end-card. Every tier ships at this craft level — the $299 test pack includes three hook variations at this bar.",
      "shot1.label": "85MM MACRO",
      "shot1.title": "Product Geometry",
      "shot1.desc": "Controlled specular highlights, steam, and locked matte-black titanium hardware. The espresso maker stays identical across every angle — no warped geometry, no invented details.",
      "shot2.label": "ALPINE LIFESTYLE",
      "shot2.title": "Context & Aspiration",
      "shot2.desc": "Wide environmental frame with natural light and real texture. Product-in-hand scale that still reads instantly on a phone screen.",
      "shot3.label": "HERO VECTOR END-CARD",
      "shot3.title": "Vector Logo Lockup",
      "shot3.desc": "Crisp vector end-card rendered in-engine: correct kerning, zero garbled text, and a clean final frame ready for paid social.",
      "pricing.index": "02 / PRICING",
      "pricing.title": "Three Productized Creative Tiers",
      "pricing.note": "START AT $299 · MONTH-TO-MONTH RETAINERS",
      "tier1.kicker": "ONE-TIME · ZERO-RISK TEST",
      "tier1.name": "Starter Ad Test Pack",
      "tier1.desc": "A zero-risk door-opener for Meta and TikTok testing: three distinct hooks on one product, delivered in 72 hours.",
      "tier1.f1": "3 × 15s product ad variations",
      "tier1.f2": "3 distinct scroll-stopping hooks",
      "tier1.f3": "9:16 + 16:9 exports",
      "tier1.f4": "Native SFX & sound design",
      "tier1.f5": "Commercial rights included",
      "tier1.f6": "72h delivery",
      "tier1.cta": "Start the $299 test pack",
      "common.oneTime": "/ one-time",
      "common.permonth": "/ month",
      "tier2.kicker": "MONTHLY · WEEKLY HOOK ENGINE",
      "tier2.badge": "MOST POPULAR",
      "tier2.name": "Growth Creative Retainer",
      "tier2.desc": "Your weekly creative pipeline: 3 new hooks every week, script and angle iteration, and a dedicated async channel.",
      "tier2.f1": "12 × 15s/30s testable product ad variants / mo",
      "tier2.f2": "3 new hooks every week",
      "tier2.f3": "Script & angle iteration",
      "tier2.f4": "Fast 48h turnaround",
      "tier2.f5": "Dedicated async Slack/email channel",
      "tier2.f6": "Commercial rights included",
      "tier2.cta": "Start Growth — $1,490/mo",
      "tier3.kicker": "MONTHLY · MULTI-SKU SCALE",
      "tier3.name": "Scale Performance Retainer",
      "tier3.desc": "For brands testing across a catalog: more variants, more SKUs, and a teardown of the hooks competitors are running.",
      "tier3.f1": "28 × testable variants / month",
      "tier3.f2": "Up to 4 SKUs",
      "tier3.f3": "Competitor ad hook teardown",
      "tier3.f4": "Reels / TikTok / YouTube Shorts / Shopify PDP exports",
      "tier3.f5": "Fast 48h turnaround",
      "tier3.f6": "Dedicated async Slack/email channel",
      "tier3.cta": "Start Scale — $2,990/mo",
      "pricing.foot": "ALL PRICES USD · MONTH-TO-MONTH AFTER FIRST CYCLE · CARD, ALIPAY & INVOICE VIA CREEM",
      "velocity.index": "03 / WHY VELOCITY",
      "velocity.title": "Why Testing Velocity Beats $10k Studio Shoots",
      "velocity.note": "ONE SYSTEM · MANY HYPOTHESES",
      "velocity.old.kicker": "THE TRADITIONAL ROUTE",
      "velocity.old.name": "$10k studio shoot",
      "velocity.old.lede": "One polished hero cut, built slowly and expensively.",
      "velocity.new.kicker": "THE WEEKLY ENGINE",
      "velocity.new.name": "2ThetaLab retainer",
      "velocity.new.lede": "A steady stream of testable hooks, built to be killed and replaced.",
      "velocity.r1.label": "Cost per testable ad",
      "velocity.r1.old": "$2,500+ after crew, talent, edit, and reshoots",
      "velocity.r1.new": "$125–$249 per finished variant",
      "velocity.r2.label": "Time to first test",
      "velocity.r2.old": "3–6 weeks of pre-pro, shoot, and post",
      "velocity.r2.new": "5s preview in 24h; hooks in 48–72h",
      "velocity.r3.label": "Variants per cycle",
      "velocity.r3.old": "1–2 hero cuts; every re-edit costs extra",
      "velocity.r3.new": "12–28 testable variants per month",
      "velocity.r4.label": "Hook iteration",
      "velocity.r4.old": "Wait for the next shoot date",
      "velocity.r4.new": "A new hook shipped every week",
      "velocity.r5.label": "Format coverage",
      "velocity.r5.old": "One master; extra cost per aspect ratio",
      "velocity.r5.new": "9:16 + 16:9, Reels / TikTok / Shorts / PDP",
      "velocity.r6.label": "When a hook flops",
      "velocity.r6.old": "The budget is already spent",
      "velocity.r6.new": "Kill it and brief the next batch",
      "velocity.quote": "A $10k shoot buys one polished guess. A retainer buys a testing system.",
      "velocity.foot": "COST PER TESTABLE AD: $125–$249 · CADENCE: WEEKLY · TURNAROUND: 48H",
      "process.index": "04 / PROCESS",
      "process.title": "How It Works",
      "process.note": "PRODUCT LINK → 5S PREVIEW → WEEKLY HOOKS",
      "step1.title": "Send Product Link",
      "step1.desc": "Drop a Shopify or Amazon product URL plus your logo. We pull the product, the claims, and the angles already running.",
      "step2.title": "5s Free Preview",
      "step2.desc": "Within 24 hours you get a 5-second hook preview on your real product. Approve the direction before any retainer starts.",
      "step3.title": "Ship Weekly Hooks",
      "step3.desc": "New hooks land every week in 48 hours, exported for 9:16 and 16:9. Kill losers, scale winners, brief the next batch.",
      "book.eyebrow": "START A CREATIVE CYCLE",
      "book.title": "Send a product link. See a hook in 24h.",
      "book.desc": "Email one product URL and your goal. You get a free 5-second preview, then a clear tier recommendation — test pack or retainer.",
      "book.note": "REPLY WITHIN 24H · WORLDWIDE · ENGLISH & 中文",
      "book.cta.email": "Email a Product Link",
      "book.cta.x": "DM @2thetalab on X",
      "book.fine": "CARD / ALIPAY · INVOICE AVAILABLE",
      "footer.copy": "© 2026 2ThetaLab Studio",
      "footer.note": "Card & Alipay checkout powered by Creem (direct checkout link activating upon merchant verification) / Invoice available.",
      "footer.back": "2ThetaLab"
    },
    zh: {
      "meta.title": "2ThetaLab Studio — 面向 DTC 品牌的每周 AI 广告创意",
      "meta.description": "为海外 DTC 品牌提供产品化 AI 广告创意：$299 测试包、$1,490/月 Growth 月度合作、$2,990/月 Scale 月度合作。9:16 + 16:9、48 小时交付，并附真实 15 秒 NOIR PRESSO 样片。",
      "a11y.skip": "跳到主要内容",
      "nav.showreel": "样片",
      "nav.pricing": "报价",
      "nav.velocity": "为什么",
      "nav.process": "流程",
      "nav.book": "下单",
      "hero.eyebrow": "2THETALAB STUDIO · DTC 广告创意",
      "hero.title": "每周新创意，告别 $10k 棚拍。",
      "hero.sub": "面向海外 DTC 品牌的产品化 AI 广告创意月度合作：每周 3 个新钩子、48 小时交付，所有导出直接适配 Meta、TikTok、Reels 与 Shopify。",
      "hero.line": "先用 $299 测试包验证方向，钩子跑通后再进入月度合作。",
      "hero.cta.watch": "观看 15 秒样片",
      "hero.cta.book": "查看月度方案（$299 起）",
      "meta.turnaround.label": "交付周期",
      "meta.turnaround.value": "48 小时（月付）· 72 小时（测试包）",
      "meta.formats.label": "交付格式",
      "meta.formats.value": "9:16 + 16:9 MP4",
      "meta.start.label": "起价",
      "meta.start.value": "$299 / 测试包",
      "meta.cadence.label": "节奏",
      "meta.cadence.value": "每周 3 个钩子",
      "showreel.index": "01 / 样片",
      "showreel.title": "NOIR PRESSO — 15 秒商业广告",
      "showreel.note": "真实样片 · 3 个钩子 · 请开声音",
      "stage.left": "NOIR PRESSO · 15.1 秒 · 产品广告",
      "stage.right": "请开启声音播放",
      "stage.fallback": "你的浏览器不支持 HTML5 视频。",
      "stage.download": "下载 MP4",
      "video.label": "NOIR PRESSO 15 秒产品广告",
      "spec.client.label": "品牌",
      "spec.client.value": "NOIR PRESSO（演示）",
      "spec.runtime.label": "时长",
      "spec.runtime.value": "15.1 秒",
      "spec.format.label": "规格",
      "spec.format.value": "1280×720 · 24fps",
      "spec.delivery.label": "交付",
      "spec.delivery.value": "H.264 MP4 + AAC",
      "showreel.caption": "一支完整的 15 秒产品广告：浓缩咖啡微距、高山生活场景与矢量 logo 片尾卡。每一档都按这个完成度交付——$299 测试包包含 3 个同水准的钩子变体。",
      "shot1.label": "85MM 微距",
      "shot1.title": "产品几何",
      "shot1.desc": "受控高光、蒸汽与锁定的磨砂黑拉丝钛机身轮廓。每个角度的产品硬件都保持一致——不扭曲结构，不编造细节。",
      "shot2.label": "高山生活",
      "shot2.title": "场景与向往",
      "shot2.desc": "宽阔的环境镜头，自然光与真实质感。手持比例在手机屏幕上也一眼可读。",
      "shot3.label": "矢量片尾卡",
      "shot3.title": "矢量 Logo 定格",
      "shot3.desc": "引擎内渲染的清晰矢量片尾卡：字距正确、零乱码，最后一帧可直接用于付费投放。",
      "pricing.index": "02 / 报价",
      "pricing.title": "三档产品化创意方案",
      "pricing.note": "测试包 $299 起 · 月度合作按月续约",
      "tier1.kicker": "单次 · 零风险测试",
      "tier1.name": "Starter 广告测试包",
      "tier1.desc": "面向 Meta 与 TikTok 测试的零风险敲门砖：同一产品、3 个不同钩子，72 小时交付。",
      "tier1.f1": "3 条 15 秒产品广告变体",
      "tier1.f2": "3 个不同的停刷钩子",
      "tier1.f3": "9:16 + 16:9 双版本导出",
      "tier1.f4": "原生音效与声音设计",
      "tier1.f5": "包含商业使用授权",
      "tier1.f6": "72 小时交付",
      "tier1.cta": "开始 $299 测试包",
      "common.oneTime": "/ 一次性",
      "common.permonth": "/ 月",
      "tier2.kicker": "月度 · 每周钩子引擎",
      "tier2.badge": "最受欢迎",
      "tier2.name": "Growth 创意月度合作",
      "tier2.desc": "你的每周创意产线：每周 3 个新钩子、脚本与角度持续迭代，并配备专属异步沟通渠道。",
      "tier2.f1": "每月 12 条 15 秒 / 30 秒可测试产品广告变体",
      "tier2.f2": "每周 3 个新钩子",
      "tier2.f3": "脚本与角度迭代",
      "tier2.f4": "48 小时快速交付",
      "tier2.f5": "专属异步 Slack / 邮件渠道",
      "tier2.f6": "包含商业使用授权",
      "tier2.cta": "开始 Growth — $1,490/月",
      "tier3.kicker": "月度 · 多 SKU 放量",
      "tier3.name": "Scale 效果月度合作",
      "tier3.desc": "适合跨多个产品持续测试的品牌：更多变体、更多 SKU，并拆解竞品正在跑的钩子。",
      "tier3.f1": "每月 28 条可测试变体",
      "tier3.f2": "最多 4 个 SKU",
      "tier3.f3": "竞品广告钩子拆解",
      "tier3.f4": "Reels / TikTok / YouTube Shorts / Shopify PDP 多版本导出",
      "tier3.f5": "48 小时快速交付",
      "tier3.f6": "专属异步 Slack / 邮件渠道",
      "tier3.cta": "开始 Scale — $2,990/月",
      "pricing.foot": "所有价格均为美元 · 首期后按月续约 · 通过 Creem 支持银行卡、支付宝与发票",
      "velocity.index": "03 / 为什么",
      "velocity.title": "为什么测试速度胜过 $10k 棚拍",
      "velocity.note": "一套系统 · 多种假设",
      "velocity.old.kicker": "传统路径",
      "velocity.old.name": "$10k 棚拍",
      "velocity.old.lede": "支出一大笔，慢慢打磨一支精致的英雄片。",
      "velocity.new.kicker": "每周钩子引擎",
      "velocity.new.name": "2ThetaLab 月度合作",
      "velocity.new.lede": "持续产出可测试的钩子，跑不动就换，不心疼。",
      "velocity.r1.label": "每条可测试广告成本",
      "velocity.r1.old": "团队、演员、剪辑与补拍后 $2,500 起",
      "velocity.r1.new": "每条成片 $125–$249",
      "velocity.r2.label": "首次测试时间",
      "velocity.r2.old": "3–6 周前期、拍摄与后期",
      "velocity.r2.new": "24 小时出 5 秒预览；48–72 小时出钩子",
      "velocity.r3.label": "单周期变体数",
      "velocity.r3.old": "1–2 支英雄片，每次重剪另计",
      "velocity.r3.new": "每月 12–28 条可测试变体",
      "velocity.r4.label": "钩子迭代",
      "velocity.r4.old": "等下一次拍摄档期",
      "velocity.r4.new": "每周交付一个新钩子",
      "velocity.r5.label": "格式覆盖",
      "velocity.r5.old": "一支母版，每多一个比例都加钱",
      "velocity.r5.new": "9:16 + 16:9，Reels / TikTok / Shorts / PDP",
      "velocity.r6.label": "钩子跑不动时",
      "velocity.r6.old": "预算已经花完",
      "velocity.r6.new": "直接砍掉，下一批马上补上",
      "velocity.quote": "一次 $10k 棚拍只买到一次精致的猜测；月度合作买到的是持续测试的系统。",
      "velocity.foot": "单条可测试广告：$125–$249 · 节奏：每周 · 交付：48 小时",
      "process.index": "04 / 流程",
      "process.title": "如何运作",
      "process.note": "产品链接 → 5 秒预览 → 每周钩子",
      "step1.title": "发送产品链接",
      "step1.desc": "发一个 Shopify 或 Amazon 产品链接和 Logo。我们会提取产品、卖点，以及正在跑的角度。",
      "step2.title": "5 秒免费预览",
      "step2.desc": "24 小时内，你会看到基于真实产品的 5 秒钩子预览。确认方向后，月度合作才开始。",
      "step3.title": "每周交付钩子",
      "step3.desc": "新钩子每周交付，48 小时出片，同时导出 9:16 与 16:9。砍掉输家，放大赢家，再给下一批 brief。",
      "book.eyebrow": "开始一个创意周期",
      "book.title": "发一个产品链接，24 小时看到钩子。",
      "book.desc": "邮件里放一个产品链接和你的目标即可。你会先收到免费的 5 秒预览，再得到清晰的档位建议——测试包或月度合作。",
      "book.note": "24 小时内回复 · 全球接单 · 中英文沟通",
      "book.cta.email": "邮件发送产品链接",
      "book.cta.x": "在 X 私信 @2thetalab",
      "book.fine": "银行卡 / 支付宝 · 可开发票",
      "footer.copy": "© 2026 2ThetaLab Studio",
      "footer.note": "银行卡与支付宝收款由 Creem 提供支持（商户验证通过后开放直接结账链接）/ 可开发票。",
      "footer.back": "2ThetaLab"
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
      var value = dict[node.getAttribute('data-i18n')];
      if (typeof value === 'string') node.textContent = value;
    });

    document.querySelectorAll('[data-i18n-aria]').forEach(function (node) {
      var value = dict[node.getAttribute('data-i18n-aria')];
      if (typeof value === 'string') node.setAttribute('aria-label', value);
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

    if (persist) {
      try {
        localStorage.setItem('2thetalab_lang', lang);
      } catch (err) {}
    }

    document.documentElement.classList.remove('i18n-boot');
  }

  applyLang(detectLang(), true);

  document.querySelectorAll('[data-lang-btn]').forEach(function (button) {
    button.addEventListener('click', function () {
      var lang = button.getAttribute('data-lang-btn');
      if (lang && lang !== currentLang) applyLang(lang, true);
    });
  });
}());
