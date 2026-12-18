(() => {
  const tabs = document.getElementById('detail-tabs');
  if (!tabs) return;
  const buttons = Array.from(tabs.querySelectorAll('button'));
  const panels = buttons.map(button => document.getElementById(button.getAttribute('aria-controls')));
  if (panels.some(panel => !panel)) return;

  // Without JavaScript, all tables remain visible.
  tabs.setAttribute('role', 'tablist');
  buttons.forEach((button, index) => {
    button.setAttribute('role', 'tab');
    panels[index].setAttribute('role', 'tabpanel');
    panels[index].setAttribute('aria-labelledby', button.id);
    button.addEventListener('click', () => activate(index));
    button.addEventListener('keydown', event => {
      let next;
      if (event.key === 'ArrowRight') next = (index + 1) % buttons.length;
      else if (event.key === 'ArrowLeft') next = (index + buttons.length - 1) % buttons.length;
      else if (event.key === 'Home') next = 0;
      else if (event.key === 'End') next = buttons.length - 1;
      else return;
      event.preventDefault();
      activate(next);
      buttons[next].focus();
    });
  });
  function activate(selected) {
    buttons.forEach((button, index) => {
      const active = selected === index;
      button.setAttribute('aria-selected', String(active));
      button.tabIndex = active ? 0 : -1;
      panels[index].hidden = !active;
    });
  }
  activate(0);
  tabs.hidden = false;
})();
