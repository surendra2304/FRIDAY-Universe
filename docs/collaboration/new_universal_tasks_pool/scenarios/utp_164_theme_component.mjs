/* Pure resolver / storage boundary only, not a browser rendering assertion. */
import assert from 'node:assert/strict';
import { pathToFileURL } from 'node:url';

const modulePath = process.argv[2];
const t = await import(pathToFileURL(modulePath));
assert.deepEqual(t.THEMES, ['ultron']);
assert.equal(t.parseTheme('halo'), null);
assert.equal(t.parseTheme('unknown'), null);
const scenarios = [
  ['ULTRON', null], [null, 'halo'], ['halo', 'ultron'], ['unknown', null],
];
assert.equal(t.getThemeSnapshot(), 'ultron');
for (const [query, stored] of scenarios) {
  let remembered = stored;
  globalThis.window = {
    location: { search: query ? `?theme=${query}` : '' },
    localStorage: { getItem: () => remembered, setItem: (_, v) => { remembered = v; } },
  };
  assert.equal(t.resolveTheme(query, stored), 'ultron');
  assert.equal(t.getThemeSnapshot(), 'ultron');
  t.setThemePref('ultron');
  assert.equal(remembered, 'ultron');
  assert.equal(t.getThemeSnapshot(), 'ultron');
}
delete globalThis.window;
console.log(JSON.stringify({ task: 'UTP-164', component_only: true, resolver_cases: scenarios.length }));
