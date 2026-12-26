const el = id => document.getElementById(id);
let catalog;
function item(tag, text, cls = '') {
  const node = document.createElement(tag);
  node.textContent = text;
  node.className = cls;
  return node;
}
async function api(path, options) {
  const response = await fetch('/api/' + path, options);
  if (!response.ok && response.status !== 403) throw Error(response.status);
  return response.json();
}
function update() {
  const person = catalog.people[el('employee').value];
  const defect = catalog.defects[el('defect').value];
  const tags = (...values) => values.map(v => item('span', v));
  el('profile').replaceChildren(...tags(person.role, 'Цех №' + person.shop,
    'Допуск ' + person.clearance, person.shift));
  el('object').replaceChildren(...tags('Цех №' + defect.shop, 'Критичность ' + defect.severity));
  el('verdict').className = '';
  el('verdict').textContent = 'Нажмите «Проверить доступ», чтобы применить правила.';
  el('checks').replaceChildren();
}
function render(result) {
  const failed = result.checks.filter(row => !row.ok).map(row => row.rule);
  el('verdict').className = result.allowed ? 'good' : 'bad';
  el('verdict').replaceChildren(item('b', result.allowed ? 'Доступ разрешён' : 'Доступ запрещён'),
    result.allowed ? 'Все четыре условия выполнены.' : 'Причина отказа — ' + failed.join(', '));
  if (result.report) el('verdict').append(item('div', result.report));
  el('checks').replaceChildren(...result.checks.map(row => {
    const line = item('div', '', 'rule');
    const text = item('div', '');
    text.append(item('b', row.rule), item('small', row.detail));
    line.append(item('span', row.ok ? '✓' : '×', row.ok ? 'good' : 'bad'), text);
    return line;
  }));
}
async function journal() {
  const rows = await api('history');
  el('entries').replaceChildren(...rows.map(row => {
    const line = item('div', '', 'entry');
    line.append(item('time', new Date(row.time).toLocaleTimeString('ru-RU')),
      item('strong', catalog.people[row.employee].name), item('span', row.defect),
      catalog.actions[row.action] + ' · ' + row.shift,
      item('b', row.allowed ? 'Разрешено' : 'Запрещено', row.allowed ? 'good' : 'bad'));
    return line;
  }));
  if (!rows.length) el('entries').textContent = 'Проверок пока нет.';
}
el('request').onchange = update;
el('request').onsubmit = async event => {
  event.preventDefault();
  const data = {};
  for (const field of document.querySelectorAll('select')) {
    data[field.id] = field.value;
    field.disabled = true;
  }
  el('submit').disabled = true;
  update();
  try {
    render(await api('check', {method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify(data)}));
    await journal().catch(() => el('entries').textContent = 'Журнал недоступен.');
  } catch {
    el('verdict').textContent = 'Не удалось проверить доступ. Повторите запрос.';
  } finally {
    document.querySelectorAll('select,button').forEach(field => field.disabled = false);
  }
};
async function init() {
  catalog = await api('catalog');
  for (const [id, person] of Object.entries(catalog.people))
    el('employee').add(new Option(person.name, id));
  for (const [id, defect] of Object.entries(catalog.defects))
    el('defect').add(new Option(id + ' · ' + defect.title, id));
  for (const [id, action] of Object.entries(catalog.actions))
    el('action').add(new Option(action, id));
  update();
  el('submit').disabled = false;
  await journal();
}
init().catch(() => el('entries').textContent = 'Ошибка загрузки. Обновите страницу.');
