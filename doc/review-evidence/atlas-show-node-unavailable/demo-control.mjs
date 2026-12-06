import assert from 'node:assert/strict';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const atlas = pathToFileURL(resolve(process.argv[2]) + '/');
const {installDom, findAll, buttonNamed, fire, settle} = await import(new URL('tests/dom-stub.mjs', atlas));
const doc = installDom();
const create = doc.createElement;
const matches = (node, selector) => selector === '[data-view]' ? node.dataset.view !== undefined
  : selector === '.nav-text' ? node.classList.contains('nav-text') : node.tagName === selector.toUpperCase();
doc.createElement = tag => {
  const node = create(tag);
  node.querySelectorAll = selector => findAll(node, child => matches(child, selector));
  node.querySelector = selector => node.querySelectorAll(selector)[0] ?? null;
  return node;
};
const root = doc.createElement('div');
doc.body.append(root);
doc.documentElement = doc.createElement('html');
doc.documentElement.style = {removeProperty() {}, setProperty() {}};
doc.querySelector = selector => selector === '#app' ? root : null;
doc.querySelectorAll = selector => findAll(root, node => matches(node, selector));
doc.addEventListener = () => {};
globalThis.window = new EventTarget();
await import(new URL('web/app.js', atlas));
await settle();
assert.match(root.textContent, /NOT CONNECTED/);
fire(buttonNamed(root, 'Explore synthetic demo'), 'click');
await settle();
assert.match(root.textContent, /SYNTHETIC DEMO/);
assert.doesNotMatch(root.textContent, /LIVE LOCAL/);
window.dispatchEvent(new Event('pagehide'));
console.log('PASS: disconnected and browser demo labels remain distinct from Live Local.');
