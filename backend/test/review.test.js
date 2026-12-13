import assert from 'node:assert/strict';
import { test } from 'node:test';
import { verify } from '../src/audit.js';
import { approve, decide, exportUpdate, stage } from '../src/review.js';
import { createStore } from '../src/store.js';

const pkg = () => ({
  package_id: 'p1',
  documents: [],
  items: [{ id: 'o', type: 'replacement_obligation', quantity: 12, deadline_months: 18, warnings: [] }],
  matches: [
    { row_id: 't#1', tree_id: 'A', warnings: [] },
    { row_id: 't#2', tree_id: null, warnings: ['UNMAPPED'] },
  ],
});

test('approval is blocked until every row has a decision', () => {
  const store = createStore();
  stage(store, pkg(), 'u');
  assert.throws(() => approve(store, 'p1', 'u'), /still need a decision/);
  assert.throws(() => exportUpdate(store, 'p1'), /Not approved/);
  for (const row of ['t#1', 't#2', 'o']) decide(store, 'p1', row, { decision: 'confirm' }, 'u');
  approve(store, 'p1', 'u');
  const out = exportUpdate(store, 'p1');
  assert.deepEqual(out.approved_removals, ['A']);
  assert.deepEqual(out.field_verification, ['t#2']);
  assert.throws(() => decide(store, 'p1', 't#1', { decision: 'reject' }, 'u'), /locked/);
});

test('corrections need a note, and a tree cannot be used twice', () => {
  const store = createStore();
  stage(store, pkg(), 'u');
  const fix = { decision: 'correct', correction: { tree_id: 'A' } };
  assert.throws(() => decide(store, 'p1', 't#2', fix, 'u'), /note/);
  decide(store, 'p1', 't#2', { ...fix, note: 'site visit' }, 'u');
  decide(store, 'p1', 't#1', { decision: 'confirm' }, 'u');
  decide(store, 'p1', 'o', { decision: 'confirm' }, 'u');
  assert.throws(() => approve(store, 'p1', 'u'), /used twice/);
});

test('editing the audit log is detected', () => {
  const store = createStore();
  const record = stage(store, pkg(), 'u');
  assert.equal(verify(record.audit), true);
  record.audit[0].actor = 'someone-else';
  assert.equal(verify(record.audit), false);
});
