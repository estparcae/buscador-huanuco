// Portado de plataforma/glosario.html: se ejecuta cuando el contenido ya está en el DOM.
import { escuchar } from "../../oyentes";
export function iniciar() {
  const __ctrl = new AbortController(), __doc = escuchar(document, __ctrl.signal), __win = escuchar(window, __ctrl.signal);

(function () {
  const input = document.getElementById("q"), count = document.getElementById("qcount"), empty = document.getElementById("empty");
  const terms = [...document.querySelectorAll(".term")];
  const secs = [...document.querySelectorAll(".gsec")];
  const norm = s => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase();
  terms.forEach(t => { t.dataset.txt = norm(t.textContent); });
  function run() {
    const q = norm(input.value.trim());
    let n = 0;
    terms.forEach(t => { const ok = !q || t.dataset.txt.includes(q); t.hidden = !ok; if (ok) n++; });
    secs.forEach(s => { s.hidden = !!q && !s.querySelector(".term:not([hidden])"); });
    count.textContent = q ? n + (n === 1 ? " término" : " términos") : terms.length + " términos";
    empty.hidden = n > 0;
  }
  input.addEventListener("input", run);
  run();
})();


  return () => { __ctrl.abort(); };
}
