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

// Game mode: dark "gamer room" theme for the whole site, remembered between pages
const root = document.documentElement;
const swap = document.querySelector('.portrait.swap');
const modeBtn = document.querySelector('.mode-btn');
function setMode(on) {
  root.classList.toggle('game', on);
  try { localStorage.setItem('mode', on ? 'game' : 'normal'); } catch (e) {}
  if (swap) { swap.classList.toggle('on', on); swap.setAttribute('aria-pressed', on); }
  if (modeBtn) {
    modeBtn.setAttribute('aria-pressed', on);
    modeBtn.querySelector('.mode-label').textContent = on ? 'Exit game mode' : 'Game mode';
  }
}
setMode(root.classList.contains('game'));
if (swap) swap.addEventListener('click', () => setMode(!root.classList.contains('game')));
if (modeBtn) modeBtn.addEventListener('click', () => setMode(!root.classList.contains('game')));
