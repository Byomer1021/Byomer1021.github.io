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
