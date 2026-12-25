// Local Node/Electron main process only. No shell or visitor data.
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';

const execute = promisify(execFile);

export async function checkVpnStatus(executable = 'vpn-status') {
  try {
    const { stdout } = await execute(executable, [], {
      timeout: 10000, windowsHide: true, maxBuffer: 1024,
    });
    const label = stdout.trim();
    if (label === 'Connected' || label === 'Not connected') return label;
  } catch {
    // Never propagate local environment details to the UI.
  }
  throw new Error('VPN status unavailable');
}
