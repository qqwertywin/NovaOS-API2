"""
test_sandbox.py — проверка NovaOS на десктопе без окна и звука.

Запуск:
    python3 test_sandbox.py                 # nova_os.py рядом с тестом
    NOVAOS_PATH=/путь/nova_os.py python3 test_sandbox.py

Тесты работают во временной папке (fs.json, apps/, kernel.log создаются там),
реального экрана не открывают (SDL dummy).
"""
import ast
import os
import pathlib
import shutil
import tempfile
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

HERE = pathlib.Path(__file__).resolve().parent
SRC_PATH = pathlib.Path(os.environ.get("NOVAOS_PATH", HERE.parent / "nova_os.py"))

NS = {"__name__": "novaos_under_test"}
_STATE = {}


def setUpModule():
    import pygame
    _STATE["cwd"] = os.getcwd()
    _STATE["tmp"] = tempfile.mkdtemp(prefix="novaos_test_")
    os.chdir(_STATE["tmp"])
    src = SRC_PATH.read_text(encoding="utf-8")
    exec(compile(src, str(SRC_PATH), "exec"), NS)   # __main__-блок не запускается
    pygame.init()
    pygame.display.set_mode((960, 600))


def tearDownModule():
    import pygame
    pygame.quit()
    os.chdir(_STATE["cwd"])
    shutil.rmtree(_STATE["tmp"], ignore_errors=True)


def make_env():
    kernel = NS["Kernel"]()
    fs = NS["FileSystem"]()
    wm = NS["WindowManager"](kernel)
    kbd = NS["OnScreenKeyboard"]()
    return kernel, fs, wm, kbd


class StaticTests(unittest.TestCase):
    def test_source_parses(self):
        ast.parse(SRC_PATH.read_text(encoding="utf-8"))

    def test_no_import_os(self):
        tree = ast.parse(SRC_PATH.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                self.assertNotIn("os", [a.name for a in node.names])
            if isinstance(node, ast.ImportFrom):
                self.assertNotEqual(node.module, "os")


class EvalTests(unittest.TestCase):
    def test_arithmetic(self):
        self.assertEqual(NS["safe_eval"]("2+3*(4-1)"), 11.0)
        self.assertEqual(NS["safe_eval"]("10/4"), 2.5)

    def test_rejects_names_and_power(self):
        KE = NS["KernelError"]
        for bad in ["__import__('os')", "2**3", "abc", "(1"]:
            with self.assertRaises((KE, ZeroDivisionError)):
                NS["safe_eval"](bad)


class TileTests(unittest.TestCase):
    def test_sweep_stops_at_wall(self):
        m = NS["TileMap"](["#####", "#...#", "#####"], "#", 16)
        x, y, hx, hy = m.sweep(16, 16, 12, 12, 200, 0)
        self.assertTrue(hx)
        self.assertLessEqual(x + 12, 64)   # правый край касается стены, не проходит её

    def test_outside_map_is_wall(self):
        m = NS["TileMap"](["..", ".."], "#", 16)
        self.assertTrue(m.solid_at(-1, 0))


class PermissionTests(unittest.TestCase):
    def test_store_denied_without_permission(self):
        kernel, fs, wm, kbd = make_env()
        api = NS["make_api"]("t", kernel, fs, wm, kbd, frozenset())
        with self.assertRaises(NS["KernelError"]) as cm:
            api["store_get"]("k")
        self.assertEqual(cm.exception.code, NS["ErrorCode"].E602)

    def test_store_roundtrip_with_permission(self):
        kernel, fs, wm, kbd = make_env()
        api = NS["make_api"]("t2", kernel, fs, wm, kbd, frozenset({"store"}))
        self.assertTrue(api["store_set"]("k", "v"))
        self.assertEqual(api["store_get"]("k"), "v")

    def test_store_value_limit_returns_false(self):
        kernel, fs, wm, kbd = make_env()
        api = NS["make_api"]("t3", kernel, fs, wm, kbd, frozenset({"store"}))
        big = "x" * (NS["STORE_VALUE_MAX"] + 1)
        self.assertFalse(api["store_set"]("k", big))

    def test_file_write_denied_with_read_only(self):
        kernel, fs, wm, kbd = make_env()
        api = NS["make_api"]("t4", kernel, fs, wm, kbd, frozenset({"filesystem.read"}))
        with self.assertRaises(NS["KernelError"]) as cm:
            api["file_write"]("a", "text")
        self.assertEqual(cm.exception.code, NS["ErrorCode"].E602)

    def test_notify_rate_limited(self):
        kernel, fs, wm, kbd = make_env()
        api = NS["make_api"]("t5", kernel, fs, wm, kbd, frozenset({"notifications"}))
        self.assertTrue(api["notify"]("first"))
        self.assertFalse(api["notify"]("second"))


class CrashIsolationTests(unittest.TestCase):
    def test_crash_in_draw_does_not_raise(self):
        kernel, fs, wm, kbd = make_env()

        class Bad(NS["Process"]):
            NAME = "bad"

            def __init__(self):
                NS["Process"].__init__(self, kernel, wm)

            def draw(self, surf, font):
                raise RuntimeError("boom")

        b = Bad()
        self.assertIsNone(b.safe_call(b.draw, None, None))
        self.assertEqual(b.state, "crashed")

    def test_kernel_alive_after_crash(self):
        kernel, fs, wm, kbd = make_env()

        class Bad(NS["Process"]):
            NAME = "bad2"

            def __init__(self):
                NS["Process"].__init__(self, kernel, wm)

            def draw(self, surf, font):
                raise RuntimeError("boom")

        Bad().safe_call(Bad().draw, None, None)
        ok = NS["Process"](kernel, wm)
        self.assertEqual(ok.state, "running")


class WindowTests(unittest.TestCase):
    def test_user_draw_override_does_not_break_window(self):
        import pygame
        kernel, fs, wm, kbd = make_env()

        class App(NS["AppWindow"]):
            def draw(self, g):          # пользовательский draw(g) — не должен ломать окно
                pass

        w = App(kernel, wm, "t_app", "T", 320, 200, kbd=kbd)
        wm.add(w)
        font = pygame.font.Font(None, 22)
        w.draw_window(pygame.display.get_surface(), font)   # не падает
        self.assertEqual(w.state, "running")

    def test_window_limit(self):
        kernel, fs, wm, kbd = make_env()
        wm.max_windows = 2
        wins = [NS["Window"](wm, f"w{i}", 10, 10, 100, 100) for i in range(3)]
        for w in wins:
            w.visible = False      # скрытые окна, открываем через open_or_focus
        self.assertTrue(wm.open_or_focus(wins[0]))
        self.assertTrue(wm.open_or_focus(wins[1]))
        self.assertFalse(wm.open_or_focus(wins[2]))


class VerifierTests(unittest.TestCase):
    def _bad(self, src):
        with self.assertRaises(NS["KernelError"]) as cm:
            NS["verify_source"]("apps/t.py", src)
        self.assertEqual(cm.exception.code, NS["ErrorCode"].E606)

    def test_getattr_rejected(self):
        self._bad("x = getattr(object, 'x')\n")

    def test_dunder_class_rejected(self):
        self._bad("y = ().__class__.__bases__\n")

    def test_subclasses_chain_rejected(self):
        self._bad("z = ().__class__.__base__.__subclasses__()\n")

    def test_format_rejected(self):
        self._bad("s = '{0.__class__}'.format(1)\n")

    def test_import_rejected(self):
        self._bad("import os\n")

    def test_builtins_name_rejected(self):
        self._bad("b = __builtins__\n")

    def test_syntax_error_rejected(self):
        self._bad("def (:\n")

    def test_oversize_rejected(self):
        self._bad("# " + "x" * (NS["VERIFY_MAX_SOURCE"] + 10) + "\n")

    def test_ok_module_passes(self):
        good = ("APP_INFO = {'api': (2, 0), 'permissions': []}\n"
                "class A(object):\n"
                "    def __init__(self):\n"
                "        self.x = 1\n"
                "def register(api):\n"
                "    return {'name': 'A', 'window': None}\n")
        self.assertTrue(NS["verify_source"]("apps/ok.py", good))


class LoaderTests(unittest.TestCase):
    def _write_module(self, name, api_ver, body):
        os.makedirs("apps", exist_ok=True)
        src = (f"APP_INFO = {{'name': '{name}', 'api': {api_ver}, 'permissions': []}}\n"
               + body)
        pathlib.Path("apps", f"{name}.py").write_text(src, encoding="utf-8")

    def setUp(self):
        self._old_dev = NS["DEV_MODE_ALLOW_UNSIGNED"]
        NS["DEV_MODE_ALLOW_UNSIGNED"] = True
        NS["MANIFEST"].clear()

    def tearDown(self):
        NS["DEV_MODE_ALLOW_UNSIGNED"] = self._old_dev

    def test_api_too_new_rejected(self):
        self._write_module("future", "(9, 0)",
                           "def register(api):\n    return None\n")
        kernel, fs, wm, kbd = make_env()
        self.assertIsNone(NS["AppRegistry"]().load_module("future.py", kernel, wm, fs, kbd))

    def test_forbidden_module_not_executed(self):
        self._write_module("evil", "(2, 0)",
                           "def register(api):\n    x = getattr(api, 'k')\n    return None\n")
        kernel, fs, wm, kbd = make_env()
        self.assertIsNone(NS["AppRegistry"]().load_module("evil.py", kernel, wm, fs, kbd))

    def test_legacy_api_loads(self):
        self._write_module("oldapp", "(1, 2)",
                           "def register(api):\n"
                           "    class O(api['AppBase']):\n"
                           "        pass\n"
                           "    return {'name': 'Old', 'window': O('Old', 200, 150)}\n")
        kernel, fs, wm, kbd = make_env()
        entry = NS["AppRegistry"]().load_module("oldapp.py", kernel, wm, fs, kbd)
        self.assertIsNotNone(entry)
        self.assertEqual(entry["name"], "Old")


class BusTests(unittest.TestCase):
    def test_app_cannot_emit_system_event(self):
        kernel, fs, wm, kbd = make_env()
        with self.assertRaises(NS["KernelError"]):
            kernel.bus.post("sys.file_changed", {}, "app:x")

    def test_emit_rate_limit(self):
        kernel, fs, wm, kbd = make_env()
        for _ in range(NS["EVENT_RATE"]):
            kernel.bus.post("ok.ev", {"n": 1}, "app:spam")
        with self.assertRaises(NS["KernelError"]):
            kernel.bus.post("ok.ev", {"n": 1}, "app:spam")


if __name__ == "__main__":
    unittest.main(verbosity=2)
