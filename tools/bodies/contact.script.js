/* A small shell. Every answer below is a fact from the CV, a project page or a
   repository. Nothing here is decorative filler.

   An answer is a list. A string is a paragraph, "" is a gap, "# ..." is a heading
   and row() is a name with its text beside it. Use double quotes, Turkish suffixes
   need the apostrophe. build_pages.py checks that every project page is listed. */
(function () {
  'use strict';

  var out = document.getElementById('cli-output');
  var form = document.getElementById('cli-form');
  var input = document.getElementById('cli-input');
  var typed = [];
  var typedPos = -1;
  var ran = [];        /* what is on the screen, to print it again in the other language */

  function lang() { return document.documentElement.getAttribute('lang') === 'tr' ? 'tr' : 'en'; }
  function esc(s) { return s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }

  function row(name, lines, opts) {
    return { name: name, lines: [].concat(lines), to: opts && opts.to, run: opts && opts.run };
  }
  function project(slug, name, lines) { return row(name, lines, { to: '/projects/' + slug + '/' }); }
  function command(name, text) { return row(name, text, { run: name }); }
  function space(slug, name) { return row(name, 'huggingface.co/spaces/byomer1021/' + name, { to: '/projects/' + slug + '/' }); }

  var DEMOS = [
    space("otonomarac", "otonomarac"),
    space("floorplan", "floorplan-parser"),
    space("ada", "ada-llm-gnn"),
    space("mevzuat", "mevzuat-rag"),
    row("payflow", "omercanatli.com/projects/payflow/", { to: "/projects/payflow/" })
  ];

  var OPEN_SOURCE = {
    en: [
      project("otonomarac", "otonomarac", ["distance and time to collision from one dashcam", "6.8% median distance error against a laser · live demo"]),
      project("trafikisaret", "trafikisaret", ["Turkish traffic-sign dataset and a two-stage model", "1018 signs by day, in rain and at night · AP50 0.916"]),
      project("smart-city", "smart-city-traffic-analysis", ["271.6 million New York taxi, Uber and Lyft trips as one graph", "closing JFK would raise its neighbours' load by 263%"]),
      project("plakatanima", "plakatanima", ["Turkish plate recognition, measured end to end", "155 of 272 plates fully automatic · TensorRT FP16 24.7x"]),
      project("payflow", "payflow", ["a programming language for subscription billing", "0 of 8,454 accepted random programs went wrong · runs in the browser"]),
      project("cse331", "cse331-computer-organization", ["a MIPS program and the CPU built to run it", "assembly, gate-level datapath, MIPS32 core, multiplier"]),
      project("floorplan", "floorplan-parser", ["floor plans to walls, doors and rooms, no learned models", "test door F1 0.904, wall IoU 0.913 · live demo"]),
      project("ada", "ada-llm-gnn", ["wheelchair access (ADA) checked on IFC buildings", "right on 398 of 400 unseen buildings with 20 rooms · live demo"]),
      project("mevzuat", "mevzuat-rag", ["Turkish QA over GTÜ regulations, team of four", "e5 evidence R@5 0.429 to 0.618 · live demo"])
    ],
    tr: [
      project("otonomarac", "otonomarac", ["tek dashcam'den mesafe ve çarpışmaya kalan süre", "lazere karşı mesafede medyan hata %6,8 · canlı demo"]),
      project("trafikisaret", "trafikisaret", ["Türk trafik işareti veri seti ve iki aşamalı model", "Gündüz, yağmur ve gecede 1018 levha · AP50 0,916"]),
      project("smart-city", "smart-city-traffic-analysis", ["271,6 milyon New York taksi, Uber ve Lyft yolculuğu tek bir graph'ta", "JFK kapansa komşularının yükü %263 artar"]),
      project("plakatanima", "plakatanima", ["Türk plakası tanıma, uçtan uca ölçüldü", "272 plakanın 155 tanesi tam otomatik · TensorRT FP16 24,7x"]),
      project("payflow", "payflow", ["abonelik faturalandırması için bir programlama dili", "kabul edilen 8.454 rastgele programdan yanlış giden 0 · tarayıcıda çalışıyor"]),
      project("cse331", "cse331-computer-organization", ["bir MIPS programı ve onu çalıştıran işlemci", "assembly, kapı seviyesi datapath, MIPS32 çekirdek, çarpan"]),
      project("floorplan", "floorplan-parser", ["kat planından duvar, kapı ve oda, öğrenilmiş model yok", "testte kapı F1 0,904, duvar IoU 0,913 · canlı demo"]),
      project("ada", "ada-llm-gnn", ["IFC binalarda tekerlekli sandalye erişimi (ADA)", "20 odalı 400 yeni binanın 398'inde doğru karar · canlı demo"]),
      project("mevzuat", "mevzuat-rag", ["GTÜ yönetmeliklerinde Türkçe soru-cevap, dört kişilik ekip", "e5 kanıt R@5 0,429'dan 0,618'e · canlı demo"])
    ]
  };

  var COMMANDS = {
    help: {
      key: '12ch',
      en: [
        "Type a command or click one:",
        command("whoami", "who I am, in one paragraph"),
        command("projects", "open source, the graduation project, in development, hobby"),
        command("products", "the products behind closed repositories"),
        command("demo", "the live demos you can try"),
        command("stack", "languages, frameworks, tools"),
        command("experience", "work experience"),
        command("education", "university and school"),
        command("contact", "email and profile links"),
        command("cv", "open the CV page"),
        command("clear", "clear this screen")
      ],
      tr: [
        "Bir komut yaz ya da üstüne tıkla:",
        command("whoami", "kim olduğum, tek paragrafta"),
        command("projects", "açık kaynak, bitirme projesi, geliştirilenler, hobi"),
        command("products", "kapalı repolardaki ürünler"),
        command("demo", "deneyebileceğin canlı demolar"),
        command("stack", "diller, framework'ler, araçlar"),
        command("experience", "iş deneyimi"),
        command("education", "üniversite ve lise"),
        command("contact", "e-posta ve profil linkleri"),
        command("cv", "CV sayfasını aç"),
        command("clear", "ekranı temizle")
      ]
    },
    whoami: {
      en: [
        "Ömer Can Atlı, final-year Computer Engineering student at Gebze Technical University (expected 2027). I build backend systems, machine-learning pipelines, and the web and mobile apps on top of them.",
        "",
        "Two products with real users and nine open-source projects, each published with the measurements that say where it breaks. My graduation project is a FreeCAD assistant for architecture students, built by a team of four."
      ],
      tr: [
        "Ömer Can Atlı, Gebze Teknik Üniversitesi Bilgisayar Mühendisliği son sınıf öğrencisi (beklenen mezuniyet 2027). Backend sistemler, makine öğrenmesi pipeline'ları ve bunların üzerinde çalışan web ve mobil uygulamalar geliştiriyorum.",
        "",
        "Gerçek kullanıcısı olan iki ürünüm ve dokuz açık kaynak projem var. Projelerin her biri, nerede kırıldığını söyleyen ölçümlerle yayında. Bitirme projem mimarlık öğrencileri için bir FreeCAD asistanı, dört kişilik bir ekiple yapıyoruz."
      ]
    },
    contact: {
      key: '12ch',
      en: [
        row("email", "atli.omercan_2001@hotmail.com"),
        row("github", "github.com/Byomer1021"),
        row("linkedin", "linkedin.com/in/ömer-can-atli-8a9b491b5"),
        row("huggingface", "huggingface.co/byomer1021"),
        row("cv", "omercanatli.com/cv/"),
        row("location", "Maltepe, İstanbul (UTC+03)"),
        row("languages", "Turkish (native), English (C1)"),
        row("looking for", "internships and new-graduate roles")
      ],
      tr: [
        row("e-posta", "atli.omercan_2001@hotmail.com"),
        row("github", "github.com/Byomer1021"),
        row("linkedin", "linkedin.com/in/ömer-can-atli-8a9b491b5"),
        row("huggingface", "huggingface.co/byomer1021"),
        row("cv", "omercanatli.com/cv/"),
        row("konum", "Maltepe, İstanbul (UTC+03)"),
        row("diller", "Türkçe (ana dil), İngilizce (C1)"),
        row("aranan", "staj ve yeni mezun pozisyonları")
      ]
    },
    projects: {
      key: '29ch', wide: true,
      en: ["# Open source"].concat(OPEN_SOURCE.en, [
        "",
        "# Graduation project",
        project("cad-guidance", "cad-guidance-plugin", ["a FreeCAD assistant for architecture students, team of four", "my part: rule checker, MCP server, second training round, local judge"]),
        "",
        "# In development",
        project("dosya-arama", "dosya-arama", ["case-file search for a lawyer who works with ChatGPT", "MCP tools, hybrid search, local OCR"]),
        project("gozcu", "gözcü", ["Turkish questions about drone and thermal footage, offline", "fine-tuned detector, OpenVINO, llama.cpp"]),
        "",
        "# Hobby",
        project("meydan", "Meydan", "a game engine for TikTok LIVE crowds"),
        project("kart", "Kart Fırtınası", "a 3D kart racer for the browser"),
        project("jarvis", "Jarvis", "my own assistant, on Telegram and by voice")
      ]),
      tr: ["# Açık kaynak"].concat(OPEN_SOURCE.tr, [
        "",
        "# Bitirme projesi",
        project("cad-guidance", "cad-guidance-plugin", ["mimarlık öğrencileri için FreeCAD asistanı, dört kişilik ekip", "benim kısmım: kural denetleyicisi, MCP sunucusu, ikinci eğitim, yerel hakem"]),
        "",
        "# Geliştiriliyor",
        project("dosya-arama", "dosya-arama", ["ChatGPT ile çalışan bir avukat için dava dosyası araması", "MCP araçları, hibrit arama, yerel OCR"]),
        project("gozcu", "gözcü", ["İHA ve termal görüntüler hakkında Türkçe sorular, internetsiz", "ince ayarlı dedektör, OpenVINO, llama.cpp"]),
        "",
        "# Hobi",
        project("meydan", "Meydan", "TikTok LIVE izleyicileri için oyun motoru"),
        project("kart", "Kart Fırtınası", "tarayıcıda çalışan 3B kart yarışı"),
        project("jarvis", "Jarvis", "kendi asistanım, Telegram'dan ve sesle")
      ])
    },
    products: {
      key: '23ch', wide: true,
      en: [
        project("shorties", "Shorties", ["exam prep with AI-made short videos, three apps on one architecture", "YKS is live on the App Store and Google Play, KPSS and ALES are in development", ".NET, React Native, Python video engine · shorties.tr"]),
        project("respos", "respos", ["multi-tenant point of sale for restaurants", "Node.js, Express, React, Expo · resposapp.com"]),
        row("Mobile Fitness Tracker", ["AI meal and workout plans, a team project", "Flutter, .NET, SQL Server"]),
        "",
        "respos and Shorties have real users, so their code stays closed. Ask and I will walk you through the architecture."
      ],
      tr: [
        project("shorties", "Shorties", ["yapay zekâ ile üretilen kısa videolarla sınav hazırlığı, tek mimaride üç uygulama", "YKS App Store ve Google Play'de yayında, KPSS ve ALES geliştiriliyor", ".NET, React Native, Python video motoru · shorties.tr"]),
        project("respos", "respos", ["restoranlar için multi-tenant satış noktası sistemi", "Node.js, Express, React, Expo · resposapp.com"]),
        row("Mobile Fitness Tracker", ["yapay zekâ ile beslenme ve antrenman planı, ekip projesi", "Flutter, .NET, SQL Server"]),
        "",
        "respos ve Shorties'in gerçek kullanıcıları var, bu yüzden kodları kapalı. İstersen mimarisini anlatırım."
      ]
    },
    demo: {
      key: '17ch', wide: true,
      en: DEMOS.concat([
        "",
        "The first four run on Hugging Face. A demo nobody has opened for a while falls asleep, so the first load can be slow."
      ]),
      tr: DEMOS.concat([
        "",
        "İlk dördü Hugging Face'te çalışıyor. Bir süre açılmayan demo uykuya geçiyor, ilk açılış yavaş olabilir."
      ])
    },
    stack: {
      key: '11ch',
      en: [
/* SKILLS:EN */
      ],
      tr: [
/* SKILLS:TR */
      ]
    },
    education: {
      key: '14ch',
      en: [
        row("expected 2027", ["Gebze Technical University", "B.Sc. Computer Engineering · Kocaeli"]),
        row("2019", ["Şehit Mustafa Serin Science High School", "Balıkesir"])
      ],
      tr: [
        row("beklenen 2027", ["Gebze Teknik Üniversitesi", "Bilgisayar Mühendisliği, lisans · Kocaeli"]),
        row("2019", ["Şehit Mustafa Serin Fen Lisesi", "Balıkesir"])
      ]
    },
    experience: {
      en: [
        "# Türk Telekom, Network Management Directorate, İstanbul",
        "Intern · July to August 2025",
        "",
        "A rotational internship across the Transmission, MPLS-IP, DSL, Mobile Core, Central Office and TTVPN units. Hands-on with xDSL/FTTH access technologies, MPLS, BNG, traffic monitoring and fault analysis."
      ],
      tr: [
        "# Türk Telekom, Ağ Yönetimi Direktörlüğü, İstanbul",
        "Stajyer · Temmuz ve Ağustos 2025",
        "",
        "İletim, MPLS-IP, DSL, Mobil Çekirdek, Santral ve TTVPN birimlerinde rotasyonlu staj. xDSL/FTTH erişim teknolojileri, MPLS, BNG, trafik izleme ve arıza analizi üzerinde birebir çalışma."
      ]
    }
  };

  var ALIASES = { ls: 'projects', 'private': 'products', skills: 'stack', demos: 'demo', email: 'contact' };

  /* Addresses in the text become links. */
  var ADDRESS = /([\w.]+@[\w.]+\.\w+)|(?:github\.com|huggingface\.co|linkedin\.com|omercanatli\.com|resposapp\.com|shorties\.tr)[^\s,]*/g;
  function linked(text) {
    return esc(text).replace(ADDRESS, function (all, mail) {
      return mail
        ? '<a href="mailto:' + mail + '">' + mail + '</a>'
        : '<a href="https://' + all + '" target="_blank" rel="noreferrer">' + all + '</a>';
    });
  }

  function rowHtml(r) {
    var name = esc(r.name);
    if (r.run) name = '<button type="button" data-run="' + r.run + '">' + name + '</button>';
    else if (r.to) name = '<a href="' + r.to + '">' + name + '</a>';
    return '<div class="cli-row"><div>' + name + '</div><div>' +
      r.lines.map(function (line, n) {
        return '<div' + (n ? ' class="text-on-surface-variant"' : '') + '>' + linked(line) + '</div>';
      }).join('') + '</div></div>';
  }

  function blockHtml(items) {
    return items.map(function (item) {
      if (typeof item !== 'string') return rowHtml(item);
      if (!item) return '<div class="cli-gap"></div>';
      if (item.indexOf('# ') === 0) return '<div class="text-tertiary-fixed-dim">' + esc(item.slice(2)) + '</div>';
      return '<div>' + linked(item) + '</div>';
    }).join('');
  }

  function add(cls, html) {
    var div = document.createElement('div');
    div.className = cls;
    div.style.flex = 'none';   /* the output is a flex column, without this its rows get squeezed */
    div.innerHTML = html;
    out.appendChild(div);
    return div;
  }

  function print(raw) {
    var cmd = raw.toLowerCase();
    if (ALIASES.hasOwnProperty(cmd)) cmd = ALIASES[cmd];
    var prompt = add('mt-space-xs', '<span class="text-primary-fixed-dim">guest@oca.dev:~$</span> <span class="text-primary">' + esc(raw) + '</span>');

    if (cmd === 'cv') {
      add('text-tertiary-fixed-dim', lang() === 'tr' ? 'Açılıyor: /cv/' : 'Opening /cv/');
    } else if (COMMANDS.hasOwnProperty(cmd)) {
      var c = COMMANDS[cmd];
      var block = add('cli-block p-space-sm bg-surface-container-low/60 rounded text-primary-fixed' + (c.wide ? ' cli-wide' : ''), blockHtml(c[lang()]));
      block.style.border = '1px solid rgba(255,255,255,0.05)';
      if (c.key) block.style.setProperty('--key', c.key);
    } else {
      add('text-error', esc(lang() === 'tr'
        ? 'komut bulunamadı: ' + raw + '. Liste için help yaz.'
        : 'command not found: ' + raw + '. Type help for the list.'));
    }
    return prompt;
  }

  function run(value) {
    var raw = value.trim();
    if (!raw) return;
    if (raw.toLowerCase() === 'clear') { ran = []; redraw(); out.scrollTop = 0; return; }
    ran.push(raw);
    var prompt = print(raw);
    /* Start of the answer at the top. A long answer used to open at its last line. */
    out.scrollTop += prompt.getBoundingClientRect().top - out.getBoundingClientRect().top - 12;
    if (raw.toLowerCase() === 'cv') window.location.href = '/cv/';
  }

  function boot() {
    var tr = lang() === 'tr';
    var line = function (text, cls, value, rest) {
      return '<div>• ' + text + ' <span class="' + cls + '">' + value + '</span>' + (rest || '') + '</div>';
    };
    add('text-on-surface-variant font-label-code-sm text-label-code-sm flex flex-col gap-space-3xs',
      line(tr ? 'PROFİL YÜKLENİYOR [ÖMER CAN ATLI]...' : 'LOADING PROFILE [ÖMER CAN ATLI]...', 'text-tertiary-fixed-dim', 'OK') +
      line((tr ? 'AÇIK KAYNAK PROJE: ' : 'OPEN-SOURCE PROJECTS: ') + OPEN_SOURCE.en.length, 'text-tertiary-fixed-dim', tr ? 'İNDEKSLENDİ' : 'INDEXED') +
      line(tr ? 'DURUM:' : 'STATUS:', 'text-primary-container', tr ? 'STAJ VE YENİ MEZUN POZİSYONLARINA AÇIK' : 'OPEN TO INTERNSHIPS AND NEW-GRAD ROLES') +
      line(tr ? 'YAZ' : 'TYPE', 'text-primary-fixed', 'help', tr ? ' YA DA YUKARIDAKİ KISAYOLLARI KULLAN.' : ' OR USE THE SHORTCUTS ABOVE.'));
  }

  function redraw() {
    out.innerHTML = '';
    boot();
    ran.forEach(print);
  }

  ran = ['whoami'];
  redraw();

  /* The EN / TR switch changes the lang attribute. Print the screen again in that language. */
  var shown = lang();
  new MutationObserver(function () {
    if (lang() === shown) return;
    shown = lang();
    redraw();
    out.scrollTop = ran.length > 1 ? out.scrollHeight : 0;
  }).observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var value = input.value;
    if (value.trim()) { typed.unshift(value.trim()); typedPos = -1; }
    run(value);
    input.value = '';
  });

  input.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (typedPos < typed.length - 1) { typedPos++; input.value = typed[typedPos]; }
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      if (typedPos > 0) { typedPos--; input.value = typed[typedPos]; }
      else { typedPos = -1; input.value = ''; }
    }
  });

  /* On a phone, focusing the input would open the keyboard over the answer. */
  var hasMouse = window.matchMedia && window.matchMedia('(hover: hover)').matches;
  function runFromClick(cmd) {
    run(cmd);
    if (hasMouse) input.focus({ preventScroll: true });
  }
  document.querySelectorAll('.cmd-shortcut').forEach(function (btn) {
    btn.addEventListener('click', function () { runFromClick(btn.getAttribute('data-cmd')); });
  });
  out.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-run]');
    if (btn) runFromClick(btn.getAttribute('data-run'));
  });

  /* Local time in İstanbul, so a visitor can tell whether it is a sane hour. */
  var termClock = document.getElementById('term-clock');
  if (termClock) {
    var tick = function () {
      termClock.textContent = new Date().toLocaleTimeString('tr-TR', { timeZone: 'Europe/Istanbul', hour12: false }) + ' UTC+03';
    };
    tick();
    setInterval(tick, 1000);
  }

  /* Copy the email address. */
  var copyBtn = document.getElementById('copy-email');
  var copyIcon = document.getElementById('copy-icon');
  if (copyBtn) {
    copyBtn.addEventListener('click', function () {
      var address = 'atli.omercan_2001@hotmail.com';
      var done = function () {
        copyIcon.textContent = 'check';
        copyBtn.classList.add('text-tertiary-fixed-dim');
        setTimeout(function () {
          copyIcon.textContent = 'content_copy';
          copyBtn.classList.remove('text-tertiary-fixed-dim');
        }, 1600);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(address).then(done, function () {});
      }
    });
  }
})();
