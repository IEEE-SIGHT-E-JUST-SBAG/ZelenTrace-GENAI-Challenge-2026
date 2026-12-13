// JSON-file store for the prototype. Replace with ArangoDB collections in deployment
// (see docs/architecture.md). Single process only.
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';
import { dirname } from 'node:path';

export function createStore(file) {
  const data = file && existsSync(file) ? JSON.parse(readFileSync(file, 'utf8')) : {};
  const flush = () => {
    if (!file) return;
    mkdirSync(dirname(file), { recursive: true });
    writeFileSync(`${file}.tmp`, JSON.stringify(data));
    renameSync(`${file}.tmp`, file);
  };
  return {
    get: (id) => (Object.hasOwn(data, id) ? data[id] : undefined),
    list: () => Object.values(data),
    put: (record) => {
      data[record.package_id] = record;
      flush();
    },
  };
}
