// Build the index from the active language, including localized event descriptions.
export function setupLessons(openLesson, getLocale) {
  const find = selector => document.querySelector(selector);
  const jump = find('#jump'), search = find('#search'), matches = find('#matches');
  const filter = find('#event-filter');
  const headings = '.lesson h2, .lesson h3, .lesson details > summary';
  const normalize = text => text.toLocaleLowerCase(getLocale()).normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').trim();

  function filterEvents() {
    const term = normalize(filter.value);
    let count = 0;
    for (const group of document.querySelectorAll('.event-reference-group')) {
      const before = count;
      for (const entry of group.querySelectorAll('.event-reference-entry')) {
        entry.hidden = !normalize(entry.textContent).includes(term);
        if (!entry.hidden) count++;
      }
      group.hidden = before === count;
    }
    find('#event-count').textContent = count ? count.toLocaleString(getLocale()) : 'No results';
  }

  function visit(node) {
    const topic = node.closest('.lesson').id.slice(7);
    search.value = '';
    matches.hidden = true;
    if (node.closest('.event-reference')) {
      filter.value = '';
      filterEvents();
    }
    openLesson(topic);
    const details = node.closest('details');
    if (details) details.open = true;
    if (node.tagName !== 'SUMMARY') node.tabIndex = -1;
    node.focus({preventScroll:true});
    node.scrollIntoView({block:'start'});
  }

  function lookup() {
    const query = normalize(search.value);
    matches.replaceChildren();
    matches.hidden = !query;
    if (!query) return;
    for (const node of document.querySelectorAll(headings+', .event-reference-entry')) {
      if (!normalize(node.textContent).includes(query)) continue;
      const link = document.createElement('button');
      link.textContent = node.querySelector('dt')?.textContent || node.textContent;
      link.onclick = () => visit(node);
      matches.append(link);
    }
    if (!matches.childElementCount) matches.textContent = 'No results';
  }

  jump.onchange = () => {
    const node = document.getElementById(jump.value);
    if (node) visit(node);
  };
  find('#try-channel').onclick = () => visit(find('#channel h2'));
  search.oninput = lookup;
  search.onkeydown = e => {
    if (e.key === 'Enter') matches.querySelector('button')?.click();
  };
  filter.oninput = filterEvents;
  function refresh() {
    jump.replaceChildren(new Option('Learning topics', ''));
    document.querySelectorAll(headings).forEach((node, i) => {
      if (node.closest('.lesson').hidden) return;
      if (!node.id) node.id = 'section-'+i;
      jump.add(new Option(node.textContent, node.id));
    });
    find('#try-channel').hidden = !find('#lesson-channel').hidden;
    filterEvents();
    lookup();
  }
  window.addEventListener('signal-lab-locale-change',refresh);
  return refresh;
}
