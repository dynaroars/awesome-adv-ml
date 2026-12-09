(function () {
	var SX = 160, SY = 80;
	function wideTable() {
		var best = null, bd = Infinity, mid = window.innerHeight / 2;
		document.querySelectorAll(".scroll").forEach(function (box) {
			if (box.scrollWidth <= box.clientWidth) return;
			var r = box.getBoundingClientRect();
			if (r.bottom < 0 || r.top > window.innerHeight) return;
			var d = mid < r.top ? r.top - mid : mid > r.bottom ? mid - r.bottom : 0;
			if (d < bd) { best = box; bd = d; }
		});
		return best;
	}
	document.addEventListener("keydown", function (e) {
		if (e.ctrlKey || e.metaKey || e.altKey) return;
		var t = e.target;
		if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
		var dx = 0, dy = 0;
		switch (e.key) {
			case "h": case "ArrowLeft": dx = -SX; break;
			case "l": case "ArrowRight": dx = SX; break;
			case "j": dy = SY; break;
			case "k": dy = -SY; break;
			default: return;
		}
		if (dx) {
			var box = wideTable();
			if (!box) return;
			box.scrollBy({ left: dx, behavior: "smooth" });
		} else {
			window.scrollBy({ top: dy, behavior: "smooth" });
		}
		e.preventDefault();
	});
})();

(function () {
	var CUP = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h10v2h3v3a4 4 0 0 1-4 4h-.3A5 5 0 0 1 13 14.9V18h3v2H8v-2h3v-3.1A5 5 0 0 1 8.3 12H8a4 4 0 0 1-4-4V5h3V3zm0 4H6v1a2 2 0 0 0 1 1.7V7zm10 0v2.7A2 2 0 0 0 18 8V7h-1z"/></svg>';
	var PLACES = ["gold", "silver", "bronze"];

	function num(text) {
		var t = text.replace(/,/g, "");
		var m = t.match(/-?\d+(\.\d+)?/);
		if (!m) return null;
		var extra = t.slice(m.index + m[0].length).match(/\+\s*(\d+)/);
		var off = parseFloat(m[0]);
		return extra ? off + parseInt(extra[1], 10) + off / 1000 : off + off / 1000;
	}

	function leafHeadings(thead) {
		var grid = [], leaves = [];
		Array.prototype.forEach.call(thead.rows, function (row, r) {
			grid[r] = grid[r] || [];
			var c = 0;
			Array.prototype.forEach.call(row.cells, function (cell) {
				while (grid[r][c]) c++;
				var rs = cell.rowSpan || 1, cs = cell.colSpan || 1;
				for (var i = 0; i < rs; i++) for (var j = 0; j < cs; j++) {
					grid[r + i] = grid[r + i] || [];
					grid[r + i][c + j] = cell;
				}
				if (cs === 1 && r + rs === thead.rows.length) leaves.push([cell, c]);
				c += cs;
			});
		});
		return leaves;
	}

	function hiddenRow(table, tr) {
		return table.classList.contains("rows-collapsed") && tr.classList.contains("more-row");
	}

	function renumber(table) {
		var k = 0;
		Array.prototype.forEach.call(table.tBodies[0].rows, function (tr) {
			var n = tr.querySelector("td.rank .n");
			if (!n || tr.classList.contains("total") || hiddenRow(table, tr)) return;
			n.textContent = ++k;
		});
	}

	function podium(table, col, asc) {
		if (!table.classList.contains("podium")) return;
		table.lastPodium = [col, asc];
		var rows = Array.prototype.filter.call(table.tBodies[0].rows, function (tr) { return !tr.classList.contains("total"); });
		var place = -1, last = null, k = -1;
		rows.forEach(function (tr) {
			var slot = tr.querySelector(".cup");
			if (!slot) return;
			if (hiddenRow(table, tr)) { slot.className = "cup"; slot.innerHTML = ""; slot.removeAttribute("title"); return; }
			k += 1;
			var cell = col === undefined || col === null ? null : tr.cells[col];
			var key = col === undefined ? k : !cell || cell.hasAttribute("data-last") ? null : num(cell.textContent);
			var nothing = col !== undefined && key === 0 && !asc;
			if (key === null && col !== undefined) { place = 99; }
			else if (!nothing && (place < 0 || key !== last)) { place += 1; }
			if (!nothing) last = key;
			slot.className = "cup";
			slot.innerHTML = "";
			slot.removeAttribute("title");
			if (place >= 0 && place < 3 && !nothing) {
				slot.classList.add(PLACES[place]);
				slot.innerHTML = CUP;
				slot.title = "#" + (place + 1);
			}
		});
	}

	function sortBy(table, col, cell, forceOrder) {
		var body = table.tBodies[0];
		var rows = Array.prototype.filter.call(body.rows, function (tr) { return !tr.classList.contains("total"); });
		var totals = Array.prototype.filter.call(body.rows, function (tr) { return tr.classList.contains("total"); });
		var vals = rows.map(function (tr) {
			var td = tr.cells[col], text = td ? (td.dataset.sort || td.textContent).trim() : "";
			if (td && td.hasAttribute("data-last")) text = "";
			return { tr: tr, text: text, num: num(text) };
		});
		var numeric = vals.filter(function (v) { return v.text && v.text !== "–"; }).every(function (v) { return v.num !== null; });
		var prev = cell.getAttribute("aria-sort");
		var order = forceOrder || (prev ? (prev === "descending" ? "ascending" : "descending") : (numeric && !cell.hasAttribute("data-asc") ? "descending" : "ascending"));
		var sign = order === "ascending" ? 1 : -1;
		vals.sort(function (a, b) {
			var ea = !a.text || a.text === "–", eb = !b.text || b.text === "–";
			if (ea !== eb) return ea ? 1 : -1;
			if (numeric) return sign * ((a.num || 0) - (b.num || 0));
			return sign * a.text.localeCompare(b.text);
		});
		table.querySelectorAll("th[aria-sort]").forEach(function (th) { th.removeAttribute("aria-sort"); });
		cell.setAttribute("aria-sort", order);
		vals.forEach(function (v) { body.appendChild(v.tr); });
		totals.forEach(function (tr) { body.appendChild(tr); });
		renumber(table);
		podium(table, numeric && !cell.hasAttribute("data-nocup") ? col : null, order === "ascending");
		if (table.paginate) table.paginate(0, false);
	}

	function initTables(root) {
		root = root || document;
		root.querySelectorAll("table.podium").forEach(function (table) {
			if (!table.tHead || !table.tBodies[0]) return;
			var start = leafHeadings(table.tHead).filter(function (p) { return p[0].hasAttribute("data-podium"); })[0];
			podium(table, start ? start[1] : undefined);
		});
		root.querySelectorAll(".period-view").forEach(function (v) {
			if (v._wired) return;
			v._wired = 1;
			var bs = v.querySelectorAll("button");
			bs.forEach(function (b) {
				b.addEventListener("click", function () {
					var t = document.getElementById(v.dataset.for);
					if (!t) return;
					var k = b.dataset.p;
					bs.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
					var h = t.tHead.querySelector("th.period");
					if (h) h.textContent = b.textContent;
					t.querySelectorAll("td[data-v" + k + "]").forEach(function (td) {
						td.innerHTML = td.getAttribute("data-v" + k);
						if (td.hasAttribute("data-s" + k)) td.setAttribute("data-sort", td.getAttribute("data-s" + k));
					});
					t.querySelectorAll("th[aria-sort]").forEach(function (th) { th.removeAttribute("aria-sort"); });
					var col = leafHeadings(t.tHead).filter(function (x) { return x[0].hasAttribute("data-podium"); })[0];
					if (col) sortBy(t, col[1], col[0], "descending");
				});
			});
		});
		root.querySelectorAll("table[data-collapsible]").forEach(function (table) {
			var cols = leafHeadings(table.tHead).filter(function (p) { return p[0].hasAttribute("data-extra"); }).map(function (p) { return p[1]; });
			Array.prototype.forEach.call(table.tBodies[0].rows, function (tr) {
				Array.prototype.forEach.call(tr.cells, function (td) { td.classList.remove("xcol"); });
				cols.forEach(function (c) { if (tr.cells[c]) tr.cells[c].classList.add("xcol"); });
			});
			var btn = (table.id && document.querySelector('button.more-columns[aria-controls="' + table.id + '"]')) || document.querySelector("button.more-columns");
			if (!btn) return;
			var show = (cols.length === 1 && btn.dataset.showOne ? btn.dataset.showOne : btn.dataset.show).replace("{n}", cols.length);
			var names = Array.prototype.map.call(table.tHead.rows[0].querySelectorAll("th[data-extra]"), function (th) {
				return th.textContent.replace(/\s+/g, " ").trim();
			}).filter(function (n) { return n; });
			btn.textContent = table.classList.contains("collapsed") ? show : btn.dataset.hide;
			if (names.length) btn.title = btn.dataset.names.replace("{names}", names.join(", "));
			if (!btn._wired) {
				btn._wired = 1;
				btn.addEventListener("click", function () {
					var cur = document.getElementById(btn.getAttribute("aria-controls")) || table;
					var cs = leafHeadings(cur.tHead).filter(function (p) { return p[0].hasAttribute("data-extra"); });
					var sh = (cs.length === 1 && btn.dataset.showOne ? btn.dataset.showOne : btn.dataset.show).replace("{n}", cs.length);
					var hid = cur.classList.toggle("collapsed");
					btn.textContent = hid ? sh : btn.dataset.hide;
					btn.setAttribute("aria-expanded", hid ? "false" : "true");
					window.dispatchEvent(new Event("resize"));
				});
			}
		});
		root.querySelectorAll("table[data-rows-collapsible]").forEach(function (table) {
			var btn = table.id && document.querySelector('button.more-rows[aria-controls="' + table.id + '"]');
			if (!btn || btn._wired) return;
			btn._wired = 1;
			btn.hidden = false;
			btn.addEventListener("click", function () {
				var hid = table.classList.toggle("rows-collapsed");
				btn.textContent = hid ? btn.dataset.show : btn.dataset.hide;
				btn.setAttribute("aria-expanded", hid ? "false" : "true");
				renumber(table);
				if (table.lastPodium) podium(table, table.lastPodium[0], table.lastPodium[1]);
				window.dispatchEvent(new Event("resize"));
			});
		});
		root.querySelectorAll("table[data-page-size]").forEach(function (table) {
			var size = parseInt(table.dataset.pageSize, 10), body = table.tBodies[0];
			var nav = table.id && document.querySelector('nav.pager[aria-controls="' + table.id + '"]');
			if (!size || !nav || !body) return;
			function rows() { return Array.prototype.filter.call(body.rows, function (tr) { return !tr.classList.contains("total") && !tr.classList.contains("flt"); }); }
			function link(label, page, cur, dis) {
				var b = document.createElement("button");
				b.type = "button";
				b.textContent = label;
				if (cur) b.setAttribute("aria-current", "page");
				if (dis) b.disabled = true;
				b.addEventListener("click", function () { show(page, true, label); });
				return b;
			}
			function show(page, keep, label) {
				var before = keep ? nav.getBoundingClientRect().top : 0;
				var all = rows(), pages = Math.max(1, Math.ceil(all.length / size));
				page = Math.max(0, Math.min(page, pages - 1));
				all.forEach(function (tr, k) { tr.classList.toggle("off-page", Math.floor(k / size) !== page); });
				nav.innerHTML = "";
				nav.hidden = pages < 2;
				nav.appendChild(link(nav.dataset.prev, page - 1, false, page === 0));
				for (var p = 0; p < pages; p++) nav.appendChild(link(String(p + 1), p, p === page, false));
				nav.appendChild(link(nav.dataset.next, page + 1, false, page === pages - 1));
				window.dispatchEvent(new Event("resize"));
				if (keep) {
					window.scrollBy(0, nav.getBoundingClientRect().top - before);
					requestAnimationFrame(function () { window.scrollBy(0, nav.getBoundingClientRect().top - before); });
					var again = Array.prototype.find.call(nav.querySelectorAll("button"), function (b) { return b.textContent === label && !b.disabled; })
						|| nav.querySelector('[aria-current="page"]');
					if (again) again.focus({ preventScroll: true });
				}
			}
			table.paginate = show;
			var target = location.hash ? document.getElementById(decodeURIComponent(location.hash.slice(1))) : null;
			var ix = target ? rows().indexOf(target) : -1;
			show(ix > 0 ? Math.floor(ix / size) : 0, false);
			if (ix >= 0) target.scrollIntoView({ block: "center" });
		});
		root.querySelectorAll(".aw-view").forEach(function (v) {
			if (v._wired) return;
			v._wired = 1;
			var bs = Array.prototype.slice.call(v.querySelectorAll("button"));
			bs.forEach(function (b) {
				b.addEventListener("click", function () {
					var t = document.getElementById(v.dataset.for);
					if (!t) return;
					var a = b.dataset.a === "1";
					bs.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
					if (t.id === "digest-lists") {
						t.querySelectorAll("section.digest-city").forEach(function (sec) {
							var vis = 0;
							sec.querySelectorAll("li").forEach(function (li) {
								var hid = a && !li.hasAttribute("data-aw");
								li.classList.toggle("flt", hid);
								if (!hid) vis++;
							});
							sec.hidden = vis === 0;
						});
						return;
					}
					var rs = Array.prototype.slice.call(t.tBodies ? t.tBodies[0].rows : t.children);
					rs.forEach(function (tr) { tr.classList.toggle("flt", a && !tr.hasAttribute("data-aw")); });
					if (t.paginate) t.paginate(0, false);
				});
			});
		});
		root.querySelectorAll(".sort-view").forEach(function (v) {
			if (v._wired) return;
			v._wired = 1;
			var bs = Array.prototype.slice.call(v.querySelectorAll("button"));
			bs.forEach(function (b) {
				b.addEventListener("click", function () {
					var t = document.getElementById(v.dataset.for);
					if (!t) return;
					var k = b.dataset.s === "c" ? "c" : "d";
					bs.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
					var l = Array.prototype.slice.call(t.children);
					l.forEach(function (e, i) { if (!e.dataset.i) e.dataset.i = i; });
					l.sort(function (x, y) {
						var d = k === "c" ? y.dataset.c - x.dataset.c : 0;
						return d || x.dataset.i - y.dataset.i;
					});
					l.forEach(function (e) { t.appendChild(e); });
				});
			});
		});
		root.querySelectorAll("table").forEach(function (table) {
			if (!table.tHead || !table.tBodies[0] || table.tBodies[0].rows.length < 3) return;
			leafHeadings(table.tHead).forEach(function (pair) {
				var cell = pair[0], col = pair[1];
				if (cell.hasAttribute("data-nosort") || cell._swired) return;
				cell._swired = 1;
				cell.classList.add("sortable");
				cell.tabIndex = 0;
				cell.title = (cell.title ? cell.title + ". " : "") + "Click to sort";
				cell.addEventListener("click", function () { sortBy(table, col, cell); });
				cell.addEventListener("keydown", function (e) {
					if (e.key === "Enter" || e.key === " ") { e.preventDefault(); sortBy(table, col, cell); }
				});
			});
		});
	}

	window._site = window._site || {};
	window._site.initTables = initTables;
	window._site.sortBy = sortBy;
	window._site.leafHeadings = leafHeadings;
	initTables(document);
})();

(function () {
	var links = Array.prototype.slice.call(document.querySelectorAll('.toc nav a[href^="#"]'));
	var items = links.map(function (a) { return { a: a, h: document.getElementById(decodeURIComponent(a.hash.slice(1))) }; })
		.filter(function (i) { return i.h; });
	if (!items.length) return;
	function mark() {
		var line = 100, cur = items[0];
		items.forEach(function (i) { if (i.h.getBoundingClientRect().top <= line) cur = i; });
		if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) cur = items[items.length - 1];
		items.forEach(function (i) {
			var on = i === cur;
			i.a.classList.toggle("current", on);
			if (on) i.a.setAttribute("aria-current", "location"); else i.a.removeAttribute("aria-current");
		});
	}
	window.addEventListener("scroll", mark, { passive: true });
	window.addEventListener("resize", mark);
	mark();
})();

(function () {
	var btn = document.querySelector("nav .theme");
	if (!btn) return;
	var root = document.documentElement;
	var media = window.matchMedia ? window.matchMedia("(prefers-color-scheme: dark)") : null;
	function cur() { return root.dataset.theme || (media && media.matches ? "dark" : "light"); }
	function show() { btn.textContent = cur() === "dark" ? "☀️" : "🌙"; }
	btn.addEventListener("click", function () {
		var next = cur() === "dark" ? "light" : "dark";
		root.dataset.theme = next;
		try { localStorage.setItem("theme", next); } catch (e) {}
		show();
	});
	if (media && media.addEventListener) media.addEventListener("change", show);
	show();
})();

(function () {
	var card = null;
	function esc(t) { var d = document.createElement("div"); d.textContent = t; return d.innerHTML; }
	function place(x, y) {
		if (!card) return;
		var w = card.offsetWidth, h = card.offsetHeight, gap = 16;
		var left = x + gap + w > window.innerWidth - 8 ? x - gap - w : x + gap;
		var top = y + gap + h > window.innerHeight - 8 ? y - gap - h : y + gap;
		card.style.left = Math.max(8, left) + "px";
		card.style.top = Math.max(8, top) + "px";
	}
	function placeBy(el) { var r = el.getBoundingClientRect(); place(r.right, r.top + r.height / 2); }

	function initGraph() {
		var legend = document.querySelector(".legend-box");
		if (!card) {
			card = legend && legend.querySelector(".group-card");
			if (card) document.body.appendChild(card);
		}
		var infoEl = document.getElementById("group-info");
		var info = infoEl ? JSON.parse(infoEl.textContent) : {};
		var flagBase = (document.querySelector("link[rel=icon]") || {}).href ? new URL("img/flags/", document.querySelector("link[rel=icon]").href).href : "img/flags/";

		function showCard(slug, node) {
			if (!card) return;
			var g = info[slug], html = "";
			var d = node ? node.dataset : null;
			if (g) {
				html += "<p class=\"card-name\">" + esc(g.name) + "</p>";
				if (g.country) html += "<p class=\"note\"><img class=\"flag\" src=\"" + flagBase + g.country.toLowerCase() + ".svg\" alt=\"\" width=\"16\" height=\"12\"> " +
					esc(g.country_name) + " (where most members are)</p>";
				if (g.description) html += "<p>" + esc(g.description) + "</p>";
				if (g.tools && g.tools.length) html += "<p><span class=\"note\">Tools:</span> " + esc(g.tools.join(", ")) + "</p>";
				var ps = d ? parseInt(d.papers, 10) : g.papers;
				html += "<p class=\"note\">" + g.researchers + " researcher" + (g.researchers === 1 ? "" : "s") + ", " +
					ps + " attack paper" + (ps === 1 ? "" : "s") + (d ? ", " + d.degree + " collaborating group" + (d.degree === "1" ? "" : "s") : "") + "</p>";
			} else if (d) {
				html += "<p class=\"card-name\">" + esc(d.name) + "</p><p class=\"note\">" + d.papers + " attack paper" +
					(d.papers === "1" ? "" : "s") + ", " + d.degree + " collaborating group" + (d.degree === "1" ? "" : "s") + "</p>";
			}
			if (!html) { card.hidden = true; return; }
			card.innerHTML = html;
			card.hidden = false;
		}

		document.querySelectorAll("svg.net").forEach(function (svg) {
			var pinned = null;
			function nodeEl(id) { return svg.querySelector('.node[data-id="' + id + '"]'); }
			function off() { var f = svg.closest("figure"); return f && f.hidden; }
			function clear() {
				svg.classList.remove("focus");
				svg.querySelectorAll(".hl").forEach(function (el) { el.classList.remove("hl"); });
				if (legend) {
					legend.classList.remove("focus");
					legend.querySelectorAll(".hl").forEach(function (el) { el.classList.remove("hl"); });
				}
			}
			function lightLegend() {
				if (!legend) return;
				legend.classList.add("focus");
				svg.querySelectorAll(".node.hl").forEach(function (n) {
					legend.querySelectorAll(".graph-legend:not([hidden]) li[data-color]").forEach(function (li) {
						if (li.dataset.color === n.dataset.color) li.classList.add("hl");
					});
				});
			}
			function focus(id) {
				if (off()) return;
				clear();
				svg.classList.add("focus");
				svg.querySelectorAll('.node[data-id="' + id + '"]').forEach(function (n) { n.classList.add("hl"); });
				svg.querySelectorAll(".edge, .ew").forEach(function (e) {
					var other = e.dataset.a === id ? e.dataset.b : e.dataset.b === id ? e.dataset.a : null;
					if (other === null) return;
					e.classList.add("hl");
					svg.querySelectorAll('.node[data-id="' + other + '"]').forEach(function (n) { n.classList.add("hl"); });
				});
				lightLegend();
			}
			function focusGroup(color) {
				if (off()) return;
				clear();
				svg.classList.add("focus");
				var ids = {};
				svg.querySelectorAll(".node").forEach(function (n) {
					if (n.dataset.color === color) { ids[n.dataset.id] = true; n.classList.add("hl"); }
				});
				svg.querySelectorAll(".edge, .ew").forEach(function (e) {
					var other = ids[e.dataset.a] ? e.dataset.b : ids[e.dataset.b] ? e.dataset.a : null;
					if (other === null) return;
					e.classList.add("hl");
					svg.querySelectorAll('.node[data-id="' + other + '"]').forEach(function (n) { n.classList.add("hl"); });
				});
				lightLegend();
			}
			function restore() {
				if (off()) return;
				var n = pinned && nodeEl(pinned);
				if (n) { focus(pinned); showCard(n.dataset.group, n); placeBy(n.querySelector(".shape")); }
				else { clear(); if (card) card.hidden = true; }
			}
			svg.pin = function (id) { pinned = id; restore(); };
			svg._focusGroup = focusGroup;
			svg._restore = restore;
			svg.querySelectorAll(".node").forEach(function (n) {
				n.addEventListener("mouseenter", function (e) { focus(n.dataset.id); showCard(n.dataset.group, n); place(e.clientX, e.clientY); });
				n.addEventListener("mousemove", function (e) { if (card && !card.hidden) place(e.clientX, e.clientY); });
				n.addEventListener("focus", function () { focus(n.dataset.id); showCard(n.dataset.group, n); placeBy(n.querySelector(".shape")); });
				n.addEventListener("mouseleave", restore);
				n.addEventListener("blur", restore);
			});

			var base = svg.viewBox.baseVal, X0 = base.x, Y0 = base.y, W = base.width, H = base.height;
			var v = { x: X0, y: Y0, w: W, h: H }, MAX = 6;
			function zoomed() { return v.w < W - 0.5; }
			function apply() {
				svg.setAttribute("viewBox", v.x + " " + v.y + " " + v.w + " " + v.h);
				svg.classList.toggle("zoomed", zoomed());
			}
			function clamp() {
				v.w = Math.min(W, Math.max(W / MAX, v.w));
				v.h = v.w * H / W;
				v.x = Math.min(X0 + W - v.w, Math.max(X0, v.x));
				v.y = Math.min(Y0 + H - v.h, Math.max(Y0, v.y));
			}
			function toSvg(cx, cy) {
				var p = svg.createSVGPoint();
				p.x = cx; p.y = cy;
				return p.matrixTransform(svg.getScreenCTM().inverse());
			}
			function zoom(factor, cx, cy) {
				var c = cx === undefined ? { x: v.x + v.w / 2, y: v.y + v.h / 2 } : toSvg(cx, cy);
				var w = Math.min(W, Math.max(W / MAX, v.w / factor)), k = w / v.w;
				v.x = c.x - (c.x - v.x) * k;
				v.y = c.y - (c.y - v.y) * k;
				v.w = w;
				clamp();
				apply();
			}
			function reset() { v = { x: X0, y: Y0, w: W, h: H }; apply(); }
			svg.zoom = zoom;
			svg.zoomReset = reset;
			svg.addEventListener("wheel", function (e) {
				if (!(e.ctrlKey || e.metaKey)) return;
				e.preventDefault();
				zoom(Math.exp(-e.deltaY * 0.0025), e.clientX, e.clientY);
			}, { passive: false });
			var start = null, moved = false;
			svg.addEventListener("pointerdown", function (e) {
				if (e.button !== 0) return;
				start = { x: e.clientX, y: e.clientY, vx: v.x, vy: v.y, id: e.pointerId };
				moved = false;
			});
			svg.addEventListener("pointermove", function (e) {
				if (!start) return;
				var dx = e.clientX - start.x, dy = e.clientY - start.y;
				if (!moved) {
					if (!zoomed() || Math.sqrt(dx * dx + dy * dy) < 4) return;
					moved = true;
					svg.setPointerCapture(start.id);
					svg.classList.add("panning");
				}
				var s = v.w / svg.getBoundingClientRect().width;
				v.x = start.vx - dx * s;
				v.y = start.vy - dy * s;
				clamp();
				apply();
			});
			function end() {
				if (start && moved && svg.hasPointerCapture(start.id)) svg.releasePointerCapture(start.id);
				start = null;
				svg.classList.remove("panning");
			}
			svg.addEventListener("pointerup", end);
			svg.addEventListener("pointercancel", end);
			svg.addEventListener("click", function (e) {
				if (moved) { e.preventDefault(); e.stopPropagation(); moved = false; }
			}, true);
			svg.addEventListener("dragstart", function (e) { e.preventDefault(); });
		});

		if (legend) {
			legend.querySelectorAll("li[data-color]").forEach(function (li) {
				if (li._gw) return;
				li._gw = 1;
				li.addEventListener("mouseenter", function (e) {
					var s = document.querySelector("figure.graph:not([hidden]) svg.net");
					if (s && s._focusGroup) s._focusGroup(li.dataset.color);
					showCard(li.dataset.group);
					if (card && !card.hidden) place(e.clientX, e.clientY);
				});
				li.addEventListener("mousemove", function (e) { if (card && !card.hidden) place(e.clientX, e.clientY); });
				li.addEventListener("focusin", function () {
					var s = document.querySelector("figure.graph:not([hidden]) svg.net");
					if (s && s._focusGroup) s._focusGroup(li.dataset.color);
					showCard(li.dataset.group);
					if (card && !card.hidden) placeBy(li);
				});
				li.addEventListener("mouseleave", function () { var s = document.querySelector("figure.graph:not([hidden]) svg.net"); if (s && s._restore) s._restore(); });
				li.addEventListener("focusout", function () { var s = document.querySelector("figure.graph:not([hidden]) svg.net"); if (s && s._restore) s._restore(); });
			});
		}

		var tools = document.querySelector(".zoom-tools");
		if (tools && !tools._zw) {
			tools._zw = 1;
			tools.hidden = false;
			function activeSvg() { return document.querySelector("figure.graph:not([hidden]) svg.net"); }
			tools.querySelector("[data-zoom=in]").addEventListener("click", function () { var s = activeSvg(); if (s && s.zoom) s.zoom(1.5); });
			tools.querySelector("[data-zoom=out]").addEventListener("click", function () { var s = activeSvg(); if (s && s.zoom) s.zoom(1 / 1.5); });
			tools.querySelector("[data-zoom=reset]").addEventListener("click", function () { var s = activeSvg(); if (s && s.zoomReset) s.zoomReset(); });
		}

		var input = document.querySelector(".graph-search input");
		if (input && !input._sw) {
			input._sw = 1;
			var box = input.closest(".graph-search"), status = box.querySelector(".search-status");
			box.hidden = false;
			function fold(t) { return t.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().trim(); }
			function activeSvg() { return document.querySelector("figure.graph:not([hidden]) svg.net"); }
			function go() {
				var s = activeSvg();
				if (!s || !s.pin) return;
				var q = input.value;
				if (!fold(q)) { s.pin(null); status.textContent = ""; return; }
				var ns = Array.prototype.map.call(s.querySelectorAll(".node"), function (n) { return { el: n, key: fold(n.dataset.name || "") }; });
				var k = fold(q);
				var hit = ns.filter(function (n) { return n.key === k; })[0] || ns.filter(function (n) { return n.key.indexOf(k) >= 0; })[0] || null;
				if (!hit) { s.pin(null); status.textContent = "No group on the graph matches \u201c" + q + "\u201d."; return; }
				if (s.zoomReset) s.zoomReset();
				s.pin(hit.el.dataset.id);
				status.textContent = hit.el.dataset.name;
				var r = hit.el.querySelector(".shape").getBoundingClientRect(), fig = s.closest("figure");
				window.scrollTo({ top: window.scrollY + r.top + r.height / 2 - window.innerHeight / 2, behavior: "smooth" });
				if (fig && fig.scrollWidth > fig.clientWidth) fig.scrollLeft += r.left + r.width / 2 - window.innerWidth / 2;
			}
			var views = document.querySelectorAll(".graph-view button");
			views.forEach(function (b) {
				b.addEventListener("click", function () {
					var prev = activeSvg();
					if (prev && prev.pin) prev.pin(null);
					document.querySelectorAll("figure.graph[data-view], .graph-legend[data-view]").forEach(function (f) { f.hidden = f.dataset.view !== b.dataset.view; });
					views.forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); });
					if (input.value) go();
				});
			});
			input.addEventListener("change", go);
			input.addEventListener("keydown", function (e) { if (e.key === "Enter") { e.preventDefault(); go(); } });
			input.addEventListener("input", function () { if (!input.value) go(); });
		}
	}

	window.addEventListener("scroll", function () {
		if (card && !card.hidden) {
			var s = document.querySelector("figure.graph:not([hidden]) svg.net");
			if (s && s._restore) s._restore();
		}
	}, { passive: true });
	window._site = window._site || {};
	window._site.initGraph = initGraph;
	if (document.querySelector("svg.net")) initGraph();
})();

(function () {
	function measure() {
		document.querySelectorAll(".scroll.pinned").forEach(function (box) {
			box.classList.add("measured");
			var first = box.querySelector("td.pin0, th.pin0");
			box.style.setProperty("--pin0w", (first ? first.getBoundingClientRect().width : 0) + "px");
			var cell = box.querySelector("td.pin1, th.pin1");
			if (cell) box.style.setProperty("--pin1w", cell.getBoundingClientRect().width + "px");
		});
	}
	measure();
	window.addEventListener("resize", measure);
	if (document.fonts && document.fonts.ready) document.fonts.ready.then(measure);
	window._site = window._site || {};
	window._site.measure = measure;
})();

(function () {
	var strip = document.querySelector("nav .links"), cur = strip && strip.querySelector("a.current");
	if (strip && cur && strip.scrollWidth > strip.clientWidth) {
		strip.scrollLeft = Math.max(0, cur.offsetLeft - strip.offsetLeft - 16);
	}
})();

(function () {
	var btn = document.querySelector("form.feedback .fb-mail");
	if (!btn) return;
	btn.addEventListener("click", function () {
		var form = btn.form;
		if (!form.reportValidity()) return;
		location.href = "mailto:" + btn.dataset.to + "?subject=" + encodeURIComponent(form.elements.title.value) +
			"&body=" + encodeURIComponent(form.elements.body.value + "\n\n" + location.href);
	});
})();

(function () {
	function initCharts(root) {
		root = root || document;
		root.querySelectorAll("svg.chart.lines").forEach(function (svg) {
			var gs = svg.querySelectorAll(".series");
			function off() { svg.classList.remove("focus"); gs.forEach(function (g) { g.classList.remove("hl"); }); }
			function on(g) { off(); svg.classList.add("focus"); g.classList.add("hl"); g.parentNode.appendChild(g); }
			gs.forEach(function (g) {
				g.addEventListener("mouseenter", function () { on(g); });
				g.addEventListener("focus", function () { on(g); });
				g.addEventListener("mouseleave", off);
				g.addEventListener("blur", off);
			});
			document.querySelectorAll("tr[data-area]").forEach(function (tr) {
				if (tr._lw) return;
				tr._lw = 1;
				tr.addEventListener("mouseenter", function () {
					var cur = document.querySelector("svg.chart.lines");
					var g = cur && cur.querySelector('.series[data-key="' + tr.dataset.area + '"]');
					if (!g) return;
					cur.classList.add("focus");
					cur.querySelectorAll(".series").forEach(function (x) { x.classList.remove("hl"); });
					g.classList.add("hl");
					g.parentNode.appendChild(g);
					tr.classList.add("row-hl");
				});
				tr.addEventListener("mouseleave", function () {
					var cur = document.querySelector("svg.chart.lines");
					if (cur) { cur.classList.remove("focus"); cur.querySelectorAll(".series").forEach(function (x) { x.classList.remove("hl"); }); }
					tr.classList.remove("row-hl");
				});
			});
		});
		root.querySelectorAll("svg.chart .key[data-series]").forEach(function (key) {
			if (key._kw) return;
			key._kw = 1;
			var svg = key.closest("svg"), cls = key.getAttribute("data-series");
			function on() {
				svg.classList.add("series-hl");
				svg.querySelectorAll(".seg." + cls.split(" ")[0]).forEach(function (el) { el.classList.add("hl"); });
				key.classList.add("hl");
			}
			function off() {
				svg.classList.remove("series-hl");
				svg.querySelectorAll(".seg.hl, .key.hl").forEach(function (el) { el.classList.remove("hl"); });
			}
			key.addEventListener("mouseenter", on); key.addEventListener("focus", on);
			key.addEventListener("mouseleave", off); key.addEventListener("blur", off);
		});
	}
	window._site = window._site || {};
	window._site.initCharts = initCharts;
	initCharts(document);
})();

(function () {
	var t = document.getElementById("conf-table");
	if (!t || !t.dataset.src) return;
	function mg() {
		var pv = null;
		Array.prototype.forEach.call(t.tBodies[0].rows, function (tr) { var c = tr.cells[0], x = c.textContent.trim(); c.classList.toggle("rep", x === pv); pv = x; });
	}
	mg();
	new MutationObserver(mg).observe(t.tBodies[0], { childList: true });
	var fl = t.dataset.flags.split(" "), im = t.dataset.img;
	var ST = "AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC".split(" ");
	function kv(s) { var o = {}; s.split(",").forEach(function (x) { var p = x.split(":"); o[p[0]] = p[1]; }); return o; }
	var SN = kv("alabama:AL,alaska:AK,arizona:AZ,arkansas:AR,california:CA,colorado:CO,connecticut:CT,delaware:DE,florida:FL,georgia:GA,hawaii:HI,idaho:ID,illinois:IL,indiana:IN,iowa:IA,kansas:KS,kentucky:KY,louisiana:LA,maine:ME,maryland:MD,massachusetts:MA,michigan:MI,minnesota:MN,mississippi:MS,missouri:MO,montana:MT,nebraska:NE,nevada:NV,new hampshire:NH,new jersey:NJ,new mexico:NM,new york:NY,north carolina:NC,north dakota:ND,ohio:OH,oklahoma:OK,oregon:OR,pennsylvania:PA,rhode island:RI,south carolina:SC,south dakota:SD,tennessee:TN,texas:TX,utah:UT,vermont:VT,virginia:VA,washington:WA,west virginia:WV,wisconsin:WI,wyoming:WY,district of columbia:DC,washington dc:DC,washington d.c.:DC");
	var CC = kv("canada:ca,italy:it,germany:de,uk:gb,united kingdom:gb,england:gb,scotland:gb,wales:gb,northern ireland:gb,france:fr,china:cn,hong kong:hk,australia:au,spain:es,portugal:pt,netherlands:nl,the netherlands:nl,japan:jp,greece:gr,austria:at,singapore:sg,south korea:kr,korea:kr,republic of korea:kr,india:in,sweden:se,brazil:br,denmark:dk,taiwan:tw,ireland:ie,czech republic:cz,czechia:cz,israel:il,switzerland:ch,finland:fi,new zealand:nz,mexico:mx,turkey:tr,poland:pl,luxembourg:lu,chile:cl,belgium:be,thailand:th,norway:no,malaysia:my,cyprus:cy,croatia:hr,argentina:ar,vietnam:vn,uae:ae,united arab emirates:ae,morocco:ma,slovenia:si,iceland:is,hungary:hu,estonia:ee,south africa:za,malta:mt,curaçao:cw,curacao:cw,barbados:bb,ukraine:ua,tunisia:tn,rwanda:rw,peru:pe,latvia:lv,dominican republic:do,costa rica:cr,puerto rico:pr,serbia:rs");
	var US = ["usa", "us", "united states", "united states of america"];
	var VK = /\b(hotel|resort|spa|marina|convention cent(?:er|re)|cent(?:er|re)|campus|university|college|hall|inn|lodge|palace)\b/i;
	var MO = "jan feb mar apr may jun jul aug sep oct nov dec".split(" ");
	var F = new Intl.DateTimeFormat("en-US", { month: "short", day: "numeric", year: "numeric", timeZone: "UTC" });
	var cached = null, timer = null;
	function el(n, c, x) { var e = document.createElement(n); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
	function pp(s) {
		var g = s.replace(/\([^)]*\)/g, " ").replace(/\s+/g, " ").split(",").map(function (x) { return x.trim(); }).filter(Boolean);
		if (g.length > 1 && VK.test(g[0])) g.shift();
		if (!g.length) return null;
		var c = g.length > 1 ? g[0] : "", r = g.slice(c ? 1 : 0), l = r[r.length - 1], st = null;
		r.forEach(function (x) { var u = SN[x.toLowerCase()] || (ST.indexOf(x.toUpperCase()) >= 0 ? x.toUpperCase() : null); if (u) st = u; });
		if (US.indexOf(l.toLowerCase()) >= 0 || st) return { t: [c, st, "US"].filter(Boolean).join(", "), c: "us", n: "United States" };
		return { t: c ? c + ", " + l : l, c: CC[l.toLowerCase()] || null, n: l };
	}
	function pd(v) { var m = /^(\d{4})-(\d\d)-(\d\d)/.exec(v || ""); return m ? [+m[1], +m[2], +m[3]] : null; }
	function aoe(p) { return Date.UTC(p[0], p[1] - 1, p[2] + 1, 11, 59, 59, 999); }
	function fd(p) { return F.format(new Date(Date.UTC(p[0], p[1] - 1, p[2]))); }
	function st(c) {
		var s = c.date || "", p = pd(s), m = /\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(\d{1,2})?/i.exec(s), y = /\b(20\d\d)\b/.exec(s);
		if (p) return Date.UTC(p[0], p[1] - 1, p[2]);
		return m ? Date.UTC(y ? +y[1] : c.year, MO.indexOf(m[1].toLowerCase()), +(m[2] || 1)) : Date.UTC(c.year, 11, 31);
	}
	function p2(n) { return (n < 10 ? "0" : "") + n; }
	function cd(ms) {
		var m = Math.floor(ms / 6e4), d = Math.floor(m / 1440);
		m %= 1440;
		return d + "d " + p2(Math.floor(m / 60)) + "h " + p2(m % 60) + "m";
	}
	function ok(u) { return /^https?:\/\//.test(u || "") ? u : null; }
	function pick(cs, now) {
		var f = cs.filter(function (c) { var p = pd(c.deadline); return p && aoe(p) >= now; })
			.sort(function (a, b) { return aoe(pd(a.deadline)) - aoe(pd(b.deadline)); });
		if (f.length) return f[0];
		var u = cs.filter(function (c) { return st(c) > now; }).sort(function (a, b) { return !pd(b.deadline) - !pd(a.deadline) || st(a) - st(b) || (pd(b.deadline) ? aoe(pd(b.deadline)) : 0) - (pd(a.deadline) ? aoe(pd(a.deadline)) : 0); });
		return u[0] || null;
	}
	function fill(d) {
		cached = d;
		var now = Date.now(), by = {}, tk = [];
		d.forEach(function (c) { (c.venueKeys || []).forEach(function (k) { (by[k] = by[k] || []).push(c); }); });
		Array.prototype.forEach.call(t.tBodies[0].rows, function (tr) {
			var n = tr.cells.length, ce = tr.cells[n - 3], cl = tr.cells[n - 2], cd0 = tr.cells[n - 1];
			var cs = by[tr.dataset.k] || [], c = pick(cs, now), nm = tr.cells[1].textContent.trim();
			ce.innerHTML = ""; cl.innerHTML = ""; cd0.textContent = "";
			cd0.dataset.sort = "–";
			cd0.classList.remove("note");
			if (!c) {
				var lt = cs.slice().sort(function (a, b) { return b.year - a.year; })[0], h = lt && ok(lt.seriesLink || lt.link);
				ce.appendChild(h ? Object.assign(el("a", "", "not announced"), { href: h }) : el("span", "note", "not announced"));
				cd0.appendChild(el("span", "note", "–"));
				return;
			}
			var h = ok(c.link) || ok(c.seriesLink), x = nm + " " + c.year;
			ce.appendChild(h ? Object.assign(el("a", "", x), { href: h }) : document.createTextNode(x));
			var r = /^(Round|Cycle) \d+\/\d+/.exec(c.note || "");
			if (r) ce.appendChild(el("span", "note", " " + r[0].toLowerCase()));
			if (c.estimated) { var e = el("span", "tag est", "estimate"); e.title = "Projected from an earlier edition; no call for papers yet"; ce.append(" ", e); }
			if (c.place) {
				c.place.split(";").forEach(function (s, k) {
					var q = pp(s);
					if (!q) return;
					if (k) cl.append("; ");
					if (q.c && fl.indexOf(q.c) >= 0) {
						var i = el("img", "flag");
						i.src = im + q.c + ".svg"; i.alt = q.n; i.title = q.n; i.width = 16; i.height = 12;
						cl.append(i, " ");
					}
					cl.append(q.t);
				});
			} else cl.appendChild(el("span", "note", "TBA"));
			var p = pd(c.deadline);
			if (!p) { cd0.appendChild(el("span", "note", "TBA")); return; }
			var a = aoe(p), w = el("span", "cd");
			if (a >= now) cd0.dataset.sort = String(a);
			cd0.title = "Closes " + new Date(a).toLocaleString() + " your time";
			cd0.append(el("span", "cd", fd(p) + " AoE"), " · ", w);
			var ab = pd(c.abstractDeadline);
			if (ab && aoe(ab) >= now) cd0.append(el("br"), el("span", "note", "abstract " + fd(ab)));
			tk.push([w, a]);
		});
		function tick() {
			var now = Date.now();
			tk.forEach(function (z) {
				var l = z[1] - now;
				z[0].textContent = l > 0 ? cd(l) : "closed";
				z[0].classList.toggle("soon", l > 0 && l < 7 * 864e5);
				z[0].classList.toggle("note", l <= 0);
			});
		}
		tick();
		if (timer) clearInterval(timer);
		timer = setInterval(tick, 15000);
	}
	window._site = window._site || {};
	window._site.refillDeadlines = function () { if (cached) fill(cached); mg(); };
	fetch(t.dataset.src).then(function (r) { if (!r.ok) throw r.status; return r.json(); }).then(fill).catch(function () {
		Array.prototype.forEach.call(t.tBodies[0].rows, function (tr) { tr.cells[tr.cells.length - 1].textContent = "–"; });
		document.getElementById("dl-err").hidden = false;
	});
})();

(function () {
	function fit() {
		var r = document.querySelector(".areas-row");
		if (!r) return;
		var s = r.querySelector(".areas-side"), t = r.querySelector(".areas-table"), g = s && s.querySelector("svg.chart");
		if (!t || !g || !g.viewBox.baseVal || !g.viewBox.baseVal.height) return;
		var k = g.viewBox.baseVal.width / g.viewBox.baseVal.height;
		g.style.maxWidth = "";
		if (getComputedStyle(r).gridTemplateColumns.split(" ").length < 2) return;
		var h = t.offsetHeight - (s.offsetHeight - g.getBoundingClientRect().height);
		g.style.maxWidth = Math.max(h, 240) * k + "px";
	}
	fit();
	window.addEventListener("load", fit);
	window.addEventListener("resize", fit);
	window._site = window._site || {};
	window._site.fitTopics = fit;
})();

(function () {
	var body = document.body;
	var chips = Array.prototype.slice.call(document.querySelectorAll("nav .area-view .chip[data-area]"));
	if (!chips.length || !body.dataset.json) return;
	var ALL = chips.map(function (c) { return c.dataset.area; });
	var BASE = body.dataset.base || "/";
	var LOCAL = body.dataset.local === "1";
	var PAGE = body.dataset.page || "";
	var KEY = body.dataset.key || "";
	var MO = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
	var PR = ["", "oral", "spotlight", "highlight"];
	var CS = { neurips: "nips", sp: "oakland", uss: "usenixsec" };
	var PAT = { ml: " pat-hash", ai: " pat-stripe" };
	var PATS = '<defs><pattern id="pat-hash" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M0 3H6M3 0V6" class="pat-line"/></pattern><pattern id="pat-stripe" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><path d="M0 0V6" class="pat-line"/></pattern></defs>';
	var SHAPES = ["circle", "square", "diamond", "triangle"];
	var HUES = 8, SMALL = 20, W = 640;
	var dataP = null, curSel = ALL.slice();

	function esc(s) {
		return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
	}
	function r3(x) { return Math.round(x * 1000) / 1000; }
	function f1(x) { return x.toFixed(1); }
	function f2(x) { return x.toFixed(2); }
	function pad10(p, sc) {
		var s = (p * 1000 + sc).toFixed(4);
		while (s.length < 10) s = "0" + s;
		return s;
	}
	function pad4(n) { var s = String(n); while (s.length < 4) s = "0" + s; return s; }
	function join(xs, plain) {
		if (xs.length <= 1) return xs[0] || "";
		var last = plain || !xs.some(function (x) { return x.indexOf(" and ") >= 0; }) ? " and " : ", and ";
		return xs.slice(0, -1).join(", ") + last + xs[xs.length - 1];
	}
	function titleHtml(raw) {
		var s = esc(raw);
		if (raw.indexOf("$") < 0) return s;
		return s.replace(/\$([^$]+)\$/g, function (_, inner) {
			var m = inner.match(/^\^(\d+)$/);
			if (m) return "<sup>" + m[1] + "</sup>";
			return "<i>" + inner + "</i>";
		});
	}
	function fmtDate(d) {
		var ps = d.split("-");
		return MO[parseInt(ps[1], 10) - 1] + " " + ps[0];
	}
	function swatch(x) {
		var c = "swatch hue" + x.hue + (x.filled ? "" : " hollow");
		var sh = x.shape === "square" ? '<rect class="shape" x="-4.9" y="-4.9" width="9.8" height="9.8"/>'
			: x.shape === "diamond" ? '<polygon class="shape" points="0,-6.9 6.9,0 0,6.9 -6.9,0"/>'
			: x.shape === "triangle" ? '<polygon class="shape" points="0,-7.2 6.2,3.6 -6.2,3.6"/>'
			: '<circle class="shape" r="5.5"/>';
		return '<svg class="' + c + '" viewBox="-8 -8 16 16" aria-hidden="true">' + sh + '</svg>';
	}
	function flagHtml(cc, cn) {
		if (!cc) return "";
		var nm = cn[cc] || cc;
		return '<img class="flag" src="' + BASE + 'img/flags/' + cc.toLowerCase() + '.svg" alt="' + esc(nm) + '" title="' + esc(nm) + '" width="16" height="12" loading="lazy">';
	}
	function href(path, q) {
		var h = BASE + path;
		if (!q) return h;
		var i = h.indexOf("#");
		return i >= 0 ? h.slice(0, i) + "?areas=" + q + h.slice(i) : h + "?areas=" + q;
	}
	function step(peak, lim) {
		var ss = [1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 5000];
		for (var i = 0; i < ss.length; i++) if (peak / ss[i] <= (lim || 5)) return ss[i];
		return 5000;
	}
	function pat(cls, x, y, w, h) {
		var m = cls.split(" ").filter(function (c) { return c.indexOf("pat-") === 0; })[0];
		return m ? '<rect class="pat" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="url(#' + m + ')"/>' : "";
	}
	function legend(series, y, x) {
		var out = [];
		series.forEach(function (s) {
			var w = 18 + 6.4 * s[1].length;
			out.push('<g class="key" data-series="' + esc(s[0]) + '" tabindex="0"><rect class="key-hit" x="' + (x - 3) + '" y="' + (y - 13) + '" width="' + f1(w + 6) + '" height="18"/><rect class="' + s[0] + '" x="' + x + '" y="' + (y - 10) + '" width="12" height="12"/>' + pat(s[0], x, y - 10, 12, 12) + '<text x="' + (x + 18) + '" y="' + y + '">' + esc(s[1]) + '</text></g>');
			x += 30 + 6.4 * s[1].length;
		});
		return out.join("");
	}
	function svgStacked(label, years, series, plotH) {
		plotH = plotH || 180;
		var left = 34, right = 10, top = 34, bot = 24;
		var tots = years.map(function (_, k) { return series.reduce(function (a, s) { return a + s[2][k]; }, 0); });
		var peak = Math.max.apply(null, tots.concat([4]));
		var st = step(peak, 5), topV = st * Math.ceil(peak / st);
		var base = top + plotH, pw = W - left - right, band = pw / Math.max(years.length, 1), bar = Math.min(30, band * 0.62);
		var out = ['<svg class="chart" viewBox="0 0 ' + W + ' ' + (base + bot) + '" role="img" aria-label="' + esc(label) + '">', PATS, legend(series, 16, left)];
		for (var val = 0; val <= topV; val += st) {
			var y = base - val / topV * plotH;
			out.push('<line class="' + (val === 0 ? "axis" : "grid") + '" x1="' + left + '" y1="' + f1(y) + '" x2="' + (W - right) + '" y2="' + f1(y) + '"/><text x="' + (left - 6) + '" y="' + f1(y + 4) + '" text-anchor="end">' + val + '</text>');
		}
		years.forEach(function (yr, k) {
			var cx = left + band * (k + 0.5), lo = 0;
			series.forEach(function (s) {
				var v = s[2][k];
				if (!v) return;
				var h = v / topV * plotH, y = base - (lo + v) / topV * plotH;
				out.push('<rect class="' + s[0] + ' seg" x="' + f1(cx - bar / 2) + '" y="' + f1(y) + '" width="' + f1(bar) + '" height="' + f1(h) + '"><title>' + esc(yr + ", " + s[1] + ": " + v + " papers") + '</title></rect>' + pat(s[0], f1(cx - bar / 2), f1(y), f1(bar), f1(h)));
				lo += v;
			});
			if (tots[k]) out.push('<text class="value" x="' + f1(cx) + '" y="' + f1(base - tots[k] / topV * plotH - 5) + '" text-anchor="middle">' + tots[k] + '</text>');
			out.push('<text x="' + f1(cx) + '" y="' + (base + 17) + '" text-anchor="middle">' + yr + '</text>');
		});
		out.push("</svg>");
		return out.join("");
	}
	function wrap(text, w) {
		var lines = [], cur = "";
		text.split(/\s+/).forEach(function (wd) {
			if (cur && cur.length + 1 + wd.length > w) { lines.push(cur); cur = wd; }
			else cur = cur ? cur + " " + wd : wd;
		});
		return lines.concat([cur]);
	}
	function svgPie(label, rows, linkFn, r) {
		r = r || 112;
		var cx = 320, cy = 200;
		rows = rows.filter(function (x) { return x[2] > 0; }).sort(function (a, b) {
			if ((a[0] === "rest") !== (b[0] === "rest")) return a[0] === "rest" ? 1 : -1;
			return b[2] - a[2];
		});
		var tot = rows.reduce(function (a, x) { return a + x[2]; }, 0) || 1;
		var out = ['<svg class="chart pie" viewBox="0 0 ' + W + ' ' + (2 * cy) + '" role="img" aria-label="' + esc(label) + '">'];
		var labels = [], start = 0, slices = {};
		rows.forEach(function (x) {
			var k = x[0], nm = x[1], v = x[2];
			var sw = 2 * Math.PI * v / tot, a0 = start, a1 = start + sw;
			var p0 = [cx + r * Math.sin(a0), cy - r * Math.cos(a0)], p1 = [cx + r * Math.sin(a1), cy - r * Math.cos(a1)];
			var sh = 100 * v / tot, tip = esc(nm + ": " + v + " papers (" + sh.toFixed(0) + "%)");
			slices[k] = [rows.length === 1
				? '<circle class="slice" cx="' + cx + '" cy="' + cy + '" r="' + r + '"><title>' + tip + '</title></circle>'
				: '<path class="slice" d="M' + cx + ',' + cy + ' L' + f1(p0[0]) + ',' + f1(p0[1]) + ' A' + r + ',' + r + ' 0 ' + (sw > Math.PI ? 1 : 0) + ' 1 ' + f1(p1[0]) + ',' + f1(p1[1]) + ' Z"><title>' + tip + '</title></path>', tip];
			var mid = (a0 + a1) / 2, cnt = v + " (" + sh.toFixed(0) + "%)", ls = wrap(nm, 34);
			if (ls[ls.length - 1].length + 1 + cnt.length > 34) ls.push(cnt); else ls[ls.length - 1] += " " + cnt;
			labels.push({ key: k, href: linkFn(k), mid: mid, lines: ls, val: cnt, h: 12 * ls.length + 3, right: Math.sin(mid) >= 0, y: cy - (r + 18) * Math.cos(mid) });
			start = a1;
		});
		var top = 8, bot = 2 * cy - 8;
		[true, false].forEach(function (sd) {
			var g = labels.filter(function (l) { return l.right === sd; }).sort(function (a, b) { return a.y - b.y; });
			g.forEach(function (l, i) { l.ly = Math.max(l.y, i === 0 ? top + l.h / 2 : g[i - 1].ly + (g[i - 1].h + l.h) / 2); });
			for (var i = g.length - 1; i >= 0; i--) g[i].ly = Math.min(g[i].ly, i === g.length - 1 ? bot - g[i].h / 2 : g[i + 1].ly - (g[i + 1].h + g[i].h) / 2);
		});
		labels.forEach(function (l) {
			var ex = cx + (r + 2) * Math.sin(l.mid), ey = cy - (r + 2) * Math.cos(l.mid);
			var sd = l.right ? 1 : -1, kx = cx + sd * (r + 30), tx = kx + sd * 4;
			var ld = '<polyline class="leader" points="' + f1(ex) + ',' + f1(ey) + ' ' + f1(kx - sd * 10) + ',' + f1(l.ly) + ' ' + f1(kx) + ',' + f1(l.ly) + '"/>';
			var y0 = l.ly - 6 * (l.lines.length - 1) + 4;
			var sp = l.lines.map(function (t, i) {
				if (i === l.lines.length - 1 && t.slice(-l.val.length) === l.val) {
					var hd = t.slice(0, -l.val.length).trim();
					t = (hd ? esc(hd) + " " : "") + '<tspan class="value">' + esc(l.val) + '</tspan>';
				} else t = esc(t);
				return '<tspan x="' + f1(tx) + '" y="' + f1(y0 + 12 * i) + '">' + t + '</tspan>';
			}).join("");
			var hx = l.right ? tx : tx - 200;
			out.push('<a class="pie-item pie-' + l.key + '" href="' + l.href + '" aria-label="' + slices[l.key][1] + '">' + slices[l.key][0] + ld + '<rect class="pie-hit" x="' + f1(hx) + '" y="' + f1(l.ly - l.h / 2) + '" width="200" height="' + f1(l.h) + '"/><text class="pie-label" text-anchor="' + (l.right ? "start" : "end") + '">' + sp + '</text></a>');
		});
		out.push("</svg>");
		return out.join("");
	}
	function svgLines(label, years, series) {
		var wd = 880, left = 34, right = 300, top = 14, ph = 440, bot = 26, pw = wd - left - right, base = top + ph;
		var peak = 1;
		series.forEach(function (s) { s[2].forEach(function (v) { if (v > peak) peak = v; }); });
		var st = step(peak, 5), topV = st * Math.ceil(peak / st);
		var xs = years.map(function (_, k) { return left + pw * k / Math.max(years.length - 1, 1); });
		function yOf(v) { return base - v / topV * ph; }
		var out = ['<svg class="chart lines" viewBox="0 0 ' + wd + ' ' + (base + bot) + '" role="img" aria-label="' + esc(label) + '">'];
		for (var v = 0; v <= topV; v += st) {
			out.push('<line class="' + (v === 0 ? "axis" : "grid") + '" x1="' + left + '" y1="' + f1(yOf(v)) + '" x2="' + (left + pw) + '" y2="' + f1(yOf(v)) + '"/><text x="' + (left - 6) + '" y="' + f1(yOf(v) + 4) + '" text-anchor="end">' + v + '</text>');
		}
		years.forEach(function (yr, k) { out.push('<text x="' + f1(xs[k]) + '" y="' + (base + 17) + '" text-anchor="middle">' + yr + '</text>'); });
		var gap = 16, lo = top + 4, hi = base;
		var ends = series.map(function (s, k) { return [yOf(s[2][s[2].length - 1]), k]; }).sort(function (a, b) { return a[0] - b[0]; });
		for (var i = 0; i < ends.length; i++) ends[i][0] = Math.max(ends[i][0], i === 0 ? lo : ends[i - 1][0] + gap);
		for (var i = ends.length - 1; i >= 0; i--) ends[i][0] = Math.min(ends[i][0], i === ends.length - 1 ? hi : ends[i + 1][0] - gap);
		var ly = {};
		ends.forEach(function (e) { ly[e[1]] = e[0]; });
		var kx = xs[xs.length - 1] + 12;
		series.forEach(function (s, k) {
			var pts = xs.map(function (x, i) { return f1(x) + "," + f1(yOf(s[2][i])); }).join(" ");
			out.push('<g class="series ' + s[0] + '" data-key="' + esc(s[3]) + '" tabindex="0"><polyline class="trend-hit" points="' + pts + '"/><polyline class="trend" points="' + pts + '"/>');
			xs.forEach(function (x, i) { out.push('<circle class="trend-dot" cx="' + f1(x) + '" cy="' + f1(yOf(s[2][i])) + '" r="4"><title>' + esc(s[1] + ", " + years[i] + ": " + s[2][i] + " papers") + '</title></circle>'); });
			out.push('<line class="trend trend-key" x1="' + f1(kx) + '" y1="' + f1(ly[k]) + '" x2="' + f1(kx + 24) + '" y2="' + f1(ly[k]) + '"/><text class="trend-label" x="' + f1(kx + 30) + '" y="' + f1(ly[k] + 4) + '">' + esc(s[1]) + '</text><rect class="trend-label-hit" x="' + f1(kx - 4) + '" y="' + f1(ly[k] - 8) + '" width="' + (right - 16) + '" height="16"/></g>');
		});
		out.push("</svg>");
		return out.join("");
	}

	function compute(D, sel) {
		var m = D.m, nf = m.fields.length, nv = m.venues.length, nt = m.topics.length;
		var selSet = {}, selAi = {}, selAreas = [];
		sel.forEach(function (k) { selSet[k] = 1; });
		m.areas.forEach(function (a, i) { if (selSet[a.k]) { selAi[i] = 1; selAreas.push(a); } });
		var formT = {};
		m.topics.forEach(function (t, i) { if (t.k === m.areas[t.a].f) formT[i] = 1; });
		function isForm(p) {
			if (formT[p[4]]) return true;
			for (var i = 0; i < p[5].length; i++) if (formT[p[5][i]]) return true;
			return false;
		}
		var ps = D.p.filter(function (p) { return selAi[m.topics[p[4]].a]; });
		var fy = selAreas.reduce(function (a, x) { return Math.min(a, x.fy); }, 9999);
		var ly = m.ly;
		ps.forEach(function (p) { if (p[3] > ly) ly = p[3]; });
		var years = [];
		for (var y = fy; y <= ly; y++) years.push(y);
		var R = D.r.length, G = D.g.length;
		var cnt = new Int32Array(R), fo = new Uint8Array(R);
		var pSlugs = ps.map(function (p) {
			var u = [], seen = {};
			p[14].forEach(function (a) { if (typeof a === "number" && !seen[a]) { seen[a] = 1; u.push(a); } });
			var fm = isForm(p);
			u.forEach(function (ri) { cnt[ri]++; if (fm) fo[ri] = 1; });
			return u;
		});
		var trG = {};
		for (var ri = 0; ri < R; ri++) if (cnt[ri] >= m.tm || (cnt[ri] && D.r[ri][9])) trG[D.r[ri][2]] = 1;
		var shown = new Uint8Array(R);
		for (var ri = 0; ri < R; ri++) if (cnt[ri] >= m.tm || fo[ri] || (cnt[ri] && (trG[D.r[ri][2]] || D.r[ri][9]))) shown[ri] = 1;

		var rMap = {}, rs = [];
		var rMine = {};
		ps.forEach(function (p, pi) {
			var u = pSlugs[pi].filter(function (ri) { return shown[ri]; });
			pSlugs[pi] = u;
			u.forEach(function (ri) { (rMine[ri] = rMine[ri] || []).push(pi); });
		});
		function sfSum(arr) { var s = 0; for (var i = 0; i < nf; i++) s += r3(arr[i]); return r3(s); }
		function gm(arr) { var pr = 1; for (var i = 0; i < nf; i++) pr *= r3(arr[i]) + 1; return r3(Math.pow(pr, 1 / nf)); }
		function awRank(xs) {
			var ys = xs.filter(function (x) { return x.awards > 0; });
			var cmp = function (a, b) {
				return (b.awards - a.awards) || (b.oral - a.oral) || (b.spotlight - a.spotlight) || (b.highlight - a.highlight) || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
			};
			xs.slice().sort(cmp).forEach(function (x, k) {
				x.award_rank = k;
				if (!x.awards) { x.award_place = 0; x.award_tied = false; x.award_of = ys.length; return; }
				var gt = 0, eq = 0;
				ys.forEach(function (y) {
					var d = (y.awards - x.awards) || (y.oral - x.oral) || (y.spotlight - x.spotlight) || (y.highlight - x.highlight);
					if (d > 0) gt++; else if (d === 0) eq++;
				});
				x.award_place = 1 + gt; x.award_tied = eq > 1; x.award_of = ys.length;
			});
		}

		for (var ri = 0; ri < R; ri++) {
			if (!shown[ri] || !rMine[ri]) continue;
			var raw = D.r[ri], ld = LOCAL && raw[10] ? raw[10] : null;
			var mine = rMine[ri];
			var sf = new Float64Array(nf), sfr = new Float64Array(nf), sff = new Float64Array(nf);
			var flds = new Int32Array(nf), vens = new Int32Array(nv), tops = new Int32Array(nt);
			var rp = 0, fp = 0, cites = 0, fa = 0, la = 0, o = 0, sp = 0, hi = 0;
			var co = {};
			mine.forEach(function (pi) {
				var p = ps[pi], fi = m.venues[p[2]].fi, sh = 1 / Math.max(p[14].length, 1);
				sf[fi] += sh; flds[fi]++; vens[p[2]]++; tops[p[4]]++;
				if (p[12]) { rp++; sfr[fi] += sh; }
				if (p[13]) { fp++; sff[fi] += sh; }
				if (p[8]) cites += p[8];
				if (p[14][0] === ri) fa++;
				if (p[14].length > 1 && p[14][p[14].length - 1] === ri) la++;
				if (p[11] === 1) o++; else if (p[11] === 2) sp++; else if (p[11] === 3) hi++;
				pSlugs[pi].forEach(function (oj) { if (oj !== ri) co[oj] = (co[oj] || 0) + 1; });
			});
			var obj = {
				ri: ri, slug: raw[0], name: raw[1], gi: raw[2], group: raw[2] >= 0 ? D.g[raw[2]][0] : "",
				group_name: raw[2] >= 0 ? D.g[raw[2]][1] : "",
				inst: ld ? ld[0] : raw[3], cc: ld ? ld[1] : raw[4], via: ld ? ld[2] : raw[5],
				glabel: ld ? ld[3] : raw[6], ishort: ld ? ld[4] : raw[7],
				hasPage: !!raw[8], pinned: !!raw[9],
				papers: mine.length, score: sfSum(sf), recent_papers: rp, recent_score: sfSum(sfr),
				five_papers: fp, five_score: sfSum(sff), citations: cites, fields: flds, venues: vens, topics: tops,
				first_author: fa, last_author: la, oral: o, spotlight: sp, highlight: hi, awards: o + sp + hi,
				co: co, mine: mine, hue: 0, shape: "circle", filled: false, color: "other"
			};
			rMap[ri] = obj;
			rs.push(obj);
		}
		awRank(rs);
		rs.slice().sort(function (a, b) {
			return (b.recent_papers - a.recent_papers) || (b.recent_score - a.recent_score) || (b.score - a.score) || (b.papers - a.papers) || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
		}).forEach(function (x, k) { x.recent_rank = k; });
		rs.slice().sort(function (a, b) {
			return (b.recent_papers - a.recent_papers) || (b.recent_score - a.recent_score) || (b.papers - a.papers) || (b.score - a.score) || (b.citations - a.citations) || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
		}).forEach(function (x, k) { x.member_rank = k; });
		rs.sort(function (a, b) { return (b.score - a.score) || (b.papers - a.papers) || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0); });

		var byG = {}, gMine = {};
		rs.forEach(function (r) { (byG[r.gi] = byG[r.gi] || []).push(r); });
		ps.forEach(function (p, pi) {
			var gHit = {};
			pSlugs[pi].forEach(function (ri) {
				var gi = rMap[ri].gi;
				if (gi >= 0) gHit[gi] = (gHit[gi] || 0) + 1;
			});
			Object.keys(gHit).forEach(function (k) {
				(gMine[k] = gMine[k] || []).push([pi, gHit[k]]);
			});
		});
		var gs = [], gMap = {};
		for (var gi = 0; gi < G; gi++) {
			var ms = byG[gi];
			if (!ms || !ms.length) continue;
			var raw = D.g[gi], gm0 = gMine[gi] || [];
			var mine = [], sf = new Float64Array(nf), sfr = new Float64Array(nf), sff = new Float64Array(nf);
			var flds = new Int32Array(nf), tops = new Int32Array(nt);
			var rp = 0, fp = 0, cites = 0, o = 0, sp = 0, hi = 0;
			gm0.forEach(function (pair) {
				var pi = pair[0], hit = pair[1], p = ps[pi];
				mine.push(pi);
				var fi = m.venues[p[2]].fi, sh = hit / Math.max(p[14].length, 1);
				sf[fi] += sh; flds[fi]++; tops[p[4]]++;
				if (p[12]) { rp++; sfr[fi] += sh; }
				if (p[13]) { fp++; sff[fi] += sh; }
				if (p[8]) cites += p[8];
				if (p[11] === 1) o++; else if (p[11] === 2) sp++; else if (p[11] === 3) hi++;
			});
			var obj = {
				gi: gi, slug: raw[0], name: raw[1], label: raw[2], inst: raw[3], ic: raw[4], cc: raw[5],
				desc: raw[6], logo: raw[7], legend: !!raw[8], hasPage: !!raw[9],
				members: ms, papers: mine.length, score: gm(sf), recent_papers: rp, recent_score: gm(sfr),
				five_papers: fp, five_score: gm(sff), citations: cites, fields: flds, topics: tops,
				oral: o, spotlight: sp, highlight: hi, awards: o + sp + hi, mine: mine
			};
			gMap[gi] = obj;
			gs.push(obj);
		}
		awRank(gs);
		gs.sort(function (a, b) {
			return (b.recent_papers - a.recent_papers) || (b.recent_score - a.recent_score) || (b.score - a.score) || (b.papers - a.papers) || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
		});
		var lab = gs.filter(function (g) { return g.members.length >= m.lm || g.legend; })
			.sort(function (a, b) { return (b.members.length - a.members.length) || (b.score - a.score) || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0); });
		var lSet = {}, shG = {};
		lab.forEach(function (g) { var s = {}; g.members.forEach(function (x) { s[x.ri] = 1; }); lSet[g.gi] = s; });
		ps.forEach(function (_, pi) {
			var pr = [];
			lab.forEach(function (g) { if (pSlugs[pi].some(function (ri) { return lSet[g.gi][ri]; })) pr.push(g.gi); });
			for (var i = 0; i < pr.length; i++) for (var j = 0; j < pr.length; j++) if (i !== j) {
				var k = pr[i] + ":" + pr[j]; shG[k] = (shG[k] || 0) + 1;
			}
		});
		var byH = {}, mks = {};
		lab.forEach(function (g, k) {
			var shape = SHAPES[Math.min(Math.floor(k / HUES), SHAPES.length - 1)], taken = {};
			Object.keys(mks).forEach(function (id) { if (mks[id][1] === shape) taken[mks[id][0]] = 1; });
			var free = [];
			for (var h = 1; h <= HUES; h++) if (!taken[h]) free.push(h);
			if (!free.length) for (var h = 1; h <= HUES; h++) free.push(h);
			var bestH = free[0], bestS = Infinity;
			free.forEach(function (h) {
				var s = (byH[h] || []).reduce(function (a, o) { return a + (shG[g.gi + ":" + o] || 0); }, 0);
				if (s < bestS) { bestS = s; bestH = h; }
			});
			(byH[bestH] = byH[bestH] || []).push(g.gi);
			mks[g.gi] = [bestH, shape];
		});
		gs.forEach(function (g) {
			var mk = mks[g.gi] || [0, "circle"];
			g.hue = mk[0]; g.shape = mk[1]; g.filled = g.members.length >= m.lm; g.color = mks[g.gi] ? g.slug : "other";
			g.members.forEach(function (r) { r.hue = g.hue; r.shape = g.shape; r.filled = g.filled; r.color = g.color; });
		});

		function keepPage(rows, lim, pin) {
			var by5 = rows.slice().sort(function (a, b) { return (b.five_score - a.five_score) || (b.score - a.score) || (b.papers - a.papers); });
			var byR = rows.filter(function (x) { return x.recent_papers > 0; }).sort(function (a, b) { return (b.recent_papers - a.recent_papers) || (b.recent_score - a.recent_score); });
			var k = {};
			by5.slice(0, lim).forEach(function (x) { k[x.slug] = 1; });
			byR.slice(0, m.pf).forEach(function (x) { k[x.slug] = 1; });
			if (pin) rows.forEach(function (x) { if (x.pinned) k[x.slug] = 1; });
			return k;
		}
		var rKeep = keepPage(rs, m.rp, true);

		var fCnt = new Int32Array(nf);
		ps.forEach(function (p) { fCnt[m.venues[p[2]].fi]++; });
		var fOrd = m.fields.map(function (_, i) { return i; }).sort(function (a, b) { return fCnt[b] - fCnt[a]; });
		var bigF = fOrd.filter(function (i) { return fCnt[i] >= SMALL; });
		var restF = fOrd.filter(function (i) { return fCnt[i] < SMALL; });

		function fieldSeries(sub) {
			function cntOf(fiSet) {
				return years.map(function (yr) {
					var c = 0; sub.forEach(function (p) { if (p[3] === yr && fiSet[m.venues[p[2]].fi]) c++; }); return c;
				});
			}
			var s = bigF.map(function (fi) {
				var f = m.fields[fi], o = {}; o[fi] = 1;
				return ["ar-" + f.k + (PAT[f.k] || ""), f.n, cntOf(o)];
			});
			if (restF.length) {
				var ro = {}; restF.forEach(function (fi) { ro[fi] = 1; });
				s.push(["ar-other", "Other (" + restF.map(function (fi) { return m.fields[fi].n; }).join(", ") + ")", cntOf(ro)]);
			}
			return s;
		}

		return {
			D: D, m: m, sel: sel, selSet: selSet, selAi: selAi, selAreas: selAreas, multi: sel.length > 1,
			q: sel.length === ALL.length ? "" : sel.join("-"),
			ps: ps, pSlugs: pSlugs, years: years, fy: fy, ly: ly,
			rs: rs, rMap: rMap, gs: gs, gMap: gMap, rKeep: rKeep,
			bigF: bigF, restF: restF, fieldSeries: fieldSeries
		};
	}

	function personHtml(S, ri, name, title) {
		var r = S.rMap[ri], m = S.m, hid = m.hi.indexOf("researchers") >= 0;
		var t = title ? ' title="' + esc(title) + '"' : "";
		if (r && !hid && r.hasPage) return '<a href="' + href("researchers/" + r.slug + "/", S.q) + '"' + t + '>' + esc(name) + '</a>';
		var g = r && S.gMap[r.gi];
		if (g && g.hasPage) return '<a href="' + href("groups/" + g.slug + "/", S.q) + '"' + t + '>' + esc(name) + '</a>';
		return esc(name);
	}
	function whoTip(S, r) {
		var s = r.group_name;
		if (r.inst) s += " · " + r.inst + (r.via ? "*" : "");
		if (r.cc) s += " · " + (S.m.cn[r.cc] || r.cc);
		return s;
	}
	function numTd(v) { return v ? "<td>" + v + "</td>" : '<td class="na">&ndash;</td>'; }
	function citesTd(c) { return c == null ? '<td class="na">&ndash;</td>' : "<td>" + c + "</td>"; }

	function renderPapersList(S, idxs, selfRi, tools) {
		var m = S.m, ps = idxs.map(function (i) { return S.ps[i]; });
		var aw = ps.filter(function (p) { return p[11] > 0; }).length;
		var h = "";
		if (tools) {
			h += '<p class="table-tools"><span class="graph-view aw-view" role="group" aria-label="Papers shown" data-for="paper-ul"><button type="button" data-a="0" aria-pressed="true">All papers (' + ps.length + ')</button><button type="button" data-a="1" aria-pressed="false" title="Papers the conference chose for an oral, a spotlight or a highlight">Oral, spotlight or highlight 🎉 (' + aw + ')</button></span><span class="graph-view sort-view" role="group" aria-label="Order" data-for="paper-ul"><button type="button" data-s="d" aria-pressed="true">Newest</button><button type="button" data-s="c" aria-pressed="false">Most cited</button></span></p>';
		}
		h += '<ul class="papers"' + (tools ? ' id="paper-ul"' : "") + '>';
		ps.forEach(function (p) {
			var v = m.venues[p[2]], tp = m.topics[p[4]], pr = PR[p[11]];
			h += '<li id="' + esc(p[0]) + '"' + (pr ? " data-aw" : "") + ' data-c="' + (p[8] != null ? p[8] : -1) + '" data-d="' + p[1].replace("-", "") + '">';
			h += '<a class="tag-link" href="' + href("conferences/" + v.k + "/", S.q) + '"><span class="tag accepted">' + esc(v.n) + ' ' + p[3] + '</span></a>';
			if (pr) h += ' <span class="tag other">' + pr + '</span> 🎉';
			h += ' <a class="tag-link" href="' + href("topics/" + tp.k + "/", S.q) + '"><span class="tag other">' + esc(tp.n) + '</span></a>';
			p[5].forEach(function (ti) {
				var tg = m.topics[ti];
				h += '<a class="tag-link" href="' + href("topics/" + tg.k + "/", S.q) + '"><span class="tag own">' + esc(tg.n) + '</span></a>';
			});
			h += ' <a href="' + esc(p[7]) + '">' + titleHtml(p[6]) + '</a>';
			if (p[10]) h += ' <span class="unofficial" title="Accepted according to an author\'s page; not yet in the conference\'s published list or dblp">unofficial</span>';
			if (p[9]) h += ' <span class="note">(<a href="https://arxiv.org/abs/' + esc(p[9]) + '">arXiv</a>)</span>';
			if (p[8] != null) h += ' <span class="note cites">&middot; ' + p[8] + ' citation' + (p[8] !== 1 ? "s" : "") + '</span>';
			h += '<br><span class="authors">';
			p[14].forEach(function (a, k) {
				if (k) h += ", ";
				if (typeof a === "number") {
					var nm = S.D.r[a][1];
					if (selfRi != null && a === selfRi) h += "<strong>" + esc(nm) + "</strong>";
					else if (S.rMap[a]) h += personHtml(S, a, nm);
					else h += esc(nm);
				} else h += esc(a);
			});
			h += '</span>';
			if (p[15]) {
				h += '<span class="where">';
				p[15].forEach(function (w) {
					h += '<span>' + (w.flag ? flagHtml(w.flag, m.cn) + " " : "") + '<b>' + esc(w.city) + '</b> &middot; ' + esc(w.kind) + (w.pos ? " " + esc(w.pos) : "") + (w.room ? ", " + esc(w.room) : "") + ' &middot; ' + esc(w.when) + ' (' + esc(w.zone) + ')</span>';
				});
				h += '</span>';
			}
			h += '</li>';
		});
		h += '</ul>';
		return h;
	}

	function renderAwardTable(S, rows, id, isGrp) {
		if (!rows.length) return "";
		var h = '<h2 class="award-head">Oral, spotlight and highlight papers</h2><p class="note">All years. Papers the conference chose for an oral, a spotlight or a highlight, from the ICLR, ICML, NeurIPS, CVPR and ECCV schedules and accepted-paper lists.</p><div class="table-box"><div class="scroll pinned top"><table class="podium" id="' + id + '" data-page-size="10"><thead><tr><th class="pin0 rank" data-nosort>#</th><th class="l pin1">' + (isGrp ? "Group" : "Researcher") + '</th>' + (isGrp ? "" : '<th class="l">Group</th>') + '<th class="good" data-podium title="Oral, spotlight and highlight papers, all years">Total</th><th class="aw-o" title="Oral papers: about 1–5% of a conference\'s papers">Oral</th><th class="aw-s" title="Spotlight papers: about 4–16% of a conference\'s papers">Spotlight</th><th class="aw-h" title="Highlight papers (CVPR, ICCV): about 10–12% of a conference\'s papers">Highlight</th></tr></thead><tbody>';
		rows.forEach(function (x, n) {
			h += '<tr' + (n >= 10 ? ' class="off-page"' : "") + '><td class="pin0 rank"><span class="cup"></span><span class="n">' + (n + 1) + '</span></td>';
			if (isGrp) {
				h += '<td class="l pin1">' + swatch(x) + ' <a' + (x.hasPage ? ' href="' + href("groups/" + x.slug + "/", S.q) + '"' : "") + ' title="' + esc(x.name) + '">' + esc(x.label) + '</a></td>';
			} else {
				var g = S.gMap[x.gi];
				h += '<td class="l pin1">' + personHtml(S, x.ri, x.name) + '</td><td class="l">' + swatch(x) + ' <a' + (g && g.hasPage ? ' href="' + href("groups/" + x.group + "/", S.q) + '"' : "") + ' title="' + esc(x.group_name) + '">' + esc(x.glabel) + '</a></td>';
			}
			h += '<td class="total good" data-sort="' + pad4(x.awards) + pad4(x.oral) + pad4(x.spotlight) + '">' + x.awards + '</td>';
			h += '<td class="aw-o">' + (x.oral || '<span class="na">&ndash;</span>') + '</td><td class="aw-s">' + (x.spotlight || '<span class="na">&ndash;</span>') + '</td><td class="aw-h">' + (x.highlight || '<span class="na">&ndash;</span>') + '</td></tr>';
		});
		h += '</tbody></table></div><nav class="pager" aria-controls="' + id + '" aria-label="Pages" data-prev="Previous" data-next="Next" hidden></nav></div>';
		return h;
	}

	function renderAwardLine(S, x, who, target) {
		if (!x || !x.awards) return "";
		var ps = [];
		if (x.oral) ps.push(x.oral + " oral");
		if (x.spotlight) ps.push(x.spotlight + " spotlight");
		if (x.highlight) ps.push(x.highlight + " highlight");
		return '<p>' + x.awards + ' oral, spotlight or highlight paper' + (x.awards !== 1 ? "s" : "") + ' 🎉 (' + ps.join(", ") + '): ' + (x.award_tied ? "tied " : "") + '#' + x.award_place + ' of the ' + x.award_of + ' ' + who + ' with one, all years (<a href="' + href(target, S.q) + '">table</a>).</p>';
	}

	function renderResearcherRows(S, rows, showGrp, flIdxs, pageSz) {
		var m = S.m;
		return rows.map(function (r, n) {
			var g = S.gMap[r.gi];
			var h = '<tr' + (pageSz && n >= pageSz ? ' class="off-page"' : "") + '><td class="pin0 rank"><span class="cup"></span><span class="n">' + (n + 1) + '</span></td><td class="l pin1">' + personHtml(S, r.ri, r.name) + '</td>';
			if (showGrp) h += '<td class="l pin2">' + swatch(r) + ' <a' + (g && g.hasPage ? ' href="' + href("groups/" + r.group + "/", S.q) + '"' : "") + ' title="' + esc(r.group_name) + '">' + esc(r.glabel) + '</a></td>';
			h += '<td class="l">' + flagHtml(r.cc, m.cn) + (r.cc ? " " : "") + esc(r.inst) + (r.via ? '<span class="note" title="Institution of ' + esc(r.via) + ', their likely supervisor">*</span>' : "") + '</td>';
			flIdxs.forEach(function (fi) { h += numTd(r.fields[fi]); });
			h += '<td class="total good" data-sort="' + pad10(r.recent_papers, r.recent_score) + '" data-v0="' + r.recent_papers + '" data-v1="' + r.five_papers + '" data-v2="' + r.papers + '" data-s0="' + pad10(r.recent_papers, r.recent_score) + '" data-s1="' + pad10(r.five_papers, r.five_score) + '" data-s2="' + pad10(r.papers, r.score) + '">' + r.recent_papers + '</td>';
			h += '<td class="score" data-v0="' + f2(r.recent_score) + '" data-v1="' + f2(r.five_score) + '" data-v2="' + f2(r.score) + '">' + f2(r.recent_score) + '</td><td>' + r.citations + '</td></tr>';
			return h;
		}).join("");
	}

	function restorePeriod(tableId) {
		var pv = document.querySelector('.period-view[data-for="' + tableId + '"]');
		var on = pv && pv.querySelector('button[aria-pressed="true"]');
		if (on && on.dataset.p !== "0") on.click();
	}

	function updateCommon(S) {
		var m = S.m, as = S.selAreas;
		var what = "adversarial attacks on " + join(as.map(function (a) { return a.w.replace(/^adversarial attacks on /, ""); }));
		var short = as.length === 1 ? as[0].n + "-attack" : "attack";
		var title = join(as.map(function (a) { return a.n; }), true) + " attack";
		document.querySelectorAll("[data-v]").forEach(function (el) {
			var k = el.dataset.v;
			el.textContent = k === "what" ? what : k === "short" ? short : k === "title" ? title : el.textContent;
		});
		document.querySelectorAll("[data-years]").forEach(function (el) { el.innerHTML = S.fy + "&ndash;" + S.ly; });
		document.querySelectorAll("[data-only]").forEach(function (el) {
			var ks = el.dataset.only.split(/\s+/);
			var ok = ks.some(function (k) { return S.selSet[k]; });
			if (el.dataset.mode === "multi") ok = ok && S.multi;
			if (el.dataset.mode === "single") ok = ok && !S.multi;
			el.hidden = !ok;
		});
		document.querySelectorAll("[data-formal-links]").forEach(function (el) {
			var h = "";
			as.forEach(function (a, i) {
				if (i > 0) h += i === as.length - 1 ? " and " : ", ";
				h += '<a href="' + href("topics/" + a.f + "/", S.q) + '">' + esc(a.n) + ' threat models &amp; formal definitions</a>';
			});
			el.innerHTML = h + " page" + (as.length > 1 ? "s" : "");
		});
	}

	function renderPage(S) {
		var m = S.m;
		updateCommon(S);
		if (PAGE === "home" || PAGE === "groups") {
			var gt = document.getElementById("groups-table");
			if (gt) {
				var rows = S.gs.filter(function (g) { return g.members.length > 1 && g.recent_papers > 0; });
				var fAll = m.fields.map(function (_, i) { return i; });
				gt.tBodies[0].innerHTML = rows.map(function (g, n) {
					var mem = g.members.slice(0, 3).map(function (r) { return personHtml(S, r.ri, r.name); }).join(", ");
					if (g.members.length > 3) mem += ', <a class="more"' + (g.hasPage ? ' href="' + href("groups/" + g.slug + "/", S.q) + '"' : "") + '>+' + (g.members.length - 3) + ' more</a>';
					var tip = g.name + (g.desc ? ": " + g.desc : "");
					var h = '<tr' + (n >= 10 ? ' class="off-page"' : "") + '><td class="pin0 rank"><span class="cup"></span><span class="n">' + (n + 1) + '</span></td><td class="l pin1">' + swatch(g) + ' <a' + (g.hasPage ? ' href="' + href("groups/" + g.slug + "/", S.q) + '"' : "") + ' title="' + esc(tip) + '">' + esc(g.label) + '</a>' + (g.logo ? ' <img class="mini" src="' + BASE + g.logo + '" alt="" loading="lazy">' : "") + (g.inst ? '<br><span class="group-home">' + flagHtml(g.ic, m.cn) + (g.ic ? " " : "") + esc(g.inst) + '</span>' : "") + '</td><td class="l members" data-sort="' + g.members.length + '">' + mem + '</td>';
					fAll.forEach(function (fi) { h += numTd(g.fields[fi]); });
					h += '<td class="total good" data-sort="' + pad10(g.recent_papers, g.recent_score) + '" data-v0="' + g.recent_papers + '" data-v1="' + g.five_papers + '" data-v2="' + g.papers + '" data-s0="' + pad10(g.recent_papers, g.recent_score) + '" data-s1="' + pad10(g.five_papers, g.five_score) + '" data-s2="' + pad10(g.papers, g.score) + '">' + g.recent_papers + '</td><td class="score" data-v0="' + f2(g.recent_score) + '" data-v1="' + f2(g.five_score) + '" data-v2="' + f2(g.score) + '">' + f2(g.recent_score) + '</td><td>' + g.citations + '</td></tr>';
					return h;
				}).join("");
				window._site.initTables(gt.closest(".table-box"));
				restorePeriod("groups-table");
			}
			var awW = document.getElementById("award-groups-wrap");
			if (awW) {
				var awRows = S.gs.filter(function (g) { return g.members.length > 1 && g.awards > 0; }).sort(function (a, b) { return a.award_rank - b.award_rank; });
				awW.innerHTML = renderAwardTable(S, awRows, "award-groups", true);
				window._site.initTables(awW);
			}
			var fyEl = document.getElementById("fig-years"), ftEl = document.getElementById("fig-topics");
			if (fyEl) {
				fyEl.innerHTML = svgStacked("attack papers per year by field", S.years, S.fieldSeries(S.ps), 342) + '<figcaption>Attack papers per year across all ' + m.venues.length + ' conferences, broken down by field (includes all authors, not just listed researchers).</figcaption>';
				window._site.initCharts(fyEl);
			}
			if (ftEl) {
				var pieSvg = S.multi
					? svgPie("attack papers per area", S.selAreas.map(function (a) {
						var ai = m.areas.indexOf(a);
						return [a.k, a.n, S.ps.filter(function (p) { return m.topics[p[4]].a === ai; }).length];
					}), function (k) { return "?areas=" + k; })
					: svgPie("attack papers per primary topic", m.topics.filter(function (t) { return S.selAi[t.a]; }).map(function (t) {
						var ti = m.topics.indexOf(t);
						return [t.k, t.n, S.ps.filter(function (p) { return p[4] === ti; }).length];
					}), function (k) { return href("topics/" + k + "/", S.q); });
				ftEl.innerHTML = pieSvg + '<figcaption>All attack papers by ' + (S.multi ? "area" : "primary topic") + ', largest first (clockwise from the top).</figcaption>';
			}
		} else if (PAGE === "researchers") {
			var rt = document.getElementById("researchers-table");
			if (rt) {
				var rows = S.rs.filter(function (r) { return r.recent_papers > 0 && S.rKeep[r.slug]; }).sort(function (a, b) { return a.recent_rank - b.recent_rank; });
				var fAll = m.fields.map(function (_, i) { return i; });
				rt.tBodies[0].innerHTML = renderResearcherRows(S, rows, true, fAll, 20);
				window._site.initTables(rt.closest(".table-box"));
				restorePeriod("researchers-table");
			}
			var awW = document.getElementById("award-researchers-wrap");
			if (awW) {
				var awRows = S.rs.filter(function (r) { return r.awards > 0; }).sort(function (a, b) { return a.award_rank - b.award_rank; });
				awW.innerHTML = renderAwardTable(S, awRows, "award-researchers", false);
				window._site.initTables(awW);
			}
		} else if (PAGE === "groups-single") {
			var g = S.gs.filter(function (x) { return x.slug === KEY; })[0];
			var sm = document.getElementById("group-summary"), al = document.getElementById("award-line"), bd = document.getElementById("group-body");
			if (!g) {
				if (sm) sm.textContent = "0 listed researchers, 0 attack papers in the selected areas.";
				if (al) al.innerHTML = "";
				if (bd) bd.hidden = true;
			} else {
				if (bd) bd.hidden = false;
				if (sm) sm.textContent = g.members.length + " listed researcher" + (g.members.length !== 1 ? "s" : "") + ", " + g.papers + " attack paper" + (g.papers !== 1 ? "s" : "") + " (shared papers counted once), " + g.citations + " citations, and a score of " + f2(g.score) + ".";
				if (al) al.innerHTML = renderAwardLine(S, g, "groups", "#award-groups");
				var mt = document.getElementById("members-table");
				if (mt) {
					var mRows = g.members.slice().sort(function (a, b) { return a.member_rank - b.member_rank; });
					var fl = [];
					m.fields.forEach(function (_, fi) { if (mRows.some(function (r) { return r.fields[fi] > 0; })) fl.push(fi); });
					var th0 = '<tr><th rowspan="2" class="pin0 rank" data-nosort>#</th><th rowspan="2" class="l pin1">Researcher</th><th rowspan="2" class="l">Institution</th>' + (fl.length ? '<th colspan="' + fl.length + '" data-extra>Attack papers by field</th>' : "") + '<th colspan="2" class="period">Last year</th><th rowspan="2">Citations</th></tr>';
					var th1 = '<tr>' + fl.map(function (fi) { return '<th data-extra title="' + esc(m.fields[fi].fn) + '">' + esc(m.fields[fi].n) + '</th>'; }).join("") + '<th class="good" data-podium>Papers</th><th class="score">Score</th></tr>';
					mt.tHead.innerHTML = th0 + th1;
					mt.tBodies[0].innerHTML = renderResearcherRows(S, mRows, false, fl, 0);
					window._site.initTables(mt.closest(".table-box"));
					restorePeriod("members-table");
				}
				var minePs = g.mine.map(function (pi) { return S.ps[pi]; });
				var fgY = document.getElementById("fig-group-years"), fgP = document.getElementById("fig-group-pie");
				if (fgY) {
					fgY.innerHTML = svgStacked(g.name + ": attack papers per year by field", S.years, S.fieldSeries(minePs), 342) + '<figcaption>The group\'s attack papers per year, by CSRankings field (a paper with several members counts once).</figcaption>';
					window._site.initCharts(fgY);
				}
				if (fgP) {
					var pSvg = S.multi
						? svgPie(g.name + ": attack papers per area", S.selAreas.map(function (a) {
							var ai = m.areas.indexOf(a);
							return [a.k, a.n, minePs.filter(function (p) { return m.topics[p[4]].a === ai; }).length];
						}), function (k) { return "?areas=" + k; })
						: svgPie(g.name + ": attack papers per primary topic", m.topics.filter(function (t) { return S.selAi[t.a]; }).map(function (t) {
							var ti = m.topics.indexOf(t);
							return [t.k, t.n, minePs.filter(function (p) { return p[4] === ti; }).length];
						}), function (k) { return href("topics/" + k + "/", S.q); });
					fgP.innerHTML = pSvg + '<figcaption>The group\'s attack papers by ' + (S.multi ? "primary area" : "primary topic") + ', largest first (clockwise from the top).</figcaption>';
				}
				var gtEl = document.getElementById("group-topics");
				if (gtEl) {
					gtEl.innerHTML = m.topics.map(function (t, ti) {
						var n = g.topics[ti];
						if (!n) return "";
						return '<li><a href="' + href("topics/" + t.k + "/", S.q) + '">' + (S.multi ? esc(m.areas[t.a].n) + ": " : "") + esc(t.n) + '</a>: ' + n + '</li>';
					}).join("");
				}
				var gpEl = document.getElementById("group-papers");
				if (gpEl) {
					gpEl.innerHTML = renderPapersList(S, g.mine, null, true);
					window._site.initTables(gpEl);
				}
			}
		} else if (PAGE === "researchers-single") {
			var r = S.rs.filter(function (x) { return x.slug === KEY; })[0];
			var sm = document.getElementById("researcher-summary"), al = document.getElementById("award-line"), bd = document.getElementById("researcher-body");
			if (!r) {
				if (sm) sm.textContent = "0 attack papers in the selected areas.";
				if (al) al.innerHTML = "";
				if (bd) bd.hidden = true;
			} else {
				if (bd) bd.hidden = false;
				if (sm) sm.textContent = r.name + " has " + r.papers + " attack paper" + (r.papers !== 1 ? "s" : "") + " across the " + m.venues.length + " tracked conferences since " + S.fy + ", with an adjusted score of " + f2(r.score) + " and " + r.citations + " citations" + (r.first_author || r.last_author ? " (" + r.first_author + " as first author, " + r.last_author + " as last author)" : "") + ".";
				if (al) al.innerHTML = renderAwardLine(S, r, "researchers", "researchers/#award-researchers");
				var rv = document.getElementById("researcher-venues");
				if (rv) {
					var tds = "";
					m.fields.forEach(function (f) { f.vs.forEach(function (vi) { tds += numTd(r.venues[vi]); }); });
					rv.tBodies[0].innerHTML = "<tr>" + tds + '<td class="total">' + r.papers + "</td></tr>";
				}
				var rt = document.getElementById("researcher-topics");
				if (rt) {
					rt.innerHTML = m.topics.map(function (t, ti) {
						var n = r.topics[ti];
						if (!n) return "";
						return '<li><a href="' + href("topics/" + t.k + "/", S.q) + '">' + (S.multi ? esc(m.areas[t.a].n) + ": " : "") + esc(t.n) + '</a>: ' + n + '</li>';
					}).join("");
				}
				var rc = document.getElementById("researcher-coauthors");
				if (rc) {
					var cs = Object.keys(r.co).map(function (k) { return [parseInt(k, 10), r.co[k]]; }).sort(function (a, b) { return b[1] - a[1]; });
					rc.innerHTML = cs.length ? "<h2>Listed co-authors</h2><p>" + cs.map(function (c) { return personHtml(S, c[0], S.D.r[c[0]][1]) + " (" + c[1] + ")"; }).join(", ") + "</p>" : "";
				}
				var rp = document.getElementById("researcher-papers");
				if (rp) {
					rp.innerHTML = renderPapersList(S, r.mine, r.ri, true);
					window._site.initTables(rp);
				}
			}
		} else if (PAGE === "topics") {
			var ft = document.getElementById("fig-trends");
			if (ft) {
				var yrs = S.years.filter(function (y) { return y <= m.ly; });
				var ser;
				if (S.multi) {
					ser = S.selAreas.map(function (a) {
						var ai = m.areas.indexOf(a);
						return ["hue" + (ai + 1) + " solid", a.n, yrs.map(function (y) {
							var c = 0; S.ps.forEach(function (p) { if (p[3] === y && m.topics[p[4]].a === ai) c++; }); return c;
						}), a.k];
					});
				} else {
					var selTs = m.topics.map(function (t, ti) {
						var vs = yrs.map(function (y) {
							var c = 0; S.ps.forEach(function (p) { if (p[3] === y && (p[4] === ti || p[5].indexOf(ti) >= 0)) c++; }); return c;
						});
						return { t: t, vs: vs, tot: vs.reduce(function (a, b) { return a + b; }, 0) };
					}).filter(function (x) { return S.selAi[x.t.a]; }).sort(function (a, b) { return b.tot - a.tot; });
					ser = selTs.map(function (x) { return ["hue" + x.t.l[0] + " " + x.t.l[1], x.t.n, x.vs, x.t.k]; });
				}
				ft.innerHTML = svgLines("attack papers per year by " + (S.multi ? "area" : "topic"), yrs, ser) + '<figcaption>' + (S.multi ? "Attack papers per year in each area. Choose one area with the buttons at the top to see its topics as lines." : "Attack papers per year in each topic, counting a paper in every topic it belongs to (main topic or tag). Colour and line style together identify a topic; hover a line, its label or a table row to pick it out.") + '</figcaption>';
				window._site.initCharts(ft);
			}
			var tt = document.getElementById("topics-table");
			if (tt) {
				tt.querySelectorAll("[data-area-col]").forEach(function (el) { el.hidden = !S.multi; });
				Array.prototype.forEach.call(tt.tBodies[0].rows, function (tr) {
					var tk = tr.dataset.topic;
					var ti = m.topics.findIndex(function (t) { return t.k === tk; });
					var ak = ti >= 0 ? m.areas[m.topics[ti].a].k : "";
					tr.hidden = !S.selSet[ak];
					tr.dataset.area = S.multi ? ak : tk;
				});
			}
			if (window._site.fitTopics) window._site.fitTopics();
		} else if (PAGE === "conferences") {
			var fg = document.getElementById("field-grid");
			var vCnt = new Int32Array(m.venues.length), vYr = m.venues.map(function () { return {}; });
			S.ps.forEach(function (p) { vCnt[p[2]]++; vYr[p[2]][p[3]] = (vYr[p[2]][p[3]] || 0) + 1; });
			if (fg) {
				var cards = [];
				S.bigF.forEach(function (fi) {
					var f = m.fields[fi];
					var vs = f.vs.filter(function (vi) { return vCnt[vi] > 0; }).sort(function (a, b) { return vCnt[b] - vCnt[a]; });
					var ser = vs.map(function (vi, i) { return ["vs" + i, m.venues[vi].n, S.years.map(function (y) { return vYr[vi][y] || 0; })]; });
					var tot = vs.reduce(function (a, vi) { return a + vCnt[vi]; }, 0);
					cards.push('<figure><figcaption><strong>' + esc(f.fn) + '</strong> <span class="note">' + esc(f.n) + ' &middot; ' + tot + ' papers</span></figcaption>' + svgStacked(f.fn + ": attack papers per year", S.years, ser, 180) + '</figure>');
				});
				if (S.restF.length) {
					var ser = S.restF.map(function (fi, i) {
						var f = m.fields[fi];
						return ["vs" + i, f.n, S.years.map(function (y) {
							var c = 0; S.ps.forEach(function (p) { if (p[3] === y && m.venues[p[2]].fi === fi) c++; }); return c;
						})];
					}).filter(function (x) { return x[2].some(function (v) { return v > 0; }); });
					if (ser.length) {
						var tot = ser.reduce(function (a, s) { return a + s[2].reduce(function (x, y) { return x + y; }, 0); }, 0);
						cards.push('<figure><figcaption><strong>Other fields</strong> <span class="note">' + esc(S.restF.map(function (fi) { return m.fields[fi].n; }).join(", ")) + ' &middot; ' + tot + ' papers</span></figcaption>' + svgStacked("Other fields: attack papers per year", S.years, ser, 180) + '</figure>');
					}
				}
				fg.innerHTML = cards.join("");
				window._site.initCharts(fg);
			}
			var ct = document.getElementById("conf-table");
			if (ct) {
				var ftot = {};
				m.venues.forEach(function (v, vi) { if (vCnt[vi] > 0) ftot[v.fi] = (ftot[v.fi] || 0) + vCnt[vi]; });
				var shownV = m.venues.map(function (v, vi) { return vi; }).filter(function (vi) { return vCnt[vi] > 0; }).sort(function (a, b) {
					var va = m.venues[a], vb = m.venues[b], fa = m.fields[va.fi].k, fb = m.fields[vb.fi].k;
					return (ftot[vb.fi] - ftot[va.fi]) || (fa < fb ? -1 : fa > fb ? 1 : 0) || (vCnt[b] - vCnt[a]) || (va.k < vb.k ? -1 : 1);
				});
				ct.tHead.innerHTML = '<tr><th class="l">Field</th><th class="l">Conference</th>' + S.years.map(function (y) { return '<th data-extra>' + y + '</th>'; }).join("") + '<th class="good">Attack papers</th><th title="All main-track papers in dblp for these years">All papers</th><th title="attack papers as a share of all papers">Share</th><th class="l" title="The edition with the next paper deadline, linked to its site or call for papers">Next edition</th><th class="l">Location</th><th class="l" data-asc title="Paper deadline, anywhere on Earth (UTC&minus;12)">Deadline</th></tr>';
				ct.tBodies[0].innerHTML = shownV.map(function (vi) {
					var v = m.venues[vi], f = m.fields[v.fi], allP = 0;
					var yCells = S.years.map(function (y) {
						allP += v.ay[String(y)] || 0;
						if (v.nh.indexOf(y) >= 0) return '<td class="na" title="Not held this year"></td>';
						if (v.ms.indexOf(y) >= 0) return '<td class="na">&ndash;</td>';
						return numTd(vYr[vi][y] || 0);
					}).join("");
					var sh = (100 * vCnt[vi] / Math.max(allP, 1)).toFixed(1);
					return '<tr data-k="' + (CS[v.k] || v.k) + '" data-v="' + v.k + '"><td class="l">' + esc(f.n) + '</td><td class="l"><a href="' + href("conferences/" + v.k + "/", S.q) + '" title="' + esc(v.fn) + '">' + esc(v.n) + '</a></td>' + yCells + '<td class="total good">' + vCnt[vi] + '</td><td>' + allP + '</td><td>' + sh + '%</td><td class="l"></td><td class="l"></td><td class="l note">loading&hellip;</td></tr>';
				}).join("");
				window._site.initTables(ct.closest(".scroll").parentElement);
				if (window._site.refillDeadlines) window._site.refillDeadlines();
			}
		} else if (PAGE === "conferences-single") {
			var vi = m.venues.findIndex(function (v) { return v.k === KEY; });
			if (vi >= 0) {
				var v = m.venues[vi], f = m.fields[v.fi];
				var idxs = [], yCnt = {};
				S.ps.forEach(function (p, pi) { if (p[2] === vi) { idxs.push(pi); yCnt[p[3]] = (yCnt[p[3]] || 0) + 1; } });
				var allP = S.years.reduce(function (a, y) { return a + (v.ay[String(y)] || 0); }, 0);
				var sh = (100 * idxs.length / Math.max(allP, 1)).toFixed(1);
				var sm = document.getElementById("conf-summary");
				if (sm) {
					var what = "adversarial attacks on " + join(S.selAreas.map(function (a) { return a.w.replace(/^adversarial attacks on /, ""); }));
					sm.innerHTML = esc(v.fn) + ' (' + esc(f.n) + '). Since ' + S.fy + ', ' + idxs.length + ' out of ' + allP + ' main-track papers in dblp (' + sh + '%) are about <span data-v="what">' + esc(what) + '</span>.';
				}
				var cy = document.getElementById("conf-years");
				if (cy) {
					cy.tHead.innerHTML = '<tr><th class="l"></th>' + S.years.map(function (y) { return "<th>" + y + "</th>"; }).join("") + "</tr>";
					var r1 = S.years.map(function (y) { return v.nh.indexOf(y) >= 0 ? '<td class="na"></td>' : v.ms.indexOf(y) >= 0 ? '<td class="na">&ndash;</td>' : numTd(yCnt[y] || 0); }).join("");
					var r2 = S.years.map(function (y) { return v.nh.indexOf(y) >= 0 ? '<td class="na"></td>' : v.ms.indexOf(y) >= 0 ? '<td class="na">&ndash;</td>' : numTd(v.ay[String(y)] || 0); }).join("");
					cy.tBodies[0].innerHTML = '<tr><td class="l">Attack papers</td>' + r1 + '</tr><tr><td class="l">All papers</td>' + r2 + '</tr>';
				}
				var cl = document.getElementById("conf-leaders");
				if (cl) {
					var ranked = S.rs.filter(function (r) { return r.venues[vi] >= 2; }).sort(function (a, b) {
						return (b.venues[vi] - a.venues[vi]) || (b.score - a.score) || (a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
					});
					var cut = ranked.length >= 10 ? ranked[9].venues[vi] : 0;
					var lead = ranked.filter(function (r, k) { return k < 10 || (r.venues[vi] === cut && cut > 2); });
					cl.innerHTML = lead.length ? "<h2>Leading researchers</h2><ol>" + lead.map(function (r) { return "<li>" + personHtml(S, r.ri, r.name) + ": " + r.venues[vi] + "</li>"; }).join("") + "</ol>" : "";
				}
				var cp = document.getElementById("conf-papers");
				if (cp) cp.innerHTML = renderPapersList(S, idxs, null, false);
			}
		} else if (PAGE === "digest" || PAGE === "digest-single") {
			var ni = m.venues.findIndex(function (v) { return v.k === "neurips"; });
			var nps = [];
			S.ps.forEach(function (p, pi) { if (p[2] === ni && p[3] === 2026) nps.push(pi); });
			var awN = nps.filter(function (pi) { return S.ps[pi][11] > 0; }).length;
			var ac = {};
			nps.forEach(function (pi) { var a = m.areas[m.topics[S.ps[pi][4]].a].k; ac[a] = (ac[a] || 0) + 1; });
			var parts = S.selAreas.filter(function (a) { return ac[a.k]; }).map(function (a) { return ac[a.k] + " " + a.n; });
			var intro = parts.length ? "NeurIPS 2026: " + parts.join(", ") + "." + (awN ? " Includes " + awN + " oral/spotlight paper" + (awN !== 1 ? "s" : "") + "." : "") : "No NeurIPS 2026 papers in the selected areas.";
			if (PAGE === "digest") {
				var vc = document.getElementById("digest-vcount"), di = document.getElementById("digest-intro"), dl = document.getElementById("digest-link");
				if (vc) vc.textContent = String(nps.length);
				if (di) di.textContent = intro;
				if (dl) dl.innerHTML = "See the " + nps.length + " paper" + (nps.length !== 1 ? "s" : "") + " &rarr;";
			} else {
				var db = document.getElementById("digest-body");
				if (db) {
					var ctots = { Sydney: 5303, Atlanta: 1523, Paris: 1067 };
					var byC = {};
					nps.forEach(function (pi) {
						var p = S.ps[pi], w = (p[15] && p[15][0]) || {};
						var c = w.city || "Other";
						if (!byC[c]) byC[c] = { city: c, flag: w.flag || "", total: ctots[c] || 0, items: [] };
						byC[c].items.push([w.at || "~", p[6].toLowerCase(), pi]);
					});
					var cities = Object.keys(byC).map(function (k) {
						var g = byC[k];
						g.items.sort(function (a, b) { return (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0) || (a[1] < b[1] ? -1 : a[1] > b[1] ? 1 : 0); });
						return g;
					}).sort(function (a, b) { return (b.items.length - a.items.length) || (a.city < b.city ? -1 : 1); });
					var h = '<p class="digest-intro" id="digest-intro">' + esc(intro) + '</p>';
					h += '<p id="digest-summary">' + nps.length + ' attack paper' + (nps.length !== 1 ? "s" : "") + ' in December 2026, at <a href="' + href("conferences/neurips/", S.q) + '">NeurIPS 2026</a>.</p>';
					h += '<p class="table-tools"><span class="graph-view aw-view" role="group" aria-label="Papers shown" data-for="digest-lists"><button type="button" data-a="0" aria-pressed="true">All papers (' + nps.length + ')</button><button type="button" data-a="1" aria-pressed="false" title="Papers the conference chose for an oral, a spotlight or a highlight">Oral, spotlight or highlight 🎉 (' + awN + ')</button></span></p><div id="digest-lists">';
					cities.forEach(function (c) {
						var cn = c.total ? c.items.length + " / " + c.total.toLocaleString("en-US") + " NeurIPS 2026 papers are attack papers, by poster session" : c.items.length + " paper" + (c.items.length !== 1 ? "s" : "") + ", by poster session";
						h += '<section class="digest-city" data-city="' + esc(c.city) + '"><h2 class="digest-venue">' + (c.flag ? flagHtml(c.flag, m.cn) + " " : "") + esc(c.city) + (c.flag ? ", " + esc(m.cn[c.flag] || c.flag) : "") + ' <span class="note">' + cn + '</span></h2><ul class="papers digest">';
						c.items.forEach(function (it) {
							var p = S.ps[it[2]], v = m.venues[p[2]], tp = m.topics[p[4]], pr = PR[p[11]];
							h += '<li id="' + esc(p[0]) + '"' + (pr ? " data-aw" : "") + '><a class="tag-link" href="' + href("conferences/" + v.k + "/", S.q) + '"><span class="tag accepted">' + esc(v.n) + ' ' + p[3] + '</span></a>';
							if (pr) h += ' <span class="tag other">' + pr + '</span> 🎉';
							h += ' <a class="tag-link" href="' + href("topics/" + tp.k + "/", S.q) + '"><span class="tag other">' + esc(tp.n) + '</span></a>';
							p[5].forEach(function (ti) { var tg = m.topics[ti]; h += '<a class="tag-link" href="' + href("topics/" + tg.k + "/", S.q) + '"><span class="tag own">' + esc(tg.n) + '</span></a>'; });
							h += ' <a href="' + esc(p[7]) + '">' + titleHtml(p[6]) + '</a>';
							if (p[10]) h += ' <span class="unofficial" title="Accepted according to an author\'s page; not yet in the conference\'s published list or dblp">unofficial</span>';
							if (p[9]) h += ' <span class="note">(<a href="https://arxiv.org/abs/' + esc(p[9]) + '">arXiv</a>)</span>';
							if (p[8] != null) h += ' <span class="note cites">&middot; ' + p[8] + ' citation' + (p[8] !== 1 ? "s" : "") + '</span>';
							h += '<br><span class="authors">';
							p[14].forEach(function (a, k) {
								if (k) h += ", ";
								if (typeof a === "number") { var nm = S.D.r[a][1]; h += S.rMap[a] ? personHtml(S, a, nm) : esc(nm); }
								else h += esc(a);
							});
							h += '</span>';
							if (p[15]) {
								h += '<p class="digest-where">';
								p[15].forEach(function (w) {
									h += '<span>' + (w.flag ? flagHtml(w.flag, m.cn) + " " : "") + '<b>' + esc(w.city) + '</b> &middot; ' + esc(w.kind) + (w.pos ? " " + esc(w.pos) : "") + (w.room ? ", " + esc(w.room) : "") + ' &middot; ' + esc(w.when) + ' (' + esc(w.zone) + ')</span>';
								});
								h += '</p>';
							}
							h += '</li>';
						});
						h += '</ul></section>';
					});
					h += '</div><nav class="digest-nav"><a href="' + href("digest/", S.q) + '">&larr; All of 2026</a></nav>';
					db.innerHTML = h;
					window._site.initTables(db);
				}
			}
		} else if (PAGE === "graph") {
			var root = document.getElementById("graph-root");
			if (root) {
				function layoutGroupLcc(filt, pKey) {
					var gBy = {}, adj = {}, wt = {};
					S.gs.forEach(function (g) { if (g[pKey] > 0) gBy[g.gi] = g; });
					S.ps.forEach(function (p, pi) {
						if (!filt(p)) return;
						var s = {}, arr = [];
						S.pSlugs[pi].forEach(function (ri) {
							var gi = S.rMap[ri].gi;
							if (gBy[gi] && !s[gi]) { s[gi] = 1; arr.push(gi); }
						});
						arr.sort(function (a, b) { return a - b; });
						for (var i = 0; i < arr.length; i++) for (var j = i + 1; j < arr.length; j++) {
							var a = arr[i], b = arr[j], k = a + ":" + b;
							wt[k] = (wt[k] || 0) + 1;
							(adj[a] = adj[a] || []).push(b);
							(adj[b] = adj[b] || []).push(a);
						}
					});
					var vis = {}, best = [];
					Object.keys(adj).forEach(function (k0) {
						var k = parseInt(k0, 10);
						if (vis[k]) return;
						var q = [k], comp = [];
						vis[k] = 1;
						while (q.length) {
							var u = q.shift();
							comp.push(u);
							adj[u].forEach(function (v) { if (!vis[v]) { vis[v] = 1; q.push(v); } });
						}
						comp.sort(function (a, b) { return a - b; });
						if (comp.length > best.length) best = comp;
					});
					if (!best.length) return { w: 1200, h: 240, nodes: [], edges: [], legend: [] };
					var lSet = {}; best.forEach(function (x) { lSet[x] = 1; });
					var edges = [];
					Object.keys(wt).forEach(function (k) {
						var ps0 = k.split(":"), a = parseInt(ps0[0], 10), b = parseInt(ps0[1], 10);
						if (lSet[a] && lSet[b]) edges.push([a, b, wt[k]]);
					});
					var deg = {};
					best.forEach(function (x) { deg[x] = 0; });
					edges.forEach(function (e) { deg[e[0]]++; deg[e[1]]++; });
					var n = best.length, pos = {}, sz = {};
					best.forEach(function (gi, i) {
						var ang = 2 * Math.PI * i / n, rad = 110 * Math.sqrt(n) * 0.5;
						pos[gi] = [rad * Math.cos(ang), rad * Math.sin(ang)];
						var r = Math.round((7 + 2.2 * Math.sqrt(Math.max(gBy[gi][pKey], 1))) * 10) / 10;
						sz[gi] = [r + 2, r + 8 + 7.2 * gBy[gi].label.length, r];
					});
					var kL = 120, iters = Math.min(140, Math.max(50, Math.floor(18000 / Math.max(n, 1))));
					for (var it = 0; it < iters; it++) {
						var fx = {}, fy = {};
						best.forEach(function (u) { fx[u] = 0; fy[u] = 0; });
						for (var i = 0; i < n; i++) for (var j = i + 1; j < n; j++) {
							var u = best[i], v = best[j], dx = pos[u][0] - pos[v][0], dy = pos[u][1] - pos[v][1];
							var d2 = dx * dx + dy * dy + 1, d = Math.sqrt(d2), f = (kL * kL) / d2;
							fx[u] += dx / d * f; fy[u] += dy / d * f; fx[v] -= dx / d * f; fy[v] -= dy / d * f;
						}
						edges.forEach(function (e) {
							var u = e[0], v = e[1], dx = pos[u][0] - pos[v][0], dy = pos[u][1] - pos[v][1];
							var d = Math.sqrt(dx * dx + dy * dy) || 1, f = (d * d) / kL * Math.sqrt(e[2]) * 0.25;
							fx[u] -= dx / d * f; fy[u] -= dy / d * f; fx[v] += dx / d * f; fy[v] += dy / d * f;
						});
						var temp = kL * (1 - it / iters);
						best.forEach(function (u) {
							var d = Math.sqrt(fx[u] * fx[u] + fy[u] * fy[u]) || 1, mv = Math.min(d, temp);
							pos[u][0] += fx[u] / d * mv; pos[u][1] += fy[u] / d * mv;
						});
					}
					for (var r0 = 0; r0 < 120; r0++) {
						var moved = false;
						var ord = best.slice().sort(function (a, b) { return (pos[a][0] - sz[a][0]) - (pos[b][0] - sz[b][0]); });
						for (var i = 0; i < ord.length; i++) for (var j = i + 1; j < ord.length; j++) {
							var a = ord[i], b = ord[j];
							var ax0 = pos[a][0] - sz[a][0], ax1 = pos[a][0] + sz[a][1], bx0 = pos[b][0] - sz[b][0], bx1 = pos[b][0] + sz[b][1];
							if (bx0 > ax1 + 6) break;
							var ox = Math.min(ax1, bx1) - Math.max(ax0, bx0) + 6;
							var oy = Math.min(pos[a][1] + 11, pos[b][1] + 11) - Math.max(pos[a][1] - 11, pos[b][1] - 11) + 6;
							if (ox <= 0 || oy <= 0) continue;
							moved = true;
							if (oy < ox) { var dy = oy / 2 * (pos[a][1] >= pos[b][1] ? 1 : -1); pos[a][1] += dy; pos[b][1] -= dy; }
							else { var dx = ox / 2 * (pos[a][0] >= pos[b][0] ? 1 : -1); pos[a][0] += dx; pos[b][0] -= dx; }
						}
						if (!moved) break;
					}
					var minX = Infinity, minY = Infinity;
					best.forEach(function (u) { minX = Math.min(minX, pos[u][0] - sz[u][0]); minY = Math.min(minY, pos[u][1] - 11); });
					var maxX = 0, maxY = 0;
					best.forEach(function (u) {
						pos[u][0] = pos[u][0] - minX + 30; pos[u][1] = pos[u][1] - minY + 42;
						maxX = Math.max(maxX, pos[u][0] + sz[u][1] + 30); maxY = Math.max(maxY, pos[u][1] + 42);
					});
					var nodes = best.map(function (u) {
						var gr = gBy[u], x = pos[u][0], y = pos[u][1], r = sz[u][2];
						return { id: gr.slug, name: gr.label, x: x, y: y, r: r, hue: gr.hue, shape: gr.shape, filled: gr.filled, color: gr.color, papers: gr[pKey], degree: deg[u], hasPage: gr.hasPage, gr: gr };
					});
					var drawn = {}; nodes.forEach(function (nd) { drawn[nd.color] = 1; });
					var leg = S.gs.filter(function (g) { return g.color !== "other" && drawn[g.color]; });
					if (drawn.other) leg.push({ color: "other", hue: 0, shape: "circle", filled: false, label: "", slug: "", logo: "", cc: "" });
					return { w: Math.max(1200, Math.round(maxX)), h: Math.max(300, Math.round(maxY)), nodes: nodes, edges: edges.map(function (e) {
						return { a: gBy[e[0]].slug, b: gBy[e[1]].slug, an: gBy[e[0]].label, bn: gBy[e[1]].label, w: e[2], x1: pos[e[0]][0], y1: pos[e[0]][1], x2: pos[e[1]][0], y2: pos[e[1]][1] };
					}), legend: leg };
				}
				function renderNetSvg(G, view, hide) {
					var h = '<figure class="graph" data-view="' + view + '"' + (hide ? " hidden" : "") + '><svg class="net" viewBox="0 0 ' + G.w + ' ' + G.h + '" role="img" aria-label="Collaboration, ' + view + '">';
					G.edges.forEach(function (e) {
						var sw = f1(1.2 + 1.3 * Math.sqrt(e.w));
						h += '<line class="edge" data-a="' + esc(e.a) + '" data-b="' + esc(e.b) + '" x1="' + f1(e.x1) + '" y1="' + f1(e.y1) + '" x2="' + f1(e.x2) + '" y2="' + f1(e.y2) + '" stroke-width="' + sw + '"><title>' + esc(e.an + " – " + e.bn + ": " + e.w + " shared paper" + (e.w !== 1 ? "s" : "")) + '</title></line>';
					});
					G.edges.forEach(function (e) {
						if (e.w >= 2) h += '<text class="ew" data-a="' + esc(e.a) + '" data-b="' + esc(e.b) + '" x="' + f1((e.x1 + e.x2) / 2) + '" y="' + f1((e.y1 + e.y2) / 2 + 4) + '" text-anchor="middle">' + e.w + '</text>';
					});
					G.nodes.forEach(function (nd) {
						var sh = nd.shape === "square" ? '<rect class="shape" x="' + f1(nd.x - 0.89 * nd.r) + '" y="' + f1(nd.y - 0.89 * nd.r) + '" width="' + f1(1.78 * nd.r) + '" height="' + f1(1.78 * nd.r) + '"/>'
							: nd.shape === "diamond" ? '<polygon class="shape" points="' + f1(nd.x) + ',' + f1(nd.y - 1.25 * nd.r) + ' ' + f1(nd.x + 1.25 * nd.r) + ',' + f1(nd.y) + ' ' + f1(nd.x) + ',' + f1(nd.y + 1.25 * nd.r) + ' ' + f1(nd.x - 1.25 * nd.r) + ',' + f1(nd.y) + '"/>'
							: nd.shape === "triangle" ? '<polygon class="shape" points="' + f1(nd.x) + ',' + f1(nd.y - 1.56 * nd.r) + ' ' + f1(nd.x + 1.351 * nd.r) + ',' + f1(nd.y + 0.78 * nd.r) + ' ' + f1(nd.x - 1.351 * nd.r) + ',' + f1(nd.y + 0.78 * nd.r) + '"/>'
							: '<circle class="shape" cx="' + f1(nd.x) + '" cy="' + f1(nd.y) + '" r="' + nd.r + '"/>';
						h += '<a' + (nd.hasPage ? ' href="' + href("groups/" + nd.id + "/", S.q) + '"' : "") + ' class="node hue' + nd.hue + (nd.filled ? "" : " hollow") + '" data-id="' + esc(nd.id) + '" data-name="' + esc(nd.name) + '" data-group="' + esc(nd.id) + '" data-papers="' + nd.papers + '" data-degree="' + nd.degree + '" data-color="' + esc(nd.color) + '">' + sh + '<text class="deg" x="' + f1(nd.x) + '" y="' + f1(nd.y + 4) + '" text-anchor="middle">' + nd.degree + '</text><text x="' + f1(nd.x + nd.r + 4) + '" y="' + f1(nd.y + 4) + '">' + esc(nd.name) + '</text></a>';
					});
					return h + '</svg></figure>';
				}
				function renderLeg(leg) {
					return leg.map(function (g) {
						return '<li data-color="' + esc(g.color) + '" data-group="' + esc(g.slug) + '">' + swatch(g) + (g.logo ? '<img class="legend-logo" src="' + BASE + g.logo + '" alt="" loading="lazy">' : "") + (g.cc ? flagHtml(g.cc, m.cn) : "") + (g.label === "" ? "Other groups" : '<a' + (g.hasPage ? ' href="' + href("groups/" + g.slug + "/", S.q) + '"' : "") + '>' + esc(g.label) + '</a>') + '</li>';
					}).join("") + '<li class="edge-key"><span class="line-key"></span>Shared attack papers</li><li class="size-key">' + swatch({ hue: 0, shape: "circle", filled: true }) + 'Group of ' + m.lm + '+ researchers</li><li class="size-key">' + swatch({ hue: 0, shape: "circle", filled: false }) + 'Group of 1&ndash;' + (m.lm - 1) + ' researchers</li>';
				}
				var curV = (root.querySelector('.graph-view button[aria-pressed="true"]') || { dataset: { view: "recent" } }).dataset.view;
				var grR = layoutGroupLcc(function (p) { return p[12] === 1; }, "recent_papers");
				var grF = layoutGroupLcc(function (p) { return p[13] === 1; }, "five_papers");
				var grA = layoutGroupLcc(function () { return true; }, "papers");
				var info = {};
				S.gs.forEach(function (g) { info[g.slug] = { name: g.name, description: g.desc, tools: [], researchers: g.members.length, papers: g.papers, logo: g.logo, country: g.cc, country_name: m.cn[g.cc] || g.cc }; });
				var infoEl = document.getElementById("group-info");
				if (infoEl) infoEl.textContent = JSON.stringify(info);
				var vMap = { recent: grR, five: grF, all: grA };
				["recent", "five", "all"].forEach(function (vk) {
					var ul = root.querySelector('.graph-legend[data-view="' + vk + '"]');
					if (ul) { ul.innerHTML = renderLeg(vMap[vk].legend); ul.hidden = vk !== curV; }
					var btn = root.querySelector('.graph-view button[data-view="' + vk + '"]');
					if (btn) btn.textContent = (vk === "recent" ? "Last year" : vk === "five" ? "Last 5 years" : "All years") + " (" + vMap[vk].nodes.length + " groups)";
				});
				var dl = document.getElementById("graph-names");
				if (dl) dl.innerHTML = grA.nodes.slice().sort(function (a, b) { return a.name < b.name ? -1 : 1; }).map(function (nd) { return '<option value="' + esc(nd.name) + '">'; }).join("");
				var figs = document.getElementById("graph-figs");
				if (figs) figs.innerHTML = renderNetSvg(grR, "recent", curV !== "recent") + renderNetSvg(grF, "five", curV !== "five") + renderNetSvg(grA, "all", curV !== "all");
				if (window._site.initGraph) window._site.initGraph();
			}
		} else if (PAGE === "papers") {
			var pt = document.getElementById("papers-table");
			if (pt) {
				var awN = S.ps.filter(function (p) { return p[11] > 0; }).length;
				var awV = document.querySelector('.aw-view[data-for="papers-table"]');
				if (awV) {
					var bs = awV.querySelectorAll("button");
					if (bs[0]) bs[0].textContent = "All papers (" + S.ps.length + ")";
					if (bs[1]) bs[1].textContent = "Oral, spotlight or highlight 🎉 (" + awN + ")";
				}
				var awOn = awV && awV.querySelector('button[data-a="1"][aria-pressed="true"]');
				pt.tBodies[0].innerHTML = S.ps.map(function (p, k) {
					var v = m.venues[p[2]], tp = m.topics[p[4]], pr = PR[p[11]];
					var rs = [];
					p[14].forEach(function (a) {
						if (typeof a === "number" && S.rMap[a]) rs.push(personHtml(S, a, S.D.r[a][1], whoTip(S, S.rMap[a])));
					});
					var cls = (k >= 15 ? "off-page" : "") + (awOn && !pr ? " flt" : "");
					return '<tr id="' + esc(p[0]) + '" data-area="' + m.areas[tp.a].k + '"' + (cls ? ' class="' + cls.trim() + '"' : "") + (pr ? " data-aw" : "") + '><td class="l" data-sort="' + p[1].replace("-", ".") + '">' + fmtDate(p[1]) + '</td><td class="l venue-year"><a href="' + href("conferences/" + v.k + "/", S.q) + '">' + esc(v.n) + '</a>&rsquo;' + String(p[3] % 100).padStart(2, "0") + (pr ? ' <span class="tag other">' + pr + '</span> 🎉' : "") + '</td><td class="l"><a href="' + href("topics/" + tp.k + "/", S.q) + '">' + esc(tp.n) + '</a></td><td class="l">' + (rs.length ? rs.join(", ") : '<span class="na">&ndash;</span>') + '</td><td class="l wrap-cell"><a href="' + esc(p[7]) + '">' + titleHtml(p[6]) + '</a>' + (p[10] ? ' <span class="unofficial" title="Accepted according to an author\'s page; not yet in the conference\'s published list or dblp">unofficial</span>' : "") + (p[9] ? ' <span class="note">(<a href="https://arxiv.org/abs/' + esc(p[9]) + '">arXiv</a>)</span>' : "") + '</td>' + citesTd(p[8]) + '</tr>';
				}).join("");
				window._site.initTables(pt.closest(".table-box"));
			}
		}
		if (window._site.measure) window._site.measure();
	}

	function syncLinks(q) {
		var orig = location.origin;
		document.querySelectorAll("a[href]").forEach(function (a) {
			var raw = a.getAttribute("href");
			if (!raw || raw[0] === "#" || raw.indexOf("?areas=") === 0 || /^mailto:|^javascript:/i.test(raw)) return;
			try {
				var u = new URL(a.href);
				if (u.origin !== orig || u.pathname.indexOf(BASE) !== 0) return;
				if (q) u.searchParams.set("areas", q); else u.searchParams.delete("areas");
				a.href = u.pathname + u.search + u.hash;
			} catch (e) {}
		});
	}

	function syncChips(sel) {
		var set = {};
		sel.forEach(function (k) { set[k] = 1; });
		chips.forEach(function (c) {
			var on = !!set[c.dataset.area];
			c.setAttribute("aria-pressed", String(on));
			if (on && sel.length === 1) {
				c.setAttribute("aria-disabled", "true");
				c.title = "At least one area stays on";
			} else {
				c.removeAttribute("aria-disabled");
				c.title = (on ? "Hide " : "Show ") + c.textContent + " attacks";
			}
		});
	}

	function loadData() {
		if (!dataP) dataP = fetch(body.dataset.json).then(function (r) { return r.json(); });
		return dataP;
	}

	function setAreas(sel, pushUrl) {
		var clean = ALL.filter(function (k) { return sel.indexOf(k) >= 0; });
		if (!clean.length) clean = ALL.slice();
		if (PAGE === "topics-single") {
			var ta = document.querySelector("[data-topic-area]");
			if (ta && clean.indexOf(ta.dataset.topicArea) < 0) {
				location.href = href("topics/", clean.length === ALL.length ? "" : clean.join("-"));
				return;
			}
		}
		curSel = clean;
		var q = clean.length === ALL.length ? "" : clean.join("-");
		syncChips(clean);
		if (pushUrl) {
			var u = new URL(location.href);
			if (q) u.searchParams.set("areas", q); else u.searchParams.delete("areas");
			history.replaceState(null, "", u.pathname + u.search + u.hash);
		}
		loadData().then(function (D) {
			var S = compute(D, curSel);
			renderPage(S);
			syncLinks(q);
		});
	}

	chips.forEach(function (c) {
		c.addEventListener("click", function () {
			if (c.getAttribute("aria-disabled") === "true") return;
			var k = c.dataset.area;
			var next = curSel.indexOf(k) >= 0 ? curSel.filter(function (x) { return x !== k; }) : curSel.concat([k]);
			if (!next.length) return;
			setAreas(next, true);
		});
	});

	document.addEventListener("click", function (e) {
		var a = e.target && e.target.closest ? e.target.closest("a.pie-item") : null;
		if (!a) return;
		var raw = a.getAttribute("href") || "";
		var m = raw.match(/^\?areas=([a-z0-9-]+)$/);
		if (m) {
			e.preventDefault();
			setAreas(m[1].split("-"), true);
		}
	});

	var initQ = new URLSearchParams(location.search).get("areas");
	if (initQ) {
		var initSel = ALL.filter(function (k) { return initQ.split("-").indexOf(k) >= 0; });
		if (initSel.length && initSel.length < ALL.length) setAreas(initSel, false);
	}
})();
