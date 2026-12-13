// Hash-chained audit trail: editing or removing an entry inside the chain breaks verification.
import { createHash } from 'node:crypto';

const digest = ({ hash, ...entry }) =>
  createHash('sha256').update(JSON.stringify(entry)).digest('hex');

export function append(log, actor, action, detail) {
  const entry = {
    at: new Date().toISOString(),
    actor,
    action,
    detail,
    prev: log.at(-1)?.hash ?? null,
  };
  log.push({ ...entry, hash: digest(entry) });
}

export const verify = (log) =>
  log.every((e, i) => e.hash === digest(e) && e.prev === (i ? log[i - 1].hash : null));
