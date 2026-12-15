import os
import subprocess
import unittest
from unittest.mock import Mock, call, patch

import launcher


class BackendLaunchTests(unittest.TestCase):
    def test_pythonw_uses_python_with_new_console(self):
        executable = os.path.join('C:\\', 'Python', 'pythonw.exe')
        with patch.object(launcher, 'FROZEN', False), \
                patch.object(launcher.sys, 'executable', executable), \
                patch.object(launcher.subprocess, 'Popen') as popen:
            launcher.start_backend()
        popen.assert_called_once_with(
            [os.path.join('C:\\', 'Python', 'python.exe'), os.path.join(launcher.HERE, 'app.py')],
            cwd=launcher.HERE,
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )

    def test_frozen_backend_uses_new_console(self):
        with patch.object(launcher, 'FROZEN', True), \
                patch.object(launcher.subprocess, 'Popen') as popen:
            launcher.start_backend()
        popen.assert_called_once_with(
            [launcher.sys.executable, '--backend'],
            cwd=launcher.HERE,
            creationflags=subprocess.CREATE_NEW_CONSOLE,
        )

    def test_running_server_is_reused(self):
        with patch.object(launcher, 'is_up', return_value=True), \
                patch.object(launcher, 'start_backend') as start, \
                patch.object(launcher.webbrowser, 'open') as browser:
            launcher.main()
        start.assert_not_called()
        browser.assert_called_once_with(launcher.URL)

    def test_new_backend_starts_before_waiting_and_opening_browser(self):
        steps = Mock()
        with patch.object(launcher, 'is_up', side_effect=[False, True]), \
                patch.object(launcher, 'start_backend', steps.start), \
                patch.object(launcher, 'play_until_ready', steps.wait), \
                patch.object(launcher.webbrowser, 'open', steps.open):
            launcher.main()
        self.assertEqual(steps.mock_calls, [call.start(), call.wait(), call.open(launcher.URL)])


if __name__ == '__main__':
    unittest.main()
