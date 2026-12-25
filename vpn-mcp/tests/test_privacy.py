import io
import subprocess
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from vpn_status import StatusUnavailable, check_vpn_status, create_server, show


class PrivateResults(unittest.IsolatedAsyncioTestCase):
    async def test_unexpected_native_error_redacted(self):
        from mcp.server.fastmcp.exceptions import ToolError

        sentinel = "PRIVATE_TEST_VALUE"
        server = create_server()
        with patch("psutil.net_if_stats", side_effect=RuntimeError(sentinel)):
            with self.assertRaises(StatusUnavailable) as caught:
                check_vpn_status()
            self.assertIsNone(caught.exception.__context__)
            with (
                redirect_stdout(io.StringIO()) as out,
                redirect_stderr(io.StringIO()) as err,
            ):
                self.assertEqual(show(), 2)
                self.assertEqual(out.getvalue(), "")
                self.assertEqual(err.getvalue(), "VPN status unavailable\n")
                with self.assertRaises(ToolError) as failed:
                    await server.call_tool("check_vpn_status", {})
                self.assertNotIn(sentinel, str(failed.exception))

    async def test_bundled_prompts(self):
        server = create_server()
        prompts = await server.list_prompts()
        self.assertEqual(
            {p.name for p in prompts}, {"check_local_vpn", "review_vpn_integration"}
        )
        with patch("psutil.net_if_stats") as inspect:
            for prompt in prompts:
                self.assertFalse(prompt.arguments)
                result = await server.get_prompt(prompt.name, {})
                self.assertTrue(result.messages)
            inspect.assert_not_called()

    def test_config_output_has_no_system_paths(self):
        script = Path(__file__).resolve().parents[1] / "config.py"
        output = subprocess.check_output([sys.executable, str(script)], text=True)
        self.assertNotIn(sys.prefix, output)
        self.assertNotIn(str(Path.home()), output)
        self.assertIn('"vpn-status-mcp"', output)
