// The full diagram, table, directory and case links work without scripting.
(() => {
  const directory = document.querySelector('.task-directory');
  const filters = directory.querySelector('.task-filters');
  const records = [...directory.querySelectorAll('li')];
  const query = filters.querySelector('input');
  const level = filters.querySelector('select');
  const keys = [...document.querySelectorAll('.mix-key button')];
  const frame = document.querySelector('.flow-frame');
  const hint = document.getElementById('mix-hint');
  const instruction = hint.textContent;

  function search() {
    const term = query.value.trim().toLowerCase();
    let found = 0;
    for (const row of records) {
      row.hidden = (level.value && level.value !== row.dataset.level) ||
                   !row.textContent.toLowerCase().includes(term);
      if (!row.hidden) found++;
    }
    filters.querySelector('output').textContent = found ? found + ' 道' : '没找到匹配的题目';
    document.getElementById('task-total').textContent = '· ' + found + ' 道';
    directory.querySelector('ul').scrollTop = 0;
  }

  function focusGrade(grade) {
    const index = keys.findIndex(key => key.dataset.grade === grade);
    const name = level.options[index].text;
    keys.forEach((key, i) => key.setAttribute('aria-pressed', String(i === index)));
    frame.classList.toggle('highlight', Boolean(grade));
    for (const node of frame.querySelectorAll('[data-grade]')) {
      node.classList.toggle('muted-flow', Boolean(grade) && node.dataset.grade !== grade);
    }
    for (const count of frame.querySelectorAll('[data-counts]')) {
      count.textContent = count.dataset.counts.split(' ')[index];
      count.classList.toggle('muted-count', count.textContent === '0');
    }
    hint.textContent = grade ? '图中各领域和题型只显示' + name + ' 的题数，题目清单也按此筛选。' : instruction;
    search();
  }
  keys.forEach(key => key.addEventListener('click', () => {
    level.value = key.dataset.grade;
    query.value = '';
    focusGrade(level.value);
  }));
  filters.hidden = false;
  hint.hidden = false;
  query.addEventListener('input', search);
  level.addEventListener('change', () => focusGrade(level.value));
  focusGrade(level.value);

  function openList() {
    if (location.hash === '#task-list') directory.open = true;
  }
  document.querySelectorAll('[href="#task-list"]').forEach(link => {
    link.addEventListener('click', () => { directory.open = true; });
  });
  openList();
  window.addEventListener('hashchange', openList);

  const group = document.querySelector('.case-switch');
  const choices = [...group.querySelectorAll('button')];
  function select(button) {
    choices.forEach(choice => choice.setAttribute('aria-pressed', String(choice === button)));
    const tier = button.dataset.filter;
    document.querySelector('.case-grid').dataset.active = tier;
    document.querySelectorAll('#cases [data-tier]').forEach(card => {
      card.hidden = tier === 'astra' ? !card.hasAttribute('data-astra') : tier !== 'all' && card.dataset.tier !== tier;
    });
  }
  choices.forEach(button => button.addEventListener('click', () => select(button)));
  select(choices[0]);
  group.hidden = false;
})();
