# Admin password recovery

Signed-in administrators can change their password using Reset Password in the workspace. Enter the current password and a matching new password of 12–128 characters. All sessions are revoked.

For forgotten passwords, a trusted local server operator should stop the backend, back up the database, run `npm run reset-password` in the project directory, enter the administrator email and new password twice, then restart the backend. No email service or public reset endpoint is required. Keep database and terminal access restricted.

Test incorrect current password, mismatched confirmation, short password, successful change, old password rejection, new login, session revocation and local recovery before acceptance.

## Browser recovery

Generate a private random code with `node -e "console.log(require('node:crypto').randomBytes(32).toString('hex'))"`. Set ADMIN_RECOVERY_CODE to that value in the private .env.server file and restart the backend. Keep the code offline and never commit it. The login Reset Password form requires email, code and matching new passwords. Recovery is disabled without a configured code. The code is reusable until rotated by the operator; rotate it after use. Use only localhost or HTTPS. The terminal recovery command remains available.
