import { existsSync, readFileSync } from 'node:fs';
import { createApp, ROLES } from './app.js';
import { stage } from './review.js';
import { createStore } from './store.js';

// The demo login accepts anyone. It binds to localhost and must be asked for explicitly.
if (process.env.DEV_AUTH !== '1') {
  console.error('No Keycloak middleware wired yet. For the local demo set DEV_AUTH=1.');
  process.exit(1);
}
const authenticate = (req, res, next) => {
  req.user = { id: 'demo-officer', roles: Object.values(ROLES) };
  next();
};

const store = createStore(process.env.STORE_FILE ?? '../out/store.json');
const seed = process.env.SEED_FILE ?? '../out/package.json';
if (existsSync(seed)) {
  const pkg = JSON.parse(readFileSync(seed, 'utf8'));
  if (!store.get(pkg.package_id)) stage(store, pkg, 'pipeline');
}
createApp({ store, authenticate }).listen(Number(process.env.PORT ?? 3001), '127.0.0.1', () =>
  console.log('Review API on http://127.0.0.1:3001'));
