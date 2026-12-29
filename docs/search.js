"use strict";
// Reads the public Alexandria catalog. Third-party text is only ever set with textContent.
const CATALOG = "https://gazzire.github.io/Alexandria-Biblioteca/index.html";
const RISK = {VERDE: ["Green", "Verde"], AMARELO: ["Yellow", "Amarelo"], VERMELHO: ["Red", "Vermelho"]};
const box = document.getElementById("query"), status_ = document.getElementById("status"), list = document.getElementById("results");
let items = null, loading = null;

function load() {
  loading ??= fetch(CATALOG)
    .then(r => r.ok ? r.text() : Promise.reject(r.status))
    .then(page => {
      const start = page.indexOf("const D=") + 8;
      items = JSON.parse(page.slice(start, page.indexOf("\n", start)).trim().replace(/;$/, ""));
    })
    .catch(error => { loading = null; throw error; });
  return loading;
}

function add(parent, tag, text) {
  const el = parent.appendChild(document.createElement(tag));
  el.textContent = text;
  return el;
}

async function search() {
  const words = box.value.toLowerCase().split(/\s+/).filter(Boolean);
  const pt = document.documentElement.lang === "pt-BR";
  list.replaceChildren();
  status_.textContent = "";
  if (!words.length) return;
  if (!items) {
    status_.textContent = pt ? "Carregando..." : "Loading...";
    try { await load(); } catch { status_.textContent = pt ? "Não consegui abrir o catálogo." : "Could not open the catalog."; return; }
    return search();
  }
  const found = items.filter(i => words.every(w => `${i.n} ${i.d} ${i.de} ${i.t}`.toLowerCase().includes(w)))
    .sort((a, b) => !!b.o - !!a.o || b.e - a.e);
  status_.textContent = pt ? `${found.length} encontrado(s)` : `${found.length} found`;
  for (const item of found.slice(0, 20)) {
    const card = add(list, "div", "");
    card.className = "item";
    const link = add(card, "a", item.n);
    if (/^https:\/\//.test(item.l)) link.href = item.l;
    add(card, "small", `${item.c} | ${item.t} | ${pt ? "Risco" : "Risk"}: ${RISK[item.v]?.[+pt] ?? (pt ? "não examinado" : "not examined")}`);
    add(card, "div", pt ? item.d : item.de);
  }
}

box.addEventListener("input", search);
document.addEventListener("language", search);
