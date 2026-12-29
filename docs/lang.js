"use strict";
let portuguese = false;
document.getElementById("lang").addEventListener("click", event => {
  portuguese = !portuguese;
  document.documentElement.lang = portuguese ? "pt-BR" : "en";
  event.target.textContent = portuguese ? "English" : "Português";
  for (const el of document.querySelectorAll("[data-pt]")) {
    el.dataset.en ??= el.textContent;
    el.textContent = portuguese ? el.dataset.pt : el.dataset.en;
  }
  for (const el of document.querySelectorAll("[data-pt-hint]")) {
    el.dataset.enHint ??= el.placeholder;
    el.placeholder = portuguese ? el.dataset.ptHint : el.dataset.enHint;
  }
  document.dispatchEvent(new Event("language"));
});
