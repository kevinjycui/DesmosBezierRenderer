import os
import sys
import types
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PYPOTRACE = ROOT / "pypotrace"
sys.path.insert(0, str(PYPOTRACE))

cython_module = types.ModuleType("Cython")
cython_build_module = types.ModuleType("Cython.Build")
cython_build_module.cythonize = lambda extensions: extensions
sys.modules.setdefault("Cython", cython_module)
sys.modules.setdefault("Cython.Build", cython_build_module)

numpy_module = types.ModuleType("numpy")
numpy_module.get_include = lambda: "/tmp/numpy/include"
sys.modules.setdefault("numpy", numpy_module)

import build  # noqa: E402


class PypotraceBuildConfigTests(unittest.TestCase):
    def test_libagg_include_dir_points_at_parent_include_dir(self):
        flags = build.normalize_libagg_cflags(
            ["-I/opt/homebrew/Cellar/libagg/2.5_1/include/agg2"]
        )

        self.assertIn("-I/opt/homebrew/Cellar/libagg/2.5_1/include", flags)
        self.assertNotIn("-I/opt/homebrew/Cellar/libagg/2.5_1/include/agg2", flags)

    @unittest.skipUnless(sys.platform == "darwin", "macOS-specific build flags")
    def test_macos_archflags_are_limited_to_current_machine_architecture(self):
        original = os.environ.get("ARCHFLAGS")
        try:
            os.environ["ARCHFLAGS"] = "-arch arm64 -arch x86_64"

            build.configure_macos_arch()

            self.assertEqual(os.environ["ARCHFLAGS"], f"-arch {os.uname().machine}")
        finally:
            if original is None:
                os.environ.pop("ARCHFLAGS", None)
            else:
                os.environ["ARCHFLAGS"] = original


if __name__ == "__main__":
    unittest.main()
