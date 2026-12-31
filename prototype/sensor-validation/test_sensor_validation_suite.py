"""--device must not produce a hardware PASS that no check backs (#156)."""
import contextlib
import io
import sys
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sensor_validation_suite as suite  # noqa: E402


class HardwareModeRefusedTest(unittest.TestCase):
    def run_main(self, *argv):
        stderr = io.StringIO()
        run_all = unittest.mock.Mock(return_value=True)
        with unittest.mock.patch.object(sys, "argv", ["sensor_validation_suite.py", *argv]), \
             unittest.mock.patch.object(suite, "run_all_tests", run_all), \
             contextlib.redirect_stderr(stderr), \
             contextlib.redirect_stdout(io.StringIO()), \
             self.assertRaises(SystemExit) as exit_info:
            suite.main()
        return exit_info.exception.code, stderr.getvalue(), run_all

    def test_full_suite_with_device_is_refused(self):
        code, err, run_all = self.run_main("--device", "AA:BB:CC:DD:EE:FF")
        self.assertNotEqual(code, 0)
        self.assertIn("real-hardware mode is not implemented", err)
        run_all.assert_not_called()

    def test_single_test_with_device_is_refused(self):
        code, err, _ = self.run_main("--test", "glucose", "--device", "AA:BB:CC:DD:EE:FF")
        self.assertNotEqual(code, 0)
        self.assertIn("real-hardware mode is not implemented", err)

    def test_simulation_still_runs(self):
        code, _, run_all = self.run_main("--sim")
        self.assertEqual(code, 0)
        run_all.assert_called_once_with(sim=True, device_addr=None)


if __name__ == "__main__":
    unittest.main()
