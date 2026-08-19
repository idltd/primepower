/* Static GitHub Pages data adapter. The local Python server bypasses this. */
window.StaticPrimepower = (() => {
  const isStatic = location.hostname.endsWith('github.io') || location.protocol === 'file:' || location.search.includes('static=1');
  let summary, timeline, primes, primeIndex;

  async function init() {
    if (!isStatic || summary) return;
    const [summaryResponse, timelineResponse] = await Promise.all([
      fetch('data/summary.json'), fetch('data/timeline.bin'),
    ]);
    summary = await summaryResponse.json();
    timeline = new Uint8Array(await timelineResponse.arrayBuffer());
    const limit = summary.limit;
    const composite = new Uint8Array(limit + 1);
    primes = [];
    for (let n = 2; n <= limit; n++) {
      if (!composite[n]) {
        primes.push(n);
        if (n * n <= limit) for (let multiple = n * n; multiple <= limit; multiple += n) composite[multiple] = 1;
      }
    }
    primeIndex = new Map(primes.map((prime, index) => [prime, index]));
  }

  function check(n) {
    if (!Number.isInteger(n) || n < 1 || n > summary.limit) throw Error(`number must be between 1 and ${summary.limit.toLocaleString()}`);
  }

  function factor(n) {
    if (n === 1) return [];
    const result = [];
    let remainder = n;
    for (const prime of primes) {
      if (prime * prime > remainder) break;
      if (remainder % prime) continue;
      let exponent = 0;
      while (remainder % prime === 0) { remainder /= prime; exponent++; }
      result.push({prime, exponent});
    }
    if (remainder > 1) result.push({prime: remainder, exponent: 1});
    return result;
  }

  const field = (n, offset) => timeline[(n - 1) * 4 + offset];
  const shape = n => field(n, 0), height = n => field(n, 1), nodes = n => field(n, 2), support = n => field(n, 3);

  function recursive(n) {
    if (n === 1) return '1';
    const factors = factor(n), byPrime = new Map(factors.map(item => [item.prime, item.exponent]));
    const columns = primeIndex.get(factors.at(-1).prime) + 1;
    let result = '0';
    for (let index = 0; index < columns; index++) {
      const exponent = byPrime.get(primes[index]) || 0;
      result += exponent === 0 ? '0' : exponent === 1 ? '1' : `1(${recursive(exponent)})`;
    }
    return result;
  }

  function flat(n) {
    if (n === 1) return '1';
    const factors = factor(n), byPrime = new Map(factors.map(item => [item.prime, item.exponent]));
    const columns = primeIndex.get(factors.at(-1).prime) + 1;
    return '0' + primes.slice(0, columns).map(prime => {
      const exponent = byPrime.get(prime) || 0;
      return exponent < 10 ? exponent : `[${exponent}]`;
    }).join('');
  }

  function tree(n) {
    if (n === 1) return {value: 1, terminal: true, children: []};
    return {value: n, terminal: false, children: factor(n).map(item => ({
      prime: item.prime, exponent: item.exponent, tree: tree(item.exponent),
    }))};
  }

  function leaves(n) {
    if (n === 1) return 1;
    return factor(n).reduce((sum, item) => sum + leaves(item.exponent), 0);
  }

  function subtreeValues(n, values = new Set()) {
    values.add(n);
    if (n > 1) factor(n).forEach(item => subtreeValues(item.exponent, values));
    return values;
  }

  function gcd(a, b) { while (b) [a, b] = [b, a % b]; return a; }

  function number(n) {
    check(n);
    const factors = factor(n), distinct = subtreeValues(n).size;
    const columns = n === 1 ? 0 : primeIndex.get(factors.at(-1).prime) + 1;
    return {
      n, factorization: factors,
      columns: n === 1 ? [] : primes.slice(0, primeIndex.get(factors.at(-1).prime) + 1).map(prime => ({prime, exponent: factors.find(item => item.prime === prime)?.exponent || 0})),
      flat: flat(n), recursive: recursive(n), tree: tree(n), shape_id: shape(n),
      metrics: {
        prime_columns: columns, prime_support: support(n), height: height(n), nodes: nodes(n), leaves: leaves(n),
        distinct_subtrees: distinct, repeated_subtrees: nodes(n) - distinct, dag_nodes: distinct,
        recursive_text_length: recursive(n).length, flat_text_length: flat(n).length, exponent_complexity: Math.max(0, nodes(n) - 1),
      },
      is_prime: factors.length === 1 && factors[0].exponent === 1,
      is_perfect_power: factors.length > 0 && factors.map(item => item.exponent).reduce(gcd) > 1,
      carry_from_previous: factors.map(item => ({base: item.prime, length: item.exponent})),
    };
  }

  function range(start, count) {
    start = Math.max(1, start); const end = Math.min(summary.limit, start + Math.min(count, 2000) - 1), rows = [];
    for (let n = start; n <= end; n++) rows.push({n, shape: shape(n), height: height(n), nodes: nodes(n), support: support(n)});
    return rows;
  }

  function compare(a, b) {
    check(a); check(b);
    const wrap = n => n <= summary.limit ? number(n) : {n, outside_limit: true};
    return {a: number(a), b: number(b), sum: wrap(a + b), product: wrap(a * b)};
  }

  async function api(path) {
    if (!isStatic) return null;
    await init();
    const url = new URL(path, location.href), integer = (name, fallback) => +(url.searchParams.get(name) ?? fallback);
    if (url.pathname.endsWith('/summary')) return summary;
    if (url.pathname.endsWith('/number')) return number(integer('n'));
    if (url.pathname.endsWith('/range')) return range(integer('start', 1), integer('count', 300));
    if (url.pathname.endsWith('/compare')) return compare(integer('a'), integer('b'));
    throw Error('unknown static endpoint');
  }

  return {isStatic, api};
})();
