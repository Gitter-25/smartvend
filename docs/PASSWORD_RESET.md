# Admin password recovery

Signed-in administrators can change their password using Reset Password in the workspace. Enter the current password and a matching new password of 12–128 characters. All sessions are revoked.

The login page Reset Password button displays local recovery instructions. For forgotten passwords, a trusted local server operator should stop the backend, back up the database, run `npm run reset-password` in the project directory, enter the administrator email and new password twice, then restart the backend. No email service or public reset endpoint is required. Keep database and terminal access restricted.

Test incorrect current password, mismatched confirmation, short password, successful change, old password rejection, new login, session revocation and local recovery before acceptance.
