import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {findAll, installDom, settle} from './dom-stub.mjs';
import {Store} from '../web/core/store.js';
import {networkView} from '../web/views/network.js';

const sample = JSON.parse(readFileSync(process.env.ATLAS_REGTEST_HEADER, 'utf8'));
const snapshot = JSON.parse(readFileSync(process.env.ATLAS_SNAPSHOT_HEADER, 'utf8'));

async function render(header, ancestors, canReadBody, chain='regtest') {
  const doc = installDom();
  const create = doc.createElement;
  doc.createElement = tag => {
    const node = create(tag);
    node.querySelectorAll = selector => findAll(node, n => n.tagName === selector.toUpperCase());
    return node;
  };
  const samples = [header, ...ancestors];
  const chainInfo = () => ({getblockchaininfo: {result: {chain, blocks: header.height, bestblockhash: header.hash}}});
  const reads = [];
  const app = {
    state: new Store({sources: chainInfo()}),
    mempoolSamples: [],
    bridge: {
      async read(method, [argument]) {
        reads.push(method);
        if (method === 'getblockhash') {
          const found = samples.find(entry => entry.height === Number(String(argument)));
          return {result: found?.hash ?? ''};
        }
        const found = samples.find(entry => entry.hash === argument);
        assert.ok(found);
        if (method === 'getblock' && found === header && !canReadBody) throw new Error(sample.body_error);
        assert.ok(method === 'getblock' || method === 'getblockheader');
        return {result: found};
      }
    }
  };
  const root = networkView(app);
  await settle();
  const [section] = findAll(root, node => node.tagName === 'SECTION' && node.children[0]?.textContent === 'Recent blocks');
  const [row] = findAll(section, node => node.tagName === 'TR' && node.textContent.includes(header.hash));
  return {app, reads, row, section, chainInfo};
}

test('the snapshot active tip keeps its genuine hash and time when the body is absent', async () => {
  const {row} = await render(snapshot.header, [], false, 'main');
  assert.ok(row, 'the captured active snapshot hash must be shown');
  assert.equal(row.children[1].textContent, String(snapshot.header.time));
  assert.equal(row.children[2].textContent.trim(), '');
});

test('the actual regtest header can render without a count or repeated reads', async () => {
  const {app, reads, row, chainInfo} = await render(sample.header_only, [sample.genesis], false);
  assert.ok(row, 'known header survives the real body-absent response');
  assert.equal(row.children[2].textContent.trim(), '');
  const count = reads.length;
  app.state.update({sources: chainInfo()});
  await settle();
  assert.equal(reads.length, count, 'a successful header read is cached at the same tip');
});

test('the same block with its body preserves its known transaction count', async () => {
  const {row} = await render(sample.full, [sample.genesis], true);
  assert.ok(row);
  assert.equal(row.children[2].textContent.trim(), String(sample.full.nTx));
});
