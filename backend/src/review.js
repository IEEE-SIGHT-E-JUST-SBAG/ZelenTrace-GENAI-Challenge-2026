// Review rules: every row needs a human decision before anything can be approved.
import { append } from './audit.js';

export class ReviewError extends Error {
  constructor(message, status = 400) {
    super(message);
    this.status = status;
  }
}

const DECISIONS = ['confirm', 'correct', 'reject'];
const CORRECTABLE = {
  tree: ['tree_id'],
  obligation: ['quantity', 'deadline_months'],
};

export function stage(store, pkg, actor) {
  if (!/^[\w-]{1,64}$/.test(pkg?.package_id ?? '') || !Array.isArray(pkg.items)) {
    throw new ReviewError('Invalid package');
  }
  if (store.get(pkg.package_id)) throw new ReviewError('Package already staged', 409);
  const rows = [
    ...pkg.matches.map((m) => ({ ...m, kind: 'tree' })),
    ...pkg.items
      .filter((i) => i.type === 'replacement_obligation')
      .map((i) => ({
        kind: 'obligation',
        row_id: i.id,
        item_id: i.id,
        quantity: i.quantity,
        deadline_months: i.deadline_months,
        warnings: i.warnings,
      })),
  ];
  const record = { ...pkg, rows, status: 'pending_review', audit: [] };
  delete record.matches;
  append(record.audit, actor, 'staged', { rows: rows.length });
  store.put(record);
  return record;
}

function load(store, id) {
  const record = store.get(id);
  if (!record) throw new ReviewError('Package not found', 404);
  return record;
}

export function decide(store, id, rowId, { decision, correction, note } = {}, actor) {
  const record = load(store, id);
  if (record.status !== 'pending_review') throw new ReviewError('Record is locked', 409);
  const row = record.rows.find((r) => r.row_id === rowId);
  if (!row) throw new ReviewError('Row not found', 404);
  if (!DECISIONS.includes(decision)) throw new ReviewError('Unknown decision');

  let changes = null;
  if (decision === 'correct') {
    const entries = Object.entries(correction ?? {});
    if (!entries.length || entries.some(([k]) => !CORRECTABLE[row.kind].includes(k))) {
      throw new ReviewError(`Correctable fields: ${CORRECTABLE[row.kind].join(', ')}`);
    }
    for (const [key, value] of entries) {
      const ok = key === 'tree_id'
        ? typeof value === 'string' && /^[\w-]{1,64}$/.test(value)
        : Number.isInteger(value) && value > 0;
      if (!ok) throw new ReviewError(`Invalid value for ${key}`);
    }
    if (!note?.trim()) throw new ReviewError('A correction needs a note');
    changes = Object.fromEntries(entries.map(([k, v]) => [k, { from: row[k] ?? null, to: v }]));
    Object.assign(row, correction);
  }
  row.decision = decision;
  append(record.audit, actor, decision, { rowId, changes, note: note ?? null });
  store.put(record);
  return record;
}

export function approve(store, id, actor) {
  const record = load(store, id);
  if (record.status !== 'pending_review') throw new ReviewError('Record is locked', 409);
  const open = record.rows.filter((r) => !r.decision).length;
  if (open) throw new ReviewError(`${open} row(s) still need a decision`, 409);
  const ids = record.rows
    .filter((r) => r.kind === 'tree' && r.decision !== 'reject' && r.tree_id)
    .map((r) => r.tree_id);
  if (new Set(ids).size !== ids.length) {
    throw new ReviewError('The same Cadastre tree is used twice', 409);
  }
  record.status = 'approved_pending_replacement';
  append(record.audit, actor, 'approved', { trees: ids });
  store.put(record);
  return record;
}

// An export for PE Parks and Greenery to load. Nothing here writes to the Cadastre.
export function exportUpdate(store, id) {
  const record = load(store, id);
  if (record.status !== 'approved_pending_replacement') {
    throw new ReviewError('Not approved', 409);
  }
  const kept = record.rows.filter((r) => r.decision !== 'reject');
  const trees = kept.filter((r) => r.kind === 'tree');
  return {
    package_id: record.package_id,
    status: 'Pending Replacement',
    approved_removals: trees.filter((r) => r.tree_id).map((r) => r.tree_id),
    field_verification: trees.filter((r) => !r.tree_id).map((r) => r.row_id),
    obligations: kept
      .filter((r) => r.kind === 'obligation')
      .map(({ quantity, deadline_months }) => ({ quantity, deadline_months })),
  };
}
