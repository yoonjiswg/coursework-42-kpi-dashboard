/* Progressive enhancement: native month field remains available without JS. */
(() => {
  'use strict';
  const months = ['Январь','Февраль','Март','Апрель','Май','Июнь','Июль','Август','Сентябрь','Октябрь','Ноябрь','Декабрь'];
  function parse(text) {
    const m = /^(0[1-9]|1[0-2])\.([0-9]{4})$/.exec(text.trim());
    return m && Number(m[2]) > 0 ? `${m[2]}-${m[1]}` : '';
  }
  function format(value) {
    const m = /^([0-9]{4})-(0[1-9]|1[0-2])$/.exec(value);
    return m ? `${m[2]}.${m[1]}` : '';
  }
  if (typeof module !== 'undefined') module.exports = {parse, format};
  if (typeof document === 'undefined') return;
  const make = (tag, cls, text) => {
    const el = document.createElement(tag); if (cls) el.className = cls;
    if (text) el.textContent = text; return el;
  };
  document.querySelectorAll('input[type="month"]').forEach(native => {
    const id = native.id;
    const wrapper = make('div','month-picker');
    const line = make('div','month-line');
    const input = make('input','month-text');
    input.type = 'text'; input.id = id; input.required = native.required;
    input.placeholder = 'ММ.ГГГГ'; input.autocomplete = 'off'; input.maxLength = 7;
    input.value = format(native.value);
    for (const attr of ['aria-invalid','aria-describedby']) if (native.hasAttribute(attr)) input.setAttribute(attr,native.getAttribute(attr));
    const hint = make('small','month-hint','Формат: ММ.ГГГГ'); hint.id = id+'-hint';
    input.setAttribute('aria-describedby', [input.getAttribute('aria-describedby'),hint.id].filter(Boolean).join(' '));
    const toggle = make('button','month-toggle','▦'); toggle.type='button';
    toggle.setAttribute('aria-label','Выбрать месяц'); toggle.setAttribute('aria-expanded','false');
    const panel = make('div','month-panel'); panel.id=id+'-calendar'; panel.hidden=true;
    panel.setAttribute('role','group'); panel.setAttribute('aria-label','Календарь месяцев'); toggle.setAttribute('aria-controls',panel.id);
    const controls = make('div','month-year');
    const prev = make('button','','‹'), next = make('button','','›');
    prev.type=next.type='button'; prev.setAttribute('aria-label','Предыдущий год'); next.setAttribute('aria-label','Следующий год');
    const year = make('input'); year.type='text'; year.inputMode='numeric'; year.maxLength=4; year.setAttribute('aria-label','Год');
    const grid = make('div','month-grid');
    const validYear = () => /^[0-9]{4}$/.test(year.value) && Number(year.value)>0;
    function sync() {
      const value = parse(input.value); native.value=value;
      input.setCustomValidity(value || (!input.value && !input.required) ? '' : 'Введите корректный месяц и год в формате ММ.ГГГГ.');
      return value;
    }
    function close(focus=false) { panel.hidden=true; toggle.setAttribute('aria-expanded','false'); if(focus) toggle.focus(); }
    const buttons = months.map((name,i) => {
      const b=make('button','',name.slice(0,3)); b.type='button'; b.setAttribute('aria-label',name);
      b.addEventListener('click',()=>{ if(!validYear()) return; input.value=`${String(i+1).padStart(2,'0')}.${year.value}`; sync(); close(); input.focus(); }); grid.append(b); return b;
    });
    function refresh() {
      const valid=validYear(); prev.disabled=!valid || Number(year.value)<=1; next.disabled=!valid || Number(year.value)>=9999;
      buttons.forEach((b,i)=>{ b.disabled=!valid; b.setAttribute('aria-pressed',String(valid && native.value===`${year.value}-${String(i+1).padStart(2,'0')}`)); });
    }
    function step(n) { if(validYear()) { year.value=String(Number(year.value)+n).padStart(4,'0'); refresh(); } }
    prev.addEventListener('click',()=>step(-1)); next.addEventListener('click',()=>step(1)); year.addEventListener('input',refresh);
    input.addEventListener('input',()=>{sync(); refresh();});
    toggle.addEventListener('click',()=>{ if(!panel.hidden){close();return;} sync(); year.value=native.value.slice(0,4)||String(new Date().getFullYear()); refresh(); panel.hidden=false; toggle.setAttribute('aria-expanded','true'); year.focus(); });
    wrapper.addEventListener('keydown',e=>{if(e.key==='Escape'&&!panel.hidden){e.preventDefault();close(true);} if(e.key==='Enter'&&e.target===year){e.preventDefault();}});
    document.addEventListener('pointerdown',e=>{if(!wrapper.contains(e.target))close();});
    controls.append(prev,year,next); panel.append(controls,grid); line.append(input,toggle); wrapper.append(line,hint,panel);
    native.removeAttribute('id'); native.type='hidden'; native.required=false; native.after(wrapper); sync();
  });
})();
