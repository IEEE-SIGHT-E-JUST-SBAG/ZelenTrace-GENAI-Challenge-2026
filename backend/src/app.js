import express from 'express';
import { verify } from './audit.js';
import { ReviewError, approve, decide, exportUpdate, stage } from './review.js';

export const ROLES = { review: 'cadastre_reviewer', approve: 'cadastre_approver' };

// Production: `authenticate` must set req.user = { id, roles } from a verified Keycloak token.
export function createApp({ store, authenticate }) {
  const app = express();
  app.use(express.json({ limit: '2mb' }));
  app.use('/api', authenticate);

  const need = (...roles) => (req, res, next) =>
    roles.some((r) => req.user?.roles.includes(r)) ? next() : res.status(403).json({ error: 'Forbidden' });
  const reader = need(ROLES.review, ROLES.approve);

  app.get('/api/packages', reader, (req, res) =>
    res.json(store.list().map(({ package_id, status }) => ({ package_id, status }))));
  app.get('/api/packages/:id', reader, (req, res) => {
    const record = store.get(req.params.id);
    if (!record) return res.status(404).json({ error: 'Package not found' });
    return res.json({ ...record, audit_intact: verify(record.audit) });
  });
  app.post('/api/packages', reader, (req, res) =>
    res.status(201).json(stage(store, req.body, req.user.id)));
  app.post('/api/packages/:id/rows/:rowId', reader, (req, res) =>
    res.json(decide(store, req.params.id, req.params.rowId, req.body, req.user.id)));
  app.post('/api/packages/:id/approve', need(ROLES.approve), (req, res) =>
    res.json(approve(store, req.params.id, req.user.id)));
  app.get('/api/packages/:id/export', reader, (req, res) =>
    res.json(exportUpdate(store, req.params.id)));

  app.use((error, req, res, next) => {
    if (res.headersSent) return next(error);
    const status = error instanceof ReviewError ? error.status : error.status ?? 500;
    return res.status(status).json({ error: status === 500 ? 'Internal error' : error.message });
  });
  return app;
}
