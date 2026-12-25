import { test } from 'node:test';
import assert from 'node:assert/strict';
import { checkVpnStatus } from './status.mjs';

test('installed CLI returns one status', async () => {
  assert.ok(['Connected', 'Not connected'].includes(await checkVpnStatus()));
});

test('missing installation does not turn into a negative result', async () => {
  await assert.rejects(checkVpnStatus('missing-vpn-status-test-bin'), {message: 'VPN status unavailable'});
});
