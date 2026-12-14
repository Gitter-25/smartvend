import { useState } from 'react';
import { Navigate, useNavigate } from 'react-router-dom';
import { useAuth } from '../data/AuthContext';
import PageHeading from '../components/PageHeading';
import Button from '../components/Button';
import Input from '../components/Input';

// Let a signed-in administrator update their own password.
export default function ChangePassword() {
  const auth = useAuth();
  const navigate = useNavigate();
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');

  // Validate the new password and submit it to the existing protected API.
  async function savePassword(event) {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.currentTarget));
    setMessage('');
    if (data.password !== data.confirm) {
      return setMessage('Passwords do not match');
    }
    if (data.password === data.currentPassword) {
      return setMessage('Choose a different new password');
    }
    setBusy(true);
    try {
      await auth.changePassword(data);
    } catch (error) {
      setMessage(error.message);
    } finally {
      setBusy(false);
    }
  }

  if (auth.demoMode) {
    return <Navigate to="/dashboard" replace />;
  }

  return (
    <>
      <PageHeading
        title="Change Password"
        description="Update your administrator password using your current password."
      />
      <section className="card slot-editor">
        <form onSubmit={savePassword}>
          <Input
            label="Current password"
            id="current-password"
            name="currentPassword"
            type="password"
            autoComplete="current-password"
            maxLength={128}
            required
          />
          <Input
            label="New password (12–128 characters)"
            id="change-password"
            name="password"
            type="password"
            autoComplete="new-password"
            minLength={12}
            maxLength={128}
            required
          />
          <Input
            label="Confirm new password"
            id="change-confirm"
            name="confirm"
            type="password"
            autoComplete="new-password"
            maxLength={128}
            required
          />
          <p className="helper-text">
            You will need to sign in again after changing your password.
          </p>
          <Button type="submit" disabled={busy}>
            {busy ? 'Changing…' : 'Change Password'}
          </Button>
          <Button className="secondary" disabled={busy} onClick={() => navigate('/dashboard')}>
            Cancel
          </Button>
        </form>
        {message && (
          <p className="form-message" role="alert">
            {message}
          </p>
        )}
      </section>
    </>
  );
}
