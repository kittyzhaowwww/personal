// Footer year
document.getElementById('year').textContent = new Date().getFullYear();

// Underline the current page in the menu
const here = location.pathname.split('/').pop() || 'index.html';
document.querySelectorAll('.nav-links a').forEach(a => {
  const href = a.getAttribute('href');
  if (href === here || (href === 'projects.html' && here.startsWith('project-'))) a.classList.add('active');
});

// Phone menu open/close
const links = document.querySelector('.nav-links');
document.querySelector('.menu-btn').addEventListener('click', () => links.classList.toggle('open'));
links.querySelectorAll('a').forEach(a => a.addEventListener('click', () => links.classList.remove('open')));

// Email links: the address is stored reversed and encoded so spam bots can't read it
document.querySelectorAll('[data-m]').forEach(el => {
  const addr = atob(el.dataset.m).split('').reverse().join('');
  const q = el.dataset.q ? '?' + el.dataset.q.replace(/&amp;/g, '&') : '';
  el.href = 'mailto:' + addr + q;
  if (el.classList.contains('em-text')) el.textContent = addr;
});

// Portrait: tap (or Enter/Space) toggles game mode
const swap = document.querySelector('.portrait.swap');
if (swap) swap.addEventListener('click', () => {
  const on = swap.classList.toggle('on');
  swap.setAttribute('aria-pressed', on);
});
