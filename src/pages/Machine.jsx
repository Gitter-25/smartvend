import { useEffect, useState, useRef } from 'react';
import { api, apiResult, demoMode } from '../lib/api';
import { useData } from '../data/AppData';
import PageHeading from '../components/PageHeading';
import Button from '../components/Button';
import Icon from '../components/Icon';
import StatusBadge from '../components/StatusBadge';

// Show machine contact and allow explicit reconciliation of uncertain dispensing.
export default function Machine() {
  const [seen, setSeen] = useState(null);
  // Store the latest machine connection information.
  const [connectionStatus, setConnectionStatus] = useState('unknown');
  const [contactAge, setContactAge] = useState(null);
  const [offlineTimeout, setOfflineTimeout] = useState(90000);
  const [jobs, setJobs] = useState([]);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [refreshing, setRefreshing] = useState(false);
  const { loadData } = useData();
  // Prevent multiple status requests from running together.
const refreshInProgress = useRef(false);

  // Convert backend connection states into readable labels.
  const connectionLabels = {
    online: 'Online',
    offline: 'Offline',
    not_connected: 'Not connected',
    unknown: 'Unknown',
  };

  // Assign a color to each connection state.
  const connectionColors = {
    online: '#16a34a',
    offline: '#dc2626',
    not_connected: '#64748b',
    unknown: '#d97706',
  };

  // Read unresolved jobs; no timeout automatically refunds or repeats a dispense.
  // Retrieve the latest machine status and unresolved jobs.
// Retrieve the latest machine status and unresolved jobs.
async function refresh(automatic = false) {
  // Prevent overlapping requests.
  if (demoMode || refreshInProgress.current) {
    return;
  }

  refreshInProgress.current = true;

  // Show the loading indicator only for manual refresh.
  if (!automatic) {
    setRefreshing(true);
  }

  try {
    const data = await api('/machine');

    // Update device contact and unresolved jobs.
    setSeen(data.last_seen);
    setJobs(data.jobs);

    // Update machine connection information.
    setConnectionStatus(
      data.connection_status ?? 'unknown',
    );

    setContactAge(data.contact_age_ms ?? null);
    setOfflineTimeout(
      data.offline_timeout_ms ?? 90000,
    );

    setError('');
  } catch (failure) {
    // Mark the connection as unknown when the API fails.
    setConnectionStatus('unknown');
    setContactAge(null);
    setError(failure.message);
  } finally {
    // Allow the next status request.
    refreshInProgress.current = false;
    setRefreshing(false);
  }
}
// Load machine status and refresh it every five seconds.
useEffect(() => {
  if (demoMode) {
    return;
  }

  // Retrieve the initial machine status.
  refresh();

  // Automatically retrieve updated status.
  const interval = setInterval(() => {
    refresh(true);
  }, 5000);

  // Stop automatic refresh when leaving the page.
  return () => {
    clearInterval(interval);
  };
}, []);

  // Record the checked physical outcome and let the backend settle it once.
  async function resolve(event, job) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setBusy(true);
    try {
      const { error } = await apiResult('/resolve', {
        request_id: job.id,
        dispensed: form.get('outcome') === 'yes',
        reason: form.get('reason').trim(),
      });
      if (error) {
        throw error;
      }
      await refresh();
      await loadData();
    } catch (failure) {
      setError(failure.message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <>
      <PageHeading
        title="Machine status"
        description="Device contact and recovery for a two-slot ESP32-S3 machine."
      />
      <section className="card">
        {/* Display the latest device contact and connection status. */}
        <div>
          <h3>Last device contact</h3>

          <p>{seen ? new Date(seen).toLocaleString() : 'No device contact recorded'}</p>

          <p
            style={{
              color: connectionColors[connectionStatus] ?? connectionColors.unknown,
              fontWeight: 600,
            }}
          >
            {connectionLabels[connectionStatus] ?? 'Unknown'}
          </p>

          <p>
            Time since last contact:{' '}
            {contactAge === null ? 'Unavailable' : `${Math.floor(contactAge / 1000)} seconds`}
          </p>

              <p>Offline timeout: {offlineTimeout / 1000} seconds</p>

    <p>Status updates automatically every 5 seconds.</p>

          
          
        </div>
        {/* Explain the meaning and limitations of machine connectivity. */}
        <p className="scope-note">
          Connection status is based on recent authenticated device contact. Software test requests
          can also update this status. RFID and button hardware testing has been completed.
          Dispensing is currently simulated.
        </p>
        <p role="status">{error}</p>
      </section>
      <section className="card">
        <h3>Unresolved dispensing</h3>
        <p>
          Stop the device and inspect the output before resolving. An unknown result must remain
          pending. Resume the device only after it clears the resolved job.
        </p>
        {!jobs.length && !error && !refreshing && (
          <div className="empty-state">
            <Icon name="check" size={28} />
            <h4>No unresolved jobs{demoMode ? ' in this preview' : ''}</h4>
            <p>Orders awaiting payment, a dispense outcome, or a refund will appear here.</p>
          </div>
        )}
        {jobs.map((job) => (
          <form className="job-form" key={job.id} onSubmit={(event) => resolve(event, job)}>
            <div className="section-heading">
              <h4>
                {job.transactions?.product_name} · Slot {job.transactions?.slot_id}
              </h4>
              <StatusBadge>{job.state}</StatusBadge>
            </div>
            <p className="reference">{job.id}</p>
            <p>{job.transactions?.payment_method}</p>
            {['AwaitingPayment', 'RefundPending'].includes(job.state) ? (
              <p>
                Continue payment or refund recovery on the <a href="/qr">QR page</a>.
              </p>
            ) : (
              <>
                <label>
                  Confirmed outcome
                  <select name="outcome" required disabled={busy}>
                    <option value="">Select after inspection</option>
                    {job.state === 'Dispensing' && (
                      <option value="yes">Item dispensed — keep charge</option>
                    )}
                    <option value="no">No item dispensed — restore stock and settle payment</option>
                  </select>
                </label>
                <label>
                  Inspection note
                  <input name="reason" required minLength={3} maxLength={200} disabled={busy} />
                </label>
                <label>
                  <input type="checkbox" required disabled={busy} /> Device stopped and physical
                  outcome checked
                </label>
                <Button type="submit" disabled={busy}>
                  Record confirmed outcome
                </Button>
              </>
            )}
          </form>
        ))}
      </section>
    </>
  );
}
