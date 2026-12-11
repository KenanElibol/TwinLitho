// Inspect the embedded HTML, then exercise the offline numerical model in Node.
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {Script} from 'node:vm';

const html = readFileSync(new URL('../TwinLitho.html', import.meta.url), 'utf8');
assert.doesNotMatch(html, /<script[^>]*\bsrc=/i);
for (const id of ['column', 'psf', 'energy', 'probe', 'areal', 'threshold']) {
    assert.ok(html.includes(`id="${id}"`), `Missing field or panel: ${id}`);
}
const script = html.match(/<script>([\s\S]*?)<\/script>/)?.[1];
assert.ok(script);
new Script(script);
const boundary = script.indexOf('const get = id =>');
assert.ok(boundary > 0);
const {simulate, presets} = new Function(script.slice(0, boundary) +
    '\nreturn {simulate, presets};')();

for (const [key, psf] of Object.entries(presets)) {
    const [mode, material] = key.split(' ');
    const base = await simulate(mode, material, 'bowtie', 2026, 2, -1, 1, 8,
                                ...psf, 30, 2, 480, 300);
    const changed = await simulate(mode, material, 'bowtie', 2026, 2, -1, 1, 8,
                                   ...psf, 30, 4, 960, 300);
    assert.equal(base.maps.length, 6);
    assert.equal(base.maps[0].length, 80);
    assert.ok(base.maps[1].flat().includes(1.6));
    assert.ok(changed.maps[1].flat().includes(3.2));
    assert.ok(changed.core > base.core);
    assert.notDeepEqual(changed.exposures[0], base.exposures[0]);
    assert.ok(changed.maps[2].flat().every(v => Number.isFinite(v) && v >= 0 && v <= 4));
}
console.log('Dashboard checks passed.');
