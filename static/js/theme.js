(() => {
 let theme = 'light';
 try { if (localStorage.getItem('kpi-theme') === 'dark') theme = 'dark'; } catch (_) {}
 document.documentElement.dataset.theme = theme;
 document.addEventListener('DOMContentLoaded', () => {
  const button = document.getElementById('theme');
  const update = () => { button.textContent = theme === 'dark' ? '☀ Светлая тема' : '☾ Тёмная тема'; };
  update();
  button.addEventListener('click', () => {
   theme = theme === 'dark' ? 'light' : 'dark';
   document.documentElement.dataset.theme = theme;
   try { localStorage.setItem('kpi-theme', theme); } catch (_) {}
   update();
  });
 });
})();
