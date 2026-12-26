// Leaflet and the map are deferred scripts, so they are ready once the document is.
document.addEventListener("DOMContentLoaded", function () {
  ClosureMap.mount(document.getElementById("sc-map"), {
    page: true,
    data: "/assets/data/smartcity-map.json",
    // CARTO stamps "API KEY REQUIRED" on every tile now, Esri does not. Esri puts y before x.
    tiles: "https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
    attribution: "Tiles &copy; Esri, &copy; <a href=\"https://www.openstreetmap.org/copyright\">OpenStreetMap</a> contributors",
    closed: [132], quick: [132, 138, 161]
  }).catch(function () { /* the map already says so in its own panel */ });
});

// Four questions, two sets of trips. Both answers are on the page and the style sheet moves the
// marks, so the switch sets one attribute. The rest of this block reads values out on hover,
// on touch and with the arrow keys.
(function () {
  var panel = document.querySelector(".sp");
  if (!panel) return;
  var data = JSON.parse(panel.querySelector(".sp-data").textContent), hide = [];
  var turkish = function () { return document.documentElement.lang === "tr"; };
  var side = function () { return panel.dataset.show === "yellow" ? 1 : 0; };
  var say = function (en, tr) { return turkish() ? tr : en; };
  var pct = function (v, digits) { return turkish() ? "%" + v.toFixed(digits).replace(".", ",") : v.toFixed(digits) + "%"; };
  var css = function (el, name) { return parseFloat(el.style.getPropertyValue(name)); };

  panel.querySelectorAll(".sp-switch input").forEach(function (input) {
    var set = function () {
      if (!input.checked) return;
      panel.dataset.show = input.value;
      hide.forEach(function (f) { f(); });
    };
    input.addEventListener("change", set);
    set();  // a browser may come back to the page with the other one still chosen
  });

  // marks: the elements that can be pointed at. where(el): its middle, as shares of the plot.
  // read(i): the lines to show, the first one is the title.
  function readable(plot, marks, where, read, reach) {
    var tip = document.createElement("div"), on = -1;
    tip.className = "sc-tip";
    tip.hidden = true;
    tip.setAttribute("role", "status");
    plot.closest(".sp-tile").append(tip);
    var off = function () { tip.hidden = true; if (on >= 0) marks[on].classList.remove("is-on"); on = -1; };
    var show = function (i) {
      if (i === on) return;
      off();
      if (i < 0) return;
      on = i;
      marks[i].classList.add("is-on");
      tip.replaceChildren.apply(tip, read(i).map(function (text, n) {
        var line = document.createElement(n ? "div" : "b");
        line.textContent = text;
        return line;
      }));
      tip.hidden = false;
      var at = where(marks[i]), box = plot.getBoundingClientRect(), tile = tip.parentNode.getBoundingClientRect();
      var x = box.left - tile.left + at[0] * box.width, y = box.top - tile.top + at[1] * box.height;
      var left = at[0] > 0.5 ? x - tip.offsetWidth - 14 : x + 14;
      tip.style.left = Math.max(4, Math.min(left, tile.width - tip.offsetWidth - 4)) + "px";
      tip.style.top = y - tip.offsetHeight - 10 + "px";
    };
    var nearest = function (e) {
      var box = plot.getBoundingClientRect(), best = -1, least = reach * reach;
      marks.forEach(function (el, i) {
        var at = where(el);
        if (!at) return;
        var dx = at[0] * box.width - (e.clientX - box.left), dy = at[1] * box.height - (e.clientY - box.top);
        if (dx * dx + dy * dy < least) { least = dx * dx + dy * dy; best = i; }
      });
      show(best);
    };
    plot.addEventListener("pointermove", nearest);
    plot.addEventListener("pointerdown", nearest);
    plot.addEventListener("pointerleave", function (e) { if (e.pointerType !== "touch") off(); });
    document.addEventListener("pointerdown", function (e) { if (!plot.contains(e.target)) off(); });
    plot.addEventListener("blur", off);
    plot.addEventListener("keydown", function (e) {
      var step = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
      if (e.key === "Escape") off();
      if (!step) return;
      e.preventDefault();
      var i = on;
      do { i = (i + step + marks.length) % marks.length; } while (!where(marks[i]));
      show(i);
    });
    hide.push(off);
  }
  var all = function (selector) { return Array.prototype.slice.call(panel.querySelectorAll(selector)); };
  var pick = function (el, first, second) { return css(el, side() ? second : first); };
  var cloud = all(".sp-cloud i"), cells = all(".sp-cells i"), rows = all(".sp-rank ul li"), grid = panel.querySelector(".sp-cells");
  var zones = function () { return cloud.filter(function (el) { return !side() || !el.classList.contains("no-yellow"); }).length; };
  var place = function (share) { return Math.round((100 - share) / 100 * (zones() - 1)) + 1; };
  var places = function (i) {
    var trips = place(pick(cloud[i], "--x", "--u")), score = place(pick(cloud[i], "--y", "--v"));
    return [say("place by PageRank: ", "PageRank sırası: ") + score, say("place by trips: ", "yolculuk sırası: ") + trips];
  };

  readable(panel.querySelector(".sp-rank"), rows, function (el) {
    var y = pick(el, "--y", "--v");
    return y < 10 ? [0.45, (y + 0.5) / 10] : null;
  }, function (n) {
    var i = +rows[n].dataset.z;
    return [data.names[i], data.boroughs[i]].concat(places(i));
  }, 1e4);

  readable(panel.querySelector(".sp-loss"), all(".sp-loss i"), function (el) {
    return [css(el, "--x") / 100, 1 - pick(el, "--y", "--v") / 100];
  }, function (n) {
    var lost = data.lost[side()], closed = data.closed[side()], k = n + 1;
    var nth = say(["first", "second", "third", "fourth", "fifth"], ["birinci", "ikinci", "üçüncü", "dördüncü", "beşinci"])[n];
    return [say(k + (k > 1 ? " zones closed" : " zone closed"), k + " bölge kapalı"),
      "PageRank " + pct(lost.rank[k], 1) + ", " + nth + ": " + closed[0][n],
      say("busiest ", "en yoğun ") + pct(lost.busy[k], 1) + ", " + nth + ": " + closed[1][n],
      say("random ", "rastgele ") + pct(lost.random[k], 1)];
  }, 1e4);

  readable(panel.querySelector(".sp-cloud"), cloud, function (el) {
    if (side() && el.classList.contains("no-yellow")) return null;
    return [pick(el, "--x", "--u") / 100, 1 - pick(el, "--y", "--v") / 100];
  }, function (i) { return [data.names[i], data.boroughs[i]].concat(places(i)); }, 28);

  readable(grid.lastElementChild, cells, function (el) {
    return [(pick(el, "--x", "--u") + 0.5) / css(grid, "--n"), (pick(el, "--y", "--v") + 0.5) / css(grid, "--m")];
  }, function (i) { return [data.names[i], data.boroughs[i]]; }, 24);
})();

// The hour charts: a cursor and the three values under it.
document.querySelectorAll(".sc-plot").forEach(function (plot) {
  var series = JSON.parse(plot.dataset.series), names = Object.keys(series);
  var cursor = document.createElement("i"), tip = document.createElement("div");
  cursor.className = "sc-cursor"; tip.className = "sc-tip";
  cursor.hidden = tip.hidden = true;
  plot.append(cursor, tip);
  plot.addEventListener("pointermove", function (e) {
    var box = plot.getBoundingClientRect(), tr = document.documentElement.lang === "tr";
    var h = Math.max(0, Math.min(23, Math.round(23 * (e.clientX - box.left) / box.width)));
    var pct = function (v) { return tr ? "%" + v.toFixed(1).replace(".", ",") : v.toFixed(1) + "%"; };
    tip.innerHTML = "<b>" + String(h).padStart(2, "0") + ":00</b>" + names.map(function (n) { return "<br>" + n + " " + pct(series[n][h]); }).join("");
    cursor.hidden = tip.hidden = false;
    cursor.style.left = 100 * h / 23 + "%";
    tip.style.left = h > 11 ? "auto" : "calc(" + 100 * h / 23 + "% + 10px)";
    tip.style.right = h > 11 ? "calc(" + (100 - 100 * h / 23) + "% + 10px)" : "auto";
  });
  plot.addEventListener("pointerleave", function () { cursor.hidden = tip.hidden = true; });
});
