'use strict';
const input = document.getElementById('query');
const articles = [...document.querySelectorAll('main article')];
const links = [...document.querySelectorAll('#chapters li')];
function filter() {
  const words = input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  let count = 0;
  articles.forEach((article, i) => {
    const haystack = article.textContent.toLowerCase();
    const match = words.every(word => haystack.includes(word));
    article.hidden = !match;
    links[i].hidden = !match;
    if (match) count++;
  });
  document.getElementById('results').textContent = words.length ? count + ' matching chapters' : '';
}
input.addEventListener('input', filter);
window.addEventListener('hashchange', () => {
  const target = document.getElementById(location.hash.slice(1));
  if (target && target.closest('article')?.hidden) { input.value = ''; filter(); target.scrollIntoView(); }
});
