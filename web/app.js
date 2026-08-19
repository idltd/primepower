const $ = selector => document.querySelector(selector);
const colours = ['#6f7f84', '#57d8d0', '#ffc65c', '#ff7477', '#b69cff', '#66a3ff', '#f18ee2', '#7ddc8a', '#ff9c66', '#d7de72'];
let summary;
let timelineData = [];
let inspectedNumber = 72;

async function api(path) {
  if (window.StaticPrimepower?.isStatic) return window.StaticPrimepower.api(path);
  const response = await fetch(path);
  const payload = await response.json();
  if (!response.ok) throw Error(payload.error || response.statusText);
  return payload;
}

const fmt = value => Number(value).toLocaleString();

function metricCards(data) {
  return [
    ['shape', data.shape_id], ['height', data.metrics.height], ['nodes', data.metrics.nodes],
    ['prime support', data.metrics.prime_support], ['DAG nodes', data.metrics.dag_nodes],
  ].map(([label, value]) => `<div class="stat"><strong>${value}</strong><small>${label}</small></div>`).join('');
}

function treeHTML(tree, edge = '') {
  return `<div class="tree-child">${edge ? `<div class="edge-label">${edge}</div>` : ''}<div class="tree-node">
    <div class="node-label">${tree.terminal ? '1' : fmt(tree.value)}</div>
    ${tree.children.length ? `<div class="tree-children">${tree.children.map(child => treeHTML(child.tree, `${child.prime} ^ ${child.exponent}`)).join('')}</div>` : ''}
  </div></div>`;
}

async function inspect(number, updateHash = true) {
  try {
    const data = await api(`/api/number?n=${number}`);
    inspectedNumber = number;
    $('#number-input').value = number;
    $('#number-summary').innerHTML = metricCards(data);
    $('#flat').textContent = data.flat;
    $('#columns').innerHTML = data.columns.map(column => `<span class="column-token ${column.exponent ? 'nonzero' : ''}"><b>${column.exponent}</b><small>p=${column.prime}</small></span>`).join('') || '<span class="muted">No prime columns</span>';
    $('#recursive').textContent = data.recursive;
    $('#tree').innerHTML = treeHTML(data.tree);
    drawCarries(data);
    if (updateHash) history.replaceState(null, '', `#n=${number}`);
  } catch (error) {
    $('#number-summary').innerHTML = `<span class="error">${error.message}</span>`;
  }
}

function drawCarries(data) {
  $('#carry-title').textContent = `${fmt(data.n - 1)} → ${fmt(data.n)}`;
  const carries = data.carry_from_previous;
  const longest = Math.max(...carries.map(carry => carry.length), 1);
  $('#carry-chart').innerHTML = carries.map(carry => `<div class="carry-bar">
    <strong>${carry.length}</strong><div class="fill" style="height:${30 + 170 * carry.length / longest}px"></div><span>base ${carry.base}</span>
  </div>`).join('');
  $('#carry-explanation').innerHTML = carries.length
    ? `<b>${carries.length}</b> prime base${carries.length === 1 ? '' : 's'} carry at once. Total carry load: <b>${carries.reduce((sum, carry) => sum + carry.length, 0)}</b>. Longest carry: <b>${longest}</b>.`
    : '1 is the starting point; there is no previous positive counting step.';
}

function distributionBars(element, distribution, logarithmic = false, maxItems = 30) {
  const rows = Object.entries(distribution).slice(0, maxItems);
  const maximum = Math.max(...rows.map(row => +row[1]));
  $(element).innerHTML = rows.map(([label, value]) => {
    const ratio = logarithmic ? Math.log10(+value + 1) / Math.log10(maximum + 1) : +value / maximum;
    return `<div class="bar-wrap"><div class="bar-value">${fmt(value)}</div><div class="bar" style="height:${Math.max(2, ratio * 175)}px"></div><div class="bar-label">${label}</div></div>`;
  }).join('');
}

function colourFor(data, field) {
  if (field === 'shape') return colours[data.shape % colours.length];
  return colours[Math.min(colours.length - 1, data[field] || 0)];
}

async function loadRange(start, count) {
  start = Math.max(1, Math.min(summary.limit, start));
  count = Math.max(20, Math.min(1000, count));
  $('#range-start').value = start;
  $('#range-count').value = count;
  timelineData = await api(`/api/range?start=${start}&count=${count}`);
  paintTimeline();
}

function paintTimeline() {
  const canvas = $('#timeline');
  const context = canvas.getContext('2d');
  const ratio = devicePixelRatio;
  const width = canvas.clientWidth;
  const height = 280;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  context.scale(ratio, ratio);
  context.fillStyle = '#091319';
  context.fillRect(0, 0, width, height);
  const colourField = $('#timeline-colour').value;
  const barField = $('#timeline-bars').value;
  const step = width / timelineData.length;
  const maximum = Math.max(...timelineData.map(row => row[barField]), 1);
  timelineData.forEach((row, index) => {
    context.fillStyle = colourFor(row, colourField);
    context.globalAlpha = row.n === inspectedNumber ? 1 : 0.78;
    context.fillRect(index * step, 18, Math.max(1, step), 155);
    context.globalAlpha = 1;
    context.fillStyle = row.n === inspectedNumber ? '#ffffff' : '#b7ed67';
    const barHeight = row[barField] / maximum * 60;
    context.fillRect(index * step, 245 - barHeight, Math.max(1, step), barHeight);
  });
  context.fillStyle = '#91a7a5';
  context.font = '12px sans-serif';
  context.fillText(fmt(timelineData[0].n), 5, 270);
  context.fillText(fmt(timelineData.at(-1).n), width - 75, 270);
  $('#timeline-tip').textContent = `Colour: ${colourField} · lower bars: ${barField}. Click a column to link it to the dossier.`;
}

function moveRange(direction) {
  const count = +$('#range-count').value;
  loadRange(+$('#range-start').value + direction * count, count);
}

function zoomRange(factor) {
  const oldCount = +$('#range-count').value;
  const newCount = Math.max(20, Math.min(1000, Math.round(oldCount * factor)));
  const centre = +$('#range-start').value + oldCount / 2;
  loadRange(Math.round(centre - newCount / 2), newCount);
}

function drawNetwork() {
  const edgeLimit = +$('#edge-count').value;
  const labelMode = $('#node-label').value;
  const edges = summary.counting.common_transitions.slice(0, edgeLimit);
  const ids = [...new Set(edges.flatMap(edge => [edge.source_shape_id, edge.target_shape_id]))];
  const catalog = Object.fromEntries(summary.counting.shape_catalog.map(shape => [shape.shape_id, shape]));
  const canvas = $('#network');
  const context = canvas.getContext('2d');
  const width = canvas.clientWidth;
  const height = 620;
  canvas.width = width * devicePixelRatio;
  canvas.height = height * devicePixelRatio;
  context.scale(devicePixelRatio, devicePixelRatio);
  const nodes = ids.map((id, index) => ({
    id, x: width / 2 + Math.cos(index / ids.length * Math.PI * 2) * width * .34,
    y: height / 2 + Math.sin(index / ids.length * Math.PI * 2) * height * .38,
    vx: 0, vy: 0, r: 8 + Math.sqrt(catalog[id].count) / 65,
  }));
  const byId = Object.fromEntries(nodes.map(node => [node.id, node]));
  for (let iteration = 0; iteration < 260; iteration++) {
    nodes.forEach((a, index) => nodes.slice(index + 1).forEach(b => {
      const dx = a.x - b.x, dy = a.y - b.y, square = dx * dx + dy * dy + 1, force = 1800 / square;
      a.vx += dx * force; a.vy += dy * force; b.vx -= dx * force; b.vy -= dy * force;
    }));
    edges.forEach(edge => {
      const a = byId[edge.source_shape_id], b = byId[edge.target_shape_id];
      const dx = b.x - a.x, dy = b.y - a.y;
      a.vx += dx * .0007; a.vy += dy * .0007; b.vx -= dx * .0007; b.vy -= dy * .0007;
    });
    nodes.forEach(node => {
      node.vx += (width / 2 - node.x) * .0008; node.vy += (height / 2 - node.y) * .0008;
      node.vx *= .84; node.vy *= .84;
      node.x = Math.max(25, Math.min(width - 25, node.x + node.vx));
      node.y = Math.max(25, Math.min(height - 25, node.y + node.vy));
    });
  }
  function paint() {
    context.clearRect(0, 0, width, height);
    edges.forEach(edge => {
      const a = byId[edge.source_shape_id], b = byId[edge.target_shape_id];
      context.strokeStyle = '#43616a88'; context.lineWidth = 1 + edge.count / 18000;
      context.beginPath(); context.moveTo(a.x, a.y); context.lineTo(b.x, b.y); context.stroke();
    });
    nodes.forEach(node => {
      context.fillStyle = node.id === 1 ? '#ffc65c' : '#57d8d0';
      context.beginPath(); context.arc(node.x, node.y, node.r, 0, Math.PI * 2); context.fill();
      context.fillStyle = '#081015'; context.font = `bold ${labelMode === 'id' ? 11 : 8}px sans-serif`; context.textAlign = 'center';
      const label = labelMode === 'id' ? node.id : catalog[node.id].expression;
      context.fillText(label.length > 18 ? label.slice(0, 17) + '…' : label, node.x, node.y + 3);
    });
  }
  paint();
  canvas.onmousemove = event => {
    const bounds = canvas.getBoundingClientRect(), x = event.clientX - bounds.left, y = event.clientY - bounds.top;
    const node = nodes.find(item => Math.hypot(item.x - x, item.y - y) < item.r + 5);
    $('#network-tip').textContent = node
      ? `Shape ${node.id} ${catalog[node.id].expression} · ${fmt(catalog[node.id].count)} numbers · first: ${fmt(catalog[node.id].first_example)}`
      : `${edgeLimit} most frequent transitions shown. Change density or labels above.`;
  };
  canvas.onclick = event => {
    const bounds = canvas.getBoundingClientRect(), x = event.clientX - bounds.left, y = event.clientY - bounds.top;
    const node = nodes.find(item => Math.hypot(item.x - x, item.y - y) < item.r + 5);
    if (node) inspect(catalog[node.id].first_example);
  };
}

function comparisonCard(title, data, className = '') {
  if (data.outside_limit) return `<div class="compare-card ${className}"><h3>${title}: ${fmt(data.n)}</h3><p class="muted">Outside loaded analysis range.</p></div>`;
  const factorization = data.factorization.map(item => item.exponent === 1 ? item.prime : `${item.prime}<sup>${item.exponent}</sup>`).join(' × ') || '1';
  return `<div class="compare-card ${className}"><h3>${title}: ${fmt(data.n)}</h3><div>${factorization}</div><code>${data.recursive}</code><p>shape ${data.shape_id} · height ${data.metrics.height} · ${data.metrics.nodes} nodes</p></div>`;
}

async function compare(a, b) {
  try {
    const data = await api(`/api/compare?a=${a}&b=${b}`);
    $('#comparison').innerHTML = comparisonCard('A', data.a) + comparisonCard('B', data.b) + comparisonCard('A + B', data.sum, 'result') + comparisonCard('A × B', data.product, 'result');
  } catch (error) {
    $('#comparison').innerHTML = `<span class="error">${error.message}</span>`;
  }
}

function selectMetric(metric) {
  const distribution = summary.million.distributions[metric];
  distributionBars('#height-bars', distribution, false);
  const notes = {
    height: 'Recursive nesting depth.', prime_support: 'Number of occupied outer prime columns.',
    nodes: 'Nodes in the uncompressed recursive tree.', leaves: 'Terminal 1 nodes.',
    dag_nodes: 'Distinct exact subtree types after sharing.', repeated_subtrees: 'Tree nodes removed by exact DAG sharing.',
  };
  $('#metric-note').textContent = notes[metric];
}

async function init() {
  try {
    summary = await api('/api/summary');
    $('#status').textContent = `Loaded 1–${fmt(summary.limit)} · ${fmt(summary.counting.steps)} counting steps`;
    selectMetric('height');
    distributionBars('#depth-bars', summary.carries.distributions.maximum_carry_length, true, 19);
    const hashNumber = +(location.hash.match(/n=(\d+)/)?.[1] || 72);
    await inspect(hashNumber, false);
    await loadRange(Math.max(1, hashNumber - 71), 300);
    drawNetwork();
    await compare(5, 6);
  } catch (error) {
    $('#status').innerHTML = `<span class="error">${error.message}</span>`;
  }
}

$('#number-form').onsubmit = event => { event.preventDefault(); inspect(+$('#number-input').value); };
$('#range-form').onsubmit = event => { event.preventDefault(); loadRange(+$('#range-start').value, +$('#range-count').value); };
$('#compare-form').onsubmit = event => { event.preventDefault(); compare(+$('#compare-a').value, +$('#compare-b').value); };
$('#timeline-colour').onchange = paintTimeline;
$('#timeline-bars').onchange = paintTimeline;
$('#metric-select').onchange = event => selectMetric(event.target.value);
$('#redraw-network').onclick = drawNetwork;
$('#page-back').onclick = () => moveRange(-1);
$('#page-forward').onclick = () => moveRange(1);
$('#zoom-in').onclick = () => zoomRange(.5);
$('#zoom-out').onclick = () => zoomRange(2);
$('#centre-number').onclick = () => loadRange(Math.max(1, inspectedNumber - +$('#range-count').value / 2), +$('#range-count').value);
document.querySelectorAll('[data-step]').forEach(button => button.onclick = () => inspect(Math.max(1, Math.min(summary.limit, inspectedNumber + +button.dataset.step))));
$('#timeline').onclick = event => {
  const bounds = event.target.getBoundingClientRect();
  const index = Math.floor((event.clientX - bounds.left) / bounds.width * timelineData.length);
  if (timelineData[index]) { inspect(timelineData[index].n); paintTimeline(); }
};
document.addEventListener('keydown', event => {
  if (['INPUT', 'SELECT'].includes(document.activeElement.tagName)) return;
  if (event.key === 'ArrowLeft') inspect(Math.max(1, inspectedNumber - 1));
  if (event.key === 'ArrowRight') inspect(Math.min(summary.limit, inspectedNumber + 1));
});
window.onresize = () => { if (timelineData.length) paintTimeline(); if (summary) drawNetwork(); };
init();
