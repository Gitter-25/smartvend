import express from 'express';
import helmet from 'helmet';
import { rateLimit } from 'express-rate-limit';
import { randomBytes, randomUUID, timingSafeEqual } from 'node:crypto';
import { resolve } from 'node:path';
import { check } from './store.js';
import { hashPassword, sessionUser, tokenHash, verifyPassword } from './auth.js';
import { handlerStore } from './handler-store.js';
import { createCardHandler } from './shared/card-handler.js';
import { createDeviceHandler, sameToken } from './shared/device-handler.js';
import { createQrHandler } from './shared/qr-handler.js';

// Parse only our opaque session cookie, without logging any credential.
function cookie(req) {
  return req.headers.cookie
    ?.split(';')
    .map((p) => p.trim())
    .find((p) => p.startsWith('smartvend_session='))
    ?.slice(18);
}

// Build the HTTP server independently of its listening port for integration tests.
export function createApp({ store, config, fetchImpl }) {
  const app = express();
  app.disable('x-powered-by');
  app.use(helmet({ strictTransportSecurity: config.secureCookies ? undefined : false }));
  const origins = new Set(
    config.origins ?? [
      'http://localhost:5173',
      'http://127.0.0.1:5173',
      'http://localhost:3001',
      'http://127.0.0.1:3001',
    ],
  );
  app.use('/api', (req, res, next) => {
    res.set('Cache-Control', 'no-store');
    if (req.headers.origin && !origins.has(req.headers.origin)) {
      return res.status(403).json({ error: 'Origin not allowed' });
    }
    if (req.method === 'POST' && !req.is('application/json')) {
      return res.status(415).json({ error: 'Use application/json' });
    }
    next();
  });
  app.use(
    express.json({
      limit: '64kb',
      verify: (req, _res, buffer) => {
        req.rawBody = buffer.toString('utf8');
      },
    }),
  );
  const loginLimit = rateLimit({
    windowMs: 15 * 60 * 1000,
    limit: 10,
    skipSuccessfulRequests: true,
    standardHeaders: 'draft-8',
    legacyHeaders: false,
    message: { error: 'Too many login attempts. Try again in 15 minutes.' },
  });
  const cookieOptions = {
    httpOnly: true,
    sameSite: 'strict',
    secure: !!config.secureCookies,
    path: '/api',
    maxAge: 8 * 60 * 60 * 1000,
  };

  // Require a cookie session for every admin data endpoint.
  function admin(req, res, next) {
    req.admin = sessionUser(store, cookie(req));
    if (!req.admin) {
      return res.status(401).json({ error: 'Sign in to continue' });
    }
    next();
  }
  app.post('/api/login', loginLimit, async (req, res) => {
    const email = typeof req.body?.email === 'string' ? req.body.email.trim().toLowerCase() : '';
    const user = store.get('SELECT * FROM admins WHERE email=?', email);
    const valid = await verifyPassword(req.body?.password, user?.password_hash);
    if (!user || !valid) {
      return res.status(401).json({ error: 'Invalid email or password' });
    }
    const token = randomBytes(32).toString('hex');
    store.atomic(() => {
      store.run('DELETE FROM sessions WHERE expires_at<=?', Date.now());
      store.run(
        'INSERT INTO sessions VALUES(?,?,?)',
        tokenHash(token),
        user.id,
        Date.now() + cookieOptions.maxAge,
      );
    });
    res
      .cookie('smartvend_session', token, cookieOptions)
      .json({ user: { id: user.id, email: user.email } });
  });
  app.get('/api/session', (req, res) => {
    const user = sessionUser(store, cookie(req));
    res.json({ session: user ? { user } : null });
  });
  app.post('/api/logout', (req, res) => {
    const token = cookie(req);
    if (token) {
      store.run('DELETE FROM sessions WHERE token_hash=?', tokenHash(token));
    }
    res
      .clearCookie('smartvend_session', {
        path: '/api',
        httpOnly: true,
        sameSite: 'strict',
        secure: !!config.secureCookies,
      })
      .json({ ok: true });
  });
  const passwordLimit = rateLimit({
    windowMs: 15 * 60 * 1000,
    limit: 5,
    standardHeaders: 'draft-8',
    legacyHeaders: false,
    message: { error: 'Too many password attempts. Try again later.' },
  });
  // Require the current password and revoke every session after a change.
  app.post('/api/password', admin, passwordLimit, async (req, res) => {
    const { currentPassword, password, confirm } = req.body ?? {};
    const user = store.get('SELECT * FROM admins WHERE id=?', req.admin.id);
    if (!user || !(await verifyPassword(currentPassword, user.password_hash))) {
      return res.status(401).json({ error: 'Current password is incorrect' });
    }
    check(
      typeof password === 'string' && password.length >= 12 && password.length <= 128,
      'Use a password with 12–128 characters',
      400,
    );
    check(password === confirm, 'Passwords do not match', 400);
    const hash = await hashPassword(password);
    store.atomic(() => {
      check(
        store.run(
          'UPDATE admins SET password_hash=? WHERE id=? AND password_hash=?',
          hash,
          user.id,
          user.password_hash,
        ).changes === 1,
        'Password changed; sign in again',
        409,
      );
      store.run('DELETE FROM sessions WHERE admin_id=?', user.id);
    });
    res
      .clearCookie('smartvend_session', {
        path: '/api',
        httpOnly: true,
        sameSite: 'strict',
        secure: !!config.secureCookies,
      })
      .json({ ok: true });
  });
  // Verify the private operator recovery code before changing credentials.
  app.post('/api/reset-password', passwordLimit, async (req, res) => {
    const { email, recoveryCode, password, confirm } = req.body ?? {};
    const code = config.recoveryCode;
    if (!/^[0-9a-f]{64}$/i.test(code ?? '')) {
      return res.status(503).json({ error: 'Password recovery is not configured' });
    }
    const user = store.get(
      'SELECT * FROM admins WHERE email=?',
      typeof email === 'string' ? email.trim().toLowerCase() : '',
    );
    if (
      !user ||
      typeof recoveryCode !== 'string' ||
      recoveryCode.length !== 64 ||
      !timingSafeEqual(Buffer.from(tokenHash(recoveryCode)), Buffer.from(tokenHash(code)))
    ) {
      return res.status(401).json({ error: 'Invalid email or recovery code' });
    }
    check(
      typeof password === 'string' && password.length >= 12 && password.length <= 128,
      'Use a password with 12–128 characters',
      400,
    );
    check(password === confirm, 'Passwords do not match', 400);
    const hash = await hashPassword(password);
    store.atomic(() => {
      check(
        store.run(
          'UPDATE admins SET password_hash=? WHERE id=? AND password_hash=?',
          hash,
          user.id,
          user.password_hash,
        ).changes === 1,
        'Password changed; try again',
        409,
      );
      store.run('DELETE FROM sessions WHERE admin_id=?', user.id);
    });
    res.json({ ok: true });
  });
  app.get('/api/data', admin, (_req, res) => res.json(store.data()));
  app.get('/api/transactions', admin, (req, res) => res.json(store.transactions(req.query)));
  app.get('/api/receipts/:id', admin, (req, res) =>
    res.json(store.transactions({ id: req.params.id, limit: 1 })[0] ?? null),
  );
  app.post('/api/students', admin, (req, res) =>
    res.json({
      id: store.operation('register_student', {
        student_name: req.body.name,
        student_number: req.body.number,
      }),
    }),
  );
  app.post('/api/students/:id/edit', admin, (req, res) => {
    store.operation('edit_student', {
      id: req.params.id,
      student_name: req.body.name,
      student_number: req.body.number,
    });
    res.json({ ok: true });
  });
  app.post('/api/students/:id/delete', admin, (req, res) => {
    store.operation('delete_student', { id: req.params.id });
    res.json({ ok: true });
  });
  app.post('/api/cards/:id', admin, (req, res) => {
    check(typeof req.body.active === 'boolean', 'Select an active state', 400);
    check(
      store.run('UPDATE cards SET active=? WHERE id=?', Number(req.body.active), req.params.id)
        .changes === 1,
      'Card not found',
      404,
    );
    res.json({ ok: true });
  });
  app.post('/api/products/:id', admin, (req, res) => {
    const b = req.body;
    store.operation('save_slot', {
      slot: Number(req.params.id),
      expected_version: b.version,
      product_name: b.name,
      product_price: b.price,
      stock_count: b.stock,
    });
    res.json({ ok: true });
  });
  app.post('/api/topups', admin, (req, res) =>
    res.json({ id: store.operation('admin_topup', req.body, req.admin.id) }),
  );
  app.get('/api/machine', admin, (_req, res) => {
    const offlineTimeout = 90000;
    const lastSeen = store.get('SELECT last_seen FROM machine WHERE id=1').last_seen;
    const serverTime = Date.now();
    const lastContact = Date.parse(lastSeen);
    const contactAge =
      lastSeen && Number.isFinite(lastContact) && lastContact <= serverTime
        ? serverTime - lastContact
        : null;
    // Recent contact indicates connectivity, not physical hardware health.
    const connectionStatus = !lastSeen
      ? 'not_connected'
      : contactAge === null
        ? 'unknown'
        : contactAge < offlineTimeout
          ? 'online'
          : 'offline';
    const jobs = store.all(
      `
        SELECT j.*,t.slot_id,t.product_name,t.amount_cents,t.payment_method
        FROM vend_jobs j
        JOIN transactions t ON t.id=j.id
        WHERE j.state IN ('AwaitingPayment','Authorized','Dispensing','RefundPending')
        ORDER BY j.created_at
      `,
    );
    res.json({
      last_seen: lastSeen,
      connection_status: connectionStatus,
      contact_age_ms: contactAge,
      offline_timeout_ms: offlineTimeout,
      jobs: jobs.map((j) => ({
        id: j.id,
        state: j.state,
        created_at: j.created_at,
        transactions: {
          slot_id: j.slot_id,
          product_name: j.product_name,
          amount: j.amount_cents / 100,
          payment_method: j.payment_method,
        },
      })),
    });
  });
  app.post('/api/resolve', admin, (req, res) => {
    check(
      typeof req.body.reason === 'string' &&
        req.body.reason.trim().length >= 3 &&
        req.body.reason.length <= 200,
      'Provide an inspection note',
      400,
    );
    res.json(
      store.operation('finish_vend', {
        ...req.body,
        reason: `Admin ${req.admin.id}: ${req.body.reason}`,
      }),
    );
  });
  app.get('/api/qr-orders', admin, (_req, res) =>
    res.json(
      store
        .all(
          `
            SELECT q.id,q.created_at,j.state
            FROM qr_orders q
            JOIN vend_jobs j ON j.id=q.id
            ORDER BY q.created_at DESC
            LIMIT 20
          `,
        )
        .map(({ state, ...row }) => ({ ...row, vend_jobs: { state } })),
    ),
  );
  app.get('/api/qr-orders/:id', admin, (req, res) =>
    res.json(store.get('SELECT id FROM qr_orders WHERE id=?', req.params.id) ?? null),
  );
  const db = handlerStore(store);
  const shared = {
    db,
    deviceToken: config.deviceToken,
    encryptionKey: config.encryptionKey,
    lookupKey: config.lookupKey,
  };
  // Bridge the tested Web Request handlers to Express while retaining the original webhook body.
  function bridge(handler, cookies = false) {
    return async (req, res) => {
      const headers = { 'Content-Type': 'application/json' };
      const token = cookies ? cookie(req) : null;
      if (token) {
        headers.Authorization = `Bearer ${token}`;
      } else if (req.headers.authorization) {
        headers.Authorization = req.headers.authorization;
      }
      if (req.headers['paymongo-signature']) {
        headers['Paymongo-Signature'] = req.headers['paymongo-signature'];
      }
      const response = await handler(
        new Request(`http://localhost${req.originalUrl}`, {
          method: req.method,
          headers,
          body: req.rawBody ?? '{}',
        }),
      );
      res
        .status(response.status)
        .type('json')
        .send(await response.text());
    };
  }

  // Kiosk endpoints are deliberately separate from the authenticated admin API.
  // This is a single-machine, sandbox-only interface. Never expose the device token.
  const kioskCheckoutLimit = rateLimit({
    windowMs: 60 * 1000,
    limit: 12,
    standardHeaders: 'draft-8',
    legacyHeaders: false,
    message: { error: 'Too many checkout requests. Please wait.' },
  });
  const kioskStatusLimit = rateLimit({
    windowMs: 60 * 1000,
    limit: 60,
    standardHeaders: 'draft-8',
    legacyHeaders: false,
    message: { error: 'Too many status checks. Please wait.' },
  });
  app.get('/api/kiosk/products', (_req, res) => {
    const busy = !!store.get(
      "SELECT id FROM vend_jobs WHERE state IN ('AwaitingPayment','Authorized','Dispensing','RefundPending') LIMIT 1",
    );
    res.json({
      busy,
      testMode: true,
      virtualVending: !!config.virtualVending,
      products: store
        .all('SELECT id,name,price_cents,stock FROM products ORDER BY id')
        .map(({ price_cents, ...product }) => ({ ...product, price: price_cents / 100 })),
    });
  });
  const kioskQr = createQrHandler({
    db: handlerStore(store),
    deviceToken: config.deviceToken,
    secret: config.paymongoSecret,
    webhookSecret: config.webhookSecret,
    fetchImpl,
  });
  async function kioskRequest(action, requestId, slot) {
    const response = await kioskQr(
      new Request('http://localhost/api/qr-payments', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${config.deviceToken}`,
        },
        body: JSON.stringify({ action, requestId, ...(slot ? { slot } : {}) }),
      }),
    );
    return { status: response.status, body: await response.json() };
  }
  // Ephemeral display hints only; never use them to authorize a purchase.
  let cardSession = null;
  // Single shared prototype screen: expose no card UID, student or wallet details.
  app.get('/api/kiosk/card-status', kioskStatusLimit, (_req, res) => {
    if (!config.virtualVending) return res.json(null);
    const row = store.get(
      `SELECT j.id,j.state,j.updated_at,t.product_name,t.amount_cents
       FROM vend_jobs j JOIN transactions t ON t.id=j.id
       WHERE t.payment_method='Card wallet'
       AND (j.state IN ('Authorized','Dispensing') OR
         (j.state='Completed' AND j.resolution_note='Virtual dispensing completed; no physical item released'))
       ORDER BY j.updated_at DESC LIMIT 1`,
    );
    if (cardSession && (!row || Date.parse(row.updated_at) < cardSession.updatedAt)) {
      return res.json(Date.now() < cardSession.expiresAt ? { session: cardSession.stage } : null);
    }
    if (!row || Date.now() - Date.parse(row.updated_at) > 30000) return res.json(null);
    res.json({
      requestId: row.id,
      state: row.state,
      product: row.product_name,
      amount: row.amount_cents / 100,
      virtual: true,
    });
  });
  app.post('/api/kiosk/checkout', kioskCheckoutLimit, async (req, res) => {
    if (!config.paymongoSecret?.startsWith('sk_test_')) {
      return res.status(503).json({ error: 'Sandbox QR payments are not configured.' });
    }
    const slot = req.body?.slot;
    if (!Number.isInteger(slot) || ![1, 2].includes(slot)) {
      return res.status(400).json({ error: 'Select a valid product.' });
    }
    const requestId = randomUUID();
    const result = await kioskRequest('create', requestId, slot);
    res.status(result.status).json(
      result.status === 200
        ? {
            requestId,
            state: result.body.state,
            product: result.body.product,
            amount: result.body.amount,
            checkoutUrl: result.body.checkoutUrl,
            virtual: !!config.virtualVending,
          }
        : result.body,
    );
  });
  app.get('/api/kiosk/checkout/:id', kioskStatusLimit, async (req, res) => {
    if (!/^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i.test(req.params.id)) {
      return res.status(404).json({ error: 'Checkout not found.' });
    }
    // The random checkout ID is an unguessable order-scoped capability.
    const exists = store.get('SELECT id FROM qr_orders WHERE id=?', req.params.id);
    if (!exists) {
      return res.status(404).json({ error: 'Checkout not found.' });
    }
    const result = await kioskRequest('status', req.params.id);
    res.status(result.status).json(
      result.status === 200
        ? {
            requestId: result.body.requestId,
            state: result.body.state,
            product: result.body.product,
            amount: result.body.amount,
            checkoutUrl: result.body.checkoutUrl,
            virtual: !!config.virtualVending,
          }
        : result.body,
    );
  });

  app.post('/api/card-management', admin, bridge(createCardHandler(shared), true));
  app.post(
    '/api/device-vending',
    (req, res, next) => {
      if (config.virtualVending && ['start', 'finish'].includes(req.body?.action)) {
        return res.status(409).json({ error: 'Virtual vending is managed by the server.' });
      }
      next();
    },
    async (req, res, next) => {
      if (req.body?.action !== 'session') return next();
      const token = req.headers.authorization?.match(/^Bearer ([0-9a-f]{64})$/i)?.[1];
      if (
        !/^[0-9a-f]{64}$/i.test(config.deviceToken ?? '') ||
        !token ||
        !(await sameToken(token, config.deviceToken))
      ) {
        return res.status(401).json({ error: 'Invalid device credentials' });
      }
      const stage = req.body.stage;
      if (
        ![
          'detected',
          'selected',
          'cancelled',
          'rejected',
          'insufficient_balance',
          'card_not_registered',
          'card_unavailable',
          'wallet_unavailable',
          'out_of_stock',
          'machine_busy',
          'connection_unavailable',
        ].includes(stage)
      ) {
        return res.status(400).json({ error: 'Invalid session stage' });
      }
      const now = Date.now();
      cardSession = {
        stage,
        updatedAt: now,
        expiresAt: now + (['detected', 'selected'].includes(stage) ? 35000 : 8000),
      };
      res.json({ ok: true });
    },
    bridge(createDeviceHandler(shared)),
  );
  const qr = createQrHandler({
    ...shared,
    secret: config.paymongoSecret,
    webhookSecret: config.webhookSecret,
    fetchImpl,
  });
  app.post('/api/qr-payments', bridge(qr, true));
  app.post('/api/qr-payments/webhook', bridge(qr));
  app.use('/api', (_req, res) => res.status(404).json({ error: 'Endpoint not found' }));
  app.use(express.static(resolve('dist')));
  app.get('/{*path}', (_req, res) => res.sendFile(resolve('dist/index.html')));
  // Keep SQLite errors and provider credentials out of browser responses.
  app.use((error, _req, res, _next) => {
    const constraint = String(error.message).includes('constraint failed');
    const status = error.status ?? (constraint ? 409 : 500);
    res.status(status).json({
      error: constraint
        ? 'Duplicate record or invalid database value'
        : status < 500
          ? error.message
          : 'Server could not complete the request; keep its request ID',
    });
  });
  return app;
}
