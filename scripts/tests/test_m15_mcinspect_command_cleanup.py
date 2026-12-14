"""Exercise the real Rust mcinspect command body with observed providers.

The complete, unchanged production module is compiled in its callback-library
configuration and linked to a C observer. The observer supplies callbacks and
real /dev/null descriptors; it does not open a McKernel device or use genuine
BFD/DWARF data. This checks command status and descriptor lifetime only, without
claiming installed/native diagnostic qualification.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]


class McinspectCommandCleanupTests(unittest.TestCase):
    def command(self, arguments):
        result = subprocess.run(arguments, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def test_command_results_and_owned_descriptor_lifetimes(self):
        rustc = os.environ.get("RUSTC") or shutil.which("rustc")
        cc = os.environ.get("CC") or shutil.which("cc")
        self.assertIsNotNone(rustc, "bind RUSTC; this behavioral check must not silently skip")
        self.assertIsNotNone(cc, "bind CC to the observer compiler")
        with tempfile.TemporaryDirectory(prefix="m15-mcinspect-cleanup-") as temporary:
            work = Path(temporary)
            module, observer = work / "mcinspect.o", work / "observer"
            self.command([rustc, "--edition=2021", "--crate-type=lib", "-C", "panic=abort",
                          "-C", "opt-level=1", "--emit=obj=" + str(module),
                          str(ROOT / "executer/user/rust/mcinspect_helpers.rs")])
            self.command([cc, "-std=c11", "-Wall", "-Wextra", "-Werror",
                          str(Path(__file__).parent / "fixtures/m15_mcinspect_command_cleanup.c"),
                          str(module), "-Wl,--gc-sections", "-o", str(observer)])

            opened = "symbols,open-device,open-kernel"
            initialized = opened + ",dwarf-init,globals"
            cleanup = ",dwarf-finish,close-kernel,close-device"
            # argv fields: help, kernel-present, ps, vtop, symbols-result,
            # failing-open(1=device/2=kernel), init-result, ps-result,
            # vtop-result, finish-result, failing-close(1=device/2=kernel),
            # descriptor-zero, missing-close-callback.
            default = [0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]
            cases = [
                ("both commands succeed", {}, 0, initialized + ",ps,vtop" + cleanup),
                ("ps only", {3: 0}, 0, initialized + ",ps" + cleanup),
                ("vtop only", {2: 0}, 0, initialized + ",vtop" + cleanup),
                ("ps error still runs requested vtop", {7: -5}, 1,
                 initialized + ",ps,vtop" + cleanup),
                ("vtop lookup failure", {8: -1}, 1, initialized + ",ps,vtop" + cleanup),
                ("positive command error", {8: 7}, 1, initialized + ",ps,vtop" + cleanup),
                ("both command errors", {7: -5, 8: -2}, 1,
                 initialized + ",ps,vtop" + cleanup),
                ("finish error still closes both", {9: -1}, 1,
                 initialized + ",ps,vtop" + cleanup),
                ("kernel close error still closes device", {10: 2}, 1,
                 initialized + ",ps,vtop" + cleanup),
                ("device close error", {10: 1}, 1, initialized + ",ps,vtop" + cleanup),
                ("command and cleanup errors", {7: -5, 9: -1, 10: 2}, 1,
                 initialized + ",ps,vtop" + cleanup),
                ("kernel open error closes device", {5: 2}, 1, opened + ",close-device"),
                ("DWARF init error closes both without finish", {6: -1}, 1,
                 opened + ",dwarf-init,close-kernel,close-device"),
                ("positive DWARF init error", {6: 1}, 1,
                 opened + ",dwarf-init,close-kernel,close-device"),
                ("device open failure owns no fd", {5: 1}, 1, "symbols,open-device"),
                ("symbols failure owns no fd", {4: -1}, 1, "symbols"),
                ("help never acquires providers", {0: 1}, 0, "usage"),
                ("missing kernel", {1: 0}, 1, "usage"),
                ("missing action", {2: 0, 3: 0}, 1, "usage"),
                ("missing cleanup callback", {12: 1}, -22, ""),
                ("valid descriptor zero", {11: 1}, 0, initialized + ",ps,vtop" + cleanup),
                ("descriptor zero on kernel open error", {5: 2, 11: 1}, 1,
                 opened + ",close-device"),
                ("descriptor zero on DWARF error", {6: -1, 11: 1}, 1,
                 opened + ",dwarf-init,close-kernel,close-device"),
            ]
            for name, changes, expected_status, expected_events in cases:
                with self.subTest(name=name):
                    arguments = default.copy()
                    for index, value in changes.items():
                        arguments[index] = value
                    output = self.command([str(observer), *map(str, arguments)])
                    lines = output.splitlines()
                    actual = json.loads(lines[-1])
                    self.assertEqual(lines[:-1], ["PID: 37"] if name == "missing action" else [])
                    self.assertEqual(actual["status"], expected_status, actual)
                    self.assertEqual(actual["events"], expected_events, actual)
                    self.assertEqual(actual["open_descriptors"], 0, actual)
                    self.assertEqual(actual["mcfd"], -1, actual)
                    self.assertEqual(actual["callback_errors"], 0, actual)


if __name__ == "__main__":
    unittest.main()
