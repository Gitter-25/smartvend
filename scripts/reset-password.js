import { createInterface } from 'node:readline/promises';
import { Writable } from 'node:stream';
import { existsSync } from 'node:fs';
import { openStore } from '../server/store.js';
import { hashPassword } from '../server/auth.js';

// Local operator recovery only; never expose this command through HTTP.
async function reset() {
  const path = process.env.DB_PATH ?? 'data/smartvend.sqlite';
  if (!process.stdin.isTTY || !existsSync(path)) {
    throw new Error('Use an interactive terminal with an existing database.');
  }
  const store = openStore(path);
  let hidden = false;
  const output = new Writable({
    write(chunk, _encoding, done) {
      if (!hidden) process.stdout.write(chunk);
      done();
    },
  });
  const prompt = createInterface({ input: process.stdin, output, terminal: true });
  try {
    const email = (await prompt.question('Admin email: ')).trim().toLowerCase();
    const user = store.get('SELECT id FROM admins WHERE email=?', email);
    if (!user) throw new Error('Administrator not found.');
    process.stdout.write('New password (hidden): ');
    hidden = true;
    const password = await prompt.question('');
    process.stdout.write('\nConfirm password (hidden): ');
    const confirm = await prompt.question('');
    hidden = false;
    process.stdout.write('\n');
    if (password !== confirm) throw new Error('Passwords do not match.');
    const hash = await hashPassword(password);
    store.atomic(() => {
      store.run('UPDATE admins SET password_hash=? WHERE id=?', hash, user.id);
      store.run('DELETE FROM sessions WHERE admin_id=?', user.id);
    });
    console.log('Password reset. Sign in again.');
  } finally {
    prompt.close();
    store.close();
  }
}
reset().catch((error) => {
  console.error(error.message);
  process.exitCode = 1;
});
