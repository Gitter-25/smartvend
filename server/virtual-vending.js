// The prototype has no actuator. Persist the virtual marker before completion.
// A restart resumes only jobs explicitly started by this worker.
export function advanceVirtualVending(store, time = Date.now()) {
  const job = store.get(
    `SELECT id,state,updated_at,resolution_note FROM vend_jobs
     WHERE state IN ('Authorized','Dispensing') ORDER BY created_at LIMIT 1`,
  );
  if (!job) return;
  if (job.state === 'Authorized') {
    store.operation('start_virtual_vend', { request_id: job.id });
  } else if (
    job.resolution_note === 'Virtual dispensing in progress' &&
    time - Date.parse(job.updated_at) >= 6000
  ) {
    store.operation('finish_vend', {
      request_id: job.id,
      dispensed: true,
      reason: 'Virtual dispensing completed; no physical item released',
    });
  }
}
