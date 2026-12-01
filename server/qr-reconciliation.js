import { createQrHandler } from './shared/qr-handler.js';
import { handlerStore } from './handler-store.js';

// Reuse the authenticated status handler so payment verification and stock updates stay identical.
export async function reconcileQrOrders({ store, config, fetchImpl }) {
  const handler = createQrHandler({
    db: handlerStore(store),
    secret: config.paymongoSecret,
    deviceToken: config.deviceToken,
    fetchImpl,
  });
  const orders = store.all(
    `SELECT q.id FROM qr_orders q JOIN vend_jobs j ON j.id=q.id
     WHERE j.state='AwaitingPayment' AND q.session_id IS NOT NULL`,
  );
  for (const order of orders) {
    const response = await handler(
      new Request('http://localhost/api/qr-payments', {
        method: 'POST',
        headers: {
          Authorization: `Bearer ${config.deviceToken}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ action: 'status', requestId: order.id }),
      }),
    );
    if (!response.ok) {
      throw new Error('QR reconciliation unavailable; pending order retained');
    }
  }
}

// Avoid overlapping provider calls and wait for an active check before closing SQLite.
export function startQrReconciliation(options) {
  let active = null;
  function tick() {
    if (active) return;
    active = reconcileQrOrders(options)
      .catch(() => console.error('QR reconciliation unavailable; will retry.'))
      .finally(() => {
        active = null;
      });
  }
  const timer = setInterval(tick, 10000);
  tick();
  return async () => {
    clearInterval(timer);
    await active;
  };
}
