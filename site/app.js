'use strict';
document.documentElement.classList.add('js');
const root = document.documentElement;
const theme = document.querySelector('#theme');
const storedTheme = (() => { try { return localStorage.getItem('ck-portal-theme'); } catch { return null; } })();
const darkPreference = window.matchMedia('(prefers-color-scheme: dark)');
function applyTheme(value) {
  root.dataset.theme = value;
  theme.textContent = value === 'dark' ? '☀' : '☾';
  theme.setAttribute('aria-label', value === 'dark' ? 'Use light theme' : 'Use dark theme');
  theme.setAttribute('aria-pressed', String(value === 'dark'));
}
applyTheme(storedTheme === 'dark' || storedTheme === 'light' ? storedTheme : darkPreference.matches ? 'dark' : 'light');
theme.addEventListener('click', () => {
  const value = root.dataset.theme === 'dark' ? 'light' : 'dark';
  applyTheme(value);
  try { localStorage.setItem('ck-portal-theme', value); } catch {}
});
const search = document.querySelector('#search');
const cards = [...document.querySelectorAll('.project')];
const filters = [...document.querySelectorAll('[data-filter]')];
const count = document.querySelector('#result-count');
const empty = document.querySelector('#empty');
let active = 'all';
function render() {
  const query = search.value.toLowerCase().trim();
  let n = 0;
  cards.forEach(card => {
    const match = (active === 'all' || (active === 'hacs' ? card.dataset.hacs === 'true' : card.dataset.group === active)) &&
      query.split(/\s+/).every(word => card.dataset.search.includes(word));
    card.hidden = !match;
    if (match) n++;
  });
  count.textContent = `${n} of ${cards.length} projects`;
  empty.hidden = n !== 0;
}
function choose(filter) {
  active = filter;
  filters.forEach(btn => btn.setAttribute('aria-pressed', String(btn.dataset.filter === active)));
  render();
}
filters.forEach(btn => btn.addEventListener('click', () => choose(btn.dataset.filter)));
search.addEventListener('input', render);
document.querySelector('#clear-filters').addEventListener('click', () => {search.value = ''; choose('all'); search.focus();});
render();
