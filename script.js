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
