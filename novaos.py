# ===== [ИМПОРТЫ] =====
import sys
import builtins
import json
import math
import time
import hashlib
import traceback
import ast
import re
import pygame
import numpy as np


# ===== [НАСТРОЙКИ] =====
W, H = 960, 600
FPS = 60
FS_FILE = "fs.json"
FS_BAK = "fs.json.bak"
FS_HASH = "fs.sha256"
WM_FILE = "wm.json"
BOOT_CFG = "boot.json"
BOOT_BAK = "boot.json.bak"
KERNEL_LOG = "kernel.log"
APPS_DIR = "apps"
APPS_INDEX = "apps/index.json"
APPS_MANIFEST = "apps/manifest.json"
TASKBAR_H = 40
TITLE_H = 30
CALC_MAX_LEN = 24
CALC_MAX_ABS = 1e15
SETMODE_RETRIES = 2
MEM_LIMIT_BYTES = 64 * 1024
CLIP_MAX = 2000
CLEAR_CONFIRM_SEC = 3.0
REPEAT_DELAY = 0.45
REPEAT_RATE = 0.05
DRAG_INERTIA = 0.92
DRAG_MIN_SPEED = 0.5
WATCHDOG_MS = 50
WATCHDOG_WARN_EVERY = 1.0
DEFAULT_MAX_WINDOWS = 6
ICON_W, ICON_H = 90, 84
ICON_PX = 56
ICON_X, ICON_Y0, ICON_STEP = 30, 30, 100
ICON_COL_GAP = 20
START_ITEM_H = 28
START_PAD = 10
SHOW_FPS = False
UI_LANG = "ru"  # ru | en — язык системных подсказок
AUDIO_ENABLED = True
# логическое разрешение всегда W×H; окно может быть любым — контент растягивается
MIN_WINDOW_W, MIN_WINDOW_H = 640, 400


# ===== [ЦВЕТА И СТИЛЬ] =====
# современная тёмная палитра (по умолчанию); темы ниже
BG_TOP = (22, 24, 32)
BG_BOT = (12, 14, 20)
TASKBAR = (18, 20, 28)
ACCENT = (110, 168, 254)
ACCENT_SOFT = (80, 130, 210)
ACCENT2 = (120, 200, 170)
TEXT = (236, 240, 246)
DIM = (120, 128, 142)
WIN_BG = (28, 31, 40)
WIN_BAR = (36, 40, 52)
WIN_BAR_OFF = (30, 33, 42)
BTN = (42, 46, 58)
BTN_HOT = (56, 64, 82)
RED = (240, 110, 120)
YELLOW = (240, 196, 96)
GREEN = (110, 210, 150)
KEY_BG = (36, 40, 52)
PANIC_BG = (90, 28, 36)
START_MENU_ITEMS = ["Редактор", "Файлы", "Калькулятор", "Журнал", "Тема", "Выход"]

# кэш фона рабочего стола (градиент дорогой построчно — кэшируем)
_DESKTOP_BG = {"key": None, "surf": None}


def _desktop_bg_surface():
    key = (BG_TOP, BG_BOT, W, H)
    if _DESKTOP_BG["key"] == key and _DESKTOP_BG["surf"] is not None:
        return _DESKTOP_BG["surf"]
    strip = pygame.Surface((1, H))
    for y in range(H):
        t = y / max(1, H - 1)
        col = (
            int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t),
            int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t),
            int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t),
        )
        strip.set_at((0, y), col)
    surf = pygame.transform.scale(strip, (W, H))
    _DESKTOP_BG["key"] = key
    _DESKTOP_BG["surf"] = surf
    return surf


# ===== [ТЕМЫ ОФОРМЛЕНИЯ] =====
THEMES = {
    "ночь": {
        "BG_TOP": (22, 24, 32), "BG_BOT": (12, 14, 20), "TASKBAR": (18, 20, 28),
        "ACCENT": (110, 168, 254), "ACCENT_SOFT": (80, 130, 210), "ACCENT2": (120, 200, 170),
        "TEXT": (236, 240, 246), "DIM": (120, 128, 142),
        "WIN_BG": (28, 31, 40), "WIN_BAR": (36, 40, 52), "WIN_BAR_OFF": (30, 33, 42),
        "BTN": (42, 46, 58), "BTN_HOT": (56, 64, 82), "KEY_BG": (36, 40, 52),
        "RED": (240, 110, 120), "YELLOW": (240, 196, 96), "GREEN": (110, 210, 150),
    },
    "светлая": {
        "BG_TOP": (244, 246, 250), "BG_BOT": (228, 232, 240), "TASKBAR": (255, 255, 255),
        "ACCENT": (47, 120, 255), "ACCENT_SOFT": (90, 140, 230), "ACCENT2": (40, 170, 130),
        "TEXT": (28, 32, 40), "DIM": (120, 128, 140),
        "WIN_BG": (255, 255, 255), "WIN_BAR": (245, 247, 250), "WIN_BAR_OFF": (238, 241, 246),
        "BTN": (236, 240, 246), "BTN_HOT": (220, 228, 240), "KEY_BG": (242, 245, 250),
        "RED": (230, 80, 90), "YELLOW": (220, 170, 50), "GREEN": (50, 170, 110),
    },
    "серая": {
        "BG_TOP": (48, 50, 56), "BG_BOT": (34, 36, 42), "TASKBAR": (40, 42, 48),
        "ACCENT": (160, 170, 190), "ACCENT_SOFT": (130, 140, 160), "ACCENT2": (130, 180, 160),
        "TEXT": (230, 232, 236), "DIM": (130, 134, 142),
        "WIN_BG": (56, 58, 64), "WIN_BAR": (66, 68, 76), "WIN_BAR_OFF": (60, 62, 68),
        "BTN": (70, 74, 82), "BTN_HOT": (86, 90, 100), "KEY_BG": (62, 66, 74),
        "RED": (220, 120, 120), "YELLOW": (220, 190, 120), "GREEN": (140, 190, 150),
    },
    "оранж": {
        "BG_TOP": (36, 22, 18), "BG_BOT": (22, 14, 12), "TASKBAR": (30, 18, 14),
        "ACCENT": (255, 150, 80), "ACCENT_SOFT": (220, 120, 60), "ACCENT2": (140, 200, 150),
        "TEXT": (250, 236, 224), "DIM": (160, 130, 110),
        "WIN_BG": (48, 30, 24), "WIN_BAR": (64, 40, 30), "WIN_BAR_OFF": (54, 34, 26),
        "BTN": (70, 44, 34), "BTN_HOT": (96, 58, 42), "KEY_BG": (60, 38, 30),
        "RED": (230, 110, 100), "YELLOW": (240, 190, 100), "GREEN": (140, 200, 140),
    },
}
THEME_ORDER = list(THEMES.keys())
DEFAULT_THEME = "ночь"


def set_theme(name):
    if name not in THEMES:
        raise KernelError(ErrorCode.E103, f"тема {name}")
    globals().update(THEMES[name])
    _DESKTOP_BG["key"] = None
    _DESKTOP_BG["surf"] = None
    return name


# ===== [КОДЫ ОШИБОК ЯДРА] =====
class ErrorCode:
    E100 = ("E100", "BOOT_CONFIG_MISSING", "Конфиг загрузчика не найден")
    E101 = ("E101", "BOOT_CONFIG_BROKEN", "boot.json повреждён (ошибка JSON)")
    E102 = ("E102", "BOOT_CONFIG_TYPE", "Неверный тип или значение в boot.json")
    E103 = ("E103", "BOOT_STEP_UNKNOWN", "Неизвестный или отсутствующий шаг загрузки")
    E200 = ("E200", "FS_MOUNT_FAILED", "Не удалось смонтировать fs.json")
    E201 = ("E201", "FS_BROKEN", "fs.json повреждён или не совпал хеш")
    E202 = ("E202", "FS_WRITE_FAILED", "Не удалось записать файл")
    E203 = ("E203", "FS_PATH_INVALID", "Путь файла не найден")
    E300 = ("E300", "WM_INIT_FAILED", "Менеджер окон не запустился")
    E301 = ("E301", "WM_LAYOUT_WRITE", "Не удалось сохранить раскладку")
    E400 = ("E400", "UI_INIT_FAILED", "Интерфейс не собрался")
    E500 = ("E500", "APP_CALC_OVERFLOW", "Переполнение калькулятора")
    E501 = ("E501", "APP_CALC_SYNTAX", "Ошибка в выражении")
    E502 = ("E502", "APP_CALC_DIV_ZERO", "Деление на ноль")
    E503 = ("E503", "APP_EDITOR_LIMIT", "Превышен лимит строки редактора")
    E504 = ("E504", "APP_FILES_LIMIT", "Слишком много файлов в папке")
    E600 = ("E600", "PROC_CRASHED", "Приложение упало, ядро работает")
    E601 = ("E601", "MEM_LIMIT", "Превышен лимит памяти приложения")
    E602 = ("E602", "MEM_ACCESS", "Нет права на операцию")
    E603 = ("E603", "PROC_TIMEOUT", "Приложение не ответило за кадр")
    E604 = ("E604", "PATH_DENIED", "Путь вне разрешённой папки приложения")
    E605 = ("E605", "WM_LIMIT", "Достигнут лимит открытых окон")
    E606 = ("E606", "APP_MODULE", "Модуль приложения не загрузился")
    E607 = ("E607", "EVENT_LIMIT", "Слишком много событий или очередь переполнена")
    E900 = ("E900", "KERNEL_UNKNOWN", "Неизвестная ошибка ядра")
    E901 = ("E901", "KERNEL_PANIC", "Критический сбой ядра")


class KernelError(Exception):
    def __init__(self, code, detail=""):
        self.code = code
        self.detail = detail
        super().__init__(f"{code[0]} {code[1]}: {detail}")


# ===== [ЖУРНАЛ ЯДРА (JSON-LINES)] =====
LOG_LEVEL = "INFO"
_LEVEL_RANK = {"INFO": 0, "WARN": 1, "ERROR": 2}


def klog(level, code, detail=""):
    if _LEVEL_RANK.get(level, 0) < _LEVEL_RANK.get(LOG_LEVEL, 0):
        return
    line = json.dumps({"t": round(time.time(), 2), "lvl": level,
                       "code": code[0] if code else "", "name": code[1] if code else "",
                       "detail": str(detail)}, ensure_ascii=False)
    try:
        with open(KERNEL_LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except OSError:
        pass


# ===== [ФАЙЛЫ: ЧТЕНИЕ, ЗАПИСЬ, SHA-256] =====

def _ensure_dir(path):
    # mkdir -p без import os (для iOS/ограниченных рантаймов)
    path = str(path).replace("\\", "/").strip("/")
    if not path:
        return
    cur = ""
    for part in path.split("/"):
        if not part or part == ".":
            continue
        cur = part if not cur else (cur + "/" + part)
        try:
            # если уже есть как файл/папка — ок; mkdir через pathlib если есть
            with open(cur, "rb"):
                pass
        except FileNotFoundError:
            try:
                import pathlib
                pathlib.Path(cur).mkdir(exist_ok=True)
            except Exception:
                # последний шанс: pygame не создаёт папки; просто пробуем pathlib parents
                try:
                    import pathlib
                    pathlib.Path(cur).mkdir(parents=True, exist_ok=True)
                except Exception as e:
                    raise KernelError(ErrorCode.E202, f"mkdir {cur}: {e}")
        except IsADirectoryError:
            pass
        except Exception:
            # на части платформ open(dir) даёт PermissionError — считаем что папка есть
            pass


def _read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def _read_json(path):
    return json.loads(_read_text(path))


def _write_text(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def _dump_canonical(data):
    return json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True)


def _write_json_atomic(path, data):
    try:
        _write_text(path, _dump_canonical(data))
    except OSError as e:
        raise KernelError(ErrorCode.E202, str(e))


def _sha256_of_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def file_sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def verify_fs_text(text, hash_path=FS_HASH):
    try:
        expected = _read_text(hash_path).strip()
    except FileNotFoundError:
        return None
    return expected == _sha256_of_text(text)


# ===== [ФАЙЛОВАЯ СИСТЕМА (JSON-ДЕРЕВО, С ВОССТАНОВЛЕНИЕМ)] =====
DEFAULT_FS = {
    "readme.txt": "Добро пожаловать в NovaOS!\nДвойной тап по папке откроет её.",
    "notes.txt": "Заметки:\n- попробуй текстовый редактор\n- файлы сохраняются в fs.json",
    "docs": {"todo.txt": "- сделать WM\n- сделать FS"},
}


class FileSystem:
    def __init__(self, path=FS_FILE, bak=FS_BAK, kernel=None):
        self.path = path
        self.bak = bak
        self.kernel = kernel
        self.recovered = False
        self.root = self._load()

    def _exists(self, path):
        try:
            with open(path, "rb"):
                return True
        except FileNotFoundError:
            return False

    def _load(self):
        try:
            text = _read_text(self.path)
            data = json.loads(text)
            if not isinstance(data, dict):
                raise ValueError("корень fs.json не словарь")
            ok = verify_fs_text(text)
            if ok is False:
                raise ValueError("контрольная сумма не совпала")
            if ok is None:
                _write_text(FS_HASH, _sha256_of_text(text))
            return data
        except FileNotFoundError:
            pass
        except (json.JSONDecodeError, ValueError) as e:
            klog("WARN", ErrorCode.E201, f"основной fs.json: {e}")
        except OSError as e:
            raise KernelError(ErrorCode.E200, str(e))

        try:
            text = _read_text(self.bak)
            data = json.loads(text)
            if verify_fs_text(text, FS_HASH + ".bak") is False:
                raise ValueError("хеш .bak не совпал")
            self.recovered = True
            self._commit(data)
            return data
        except (FileNotFoundError, json.JSONDecodeError, ValueError, OSError):
            pass

        if not self._exists(self.path) and not self._exists(self.bak):
            data = json.loads(json.dumps(DEFAULT_FS))
            self._commit(data)
            return data
        raise KernelError(ErrorCode.E201, "основной и резервный fs.json не проверены")

    def _commit(self, data):
        # запись с проверкой: пишем, перечитываем, сверяем хеш; при расхождении откатываем
        text = _dump_canonical(data)
        try:
            old = _read_text(self.path) if self._exists(self.path) else None
        except OSError as e:
            raise KernelError(ErrorCode.E202, f"чтение перед записью: {e}")
        try:
            _write_text(self.path, text)
            if _sha256_of_text(_read_text(self.path)) != _sha256_of_text(text):
                raise OSError("проверка после записи не совпала")
        except OSError as e:
            klog("ERROR", ErrorCode.E202, f"fs.json: {e}, откат")
            if old is not None:
                try:
                    _write_text(self.path, old)
                except OSError:
                    pass
            raise KernelError(ErrorCode.E202, str(e))
        # только после успешной проверки обновляем резервную копию и хеш
        try:
            if old is not None:
                _write_text(self.bak, old)
                _write_text(FS_HASH + ".bak", _sha256_of_text(old))
            _write_text(FS_HASH, _sha256_of_text(text))
        except OSError as e:
            raise KernelError(ErrorCode.E202, str(e))

    def save(self):
        self._commit(self.root)

    def get_node(self, path):
        node = self.root
        for part in path:
            if not isinstance(node, dict) or part not in node:
                return None
            node = node[part]
        return node

    def listdir(self, path):
        node = self.get_node(path)
        if not isinstance(node, dict):
            return []
        dirs = sorted(k for k, v in node.items() if isinstance(v, dict))
        files = sorted(k for k, v in node.items() if not isinstance(v, dict))
        return [(n, True) for n in dirs] + [(n, False) for n in files]

    def read(self, path):
        node = self.get_node(path)
        return node if isinstance(node, str) else ""

    def write(self, path, content):
        ok_path = isinstance(path, (list, tuple)) and len(path) > 0 and all(
            isinstance(p, str) and p not in ("", ".", "..") and "/" not in p and "\\" not in p
            for p in path)
        if not ok_path:
            raise KernelError(ErrorCode.E203, repr(path))
        if not isinstance(content, str) or len(content) > 20000:
            raise KernelError(ErrorCode.E601, "содержимое: строка до 20000 символов")
        parent = self.get_node(list(path[:-1]))
        name = path[-1]
        if not isinstance(parent, dict) or isinstance(parent.get(name), dict):
            raise KernelError(ErrorCode.E203, "/".join(path))
        existed = name in parent
        old = parent.get(name)
        parent[name] = content
        try:
            self.save()
        except KernelError:
            if existed:
                parent[name] = old
            else:
                del parent[name]
            raise

    def mkfile(self, folder, name):
        parent = self.get_node(folder)
        if isinstance(parent, dict) and name not in parent:
            parent[name] = ""
            self.save()
            return True
        return False

    def mkdir(self, folder, name):
        parent = self.get_node(folder)
        if isinstance(parent, dict) and name not in parent:
            parent[name] = {}
            self.save()
            return True
        return False

    def delete(self, folder, name):
        parent = self.get_node(folder)
        if isinstance(parent, dict) and name in parent:
            del parent[name]
            self.save()
            return True
        return False


# ===== [ЭКРАННАЯ КЛАВИАТУРА (С ПОВТОРОМ И СТРЕЛКАМИ)] =====
class OnScreenKeyboard:
    BOTTOM = ["123", "RU/EN", "←", "пробел", "→", "DEL", "ENTER", "скрыть"]
    NUM_BOTTOM = ["abc", "RU/EN", "←", "пробел", "→", "DEL", "ENTER", "скрыть"]
    ROWS_RU = [
        list("йцукенгшщзх"),
        list("фывапролджэ"),
        list("ячсмитьбю"),
        BOTTOM,
    ]
    ROWS_EN = [
        list("qwertyuiop"),
        list("asdfghjkl"),
        list("zxcvbnm,."),
        BOTTOM,
    ]
    ROWS_NUM = [
        list("1234567890"),
        list("-/:;()$&@\""),
        list(".,?!'*+"),
        NUM_BOTTOM,
    ]
    KEY_H = 40
    GAP = 4
    WIDE = ("пробел", "скрыть", "ENTER")

    def __init__(self):
        self.visible = False
        self.numeric = False
        self.lang = "ru"
        self.onkey = None
        self.held = None
        self.held_t = 0.0
        self.last_rep = 0.0

    def rows(self):
        if self.numeric:
            return self.ROWS_NUM
        return self.ROWS_EN if self.lang == "en" else self.ROWS_RU

    def area(self):
        h = len(self.rows()) * (self.KEY_H + self.GAP) + self.GAP
        return pygame.Rect(0, H - TASKBAR_H - h, W, h)

    def key_rects(self):
        result = []
        area = self.area()
        y = area.y + self.GAP
        for row in self.rows():
            widths = [2 if k in self.WIDE else 1 for k in row]
            unit = (area.w - self.GAP * (len(row) + 1)) / sum(widths)
            x = area.x + self.GAP
            for k, wu in zip(row, widths):
                w = int(unit * wu)
                result.append((k, pygame.Rect(x, y, w, self.KEY_H)))
                x += w + self.GAP
            y += self.KEY_H + self.GAP
        return result

    def draw(self, surf, font):
        if not self.visible:
            return
        pygame.draw.rect(surf, TASKBAR, self.area())
        for k, r in self.key_rects():
            color = ACCENT_SOFT if k == "скрыть" else KEY_BG
            pygame.draw.rect(surf, color, r, border_radius=6)
            pygame.draw.rect(surf, ACCENT, r, 1, border_radius=6)
            t = font.render(k, True, TEXT)
            surf.blit(t, t.get_rect(center=r.center))

    def hit(self, pos):
        if not self.visible or not self.area().collidepoint(pos):
            return False
        for k, r in self.key_rects():
            if r.collidepoint(pos):
                self._press(k)
                self.held = k
                self.held_t = time.time()
                self.last_rep = self.held_t
                break
        return True

    def release(self):
        self.held = None

    def tick(self):
        if self.held is None or self.held in ("скрыть", "123", "abc", "RU/EN"):
            return
        now = time.time()
        if now - self.held_t < REPEAT_DELAY:
            return
        if now - self.last_rep >= REPEAT_RATE:
            self._press(self.held, repeat=True)
            self.last_rep = now

    def _press(self, k, repeat=False):
        if k == "скрыть":
            self.visible = False
        elif k in ("123", "abc"):
            if not repeat:
                self.numeric = not self.numeric
        elif k == "RU/EN":
            if not repeat:
                self.lang = "en" if self.lang == "ru" else "ru"
        elif k == "пробел":
            self._emit(" ")
        elif k == "DEL":
            self._emit("backspace")
        elif k == "ENTER":
            self._emit("enter")
        elif k == "←":
            self._emit("left")
        elif k == "→":
            self._emit("right")
        else:
            self._emit(k)

    def _emit(self, value):
        if self.onkey:
            self.onkey(value)


# ===== [ЯДРО: ПАМЯТЬ ПРОЦЕССА (ВИРТУАЛЬНАЯ, ВМЕСТО MMU)] =====
class Memory:
    def __init__(self, owner):
        self.owner = owner
        self._heap = {}
        self._size = 0

    def get(self, key, default=None):
        return self._heap.get(key, default)

    def set(self, key, value):
        old = len(json.dumps(self._heap.get(key, ""), ensure_ascii=False))
        new = len(json.dumps(value, ensure_ascii=False))
        if self._size - old + new > MEM_LIMIT_BYTES:
            raise KernelError(ErrorCode.E601, f"{self.owner}: {self._size + new} байт")
        self._heap[key] = value
        self._size += new - old

    def used(self):
        return self._size

    def clear(self):
        self._heap = {}
        self._size = 0


# ===== [ПРАВА ПРИЛОЖЕНИЙ (ТАБЛИЦА ДОСТУПА)] =====
PERMISSIONS = {
    "fs.read": ["editor", "files", "logviewer"],
    "fs.write": ["editor", "files"],
    "fs.del": ["files"],
    "log.read": ["logviewer"],
    "log.clear": ["logviewer"],
    "ui.draw": ["calc", "editor", "files", "logviewer"],
}


class Access:
    @staticmethod
    def check(app_name, perm):
        if app_name not in PERMISSIONS.get(perm, []):
            raise KernelError(ErrorCode.E602, f"{app_name} -> {perm}")

    @staticmethod
    def granted(app_name, perm):
        return app_name in PERMISSIONS.get(perm, [])


# ===== [WATCHDOG: КОНТРОЛЬ ВРЕМЕНИ КАДРА] =====
class Watchdog:
    def __init__(self):
        self.last_warn = {}

    def timed(self, app_name, method, *args):
        t0 = time.perf_counter()
        try:
            return method(*args)
        finally:
            dt_ms = (time.perf_counter() - t0) * 1000.0
            if dt_ms > WATCHDOG_MS:
                self._warn(app_name, dt_ms)

    def _warn(self, app_name, dt_ms):
        now = time.time()
        if now - self.last_warn.get(app_name, 0) < WATCHDOG_WARN_EVERY:
            return
        self.last_warn[app_name] = now
        klog("WARN", ErrorCode.E603, f"{app_name}: {dt_ms:.1f} мс за вызов")


WATCHDOG = Watchdog()


# ===== [ЯДРО: ПРОЦЕСС (КОЛЬЦО 3, ИЗОЛЯЦИЯ ПАДЕНИЙ)] =====
class Process:
    NAME = "app"
    ALLOWED_DIR = None

    def __init__(self, kernel, wm):
        self.kernel = kernel
        self.wm = wm
        self.mem = Memory(self.NAME)
        self.state = "running"
        self.window = None
        self.timers = []

    def safe_call(self, method, *args):
        if self.state == "crashed":
            return None
        try:
            return WATCHDOG.timed(self.NAME, method, *args)
        except KernelError as e:
            self.crash(e)
        except Exception as e:
            self.crash(KernelError(ErrorCode.E600, f"{self.NAME}: {e}"))
        return None

    def crash(self, err):
        self.state = "crashed"
        klog("ERROR", err.code, f"{self.NAME}: {err.detail}")
        self.kernel.report(err)
        if self.window is not None:
            self.window.visible = False

    def tick_timers(self):
        # вызывается из цикла ОС; падение задачи ловится safe_call
        if self.state != "running" or not self.timers:
            return
        now = time.time()
        for t in list(self.timers):
            if not t.active or now < t.next_t:
                continue
            if t.once:
                t.active = False
            else:
                t.next_t += t.interval
                if now - t.next_t > t.interval:
                    t.next_t = now + t.interval
            self.safe_call(t.fn)
        self.timers = [t for t in self.timers if t.active]

    def terminate(self):
        self.state = "terminated"
        for t in self.timers:
            t.cancel()
        self.timers = []
        self.mem.clear()
        if self.window is not None:
            self.window.visible = False
            if self.window in self.wm.windows:
                self.wm.windows.remove(self.window)

    def require(self, perm):
        Access.check(self.NAME, perm)

    def check_path(self, path):
        if self.ALLOWED_DIR is None:
            return
        parts = path.split("/") if isinstance(path, str) else list(path)
        if any(p in ("..", "") for p in parts) or (isinstance(path, str) and path.startswith("/")):
            raise KernelError(ErrorCode.E604, str(path))


# ===== [WM: ОКНО (БАЗОВЫЙ КЛАСС)] =====
class Window:
    def __init__(self, wm, title, x, y, w, h, min_w=200, min_h=130):
        self.wm = wm
        self.title = title
        self.rect = pygame.Rect(x, y, w, h)
        self.saved_rect = None
        self.visible = True
        self.minimized = False
        self.dragging = False
        self.resizing = False
        self.drag_off = (0, 0)
        self.last_pos = (0, 0)
        self.vel = [0.0, 0.0]
        self.min_w = min_w
        self.min_h = min_h

    def bar_rect(self):
        return pygame.Rect(self.rect.x, self.rect.y, self.rect.w, TITLE_H)

    def btn_rect(self, i):
        return pygame.Rect(self.rect.right - 26 - i * 22, self.rect.y + 7, 16, 16)

    def content_rect(self):
        return pygame.Rect(self.rect.x, self.rect.y + TITLE_H,
                           self.rect.w, self.rect.h - TITLE_H)

    def resize_rect(self):
        return pygame.Rect(self.rect.right - 26, self.rect.bottom - 26, 26, 26)

    def toggle_maximize(self):
        # всегда логическое разрешение W×H — реальный размер окна масштабируется отдельно
        if self.saved_rect:
            self.rect = self.saved_rect.copy()
            self.saved_rect = None
        else:
            self.saved_rect = self.rect.copy()
            self.rect = pygame.Rect(0, 0, W, H - TASKBAR_H)

    def draw_frame(self, surf, font, active):
        # современный flat chrome: мягкие углы, тонкая рамка, компактный titlebar
        pygame.draw.rect(surf, WIN_BG, self.rect, border_radius=12)
        border = ACCENT if active else (DIM[0] // 2 + WIN_BG[0] // 2,
                                        DIM[1] // 2 + WIN_BG[1] // 2,
                                        DIM[2] // 2 + WIN_BG[2] // 2)
        pygame.draw.rect(surf, border, self.rect, 1, border_radius=12)
        bar = self.bar_rect()
        pygame.draw.rect(surf, WIN_BAR if active else WIN_BAR_OFF,
                         (bar.x, bar.y, bar.w, bar.h), border_radius=12)
        # нижняя часть titlebar без скругления, чтобы стык с контентом был ровным
        pygame.draw.rect(surf, WIN_BAR if active else WIN_BAR_OFF,
                         (bar.x, bar.y + 12, bar.w, bar.h - 12))
        # тонкий разделитель
        pygame.draw.line(surf, BTN, (bar.x + 1, bar.bottom - 1), (bar.right - 2, bar.bottom - 1), 1)
        title_col = TEXT if active else DIM
        surf.blit(font.render(self.title, True, title_col), (bar.x + 14, bar.y + 8))
        # traffic lights
        for i, col in enumerate((RED, GREEN, YELLOW)):
            c = self.btn_rect(i).center
            pygame.draw.circle(surf, col, c, 6)
            pygame.draw.circle(surf, (0, 0, 0), c, 6, 1)
        r = self.resize_rect()
        pygame.draw.line(surf, DIM, (r.right - 4, r.bottom - 11), (r.right - 11, r.bottom - 4), 1)
        pygame.draw.line(surf, DIM, (r.right - 4, r.bottom - 7), (r.right - 7, r.bottom - 4), 1)

    def clamp(self):
        self.rect.w = max(self.min_w, min(self.rect.w, W))
        self.rect.h = max(self.min_h, min(self.rect.h, H - TASKBAR_H))
        self.rect.x = max(0, min(self.rect.x, W - self.rect.w))
        self.rect.y = max(0, min(self.rect.y, H - TASKBAR_H - self.rect.h))

    def inertia_tick(self):
        if self.dragging or self.resizing:
            return
        if abs(self.vel[0]) < DRAG_MIN_SPEED and abs(self.vel[1]) < DRAG_MIN_SPEED:
            self.vel = [0.0, 0.0]
            return
        self.rect.x += int(self.vel[0])
        self.rect.y += int(self.vel[1])
        self.vel[0] *= DRAG_INERTIA
        self.vel[1] *= DRAG_INERTIA
        self.clamp()

    def handle_event(self, ev):
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            self.vel = [0.0, 0.0]
            if self.btn_rect(0).collidepoint(ev.pos):
                self.visible = False
                return "close"
            if self.btn_rect(1).collidepoint(ev.pos):
                self.toggle_maximize()
                return "focus"
            if self.btn_rect(2).collidepoint(ev.pos):
                self.minimized = True
                return "minimize"
            if self.resize_rect().collidepoint(ev.pos):
                self.resizing = True
                return "focus"
            if self.bar_rect().collidepoint(ev.pos):
                self.dragging = True
                self.drag_off = (ev.pos[0] - self.rect.x, ev.pos[1] - self.rect.y)
                self.last_pos = ev.pos
                return "focus"
            if self.rect.collidepoint(ev.pos):
                return "focus"
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            self.dragging = False
            self.resizing = False
            self.clamp()
        if ev.type == pygame.MOUSEMOTION:
            if self.dragging:
                nx = ev.pos[0] - self.drag_off[0]
                ny = ev.pos[1] - self.drag_off[1]
                self.vel = [float(nx - self.rect.x), float(ny - self.rect.y)]
                self.rect.x = nx
                self.rect.y = ny
                self.last_pos = ev.pos
            elif self.resizing:
                self.rect.w = ev.pos[0] - self.rect.x
                self.rect.h = ev.pos[1] - self.rect.y
                self.clamp()
        return None


# ===== [ПРИЛОЖЕНИЕ: ТЕКСТОВЫЙ РЕДАКТОР (КОЛЬЦО 3)] =====
def _fit(text, font, width):
    s = str(text)
    while s and font.size(s)[0] > width:
        s = s[:-1]
    return s


def _ui_chip(surf, font, rect, label, primary=False, danger=False, active=False):
    bg = RED if danger else ACCENT if primary else ACCENT_SOFT if active else BTN
    pygame.draw.rect(surf, bg, rect, border_radius=8)
    t = font.render(str(label), True, TEXT)
    surf.blit(t, t.get_rect(center=rect.center))


def parse_app_info(src):
    try:
        tree = ast.parse(src)
    except SyntaxError:
        return None
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(
                isinstance(t, ast.Name) and t.id == "APP_INFO" for t in node.targets):
            try:
                info = ast.literal_eval(node.value)
            except (ValueError, SyntaxError):
                return None
            return info if isinstance(info, dict) else None
    return None


def version_key(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except ValueError:
        return (0,)


def entry_ok(e):
    return (isinstance(e, dict) and _safe_stem(e.get("name"))
            and e.get("file") == e.get("name") + ".py"
            and isinstance(e.get("author"), str) and 0 < len(e["author"]) <= STORE_AUTHOR_MAX
            and isinstance(e.get("version"), str) and 0 < len(e["version"]) <= 12
            and isinstance(e.get("perms"), list))


class Editor(Process, Window):
    NAME = "editor"
    ALLOWED_DIR = "apps/editor"
    LINE_MAX = 60
    LINE_H = 20

    def __init__(self, kernel, wm, fs, kbd, path=("notes.txt",), x=120, y=80):
        Process.__init__(self, kernel, wm)
        Window.__init__(self, wm, "Редактор", x, y, 520, 420)
        self.window = self
        self.fs = fs
        self.kbd = kbd
        self.safe_call(self._load, list(path))

    def _load(self, path):
        self.check_path(path)
        text = self.fs.read(path)
        lines = text.split("\n") or [""]
        self.mem.set("path", list(path))
        self.mem.set("lines", lines)
        self.mem.set("cy", 0)
        self.mem.set("cx", 0)
        self.mem.set("scroll", 0)
        self.mem.set("msg", "")
        self.mem.set("msg_t", 0)
        self.mem.set("sel_anchor", None)
        self.mem.set("text_drag", False)
        self.mem.set("clip", "")

    def _lines(self):
        return self.mem.get("lines")

    def _set_msg(self, text):
        self.mem.set("msg", text)
        self.mem.set("msg_t", time.time())

    def _pos(self):
        return (self.mem.get("cy"), self.mem.get("cx"))

    def has_selection(self):
        anchor = self.mem.get("sel_anchor")
        return anchor is not None and tuple(anchor) != self._pos()

    def selection_range(self):
        a = tuple(self.mem.get("sel_anchor"))
        b = self._pos()
        return (a, b) if a <= b else (b, a)

    def clear_selection(self):
        self.mem.set("sel_anchor", None)

    def selected_text(self):
        if not self.has_selection():
            return ""
        (y1, x1), (y2, x2) = self.selection_range()
        lines = self._lines()
        if y1 == y2:
            return lines[y1][x1:x2]
        parts = [lines[y1][x1:]] + lines[y1 + 1:y2] + [lines[y2][:x2]]
        return "\n".join(parts)

    def delete_selection(self):
        if not self.has_selection():
            return False
        (y1, x1), (y2, x2) = self.selection_range()
        lines = self._lines()
        head = lines[y1][:x1]
        tail = lines[y2][x2:]
        lines[y1:y2 + 1] = [head + tail]
        self.mem.set("lines", lines)
        self.mem.set("cy", y1)
        self.mem.set("cx", x1)
        self.clear_selection()
        return True

    def copy(self):
        text = self.selected_text()
        if not text:
            self._set_msg("нечего копировать")
            return
        self.mem.set("clip", text[:CLIP_MAX])
        self._set_msg(f"скопировано: {len(text)} симв.")

    def cut(self):
        self.copy()
        if self.has_selection():
            self.delete_selection()

    def paste(self):
        clip = self.mem.get("clip", "")
        if not clip:
            self._set_msg("буфер пуст")
            return
        parts = clip.split("\n")
        if any(len(p) > self.LINE_MAX for p in parts):
            self._set_msg(f"{ErrorCode.E503[0]}: строка буфера длиннее {self.LINE_MAX}")
            return
        self.delete_selection()
        for i, part in enumerate(parts):
            if i > 0:
                self._on_kbd("enter")
            self.insert_text(part)
        self.follow_cursor()

    def select_all(self):
        lines = self._lines()
        self.mem.set("sel_anchor", (0, 0))
        self.mem.set("cy", len(lines) - 1)
        self.mem.set("cx", len(lines[-1]))

    def handle_combo(self, key, shift, ctrl):
        if ctrl and key == pygame.K_a:
            self.safe_call(self.select_all)
        elif ctrl and key == pygame.K_c:
            self.safe_call(self.copy)
        elif ctrl and key == pygame.K_x:
            self.safe_call(self.cut)
        elif ctrl and key == pygame.K_v:
            self.safe_call(self.paste)
        elif ctrl and key == pygame.K_s:
            self.safe_call(self.save)
        elif key in (pygame.K_LEFT, pygame.K_RIGHT):
            if not shift:
                self.clear_selection()
            elif self.mem.get("sel_anchor") is None:
                self.mem.set("sel_anchor", self._pos())
            self.safe_call(self._on_kbd, "left" if key == pygame.K_LEFT else "right")
        else:
            return False
        return True

    def visible_rows(self):
        c = self.content_rect()
        return max(1, (c.h - 50) // self.LINE_H)

    def save_btn_rect(self):
        c = self.content_rect()
        return pygame.Rect(c.right - 100, c.bottom - 34, 90, 26)

    def copy_btn_rect(self):
        c = self.content_rect()
        return pygame.Rect(c.right - 196, c.bottom - 34, 90, 26)

    def paste_btn_rect(self):
        c = self.content_rect()
        return pygame.Rect(c.right - 292, c.bottom - 34, 90, 26)

    def kbd_btn_rect(self):
        c = self.content_rect()
        return pygame.Rect(c.x + 10, c.bottom - 34, 100, 26)

    def save(self):
        path = self.mem.get("path")
        self.check_path(path)
        self.require("fs.write")
        try:
            self.fs.write(path, "\n".join(self._lines()))
            self._set_msg(f"сохранено: {path[-1]}")
        except KernelError as e:
            self._set_msg(f"{e.code[0]}: {e.code[2]}")
            klog("ERROR", e.code, e.detail)

    def insert_text(self, s):
        lines = self._lines()
        cy, cx = self.mem.get("cy"), self.mem.get("cx")
        line = lines[cy]
        if len(line) + len(s) > self.LINE_MAX:
            self._set_msg(f"{ErrorCode.E503[0]}: лимит {self.LINE_MAX} символов")
            return
        lines[cy] = line[:cx] + s + line[cx:]
        self.mem.set("lines", lines)
        self.mem.set("cx", cx + len(s))

    def follow_cursor(self):
        rows = self.visible_rows()
        cy, scroll = self.mem.get("cy"), self.mem.get("scroll")
        if cy < scroll:
            scroll = cy
        elif cy >= scroll + rows:
            scroll = cy - rows + 1
        self.mem.set("scroll", scroll)

    def on_kbd(self, value):
        self.safe_call(self._on_kbd, value)

    def _on_kbd(self, value):
        lines = self._lines()
        cy, cx = self.mem.get("cy"), self.mem.get("cx")
        if value in ("backspace", "enter") or (len(value) == 1 and value.isprintable()):
            if self.has_selection():
                self.delete_selection()
                lines = self._lines()
                cy, cx = self.mem.get("cy"), self.mem.get("cx")
        line = lines[cy]
        if value == "backspace":
            if cx > 0:
                lines[cy] = line[:cx - 1] + line[cx:]
                self.mem.set("cx", cx - 1)
            elif cy > 0:
                prev = lines[cy - 1]
                self.mem.set("cx", len(prev))
                lines[cy - 1] = prev + line
                del lines[cy]
                self.mem.set("cy", cy - 1)
            self.mem.set("lines", lines)
        elif value == "enter":
            lines[cy] = line[:cx]
            lines.insert(cy + 1, line[cx:])
            self.mem.set("lines", lines)
            self.mem.set("cy", cy + 1)
            self.mem.set("cx", 0)
        elif value == "left":
            if cx > 0:
                self.mem.set("cx", cx - 1)
            elif cy > 0:
                self.mem.set("cy", cy - 1)
                self.mem.set("cx", len(lines[cy - 1]))
        elif value == "right":
            if cx < len(line):
                self.mem.set("cx", cx + 1)
            elif cy < len(lines) - 1:
                self.mem.set("cy", cy + 1)
                self.mem.set("cx", 0)
        else:
            self.insert_text(value)
        self.follow_cursor()

    def _click_text(self, pos, c):
        lines = self._lines()
        row = (pos[1] - c.y - 8) // self.LINE_H
        idx = max(0, min(len(lines) - 1, self.mem.get("scroll") + row))
        self.mem.set("cy", idx)
        self.mem.set("cx", len(lines[idx]))

    def _scroll(self, dy):
        total = len(self._lines())
        self.mem.set("scroll", max(0, min(max(0, total - 1), self.mem.get("scroll") - dy)))

    def handle_event(self, ev):
        res = Window.handle_event(self, ev)
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
            if self.save_btn_rect().collidepoint(ev.pos):
                self.safe_call(self.save)
                return "focus"
            if self.copy_btn_rect().collidepoint(ev.pos):
                self.safe_call(self.copy)
                return "focus"
            if self.paste_btn_rect().collidepoint(ev.pos):
                self.safe_call(self.paste)
                return "focus"
            if self.kbd_btn_rect().collidepoint(ev.pos):
                self.kbd.visible = not self.kbd.visible
                self.kbd.numeric = False
                self.kbd.onkey = self.on_kbd
                return "focus"
            c = self.content_rect()
            if c.collidepoint(ev.pos):
                self.safe_call(self._click_text, ev.pos, c)
                self.mem.set("sel_anchor", self._pos())
                self.mem.set("text_drag", True)
                return "focus"
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            self.mem.set("text_drag", False)
            if not self.has_selection():
                self.clear_selection()
        if ev.type == pygame.MOUSEMOTION and self.mem.get("text_drag"):
            c = self.content_rect()
            if c.collidepoint(ev.pos):
                self.safe_call(self._click_text, ev.pos, c)
                return "focus"
        if ev.type == pygame.MOUSEWHEEL and self.content_rect().collidepoint(logical_mouse_pos()):
            self.safe_call(self._scroll, ev.y)
            return "focus"
        return res

    def draw(self, surf, font):
        if self.state == "crashed":
            return
        self.draw_frame(surf, font, self.wm.top() is self)
        c = self.content_rect()
        clip_prev = surf.get_clip()
        # текстовая область чуть выше панели
        area = pygame.Rect(c.x + 4, c.y + 4, c.w - 8, c.h - 48)
        pygame.draw.rect(surf, KEY_BG, area, border_radius=10)
        surf.set_clip(area.inflate(-2, -2))
        lines = self._lines()
        cy, cx = self.mem.get("cy"), self.mem.get("cx")
        scroll = self.mem.get("scroll")
        y = area.y + 6
        for i in range(scroll, min(len(lines), scroll + self.visible_rows())):
            ln = lines[i]
            shown = ln
            while shown and font.size(shown)[0] > area.w - 20:
                shown = shown[:-1]
            if self.has_selection():
                (y1, x1), (y2, x2) = self.selection_range()
                if y1 <= i <= y2:
                    sx = x1 if i == y1 else 0
                    ex = x2 if i == y2 else len(ln)
                    x_start = font.size(ln[:sx])[0]
                    x_end = font.size(ln[:ex])[0]
                    pygame.draw.rect(surf, BTN_HOT,
                                     pygame.Rect(area.x + 8 + x_start, y, max(2, x_end - x_start), 18))
            surf.blit(font.render(shown, True, TEXT), (area.x + 8, y))
            if i == cy:
                cx_px = font.size(ln[:cx])[0]
                if cx_px < area.w - 16:
                    pygame.draw.line(surf, ACCENT,
                                     (area.x + 8 + cx_px, y), (area.x + 8 + cx_px, y + 18), 2)
            y += self.LINE_H
        surf.set_clip(clip_prev)
        path = self.mem.get("path") or []
        path_txt = "/".join(path) if path else "новый файл"
        msg = self.mem.get("msg") if time.time() - self.mem.get("msg_t") < 2.5 else path_txt
        surf.blit(font.render(str(msg)[:42], True, DIM), (c.x + 12, c.bottom - 30))
        _ui_chip(surf, font, self.kbd_btn_rect(), tr("keyboard"), active=True)
        _ui_chip(surf, font, self.paste_btn_rect(), tr("paste"))
        _ui_chip(surf, font, self.copy_btn_rect(), tr("copy"))
        _ui_chip(surf, font, self.save_btn_rect(), tr("save"), primary=True)

class Files(Process, Window):
    NAME = "files"
    ALLOWED_DIR = None
    ROW_H = 24
    MAX_ITEMS = 200

    def __init__(self, wm, fs, kernel=None, x=520, y=120):
        Process.__init__(self, kernel, wm)
        Window.__init__(self, wm, "Файлы", x, y, 360, 340)
        self.window = self
        self.fs = fs
        self.open_editor_cb = None
        self.mem.set("cwd", [])
        self.mem.set("selected", -1)
        self.mem.set("scroll", 0)
        self.mem.set("last_click_t", 0)

    def entries(self):
        self.require("fs.read")
        key = tuple(self.mem.get("cwd"))
        now = time.time()
        c = getattr(self, "_ent", None)
        if c is None or c[0] != key or now - c[1] > 0.5:
            c = (key, now, self.fs.listdir(list(key)))
            self._ent = c
        return c[2]

    def visible_rows(self):
        c = self.content_rect()
        return max(1, (c.h - 90) // self.ROW_H)

    def row_rect(self, j):
        c = self.content_rect()
        return pygame.Rect(c.x + 8, c.y + 68 + j * self.ROW_H, c.w - 16, self.ROW_H - 2)

    def toolbar_rects(self):
        c = self.content_rect()
        y = c.y + 36
        return {
            "back": pygame.Rect(c.x + 8, y, 56, 24),
            "new_file": pygame.Rect(c.x + 70, y, 80, 24),
            "new_dir": pygame.Rect(c.x + 156, y, 86, 24),
            "del": pygame.Rect(c.x + 248, y, 80, 24),
        }

    def go_back(self):
        cwd = list(self.mem.get("cwd"))
        if cwd:
            cwd.pop()
            self.mem.set("cwd", cwd)
            self.mem.set("selected", -1)
            self.mem.set("scroll", 0)

    def _notify_changed(self):
        if self.kernel is not None:
            try:
                self.kernel.bus.post("sys.file_changed", {"app": "files"}, "kernel")
            except KernelError as e:
                klog("WARN", e.code, e.detail)

    def new_file(self):
        self.require("fs.write")
        if len(self.entries()) >= self.MAX_ITEMS:
            raise KernelError(ErrorCode.E504, f"лимит {self.MAX_ITEMS}")
        self.fs.mkfile(self.mem.get("cwd"), f"file{len(self.entries()) + 1}.txt")
        self._notify_changed()

    def new_dir(self):
        self.require("fs.write")
        self.fs.mkdir(self.mem.get("cwd"), f"dir{len(self.entries()) + 1}")
        self._notify_changed()

    def delete_selected(self):
        self.require("fs.del")
        items = self.entries()
        sel = self.mem.get("selected")
        if 0 <= sel < len(items):
            name, _ = items[sel]
            self.fs.delete(self.mem.get("cwd"), name)
            self._notify_changed()
            self.mem.set("selected", -1)

    def open_selected(self):
        items = self.entries()
        sel = self.mem.get("selected")
        if not (0 <= sel < len(items)):
            return
        name, is_dir = items[sel]
        if is_dir:
            cwd = list(self.mem.get("cwd")) + [name]
            self.mem.set("cwd", cwd)
            self.mem.set("selected", -1)
            self.mem.set("scroll", 0)
        elif self.open_editor_cb:
            self.open_editor_cb(self.mem.get("cwd") + [name])

    def handle_event(self, ev):
        res = Window.handle_event(self, ev)
        if ev.type == pygame.MOUSEWHEEL and self.content_rect().collidepoint(logical_mouse_pos()):
            self.safe_call(self._scroll, ev.y)
            return "focus"
        if ev.type != pygame.MOUSEBUTTONDOWN or ev.button != 1:
            return res
        if not self.content_rect().collidepoint(ev.pos):
            return res
        tb = self.toolbar_rects()
        if tb["back"].collidepoint(ev.pos):
            self.safe_call(self.go_back)
            return "focus"
        if tb["new_file"].collidepoint(ev.pos):
            self.safe_call(self.new_file)
            return "focus"
        if tb["new_dir"].collidepoint(ev.pos):
            self.safe_call(self.new_dir)
            return "focus"
        if tb["del"].collidepoint(ev.pos):
            self.safe_call(self.delete_selected)
            return "focus"
        self.safe_call(self._click_row, ev.pos)
        return "focus"

    def _click_row(self, pos):
        items = self.entries()
        scroll = self.mem.get("scroll")
        for j in range(self.visible_rows()):
            i = scroll + j
            if i >= len(items):
                break
            if self.row_rect(j).collidepoint(pos):
                now = time.time()
                sel = self.mem.get("selected")
                double = (sel == i and now - self.mem.get("last_click_t") < 0.4)
                self.mem.set("selected", i)
                self.mem.set("last_click_t", now)
                if double:
                    self.open_selected()
                return

    def _scroll(self, dy):
        total = len(self.entries())
        rows = self.visible_rows()
        self.mem.set("scroll", max(0, min(max(0, total - rows), self.mem.get("scroll") - dy)))

    def draw(self, surf, font):
        if self.state == "crashed":
            return
        self.draw_frame(surf, font, self.wm.top() is self)
        c = self.content_rect()
        clip_prev = surf.get_clip()
        surf.set_clip(c)
        cwd = self.mem.get("cwd")
        path_txt = "/" + "/".join(cwd) if cwd else "/"
        pygame.draw.rect(surf, KEY_BG, (c.x + 6, c.y + 4, c.w - 12, 26), border_radius=8)
        surf.blit(font.render(tr("path") + ": " + path_txt, True, DIM), (c.x + 14, c.y + 9))
        labels = {"back": tr("back"), "new_file": tr("new_file"), "new_dir": tr("new_dir"), "del": tr("delete")}
        for key, r in self.toolbar_rects().items():
            _ui_chip(surf, font, r, labels[key],
                     primary=key.startswith("new"),
                     danger=(key == "del"))
        items = self.entries()
        scroll = self.mem.get("scroll")
        sel = self.mem.get("selected")
        if not items:
            surf.blit(font.render(tr("folder_empty"), True, DIM),
                      (c.x + 12, c.y + 72))
        for j in range(self.visible_rows()):
            i = scroll + j
            if i >= len(items):
                break
            name, is_dir = items[i]
            r = self.row_rect(j)
            pygame.draw.rect(surf, BTN_HOT if i == sel else KEY_BG, r, border_radius=8)
            mark = (tr("folder_label") + " ") if is_dir else ""
            surf.blit(font.render(mark + name, True, ACCENT if is_dir else TEXT), (r.x + 8, r.y + 4))
        surf.blit(font.render(tr("double_open"), True, DIM), (c.x + 10, c.bottom - 18))
        surf.set_clip(clip_prev)

class ExprParser:
    MAX_LEN = 64

    def __init__(self, text):
        self.s = text
        self.i = 0

    def parse(self):
        value = self._expr()
        if self.i != len(self.s):
            raise KernelError(ErrorCode.E501, "лишние символы")
        return value

    def _peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def _expr(self):
        v = self._term()
        while self._peek() in ("+", "-"):
            op = self.s[self.i]
            self.i += 1
            r = self._term()
            v = v + r if op == "+" else v - r
        return v

    def _term(self):
        v = self._factor()
        while self._peek() in ("*", "/"):
            op = self.s[self.i]
            self.i += 1
            r = self._factor()
            if op == "/":
                if r == 0:
                    raise ZeroDivisionError()
                v = v / r
            else:
                v = v * r
        return v

    def _factor(self):
        if self._peek() == "-":
            self.i += 1
            return -self._factor()
        if self._peek() == "(":
            self.i += 1
            v = self._expr()
            if self._peek() != ")":
                raise KernelError(ErrorCode.E501, "нет ')'")
            self.i += 1
            return v
        return self._number()

    def _number(self):
        start = self.i
        while self._peek().isdigit() or self._peek() == ".":
            self.i += 1
        text = self.s[start:self.i]
        if not text or text.count(".") > 1 or text == ".":
            raise KernelError(ErrorCode.E501, "число")
        return float(text)


def safe_eval(expr):
    if len(expr) > ExprParser.MAX_LEN:
        raise KernelError(ErrorCode.E500, "выражение длиннее лимита")
    if any(ch not in "0123456789.+-*/()" for ch in expr):
        raise KernelError(ErrorCode.E501, "недопустимый символ")
    return ExprParser(expr).parse()


# ===== [ПРИЛОЖЕНИЕ: КАЛЬКУЛЯТОР (КОЛЬЦО 3)] =====
class Calc(Process, Window):
    NAME = "calc"
    BUTTONS = [
        ["7", "8", "9", "/"],
        ["4", "5", "6", "*"],
        ["1", "2", "3", "-"],
        ["0", ".", "=", "+"],
        ["C", "(", ")", "<"],
    ]

    def __init__(self, kernel, wm, x=600, y=380):
        Process.__init__(self, kernel, wm)
        Window.__init__(self, wm, "Калькулятор", x, y, 260, 230, min_w=200, min_h=180)
        self.window = self
        self.mem.set("expr", "")
        self.mem.set("result", "")
        self.mem.set("error", "")

    def press(self, label):
        self.mem.set("error", "")
        if label == "C":
            self.mem.set("expr", "")
            self.mem.set("result", "")
            return
        if label == "<":
            self.mem.set("expr", self.mem.get("expr")[:-1])
            return
        if label == "=":
            self.compute()
            return
        if len(self.mem.get("expr")) >= CALC_MAX_LEN:
            self.mem.set("error", f"{ErrorCode.E500[0]}: длина")
            return
        self.mem.set("expr", self.mem.get("expr") + label)

    def compute(self):
        expr = self.mem.get("expr")
        try:
            if not expr:
                return
            allowed = set("0123456789.+-*/() ")
            if any(ch not in allowed for ch in expr):
                raise KernelError(ErrorCode.E501, "недопустимый символ")
            value = safe_eval(expr)
            if math.isnan(value) or math.isinf(value):
                raise KernelError(ErrorCode.E500, "inf/nan")
            if abs(value) > CALC_MAX_ABS:
                raise KernelError(ErrorCode.E500, f"|x| > {CALC_MAX_ABS:g}")
            self.mem.set("result", f"{value:.10g}")
            self.mem.set("error", "")
        except ZeroDivisionError:
            self.mem.set("result", "")
            self.mem.set("error", ErrorCode.E502[0])
        except KernelError as e:
            self.mem.set("result", "")
            self.mem.set("error", e.code[0])
            klog("WARN", e.code, e.detail)
        except (SyntaxError, TypeError, ValueError):
            self.mem.set("result", "")
            self.mem.set("error", ErrorCode.E501[0])
        except OverflowError:
            self.mem.set("result", "")
            self.mem.set("error", ErrorCode.E500[0])
        finally:
            self.mem.set("expr", "")

    def cell_rect(self, ry, cx_):
        c = self.content_rect()
        bw, bh = c.w // 4, (c.h - 36) // 5
        return pygame.Rect(c.x + cx_ * bw, c.y + 36 + ry * bh, bw, bh)

    def handle_event(self, ev):
        res = Window.handle_event(self, ev)
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 \
                and self.content_rect().collidepoint(ev.pos):
            for ry, row in enumerate(self.BUTTONS):
                for cx_, label in enumerate(row):
                    if self.cell_rect(ry, cx_).collidepoint(ev.pos):
                        self.safe_call(self.press, label)
                        return "focus"
        return res

    def draw(self, surf, font):
        if self.state == "crashed":
            return
        self.draw_frame(surf, font, self.wm.top() is self)
        c = self.content_rect()
        clip_prev = surf.get_clip()
        surf.set_clip(c)
        error = self.mem.get("error")
        shown = error or self.mem.get("expr") or self.mem.get("result") or "0"
        while shown and font.size(shown)[0] > c.w - 24:
            shown = shown[1:]
        disp = pygame.Rect(c.x + 8, c.y + 6, c.w - 16, 28)
        pygame.draw.rect(surf, KEY_BG, disp, border_radius=8)
        pygame.draw.rect(surf, BTN, disp, 1, border_radius=8)
        surf.blit(font.render(shown, True, RED if error else TEXT), (disp.x + 10, disp.y + 6))
        ops = set("/+-*=")
        for ry, row in enumerate(self.BUTTONS):
            for cx_, label in enumerate(row):
                r = self.cell_rect(ry, cx_).inflate(-4, -4)
                _ui_chip(surf, font, r, label,
                         primary=(label in ops),
                         danger=(label == "C"))
        surf.set_clip(clip_prev)

class LogViewer(Process, Window):
    NAME = "logviewer"
    ALLOWED_DIR = None
    TAIL = 200
    ROW_H = 16
    LEVELS = ["ALL", "INFO", "WARN", "ERROR"]
    LEVEL_COL = {"INFO": TEXT, "WARN": YELLOW, "ERROR": RED}

    def __init__(self, kernel, wm, x=140, y=90):
        Process.__init__(self, kernel, wm)
        Window.__init__(self, wm, "Журнал", x, y, 540, 360, min_w=320, min_h=180)
        self.window = self
        self.mem.set("filter", 0)
        self.mem.set("scroll", 0)
        self.mem.set("rows", [])
        self.mem.set("clear_armed_t", 0)
        self.safe_call(self.reload)

    def _parse(self, raw):
        rows = []
        for line in raw.splitlines()[-self.TAIL:]:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return rows

    def reload(self):
        self.require("log.read")
        try:
            with open(KERNEL_LOG, "r", encoding="utf-8") as f:
                raw = f.read()
        except FileNotFoundError:
            raw = ""
        except OSError as e:
            raise KernelError(ErrorCode.E202, f"журнал не читается: {e}")
        self.mem.set("rows", self._parse(raw))
        self.mem.set("scroll", 0)

    def visible_rows(self):
        c = self.content_rect()
        return max(1, (c.h - 60) // self.ROW_H)

    def filtered(self):
        level = self.LEVELS[self.mem.get("filter")]
        rows = self.mem.get("rows")
        if level == "ALL":
            return rows
        return [r for r in rows if r.get("lvl") == level]

    def cycle_filter(self):
        self.mem.set("filter", (self.mem.get("filter") + 1) % len(self.LEVELS))
        self.mem.set("scroll", 0)

    def clear_log(self):
        self.require("log.clear")
        try:
            with open(KERNEL_LOG, "w", encoding="utf-8"):
                pass
        except OSError as e:
            raise KernelError(ErrorCode.E202, str(e))
        self.mem.set("rows", [])
        self.mem.set("scroll", 0)

    def request_clear(self):
        now = time.time()
        armed_at = self.mem.get("clear_armed_t", 0)
        if armed_at and now - armed_at < CLEAR_CONFIRM_SEC:
            self.mem.set("clear_armed_t", 0)
            self.clear_log()
            klog("WARN", ErrorCode.E202, "журнал очищен пользователем")
        else:
            self.mem.set("clear_armed_t", now)

    def clear_armed(self):
        armed_at = self.mem.get("clear_armed_t", 0)
        return bool(armed_at) and time.time() - armed_at < CLEAR_CONFIRM_SEC

    def _scroll(self, dy):
        total = len(self.filtered())
        rows = self.visible_rows()
        self.mem.set("scroll", max(0, min(max(0, total - rows), self.mem.get("scroll") - dy)))

    def toolbar_rects(self):
        c = self.content_rect()
        y = c.y + 6
        return {
            "reload": pygame.Rect(c.x + 8, y, 88, 24),
            "filter": pygame.Rect(c.x + 102, y, 120, 24),
            "clear": pygame.Rect(c.x + 228, y, 88, 24),
        }

    def handle_event(self, ev):
        res = Window.handle_event(self, ev)
        if ev.type == pygame.MOUSEWHEEL and self.content_rect().collidepoint(logical_mouse_pos()):
            self.safe_call(self._scroll, ev.y)
            return "focus"
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 \
                and self.content_rect().collidepoint(ev.pos):
            tb = self.toolbar_rects()
            if tb["reload"].collidepoint(ev.pos):
                self.safe_call(self.reload)
            elif tb["filter"].collidepoint(ev.pos):
                self.safe_call(self.cycle_filter)
            elif tb["clear"].collidepoint(ev.pos):
                self.safe_call(self.request_clear)
            return "focus"
        return res

    def draw(self, surf, font):
        if self.state == "crashed":
            return
        self.draw_frame(surf, font, self.wm.top() is self)
        c = self.content_rect()
        clip_prev = surf.get_clip()
        surf.set_clip(c)
        labels = {
            "reload": tr("refresh"),
            "filter": tr("filter") + ": " + self.LEVELS[self.mem.get("filter")],
            "clear": tr("confirm") if self.clear_armed() else tr("clear"),
        }
        for key, r in self.toolbar_rects().items():
            _ui_chip(surf, font, r, labels[key],
                     primary=(key == "reload"),
                     danger=(key == "clear" and self.clear_armed()),
                     active=(key == "filter"))
        rows = self.filtered()
        scroll = self.mem.get("scroll")
        list_bg = pygame.Rect(c.x + 6, c.y + 36, c.w - 12, c.h - 44)
        pygame.draw.rect(surf, KEY_BG, list_bg, border_radius=10)
        y = list_bg.y + 6
        for rec in rows[scroll:scroll + self.visible_rows()]:
            lvl = rec.get("lvl", "INFO")
            col = self.LEVEL_COL.get(lvl, TEXT)
            line = f"{time.strftime('%H:%M:%S', time.localtime(rec.get('t', 0)))}  "                    f"{rec.get('code', '')}  {rec.get('detail', '')}"
            while line and font.size(line)[0] > list_bg.w - 16:
                line = line[:-1]
            surf.blit(font.render(line, True, col), (list_bg.x + 8, y))
            y += self.ROW_H
        if not rows:
            surf.blit(font.render(tr("log_empty"), True, DIM),
                      (list_bg.x + 10, list_bg.y + 10))
        surf.set_clip(clip_prev)

class WindowManager:
    def __init__(self, kernel, path=WM_FILE):
        self.kernel = kernel
        self.path = path
        self.windows = []
        self.max_windows = DEFAULT_MAX_WINDOWS
        self.layout = {}
        self.load_layout()

    def load_layout(self):
        try:
            data = _read_json(self.path)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return
        if isinstance(data, dict):
            self.layout = data

    def apply_layout(self, win):
        rect = self.layout.get(win.title)
        if isinstance(rect, list) and len(rect) == 4 and all(_is_number(v) for v in rect):
            win.rect = pygame.Rect(*[int(v) for v in rect])
            win.clamp()
            return True
        return False

    def add(self, win):
        self.windows.append(win)
        n = len(self.windows) - 1
        if not self.apply_layout(win) and win.saved_rect is None:
            win.rect.x = 60 + (n * 28) % 300
            win.rect.y = 50 + (n * 28) % 200
        return win

    def top(self):
        visible = [w for w in self.windows if w.visible and not w.minimized]
        return visible[-1] if visible else None

    def _hook(self, win, name):
        fn = getattr(win, name, None)
        if not callable(fn):
            return
        if isinstance(win, Process):
            win.safe_call(fn)
        else:
            fn()

    def focus(self, win):
        if win in self.windows:
            prev = self.top()
            was_min = win.minimized
            self.windows.remove(win)
            self.windows.append(win)
            win.minimized = False
            if was_min:
                self._hook(win, "on_restore")
            if prev is not win:
                if prev is not None:
                    if hasattr(prev, "held"):
                        prev._release_pointer()
                        prev.held.clear()
                    self._hook(prev, "on_blur")
                self._hook(win, "on_focus")

    def open_count(self):
        return sum(1 for w in self.windows if w.visible and not w.minimized)

    def open_or_focus(self, win):
        if win in self.windows and win.visible and not win.minimized:
            self.focus(win)
            return True
        if self.open_count() >= self.max_windows:
            self.kernel.report(KernelError(ErrorCode.E605, f"лимит {self.max_windows}"))
            klog("WARN", ErrorCode.E605, f"открытие {getattr(win, 'NAME', win.title)} отклонено")
            return False
        if win not in self.windows:
            self.add(win)
        was_hidden = not win.visible or win.minimized
        win.visible = True
        win.minimized = False
        self.focus(win)
        hook = getattr(win, "on_open", None)
        if was_hidden and callable(hook):
            if isinstance(win, Process):
                win.safe_call(hook)
            else:
                hook()
        return True

    def handle_event(self, ev):
        for win in reversed(self.windows):
            if not win.visible or win.minimized:
                continue
            res = win.handle_event(ev)
            if res in ("focus", "close", "minimize"):
                if res == "focus":
                    self.focus(win)
                if res == "minimize":
                    self._hook(win, "on_minimize")
                return res
            if res is None and ev.type == pygame.MOUSEBUTTONDOWN and win.rect.collidepoint(ev.pos):
                self.focus(win)
                return "focus"
        return None

    def save_layout(self):
        data = {w.title: [w.rect.x, w.rect.y, w.rect.w, w.rect.h] for w in self.windows}
        try:
            _write_json_atomic(self.path, data)
        except KernelError as e:
            self.kernel.report(e)


# ===== [РЕЕСТР ПРИЛОЖЕНИЙ: МОДУЛИ ИЗ apps/] =====
MANIFEST = {}  # заполняется sign.py на ПК; пустой = проверка выключена


AUTO_SIGN_NEW = False  # boot.json: "auto_sign": false выключает автоподпись
DEV_MODE_ALLOW_UNSIGNED = False  # включается только через boot.json: "dev_mode": true


def verify_module(path):
    if not MANIFEST:
        if DEV_MODE_ALLOW_UNSIGNED:
            klog("WARN", ErrorCode.E606, f"{path}: без подписи (dev_mode)")
            return True
        raise KernelError(ErrorCode.E606, f"{path}: манифест пуст, модуль не подписан")
    expected = MANIFEST.get(path)
    if expected is None:
        raise KernelError(ErrorCode.E606, f"{path}: нет в манифесте")
    if file_sha256(path) != expected:
        raise KernelError(ErrorCode.E606, f"{path}: хеш не совпал")
    return True


# ===== [ПРИЛОЖЕНИЯ: API-СЛОВАРЬ, ПЕСОЧНИЦА ИМЕН, РЕЕСТР] =====
# Сторонний модуль получает только словарь api и ограниченный набор builtins.
# Ни kernel, ни wm, ни fs модулю не передаются.
SAFE_NAMES = ["abs", "all", "any", "bool", "dict", "enumerate", "float", "int", "isinstance",
              "len", "list", "max", "min", "range", "round", "set", "sorted", "str", "sum",
              "tuple", "zip", "object", "Exception", "ValueError", "TypeError", "property",
              "callable", "hasattr",
              "super", "staticmethod", "classmethod", "__build_class__"]
SAFE_BUILTINS = {n: getattr(builtins, n) for n in SAFE_NAMES if hasattr(builtins, n)}

# ===== [ПРОВЕРЯЮЩИЙ: ModuleVerifier / AppGuardian] =====
# Статический анализ ДО exec + проверка register() ПОСЛЕ.
# Цель: уронить только модуль, не ядро. Полной изоляции процессов нет —
# один Python-процесс — но отсекаем опасные импорты/вызовы и кривой register.

class ModuleVerifier:
    FORBIDDEN_MODULES = frozenset({
        "os", "sys", "subprocess", "socket", "ctypes", "importlib", "multiprocessing",
        "threading", "pathlib", "shutil", "pickle", "shelve", "http", "urllib",
        "requests", "asyncio", "signal", "fcntl", "pty", "resource", "gc",
        "inspect", "code", "codeop", "compileall", "pkgutil", "runpy",
        "builtins", "__builtin__", "posix", "nt", "winreg",
    })
    FORBIDDEN_CALLS = frozenset({
        "eval", "exec", "compile", "__import__", "open", "input", "breakpoint",
        "globals", "locals", "vars", "getattr", "setattr", "delattr",
        "classmethod",  # оставляем в SAFE_BUILTINS но вызов из модуля ок
    })
    # getattr часто нужен — уберём из forbidden calls, оставим только реально опасное
    FORBIDDEN_CALLS = frozenset({
        "eval", "exec", "compile", "__import__", "open", "input", "breakpoint",
        "globals", "locals", "vars", "delattr", "setattr",
    })
    MAX_SRC = 120000  # символов исходника

    @classmethod
    def check_source(cls, src, filename="module.py"):
        issues = []
        if not isinstance(src, str):
            return False, ["исходник не строка"]
        if len(src) > cls.MAX_SRC:
            return False, [f"исходник больше {cls.MAX_SRC} символов"]
        try:
            tree = ast.parse(src, filename=filename)
        except SyntaxError as e:
            return False, [f"синтаксис: {e}"]

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    root = (alias.name or "").split(".")[0]
                    if root in cls.FORBIDDEN_MODULES:
                        issues.append(f"запрещён import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                root = mod.split(".")[0]
                if root in cls.FORBIDDEN_MODULES or root == "":
                    if root in cls.FORBIDDEN_MODULES:
                        issues.append(f"запрещён from {mod} import ...")
                # from . relative — не даём
                if getattr(node, "level", 0) and node.level > 0:
                    issues.append("запрещён relative import")
            elif isinstance(node, ast.Call):
                name = None
                if isinstance(node.func, ast.Name):
                    name = node.func.id
                elif isinstance(node.func, ast.Attribute):
                    name = node.func.attr
                if name in cls.FORBIDDEN_CALLS:
                    issues.append(f"запрещён вызов {name}()")
            elif isinstance(node, ast.Attribute):
                # sys.modules / os.system style via string we can't catch all;
                # блокируем прямые имена модулей как атрибут base Name
                if isinstance(node.value, ast.Name) and node.value.id in cls.FORBIDDEN_MODULES:
                    issues.append(f"запрещён доступ {node.value.id}.{node.attr}")

        # обязательные символы для модуля приложения
        has_register = any(
            isinstance(n, ast.FunctionDef) and n.name == "register" for n in tree.body
        )
        if not has_register:
            issues.append("нет функции register(api)")

        ok = len(issues) == 0
        return ok, issues

    @classmethod
    def check_entry(cls, entry, filename="module.py"):
        issues = []
        if not isinstance(entry, dict):
            return False, ["register() должен вернуть dict"]
        if not isinstance(entry.get("name"), str) or not entry.get("name"):
            issues.append("нет name:str")
        win = entry.get("window")
        if win is None:
            issues.append("нет window")
        else:
            # duck-type AppWindow
            if not (hasattr(win, "draw") or hasattr(win, "draw_window")):
                issues.append("window без draw/draw_window")
            for attr in ("visible", "rect", "title"):
                if not hasattr(win, attr):
                    issues.append(f"window без атрибута {attr}")
            # процесс должен уметь safe_call если это Process
            if hasattr(win, "safe_call") and not callable(win.safe_call):
                issues.append("window.safe_call не callable")
        if entry.get("icon") is not None and not callable(entry.get("icon")):
            issues.append("icon должен быть callable или None")
        return len(issues) == 0, issues

    @classmethod
    def report(cls, kernel, filename, issues, level="ERROR"):
        detail = f"{filename}: verifier: " + "; ".join(issues[:8])
        klog(level, ErrorCode.E606, detail)
        if kernel is not None:
            try:
                kernel.report(KernelError(ErrorCode.E606, detail),
                              "error" if level == "ERROR" else "warn")
            except Exception:
                pass




def valid_module_name(name):
    if not isinstance(name, str) or not name.endswith(".py") or len(name) > 64:
        return False
    stem = name[:-3]
    return len(stem) > 0 and all(c.isascii() and (c.isalnum() or c == "_") for c in stem)


def _check_key(key):
    if not isinstance(key, str) or not (0 < len(key) <= 32) or not all(
            c.isascii() and (c.isalnum() or c == "_") for c in key) or key == "files":
        raise KernelError(ErrorCode.E604, f"ключ: {key!r}")


API_VERSION = (2, 0)
OS_VERSION = (1, 4)
KNOWN_PERMISSIONS = {"notifications", "filesystem.read", "filesystem.write", "store"}
BASE_CAPABILITIES = {"timers", "lifecycle", "events", "styles", "theme", "wrap_text", "log", "now",
                     "random", "dpad", "keys.arrows", "fps", "collide", "sprites",
                     "physics", "tween", "particles", "screen", "time"}
MAX_TASKS = 6


STYLE_KINDS = {"button", "textfield", "listview", "text"}
STYLE_KEYS = {"bg", "fg", "border", "radius"}


def _parse_color(v):
    # #RRGGBB или #RRGGBBAA (альфа игнорируется для solid-рисования)
    if isinstance(v, str) and v.startswith("#") and len(v) in (7, 9):
        try:
            return (int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16))
        except ValueError:
            pass
    if isinstance(v, (list, tuple)) and len(v) in (3, 4) and all(
            isinstance(x, int) and not isinstance(x, bool) and 0 <= x <= 255 for x in v):
        return (v[0], v[1], v[2])
    raise KernelError(ErrorCode.E102, f"цвет: {v!r}")


# ===== [ДИСПЛЕЙ: МАСШТАБ, FULLSCREEN, ЛОГИЧЕСКИЕ КООРДИНАТЫ] =====
class Display:
    # Всё UI/игры рисуются в логическом W×H.
    # Окно может быть любым размером или fullscreen — canvas растягивается.
    def __init__(self):
        self.screen = None
        self.canvas = None
        self.fullscreen = False
        self.windowed_size = (W, H)
        self.scale_x = 1.0
        self.scale_y = 1.0

    def open(self, size=None, fullscreen=False):
        size = size or (W, H)
        self.windowed_size = (max(MIN_WINDOW_W, int(size[0])), max(MIN_WINDOW_H, int(size[1])))
        self.fullscreen = bool(fullscreen)
        last = None
        for _ in range(SETMODE_RETRIES):
            try:
                if self.fullscreen:
                    self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                else:
                    self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
                break
            except pygame.error as e:
                last = e
                time.sleep(0.5)
        else:
            raise KernelError(ErrorCode.E400, f"окно не открылось: {last}")
        self.canvas = pygame.Surface((W, H))
        self._update_scale()
        return self.screen

    def _update_scale(self):
        if self.screen is None:
            return
        sw, sh = self.screen.get_size()
        self.scale_x = max(0.01, sw / float(W))
        self.scale_y = max(0.01, sh / float(H))

    def map_pos(self, pos):
        self._update_scale()
        return (int(pos[0] / self.scale_x), int(pos[1] / self.scale_y))

    def map_rel(self, rel):
        self._update_scale()
        return (int(rel[0] / self.scale_x), int(rel[1] / self.scale_y))

    def logical_event(self, ev):
        # pygame Event immutable → собираем новый с координатами в логическом пространстве
        if ev.type == pygame.MOUSEMOTION:
            return pygame.event.Event(
                ev.type,
                pos=self.map_pos(ev.pos),
                rel=self.map_rel(getattr(ev, "rel", (0, 0))),
                buttons=getattr(ev, "buttons", (0, 0, 0)),
                touch=getattr(ev, "touch", False),
                window=getattr(ev, "window", None),
            )
        if ev.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            return pygame.event.Event(
                ev.type,
                pos=self.map_pos(ev.pos),
                button=getattr(ev, "button", 1),
                touch=getattr(ev, "touch", False),
                window=getattr(ev, "window", None),
            )
        if ev.type == pygame.MOUSEWHEEL:
            return ev
        return ev

    def present(self):
        self._update_scale()
        sw, sh = self.screen.get_size()
        if sw == W and sh == H:
            self.screen.blit(self.canvas, (0, 0))
        else:
            scaled = pygame.transform.smoothscale(self.canvas, (sw, sh))
            self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def toggle_fullscreen(self):
        if self.fullscreen:
            self.fullscreen = False
            self.screen = pygame.display.set_mode(self.windowed_size, pygame.RESIZABLE)
        else:
            self.windowed_size = self.screen.get_size()
            self.fullscreen = True
            self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        if self.canvas is None or self.canvas.get_size() != (W, H):
            self.canvas = pygame.Surface((W, H))
        self._update_scale()
        return self.fullscreen

    def on_resize(self, size):
        if self.fullscreen:
            return
        w = max(MIN_WINDOW_W, int(size[0]))
        h = max(MIN_WINDOW_H, int(size[1]))
        self.windowed_size = (w, h)
        self._update_scale()

    def info(self):
        self._update_scale()
        sw, sh = self.screen.get_size() if self.screen else (W, H)
        return {
            "logical": (W, H),
            "window": (sw, sh),
            "scale": (round(self.scale_x, 4), round(self.scale_y, 4)),
            "fullscreen": self.fullscreen,
        }

    def mouse_pos(self):
        return self.map_pos(logical_mouse_pos())


DISPLAY = Display()


def logical_mouse_pos():
    return DISPLAY.mouse_pos()


# ===== [ПРОСТОЙ ЗВУК] =====
class AudioEngine:
    # лёгкие beep/tone без тяжёлого аудиостека; rate-limit от спама
    def __init__(self):
        self.ok = False
        self._last = {}
        self._cache = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=256)
            self.ok = True
        except Exception:
            self.ok = False

    def _tone(self, freq, ms, volume=0.3):
        if not self.ok or not AUDIO_ENABLED:
            return None
        key = (int(freq), int(ms))
        if key in self._cache:
            return self._cache[key]
        sample_rate = 22050
        n = max(1, int(sample_rate * (ms / 1000.0)))
        # простой square/sine через numpy
        t = np.arange(n) / sample_rate
        wave = (0.5 * np.sin(2 * np.pi * float(freq) * t))
        # fade out
        fade = np.linspace(1.0, 0.0, n)
        wave = (wave * fade * float(volume) * 32767).astype(np.int16)
        try:
            snd = pygame.sndarray.make_sound(wave)
        except Exception:
            # mono fallback shape
            try:
                snd = pygame.sndarray.make_sound(np.column_stack([wave, wave]))
            except Exception:
                return None
        self._cache[key] = snd
        if len(self._cache) > 32:
            self._cache.pop(next(iter(self._cache)))
        return snd

    def beep(self, freq=880, ms=80, volume=0.3, tag="default"):
        if not self.ok or not AUDIO_ENABLED:
            return False
        now = time.time()
        if now - self._last.get(tag, 0) < 0.05:
            return False
        self._last[tag] = now
        snd = self._tone(freq, ms, volume)
        if snd is None:
            return False
        try:
            snd.play()
            return True
        except Exception:
            return False

    def play(self, name="click"):
        presets = {
            "click": (1200, 40, 0.25),
            "ok": (880, 90, 0.3),
            "err": (220, 140, 0.35),
            "notify": (660, 70, 0.28),
        }
        freq, ms, vol = presets.get(name, presets["click"])
        return self.beep(freq, ms, vol, tag=name)


AUDIO = AudioEngine()


UI_STRINGS = {
    "ru": {
        "settings": "Настройки",
        "theme": "Тема",
        "fullscreen": "На весь экран",
        "windowed": "Оконный режим",
        "show_fps": "Показывать FPS",
        "max_windows": "Макс. окон",
        "language": "Язык",
        "audio": "Звук",
        "save": "Сохранить",
        "saved": "Сохранено",
        "hint_settings": "Изменения пишутся в boot.json",
        "start": "Пуск",
        "exit": "Выход",
        "sign": "Подпись",
        "app_editor": "Редактор",
        "app_files": "Файлы",
        "app_calc": "Калькулятор",
        "app_log": "Журнал",
        "app_terminal": "Терминал",
        "app_store": "NovaStore",
        "app_settings": "Настройки",
        "back": "Назад",
        "new_file": "+ Файл",
        "new_dir": "+ Папка",
        "delete": "Удалить",
        "folder_empty": "Папка пуста — создай файл или папку",
        "double_open": "Двойной клик — открыть",
        "path": "Путь",
        "keyboard": "Клавиатура",
        "paste": "Вставить",
        "copy": "Копировать",
        "refresh": "Обновить",
        "filter": "Фильтр",
        "clear": "Очистить",
        "confirm": "Точно?",
        "log_empty": "Журнал пуст — событий пока нет",
        "term_welcome": "NovaOS Terminal — введи help для списка команд",
        "term_no_cmd": "нет команды",
        "term_dev_only": "доступно только в dev_mode",
        "shot_ok": "скриншот сохранён",
        "shot_fail": "не удалось сохранить скриншот",
        "folder_label": "[папка]",
        "app_help": "Справка",
        "help_title": "Справка API 2.0",
        "help_hint": "← → страницы, Esc/Back — закрыть смысл нет",
    },
    "en": {
        "settings": "Settings",
        "theme": "Theme",
        "fullscreen": "Fullscreen",
        "windowed": "Windowed",
        "show_fps": "Show FPS",
        "max_windows": "Max windows",
        "language": "Language",
        "audio": "Sound",
        "save": "Save",
        "saved": "Saved",
        "hint_settings": "Changes are written to boot.json",
        "start": "Start",
        "exit": "Exit",
        "sign": "Sign",
        "app_editor": "Editor",
        "app_files": "Files",
        "app_calc": "Calculator",
        "app_log": "Log",
        "app_terminal": "Terminal",
        "app_store": "NovaStore",
        "app_settings": "Settings",
        "back": "Back",
        "new_file": "+ File",
        "new_dir": "+ Folder",
        "delete": "Delete",
        "folder_empty": "Folder is empty — create a file or folder",
        "double_open": "Double-click to open",
        "path": "Path",
        "keyboard": "Keyboard",
        "paste": "Paste",
        "copy": "Copy",
        "refresh": "Refresh",
        "filter": "Filter",
        "clear": "Clear",
        "confirm": "Sure?",
        "log_empty": "Log is empty — no events yet",
        "term_welcome": "NovaOS Terminal — type help for commands",
        "term_no_cmd": "unknown command",
        "term_dev_only": "dev_mode only",
        "shot_ok": "screenshot saved",
        "shot_fail": "failed to save screenshot",
        "folder_label": "[dir]",
        "app_help": "Help",
        "help_title": "API 2.0 Help",
        "help_hint": "← → pages",
    },
}


def tr(key):
    pack = UI_STRINGS.get(UI_LANG) or UI_STRINGS["ru"]
    return pack.get(key, key)


def _lum(c):
    return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255.0


def validate_style(kind, props):
    # проверяет стиль виджета: только разрешённые свойства и цвета; скругление 0..12
    if kind not in STYLE_KINDS:
        raise KernelError(ErrorCode.E102, f"неизвестный виджет {kind!r}")
    if not isinstance(props, dict):
        raise KernelError(ErrorCode.E102, "стиль: словарь")
    out = {}
    for k, v in props.items():
        if k not in STYLE_KEYS:
            raise KernelError(ErrorCode.E102, f"свойство {k!r} не поддерживается")
        if k == "radius":
            if not isinstance(v, int) or isinstance(v, bool) or not (0 <= v <= 12):
                raise KernelError(ErrorCode.E102, "radius: целое 0..12")
            out[k] = v
        else:
            out[k] = _parse_color(v)
    if "bg" in out and "fg" in out and abs(_lum(out["bg"]) - _lum(out["fg"])) < 0.35:
        klog("WARN", ErrorCode.E102, f"{kind}: текст слишком похож на фон, взят цвет темы")
        del out["fg"]
    return out


MAX_WIDGETS = 32


class Widget:
    # базовый виджет: координаты относительно области содержимого окна
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.visible = True
        self.enabled = True

    def abs(self, c):
        return self.rect.move(c.x, c.y)

    def draw(self, surf, font, c, owner):
        pass

    def handle_mouse(self, pos, c, owner):
        return False

    def handle_wheel(self, dy):
        return False

    def handle_text(self, text, owner):
        return False

    def handle_key(self, name, owner):
        return False


class Button(Widget):
    def __init__(self, x, y, w, h, label, on_press=None):
        Widget.__init__(self, x, y, w, h)
        self.label = str(label)[:24]
        self.on_press = on_press

    def draw(self, surf, font, c, owner):
        r = self.abs(c)
        st = owner.style_for("button")
        pygame.draw.rect(surf, st["bg"], r, border_radius=st["radius"])
        pygame.draw.rect(surf, st["border"], r, 1, border_radius=st["radius"])
        t = font.render(self.label, True, st["fg"])
        surf.blit(t, t.get_rect(center=r.center))

    def handle_mouse(self, pos, c, owner):
        if self.on_press:
            owner.safe_call(self.on_press)
        return True


class TextField(Widget):
    def __init__(self, x, y, w, h, text="", max_len=200, on_change=None):
        Widget.__init__(self, x, y, w, h)
        self.max_len = max(1, min(int(max_len), 2000))
        self.text = str(text)[:self.max_len]
        self.on_change = on_change

    def draw(self, surf, font, c, owner):
        r = self.abs(c)
        focused = owner.focus_widget is self
        st = owner.style_for("textfield")
        pygame.draw.rect(surf, st["bg"], r, border_radius=st["radius"])
        pygame.draw.rect(surf, ACCENT if focused else st["border"], r, 1, border_radius=st["radius"])
        shown = self.text
        while shown and font.size(shown)[0] > r.w - 12:
            shown = shown[1:]
        surf.blit(font.render(shown, True, st["fg"]), (r.x + 6, r.y + (r.h - 18) // 2))
        if focused and int(time.time() * 2) % 2 == 0:
            cx = r.x + 7 + font.size(shown)[0]
            pygame.draw.line(surf, ACCENT, (cx, r.y + 4), (cx, r.bottom - 4), 2)

    def _changed(self, owner):
        if self.on_change:
            owner.safe_call(self.on_change, self.text)

    def handle_mouse(self, pos, c, owner):
        return True

    def handle_text(self, text, owner):
        if len(self.text) < self.max_len:
            self.text += text
            self._changed(owner)
        return True

    def handle_key(self, name, owner):
        if name == "backspace":
            self.text = self.text[:-1]
            self._changed(owner)
            return True
        return name in ("left", "right")


class ListView(Widget):
    ROW = 20

    def __init__(self, x, y, w, h, items=None, on_select=None):
        Widget.__init__(self, x, y, w, h)
        self.items = [str(i)[:80] for i in (items or [])][:200]
        self.on_select = on_select
        self.scroll = 0
        self.selected = -1

    def visible_rows(self):
        return max(1, self.rect.h // self.ROW)

    def set_items(self, items):
        self.items = [str(i)[:80] for i in items][:200]
        self.scroll = min(self.scroll, max(0, len(self.items) - self.visible_rows()))

    def draw(self, surf, font, c, owner):
        r = self.abs(c)
        st = owner.style_for("listview")
        pygame.draw.rect(surf, st["bg"], r, border_radius=st["radius"])
        clip_prev = surf.get_clip()
        surf.set_clip(r)
        for j in range(self.visible_rows()):
            i = self.scroll + j
            if i >= len(self.items):
                break
            row = pygame.Rect(r.x + 2, r.y + 2 + j * self.ROW, r.w - 4, self.ROW - 2)
            if i == self.selected:
                pygame.draw.rect(surf, BTN_HOT, row, border_radius=3)
            text = self.items[i]
            while text and font.size(text)[0] > row.w - 10:
                text = text[:-1]
            surf.blit(font.render(text, True, st["fg"]), (row.x + 5, row.y + 3))
        surf.set_clip(clip_prev)

    def handle_mouse(self, pos, c, owner):
        r = self.abs(c)
        idx = self.scroll + (pos[1] - r.y - 2) // self.ROW
        if 0 <= idx < len(self.items):
            self.selected = idx
            if self.on_select:
                owner.safe_call(self.on_select, idx, self.items[idx])
        return True

    def handle_wheel(self, dy):
        top = max(0, len(self.items) - self.visible_rows())
        self.scroll = max(0, min(top, self.scroll - dy))
        return True


class DPad(Widget):
    # экранная крестовина: нажатие шлёт "up", "down", "left" или "right" в on_key
    def __init__(self, x, y, cell=28):
        self.cell = int(max(20, min(40, cell)))
        Widget.__init__(self, x, y, self.cell * 3, self.cell * 3)
        self.cells = {"up": (1, 0), "left": (0, 1), "right": (2, 1), "down": (1, 2)}

    def _rect_of(self, name, c):
        col, row = self.cells[name]
        r = self.abs(c)
        return pygame.Rect(r.x + col * self.cell + 2, r.y + row * self.cell + 2,
                           self.cell - 4, self.cell - 4)

    def draw(self, surf, font, c, owner):
        st = owner.style_for("button")
        for name, glyph in (("up", "^"), ("left", "<"), ("right", ">"), ("down", "v")):
            r = self._rect_of(name, c)
            pygame.draw.rect(surf, st["bg"], r, border_radius=st["radius"])
            pygame.draw.rect(surf, st["border"], r, 1, border_radius=st["radius"])
            t = font.render(glyph, True, st["fg"])
            surf.blit(t, t.get_rect(center=r.center))

    def handle_mouse(self, pos, c, owner):
        for name in self.cells:
            if self._rect_of(name, c).collidepoint(pos):
                owner.press_pointer(name)
                break
        return True


class Dialog:
    # модальный диалог: пока открыт, клики и ввод получает только он
    W, H = 260, 130

    def __init__(self, title, message, buttons, on_choose=None):
        self.title = str(title)[:40]
        self.message = str(message)[:200]
        self.buttons = [str(b)[:16] for b in buttons][:3] or ["OK"]
        self.on_choose = on_choose

    def panel(self, c):
        return pygame.Rect(c.x + (c.w - self.W) // 2, c.y + (c.h - self.H) // 2, self.W, self.H)

    def btn_rects(self, c):
        p = self.panel(c)
        n = len(self.buttons)
        bw = (p.w - 20 - 8 * (n - 1)) // n
        return [pygame.Rect(p.x + 10 + i * (bw + 8), p.bottom - 38, bw, 28) for i in range(n)]

    def draw(self, surf, font, c, owner):
        ov = pygame.Surface((c.w, c.h), pygame.SRCALPHA)
        ov.fill((0, 0, 0, 110))
        surf.blit(ov, c.topleft)
        p = self.panel(c)
        pygame.draw.rect(surf, WIN_BG, p, border_radius=10)
        pygame.draw.rect(surf, ACCENT, p, 1, border_radius=10)
        surf.blit(font.render(self.title, True, ACCENT), (p.x + 10, p.y + 8))
        for k, line in enumerate(wrap_text(self.message, font, p.w - 20)[:2]):
            surf.blit(font.render(line, True, TEXT), (p.x + 10, p.y + 34 + k * 16))
        for r, label in zip(self.btn_rects(c), self.buttons):
            pygame.draw.rect(surf, BTN_HOT, r, border_radius=6)
            t = font.render(label, True, TEXT)
            surf.blit(t, t.get_rect(center=r.center))

    def handle_mouse(self, pos, c, owner):
        for i, r in enumerate(self.btn_rects(c)):
            if r.collidepoint(pos):
                owner.modal = None
                if self.on_choose:
                    owner.safe_call(self.on_choose, i)
                return True
        return True


class ContextMenu:
    # всплывающее меню: любой клик его закрывает, пункт вызывает колбэк
    ROW = 22

    def __init__(self, items, x, y, on_choose=None):
        self.items = [str(i)[:24] for i in items][:8]
        self.x = int(x)
        self.y = int(y)
        self.on_choose = on_choose

    def rect(self, c):
        h = len(self.items) * self.ROW + 8
        w = 160
        return pygame.Rect(min(c.x + self.x, c.right - w), min(c.y + self.y, c.bottom - h), w, h)

    def draw(self, surf, font, c, owner):
        r = self.rect(c)
        pygame.draw.rect(surf, WIN_BG, r, border_radius=6)
        pygame.draw.rect(surf, ACCENT, r, 1, border_radius=6)
        for i, label in enumerate(self.items):
            surf.blit(font.render(label, True, TEXT), (r.x + 10, r.y + 4 + i * self.ROW + 4))

    def handle_mouse(self, pos, c, owner):
        r = self.rect(c)
        owner.popup = None
        if r.collidepoint(pos):
            idx = (pos[1] - r.y - 4) // self.ROW
            if 0 <= idx < len(self.items) and self.on_choose:
                owner.safe_call(self.on_choose, idx)
        return True


GFX_OPS_MAX = 3000          # графических операций на один кадр окна
COORD_LIM = 4000


def _rect_arg(v):
    if not (isinstance(v, (list, tuple)) and len(v) == 4 and all(
            isinstance(x, int) and not isinstance(x, bool) for x in v)):
        raise KernelError(ErrorCode.E102, "прямоугольник: (x, y, w, h) целые")
    return pygame.Rect(*v)


def _pos_arg(v):
    if not (isinstance(v, (list, tuple)) and len(v) == 2 and all(
            isinstance(x, int) and not isinstance(x, bool) for x in v)):
        raise KernelError(ErrorCode.E102, "точка: (x, y) целые")
    return v


class Gfx:
    # рисование в области содержимого; камера сдвигает мир, HUD-текст камеру не учитывает
    def __init__(self, surface, font, area, sprites=None):
        self._s = surface
        self._f = font
        self._a = area
        self._ops = 0
        self._sp = sprites if sprites is not None else {}
        self._cx = 0
        self._cy = 0

    def _tick(self):
        self._ops += 1
        if self._ops > GFX_OPS_MAX:
            raise KernelError(ErrorCode.E603, f"gfx: больше {GFX_OPS_MAX} операций за кадр")

    def _n(self, v, lo=-COORD_LIM, hi=COORD_LIM):
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise KernelError(ErrorCode.E102, "gfx: число ожидалось")
        return int(max(lo, min(hi, v)))

    def _p(self, x, y):
        return (self._a.x + self._n(x) - self._cx, self._a.y + self._n(y) - self._cy)

    def _hp(self, x, y):
        return (self._a.x + self._n(x), self._a.y + self._n(y))

    def camera(self, x, y):
        self._cx = self._n(x)
        self._cy = self._n(y)

    def fill(self, color):
        self._tick()
        pygame.draw.rect(self._s, _parse_color(color), self._a)

    def rect(self, color, x, y, w, h, radius=0, width=0):
        self._tick()
        r = pygame.Rect(self._a.x + self._n(x) - self._cx, self._a.y + self._n(y) - self._cy,
                        self._n(w, 0, COORD_LIM), self._n(h, 0, COORD_LIM))
        if r.w > 0 and r.h > 0:
            pygame.draw.rect(self._s, _parse_color(color), r,
                             self._n(width, 0, COORD_LIM), border_radius=self._n(radius, 0, 12))

    def circle(self, color, cx, cy, radius, width=0):
        self._tick()
        pygame.draw.circle(self._s, _parse_color(color), self._p(cx, cy),
                           self._n(radius, 0, 2000), self._n(width, 0, 2000))

    def line(self, color, x1, y1, x2, y2, width=1):
        self._tick()
        pygame.draw.line(self._s, _parse_color(color), self._p(x1, y1), self._p(x2, y2),
                         self._n(width, 1, 8))

    def polygon(self, color, points, width=0):
        self._tick()
        if not isinstance(points, (list, tuple)) or not (3 <= len(points) <= 32):
            raise KernelError(ErrorCode.E102, "polygon: от 3 до 32 точек")
        pts = [self._p(*_pos_arg(p)) for p in points]
        pygame.draw.polygon(self._s, _parse_color(color), pts, self._n(width, 0, 2000))

    def text(self, color, x, y, s):
        self._tick()
        self._s.blit(self._f.render(str(s)[:120], True, _parse_color(color)), self._hp(x, y))

    def sprite(self, name, x, y):
        self._tick()
        s = self._sp.get(name)
        if s is None:
            raise KernelError(ErrorCode.E203, f"спрайт {name!r} не найден")
        self._s.blit(s, self._p(x, y))

    def frame(self, name, index, x, y, fw, fh):
        # кадр из листа: кадры идут слева направо, затем вниз; fw x fh — размер кадра
        self._tick()
        s = self._sp.get(name)
        if s is None:
            raise KernelError(ErrorCode.E203, f"спрайт {name!r} не найден")
        if not all(isinstance(v, int) and not isinstance(v, bool) and v > 0 for v in (index, fw, fh)):
            raise KernelError(ErrorCode.E102, "frame: целые положительные")
        if fw > s.get_width() or fh > s.get_height():
            raise KernelError(ErrorCode.E102, "frame: кадр больше листа")
        cols = max(1, s.get_width() // fw)
        sx, sy = (index % cols) * fw, (index // cols) * fh
        if sy + fh > s.get_height():
            raise KernelError(ErrorCode.E102, "frame: кадр вне листа")
        self._s.blit(s, self._p(x, y), pygame.Rect(sx, sy, fw, fh))

    def sprite_size(self, name):
        s = self._sp.get(name)
        return None if s is None else s.get_size()


TILE_MAP_MAX_W = 200
TILE_MAP_MAX_H = 60
SWEEP_MAX_STEPS = 400


class TileMap:
    # карта из строк: символы из solid — стены; за пределами карты всё стена
    def __init__(self, rows, solid="#", tile=16):
        if not isinstance(rows, (list, tuple)) or not (0 < len(rows) <= TILE_MAP_MAX_H):
            raise KernelError(ErrorCode.E102, f"карта: от 1 до {TILE_MAP_MAX_H} строк")
        w = len(rows[0]) if isinstance(rows[0], str) else -1
        if not (0 < w <= TILE_MAP_MAX_W) or any(not isinstance(r, str) or len(r) != w for r in rows):
            raise KernelError(ErrorCode.E102, "карта: строки одинаковой длины")
        if not isinstance(solid, str) or not (0 < len(solid) <= 8):
            raise KernelError(ErrorCode.E102, "solid: строка до 8 символов")
        if not (isinstance(tile, int) and not isinstance(tile, bool) and 4 <= tile <= 64):
            raise KernelError(ErrorCode.E102, "tile: 4..64")
        self.rows = list(rows)
        self.solid = set(solid)
        self.tile = tile
        self.w = w
        self.h = len(rows)

    def solid_at(self, px, py):
        tx, ty = px // self.tile, py // self.tile
        if tx < 0 or ty < 0 or tx >= self.w or ty >= self.h:
            return True
        return self.rows[ty][tx] in self.solid

    def _blocked(self, x, y, w, h):
        for px, py in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
            if self.solid_at(px, py):
                return True
        return False

    def sweep(self, x, y, w, h, dx, dy):
        # двигает прямоугольник по осям до стены; возвращает (x, y, упёрся_x, упёрся_y)
        x, y = int(x), int(y)
        w, h = max(1, int(w)), max(1, int(h))
        hit_x = hit_y = False
        sx = 1 if dx > 0 else -1
        for _ in range(min(int(abs(dx)), SWEEP_MAX_STEPS)):
            if self._blocked(x + sx, y, w, h):
                hit_x = True
                break
            x += sx
        sy = 1 if dy > 0 else -1
        for _ in range(min(int(abs(dy)), SWEEP_MAX_STEPS)):
            if self._blocked(x, y + sy, w, h):
                hit_y = True
                break
            y += sy
        return x, y, hit_x, hit_y


BODY_MAX_SPEED = 1200.0
PARTICLES_MAX = 300
EASES = ("linear", "in", "out", "inout")


def ease(t, kind="linear"):
    # функции плавности: t от 0 до 1
    t = max(0.0, min(1.0, float(t)))
    if kind == "linear":
        return t
    if kind == "in":
        return t * t
    if kind == "out":
        return 1 - (1 - t) * (1 - t)
    if kind == "inout":
        return 2 * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 2) / 2
    raise KernelError(ErrorCode.E102, f"ease: {kind!r}, допустимо {EASES}")


class Tween:
    # плавное изменение значения от start к end за duration секунд
    def __init__(self, start, end, duration, kind="linear"):
        dur = float(duration)
        if not (0.01 <= dur <= 60):
            raise KernelError(ErrorCode.E102, "tween: длительность 0.01..60 с")
        ease(0, kind)
        self.a = float(start)
        self.b = float(end)
        self.dur = dur
        self.kind = kind
        self.t = 0.0

    def update(self, dt):
        self.t = min(self.dur, self.t + max(0.0, min(0.1, float(dt))))
        return self.value()

    def value(self):
        return self.a + (self.b - self.a) * ease(self.t / self.dur, self.kind)

    def done(self):
        return self.t >= self.dur - 1e-9


class Body:
    # тело с гравитацией; столкновения решает TileMap.sweep; скорости в пикселях/с
    def __init__(self, x, y, w, h, gravity=600.0, friction=0.0):
        if not (isinstance(w, int) and isinstance(h, int) and 1 <= w <= 256 and 1 <= h <= 256):
            raise KernelError(ErrorCode.E102, "body: размер 1..256")
        self.x = float(x)
        self.y = float(y)
        self.w = w
        self.h = h
        self.vx = 0.0
        self.vy = 0.0
        self.gravity = float(gravity)
        self.friction = max(0.0, min(10.0, float(friction)))
        self.on_ground = False
        self.hit_wall = False
        self._ax = 0.0
        self._ay = 0.0

    def rect(self):
        return (int(round(self.x)), int(round(self.y)), self.w, self.h)

    def step(self, dt, tmap=None):
        dt = max(0.0, min(0.1, float(dt)))
        self.vy = max(-BODY_MAX_SPEED, min(BODY_MAX_SPEED, self.vy + self.gravity * dt))
        if self.on_ground and self.friction:
            self.vx *= max(0.0, 1.0 - self.friction * dt)
        dx, dy = self.vx * dt, self.vy * dt
        if tmap is None:
            self.x += dx
            self.y += dy
            self.on_ground = False
            self.hit_wall = False
            return
        self._ax += dx
        self._ay += dy
        ix, iy = int(self._ax), int(self._ay)
        self._ax -= ix
        self._ay -= iy
        nx, ny, hx, hy = tmap.sweep(round(self.x), round(self.y), self.w, self.h, ix, iy)
        self.x, self.y = float(nx), float(ny)
        self.hit_wall = hx
        if hx:
            self.vx = 0.0
        if hy:
            self.vy = 0.0
        if iy != 0:
            self.on_ground = hy and iy > 0
        elif self.vy >= 0:
            _, _, _, self.on_ground = tmap.sweep(round(self.x), round(self.y), self.w, self.h, 0, 1)
        else:
            self.on_ground = False


class Particles:
    # частицы: [x, y, vx, vy, жизнь, цвет, гравитация]; общий лимит количества
    def __init__(self, rand, max_count=200):
        if not (isinstance(max_count, int) and 1 <= max_count <= PARTICLES_MAX):
            raise KernelError(ErrorCode.E102, f"particles: 1..{PARTICLES_MAX}")
        self.rand = rand
        self.max = max_count
        self.items = []

    def emit(self, x, y, n, color, speed=80.0, life=0.6, gravity=200.0):
        _parse_color(color)
        n = max(0, min(50, int(n)))
        for _ in range(n):
            if len(self.items) >= self.max:
                break
            ang = self.rand() * 6.2831853
            sp = float(speed) * (0.3 + 0.7 * self.rand())
            self.items.append([float(x), float(y), math.cos(ang) * sp, math.sin(ang) * sp,
                               max(0.05, min(5.0, float(life))), color, float(gravity)])

    def update(self, dt):
        dt = max(0.0, min(0.1, float(dt)))
        alive = []
        for p in self.items:
            p[4] -= dt
            if p[4] <= 0:
                continue
            p[3] += p[6] * dt
            p[0] += p[2] * dt
            p[1] += p[3] * dt
            alive.append(p)
        self.items = alive

    def draw(self, gfx):
        for p in self.items:
            gfx.rect(p[5], p[0] - 1, p[1] - 1, 2, 2)

    def count(self):
        return len(self.items)


class Task:
    # задача таймера: every (повторная) или after (однократная)
    def __init__(self, fn, interval, once):
        self.fn = fn
        self.interval = interval
        self.once = once
        self.next_t = time.time() + interval
        self.active = True

    def cancel(self):
        self.active = False


class AppWindow(Process, Window):
    # базовое окно приложения. Модуль переопределяет хуки:
    # draw_content, on_click, on_text, on_key, on_open, on_close, on_minimize,
    # on_restore, on_focus, on_blur, on_update(dt)
    NAME = "app"

    def __init__(self, kernel, wm, name, title, w=320, h=220, kbd=None):
        Process.__init__(self, kernel, wm)
        self.NAME = name
        self.mem = Memory(name)
        self.kbd = kbd
        self.widgets = []
        self.modal = None
        self.popup = None
        self.focus_widget = None
        self.styles = {}
        self.gfx = None
        self.sprites = {}
        self.held = set()
        self.pointer_keys = set()
        self._mdown = False
        Window.__init__(self, wm, title, 150, 150, w, h)
        self.window = self

    # --- отрисовка и ввод ---
    def draw_content(self, surf, font, c):
        pass

    def on_click(self, pos, c):
        pass

    def on_text(self, text):
        pass

    def on_key(self, name):
        pass

    # --- жизненный цикл: хуки модуля ---
    def on_open(self):
        pass

    def on_close(self):
        pass

    def on_minimize(self):
        pass

    def on_restore(self):
        pass

    def on_focus(self):
        pass

    def on_blur(self):
        pass

    def on_update(self, dt):
        pass

    def mouse_down(self, pos, c):
        pass

    def mouse_move(self, pos, c):
        pass

    def mouse_up(self, pos, c):
        pass

    def on_key_up(self, name):
        pass

    def press_key(self, name, fire=True):
        self.held.add(name)
        if fire:
            self.route_key(name)

    def press_pointer(self, name):
        self.pointer_keys.add(name)
        self.press_key(name)

    def release_key(self, name):
        if name in self.held:
            self.held.discard(name)
            self.safe_call(self.on_key_up, name)

    def _release_pointer(self):
        for n in list(self.pointer_keys):
            self.release_key(n)
        self.pointer_keys.clear()

    def is_held(self, name):
        return name in self.held

    def on(self, name, fn):
        try:
            if not isinstance(name, str) or not callable(fn):
                raise KernelError(ErrorCode.E102, "on: имя и функция")
            self.kernel.bus.subscribe(self, name, fn)
        except KernelError as e:
            self.kernel.report(e, "warn")

    def _closing(self):
        # системная часть закрытия: сохранить хранилище, отменить задачи, потом хук модуля
        flush = getattr(self, "store_flush", None)
        if callable(flush):
            flush()
        for t in self.timers:
            t.cancel()
        self.timers = []
        self.kernel.bus.unsubscribe_all(self)
        self.safe_call(self.on_close)

    def terminate(self):
        self._closing()
        Process.terminate(self)

    # --- таймеры ---
    def _add_task(self, seconds, fn, once):
        try:
            if not callable(fn) or not _is_number(seconds) or not (0.1 <= seconds <= 60):
                raise KernelError(ErrorCode.E102, "интервал 0.1..60 с")
            for t in self.timers:
                if t.active and t.fn == fn and t.once == once:
                    return t
            if len([t for t in self.timers if t.active]) >= MAX_TASKS:
                raise KernelError(ErrorCode.E605, f"не больше {MAX_TASKS} задач")
            task = Task(fn, float(seconds), once)
            self.timers.append(task)
            return task
        except KernelError as e:
            self.kernel.report(e, "warn")
            return None

    def every(self, seconds, fn):
        return self._add_task(seconds, fn, False)

    def after(self, seconds, fn):
        return self._add_task(seconds, fn, True)

    def cancel(self, task):
        if task is not None:
            task.cancel()

    def tick_timers(self):
        Process.tick_timers(self)
        now = time.time()
        if now - getattr(self, "_flush_check_t", 0) >= FLUSH_EVERY:
            self._flush_check_t = now
            flush = getattr(self, "store_flush", None)
            if callable(flush) and self.state == "running":
                flush()

    # --- экранная клавиатура ---
    def keyboard_on(self):
        if self.kbd is None:
            return
        self.kbd.onkey = self._kbd_value
        self.kbd.numeric = False
        self.kbd.visible = True

    def keyboard_off(self):
        if self.kbd is not None:
            self.kbd.visible = False

    def _kbd_value(self, value):
        if value in ("backspace", "enter", "left", "right"):
            self.route_key(value)
        else:
            self.route_text(value)

    def route_text(self, text):
        if self.modal is not None or self.popup is not None:
            return
        if self.focus_widget is not None and self.focus_widget.handle_text(text, self):
            return
        self.safe_call(self.on_text, text)

    def route_key(self, name):
        if self.modal is not None or self.popup is not None:
            return
        if self.focus_widget is not None and self.focus_widget.handle_key(name, self):
            return
        self.safe_call(self.on_key, name)

    def style(self, kind, props):
        self.styles[kind] = validate_style(kind, props)

    def style_for(self, kind):
        # итоговые цвета: тема по умолчанию, переопределённые приложением, контраст
        theme_bg = {"button": BTN, "text": WIN_BG}.get(kind, KEY_BG)
        radius = {"button": 8, "text": 0, "textfield": 8, "listview": 8}.get(kind, 6)
        st = {"bg": theme_bg, "fg": TEXT, "border": ACCENT_SOFT, "radius": radius}
        st.update(self.styles.get(kind, {}))
        if abs(_lum(st["bg"]) - _lum(st["fg"])) < 0.35:
            st["fg"] = (255, 255, 255) if _lum(st["bg"]) < 0.5 else (0, 0, 0)
        return st

    def palette(self):
        # цвета для собственной отрисовки в draw_content: стиль "text" или тема
        st = self.style_for("text")
        return {"bg": st["bg"], "fg": st["fg"], "accent": ACCENT, "dim": DIM}

    def add_widget(self, w):
        if len(self.widgets) >= MAX_WIDGETS:
            raise KernelError(ErrorCode.E605, f"не больше {MAX_WIDGETS} виджетов")
        self.widgets.append(w)
        return w

    def remove_widget(self, w):
        if w in self.widgets:
            self.widgets.remove(w)
        if self.focus_widget is w:
            self.focus_widget = None

    def dialog(self, d):
        self.modal = d
        self.focus_widget = None

    def popup_menu(self, items, x, y, on_choose=None):
        self.popup = ContextMenu(items, x, y, on_choose)

    def _draw_widgets(self, surf, font, c):
        for w in self.widgets:
            if w.visible:
                w.draw(surf, font, c, self)
        if self.popup is not None:
            self.popup.draw(surf, font, c, self)
        if self.modal is not None:
            self.modal.draw(surf, font, c, self)

    def _mouse_widgets(self, pos, c):
        if self.popup is not None:
            self.popup.handle_mouse(pos, c, self)
            return True
        if self.modal is not None:
            return bool(self.modal.handle_mouse(pos, c, self))
        self.focus_widget = None
        for w in reversed(self.widgets):
            if w.visible and w.enabled and w.abs(c).collidepoint(pos):
                if isinstance(w, TextField):
                    self.focus_widget = w
                    self.keyboard_on()
                return bool(w.handle_mouse(pos, c, self))
        return False

    def draw_window(self, surf, font):
        if self.state == "crashed":
            return
        self.draw_frame(surf, font, self.wm.top() is self)
        c = self.content_rect()
        clip_prev = surf.get_clip()
        surf.set_clip(c)
        try:
            self.gfx = Gfx(surf, font, c, self.sprites)
            self.draw_content(surf, font, c)
            self._draw_widgets(surf, font, c)
        finally:
            surf.set_clip(clip_prev)

    def handle_event(self, ev):
        res = Window.handle_event(self, ev)
        if res == "close":
            self._closing()
            return res
        c = self.content_rect()
        if ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1 and c.collidepoint(ev.pos):
            self._mdown = True
            if not self._mouse_widgets(ev.pos, c):
                self.safe_call(self.on_click, ev.pos, c)
                self.safe_call(self.mouse_down, ev.pos, c)
            return "focus"
        if ev.type == pygame.MOUSEMOTION and self._mdown:
            self.safe_call(self.mouse_move, ev.pos, c)
            return res
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and self.pointer_keys:
            self._release_pointer()
        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1 and self._mdown:
            self._mdown = False
            self.safe_call(self.mouse_up, ev.pos, c)
            return res
        if ev.type == pygame.MOUSEWHEEL and c.collidepoint(logical_mouse_pos()):
            for w in reversed(self.widgets):
                if w.visible and w.abs(c).collidepoint(logical_mouse_pos()) and w.handle_wheel(ev.y):
                    return "focus"
        return res


def app_theme():
    # копия текущей палитры: модуль может читать цвета, но не менять их
    return {k: globals()[k] for k in THEMES[DEFAULT_THEME]}


STORE_VALUE_MAX = 4000      # символов в одном значении
STORE_APP_MAX = 16000       # символов на всё хранилище приложения
NOTIFY_GAP = 2.0            # минимум секунд между уведомлениями
NOTIFY_PER_MIN = 10         # максимум уведомлений в минуту
FILE_LIST_TTL = 1.0         # список файлов кэшируется на секунду
FILE_MAX = 20000
FILE_COUNT_MAX = 20
FLUSH_EVERY = 5.0           # как часто проверять грязное хранилище и сохранять


def wrap_text(text, font, width):
    # перенос по словам; слишком длинное слово режется по ширине
    lines = []
    for para in str(text).split("\n"):
        cur = ""
        for word in para.split(" "):
            cand = word if not cur else cur + " " + word
            if font.size(cand)[0] <= width:
                cur = cand
                continue
            if cur:
                lines.append(cur)
            while font.size(word)[0] > width and len(word) > 1:
                k = len(word)
                while k > 1 and font.size(word[:k])[0] > width:
                    k -= 1
                lines.append(word[:k])
                word = word[k:]
            cur = word
        lines.append(cur)
    return lines


def make_api(name, kernel, fs, wm, kbd, granted, sprites=None):
    if sprites is None:
        sprites = {}
    state = {"cache": None, "dirty": False, "notes": [], "files": None, "files_t": 0.0}

    def need(perm):
        # проверка права внутри каждого системного метода, а не только в модуле
        if perm not in granted:
            raise KernelError(ErrorCode.E602, f"{name}: нет права {perm}")

    def log(level, detail):
        klog(str(level)[:5], ("APP", "APP_LOG", ""), f"{name}: {str(detail)[:200]}")

    def notify(text, level="info"):
        need("notifications")
        now = time.time()
        recent = [t for t in state["notes"] if now - t < 60]
        state["notes"] = recent
        if (recent and now - recent[-1] < NOTIFY_GAP) or len(recent) >= NOTIFY_PER_MIN:
            klog("WARN", ErrorCode.E603, f"{name}: уведомление отброшено (лимит)")
            return False
        recent.append(now)
        kernel.report(KernelError(("APP", "APP_NOTIFY", ""), f"{name}: {str(text)[:80]}"), level)
        return True

    def _soft_notify(text):
        # внутренняя ошибка приложения: без права на уведомления пишем только в журнал
        if "notifications" in granted:
            notify(text, "warn")
        else:
            klog("WARN", ErrorCode.E602, f"{name}: {text}")

    def _app_folder(create):
        if create:
            if fs.get_node(["app_data"]) is None:
                fs.mkdir([], "app_data")
            if fs.get_node(["app_data", name]) is None:
                fs.mkdir(["app_data"], name)
            if fs.get_node(["app_data", name, "files"]) is None:
                fs.mkdir(["app_data", name], "files")
        return fs.get_node(["app_data", name, "files"])

    # --- хранилище ---
    def _load_cache():
        if state["cache"] is None:
            node = fs.get_node(["app_data", name])
            cache = {}
            if isinstance(node, dict):
                for k, v in node.items():
                    if isinstance(v, str):
                        cache[k] = v
                    else:
                        klog("WARN", ErrorCode.E201, f"{name}: повреждённое значение {k!r} отброшено")
            state["cache"] = cache
        return state["cache"]

    def _flush():
        if not state["dirty"]:
            return True
        try:
            _app_folder(True)
            node = fs.get_node(["app_data", name])
            for k in [k for k, v in node.items() if isinstance(v, str)]:
                del node[k]
            node.update(_load_cache())
            fs.save()
            state["dirty"] = False
            return True
        except KernelError as e:
            klog("ERROR", e.code, f"{name}: сохранение хранилища: {e.detail}")
            _soft_notify("ошибка сохранения, повтор позже")
            return False

    def store_get(key, default=None):
        need("store")
        _check_key(key)
        return _load_cache().get(key, default)

    def store_set(key, value):
        need("store")
        try:
            _check_key(key)
            if not isinstance(value, str) or len(value) > STORE_VALUE_MAX:
                raise KernelError(ErrorCode.E601, f"заметка: до {STORE_VALUE_MAX} символов")
            cache = _load_cache()
            total = sum(len(v) for k, v in cache.items() if k != key) + len(value)
            if total > STORE_APP_MAX:
                raise KernelError(ErrorCode.E601, f"хранилище: лимит {STORE_APP_MAX} символов")
            cache[key] = value
            state["dirty"] = True
            return True
        except KernelError as e:
            _soft_notify("не сохранено: " + e.detail)
            return False

    def store_delete(key):
        need("store")
        _check_key(key)
        cache = _load_cache()
        if key in cache:
            del cache[key]
            state["dirty"] = True
            return True
        return False

    def store_clear():
        need("store")
        _load_cache().clear()
        state["dirty"] = True

    def store_keys():
        need("store")
        return sorted(_load_cache().keys())

    # --- файлы в app_data/<имя>/files ---
    def _fname(fname):
        if not isinstance(fname, str) or not (0 < len(fname) <= 32) or not all(
                c.isascii() and (c.isalnum() or c == "_") for c in fname):
            raise KernelError(ErrorCode.E604, f"имя файла: {fname!r}")
        return fname + ".txt"

    def _mutate_files(mutate):
        # все изменения файлов: при ошибке сохранения список возвращается к снимку
        node = _app_folder(True)
        snapshot = dict(node)
        try:
            mutate(node)
            fs.save()
        except KernelError:
            node.clear()
            node.update(snapshot)
            raise
        state["files"] = None
        try:
            kernel.bus.post("sys.file_changed", {"app": name}, "kernel")
        except KernelError as e:
            klog("WARN", e.code, e.detail)

    def file_list():
        need("filesystem.read")
        now = time.time()
        if state["files"] is None or now - state["files_t"] > FILE_LIST_TTL:
            node = _app_folder(False)
            state["files"] = sorted(k[:-4] for k in node) if isinstance(node, dict) else []
            state["files_t"] = now
        return list(state["files"])

    def file_read(fname):
        need("filesystem.read")
        f = _fname(fname)
        node = _app_folder(False)
        return node.get(f, "") if isinstance(node, dict) else ""

    def file_exists(fname):
        need("filesystem.read")
        f = _fname(fname)
        node = _app_folder(False)
        return isinstance(node, dict) and f in node

    def file_stat(fname):
        need("filesystem.read")
        f = _fname(fname)
        node = _app_folder(False)
        if not isinstance(node, dict) or f not in node:
            return None
        return {"size": len(node[f]), "name": fname}

    def _put(fname, text, append):
        need("filesystem.write")
        f = _fname(fname)
        if not isinstance(text, str):
            raise KernelError(ErrorCode.E601, "текст: строка")
        node = _app_folder(True)
        old = node.get(f)
        new = (old + text) if (append and old is not None) else text
        if len(new) > FILE_MAX:
            raise KernelError(ErrorCode.E601, f"файл: до {FILE_MAX} символов")
        if f not in node and len(node) >= FILE_COUNT_MAX:
            raise KernelError(ErrorCode.E504, f"не больше {FILE_COUNT_MAX} файлов")

        def mutate(n):
            n[f] = new
        _mutate_files(mutate)
        return True

    def file_write(fname, text):
        need("filesystem.write")
        try:
            return _put(fname, text, False)
        except KernelError as e:
            _soft_notify("файл не записан: " + e.detail)
            return False

    def file_append(fname, text):
        need("filesystem.write")
        try:
            return _put(fname, text, True)
        except KernelError as e:
            _soft_notify("файл не записан: " + e.detail)
            return False

    def file_delete(fname):
        need("filesystem.write")
        f = _fname(fname)
        node = _app_folder(False)
        if not isinstance(node, dict) or f not in node:
            return False

        def mutate(n):
            del n[f]
        try:
            _mutate_files(mutate)
            return True
        except KernelError as e:
            _soft_notify("не удалено: " + e.detail)
            return False

    def file_rename(old, new):
        need("filesystem.write")
        fo, fn = _fname(old), _fname(new)
        node = _app_folder(False)
        if not isinstance(node, dict) or fo not in node or fn in node:
            return False

        def mutate(n):
            n[fn] = n.pop(fo)
        try:
            _mutate_files(mutate)
            return True
        except KernelError as e:
            _soft_notify("не переименовано: " + e.detail)
            return False

    # контекст текущего окна — чтобы в update/draw писать held("left") без self
    _ctx = {"app": None, "g": None}

    def held(key_name):
        app = _ctx["app"]
        return bool(app and app.is_held(str(key_name)))

    def pressed(key_name):
        # одноразовое нажатие в этом кадре (edge) — упрощённо через held
        return held(key_name)

    class Actor:
        # простой объект для игр: x, y, w, h, цвет, скорость
        def __init__(self, x=0, y=0, w=32, h=32, color="#39B978", speed=180):
            self.x = float(x)
            self.y = float(y)
            self.w = int(w)
            self.h = int(h)
            self.color = color
            self.speed = float(speed)
            self.vx = 0.0
            self.vy = 0.0

        def move(self, left=False, right=False, up=False, down=False, dt=1 / 60):
            dx = (1 if right else 0) - (1 if left else 0)
            dy = (1 if down else 0) - (1 if up else 0)
            self.x += dx * self.speed * float(dt)
            self.y += dy * self.speed * float(dt)
            return self

        def rect(self):
            return (int(self.x), int(self.y), self.w, self.h)

        def draw(self, g):
            g.rect(self.color, int(self.x), int(self.y), self.w, self.h, radius=6)

        def hits(self, other):
            if isinstance(other, Actor):
                return overlap(self.rect(), other.rect())
            return overlap(self.rect(), other)

        def clamp(self, x0, y0, x1, y1):
            self.x = max(x0, min(self.x, x1 - self.w))
            self.y = max(y0, min(self.y, y1 - self.h))
            return self

    class Camera:
        def __init__(self, x=0, y=0):
            self.x = float(x)
            self.y = float(y)

        def follow(self, target, lerp_t=1.0, offset=(0, 0)):
            # target: Actor или (x,y); lerp_t 0..1
            if hasattr(target, "x"):
                tx = float(target.x) + getattr(target, "w", 0) * 0.5
                ty = float(target.y) + getattr(target, "h", 0) * 0.5
            else:
                tx, ty = float(target[0]), float(target[1])
            tx += float(offset[0])
            ty += float(offset[1])
            t = max(0.0, min(1.0, float(lerp_t)))
            self.x += (tx - self.x) * t
            self.y += (ty - self.y) * t
            return self

        def apply(self, g):
            if g is not None:
                g.camera(int(self.x), int(self.y))
            return self

    class Scene:
        # простой контейнер сущностей + камера + спавн
        def __init__(self):
            self.entities = []
            self.camera = Camera()
            self._spawn_id = 0

        def add(self, ent):
            self.entities.append(ent)
            return ent

        def spawn(self, factory, *args, **kwargs):
            # factory: класс/функция -> объект; удобный id
            ent = factory(*args, **kwargs) if callable(factory) else factory
            if hasattr(ent, "id") is False:
                try:
                    ent.id = self._spawn_id
                except Exception:
                    pass
            self._spawn_id += 1
            self.entities.append(ent)
            return ent

        def remove(self, ent):
            if ent in self.entities:
                self.entities.remove(ent)
            return self

        def clear(self):
            self.entities.clear()
            return self

        def update(self, dt):
            alive = []
            for ent in self.entities:
                fn = getattr(ent, "update", None)
                if callable(fn):
                    try:
                        fn(dt)
                    except Exception:
                        continue
                if getattr(ent, "dead", False):
                    continue
                alive.append(ent)
            self.entities = alive
            return self

        def draw(self, g):
            self.camera.apply(g)
            for ent in self.entities:
                fn = getattr(ent, "draw", None)
                if callable(fn):
                    try:
                        fn(g)
                    except Exception:
                        pass
            return self

        def follow(self, target, lerp_t=1.0, offset=(0, 0)):
            self.camera.follow(target, lerp_t, offset)
            return self

    class AppBase(AppWindow):
        # legacy / системный базовый класс (полный контроль хуков)
        def __init__(self, title, w=320, h=220):
            AppWindow.__init__(self, kernel, wm, name, title, w, h, kbd=kbd)
            self.store_flush = _flush
            self.api_name = name

        def held(self, key_name):
            return self.is_held(str(key_name))

    class App(AppBase):
        # простой класс для игр: start / update / draw / key / click
        def start(self):
            pass

        def stop(self):
            pass

        def update(self, dt):
            pass

        def draw(self, g):
            pass

        def key(self, name):
            pass

        def key_up(self, name):
            pass

        def click(self, pos):
            pass

        def text_input(self, text):
            pass

        def focus(self):
            pass

        def blur(self):
            pass

        def on_open(self):
            prev = _ctx["app"]
            _ctx["app"] = self
            try:
                self.start()
            finally:
                _ctx["app"] = prev

        def on_close(self):
            prev = _ctx["app"]
            _ctx["app"] = self
            try:
                self.stop()
            finally:
                _ctx["app"] = prev

        def on_update(self, dt):
            prev = _ctx["app"]
            _ctx["app"] = self
            try:
                self.update(dt)
            finally:
                _ctx["app"] = prev

        def draw_content(self, surf, font, c):
            if self.gfx is None:
                return
            prev_a, prev_g = _ctx["app"], _ctx["g"]
            _ctx["app"] = self
            _ctx["g"] = self.gfx
            try:
                self.draw(self.gfx)
            finally:
                _ctx["app"] = prev_a
                _ctx["g"] = prev_g

        def on_key(self, name):
            prev = _ctx["app"]
            _ctx["app"] = self
            try:
                self.key(name)
            finally:
                _ctx["app"] = prev

        def on_key_up(self, name):
            prev = _ctx["app"]
            _ctx["app"] = self
            try:
                self.key_up(name)
            finally:
                _ctx["app"] = prev

        def on_click(self, pos, c):
            prev = _ctx["app"]
            _ctx["app"] = self
            try:
                self.click((pos[0] - c.x, pos[1] - c.y))
            finally:
                _ctx["app"] = prev

        def on_text(self, text):
            prev = _ctx["app"]
            _ctx["app"] = self
            try:
                self.text_input(text)
            finally:
                _ctx["app"] = prev

        def on_focus(self):
            self.focus()

        def on_blur(self):
            self.blur()

    class UIBuilder:
        # декларативный UI: описал — API собрал окно
        def __init__(self):
            self._items = []
            self._title = "App"
            self._size = (320, 220)
            self._bg = None

        def size(self, w, h):
            self._size = (int(w), int(h))
            return self

        def title(self, t):
            self._title = str(t)[:40]
            return self

        def bg(self, color):
            self._bg = color
            return self

        def text(self, label, x=16, y=16, color=None):
            self._items.append(("text", {
                "label": str(label)[:120], "x": int(x), "y": int(y),
                "color": color,
            }))
            return self

        def button(self, label, x=16, y=48, w=140, h=32, on_click=None):
            self._items.append(("button", {
                "label": str(label)[:24], "x": int(x), "y": int(y),
                "w": int(w), "h": int(h), "on_click": on_click,
            }))
            return self

        def field(self, x=16, y=48, w=200, h=28, text="", max_len=200, on_change=None):
            self._items.append(("field", {
                "x": int(x), "y": int(y), "w": int(w), "h": int(h),
                "text": str(text)[:max_len], "max_len": int(max_len),
                "on_change": on_change,
            }))
            return self

        def space(self, h=12):
            self._items.append(("space", {"h": int(h)}))
            return self

        def build(self, app_name=None, icon=None):
            title = app_name or self._title
            w, h = self._size
            items = list(self._items)
            bg = self._bg

            class DeclarativeApp(App):
                def __init__(self):
                    App.__init__(self, title, w, h)
                    self._labels = []
                    y_auto = 16
                    for kind, spec in items:
                        if kind == "space":
                            y_auto += spec["h"]
                            continue
                        if kind == "text":
                            self._labels.append(spec)
                            y_auto = max(y_auto, spec["y"] + 22)
                        elif kind == "button":
                            self.add_widget(Button(
                                spec["x"], spec["y"], spec["w"], spec["h"],
                                spec["label"], spec.get("on_click"),
                            ))
                            y_auto = max(y_auto, spec["y"] + spec["h"] + 8)
                        elif kind == "field":
                            self.add_widget(TextField(
                                spec["x"], spec["y"], spec["w"], spec["h"],
                                spec.get("text", ""), spec.get("max_len", 200),
                                spec.get("on_change"),
                            ))
                            y_auto = max(y_auto, spec["y"] + spec["h"] + 8)

                def draw(self, g):
                    pal = self.palette()
                    if bg is not None:
                        g.fill(bg)
                    else:
                        g.fill(pal["bg"])
                    for spec in self._labels:
                        col = spec.get("color") or pal["fg"]
                        g.text(col, spec["x"], spec["y"], spec["label"])

            return pack(title, DeclarativeApp(), icon=icon)

    def UI():
        return UIBuilder()

    def app(title, build=None, width=320, height=220, icon=None):
        # api["app"]("Hello", build=lambda ui: ui.text(...).button(...))
        ui = UIBuilder().title(title).size(width, height)
        if callable(build):
            build(ui)
        return ui.build(title, icon=icon)
    def emit(event, data=None):
        try:
            kernel.bus.post(event, data, "app:" + name)
            return True
        except KernelError as e:
            klog("WARN", e.code, f"{name}: {e.detail}")
            return False

    def clipboard_set(text):
        if not isinstance(text, str) or len(text) > CLIP_MAX:
            return False
        kernel.clip = text
        return True

    def clipboard_get():
        return kernel.clip

    rng = {"s": (int(time.time() * 1000003) & 0xFFFFFFFF) or 1}

    def _next32():
        x = rng["s"]
        x ^= (x << 13) & 0xFFFFFFFF
        x ^= x >> 17
        x ^= (x << 5) & 0xFFFFFFFF
        rng["s"] = (x & 0xFFFFFFFF) or 1
        return rng["s"]

    def random_float():
        return _next32() / 4294967296.0

    def random_int(lo, hi):
        if not all(isinstance(v, int) and not isinstance(v, bool) for v in (lo, hi)) or hi < lo:
            raise KernelError(ErrorCode.E102, "random_int: целые lo <= hi")
        return lo + int(random_float() * (hi - lo + 1))

    def fps():
        return round(getattr(kernel, "fps", 0.0), 1)

    def overlap(a, b):
        return _rect_arg(a).colliderect(_rect_arg(b))

    def inside(pos, rect):
        return _rect_arg(rect).collidepoint(_pos_arg(pos))

    def make_sprite(sname, size, fn):
        if not _safe_stem(sname):
            raise KernelError(ErrorCode.E604, f"имя спрайта: {sname!r}")
        if not (isinstance(size, int) and not isinstance(size, bool) and 4 <= size <= CODE_SPRITE_SIDE):
            raise KernelError(ErrorCode.E102, f"размер спрайта 4..{CODE_SPRITE_SIDE}")
        if not callable(fn):
            raise KernelError(ErrorCode.E102, "make_sprite: функция")
        if len(sprites) >= SPRITES_PER_APP + CODE_SPRITE_MAX:
            raise KernelError(ErrorCode.E605, "слишком много спрайтов")
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        palette = {"accent": ACCENT, "text": TEXT, "bg": WIN_BG, "dim": DIM, "btn": BTN}
        fn(Canvas(surf, size), palette)
        sprites[sname] = surf
        return sname

    def anim_frame(count, rate=8):
        if not (isinstance(count, int) and not isinstance(count, bool) and 1 <= count <= 256):
            raise KernelError(ErrorCode.E102, "anim_frame: count 1..256")
        if not (isinstance(rate, (int, float)) and 1 <= rate <= 60):
            raise KernelError(ErrorCode.E102, "anim_frame: rate 1..60")
        return int(time.time() * rate) % count

    def tilemap(rows, solid="#", tile=16):
        return TileMap(rows, solid, tile)

    def ease_fn(t, kind="linear"):
        return ease(t, kind)

    def lerp(a, b, t):
        return float(a) + (float(b) - float(a)) * max(0.0, min(1.0, float(t)))

    def tween(start, end, duration, kind="linear"):
        return Tween(start, end, duration, kind)

    def body(x, y, w, h, gravity=600.0, friction=0.0):
        return Body(x, y, w, h, gravity, friction)

    def particles(max_count=200):
        return Particles(random_float, max_count)

    def screen_info():
        return DISPLAY.info()

    def logical_size():
        return (W, H)

    def clock_ms():
        return int(time.time() * 1000)

    def delta_clamp(dt, max_dt=0.05):
        try:
            d = float(dt)
        except (TypeError, ValueError):
            return 1.0 / 60.0
        if d <= 0:
            return 1.0 / 60.0
        return d if d <= max_dt else float(max_dt)

    def pack(app_name, window, icon=None):
        # удобный return для register()
        if not isinstance(app_name, str) or not app_name:
            raise KernelError(ErrorCode.E102, "pack: имя приложения")
        if not isinstance(window, AppWindow):
            raise KernelError(ErrorCode.E102, "pack: window должен быть App/AppBase")
        entry = {"name": app_name, "window": window}
        if icon is not None:
            entry["icon"] = icon
        return entry

    def has_perm(perm):
        return perm in granted

    def can(cap):
        return cap in caps

    caps = frozenset(BASE_CAPABILITIES | set(granted) | {
        "ui", "gfx", "mouse", "sprites", "tiles", "anim", "camera", "held", "screen", "time",
        "audio", "scene", "screenshot",
    })

    # --- пространства имён API 2.0 ---
    time_ns = {
        "now": time.time,
        "ms": clock_ms,
        "delta": delta_clamp,
        "fps": fps,
    }
    rand_ns = {
        "float": random_float,
        "int": random_int,
    }
    store_ns = {
        "get": store_get,
        "set": store_set,
        "delete": store_delete,
        "clear": store_clear,
        "keys": store_keys,
        "flush": lambda: (need("store"), _flush())[1],
    }
    files_ns = {
        "list": file_list,
        "read": file_read,
        "exists": file_exists,
        "stat": file_stat,
        "write": file_write,
        "append": file_append,
        "delete": file_delete,
        "rename": file_rename,
    }
    phys_ns = {
        "body": body,
        "tilemap": tilemap,
        "particles": particles,
        "tween": tween,
        "ease": ease_fn,
        "lerp": lerp,
        "overlap": overlap,
        "inside": inside,
        "actor": Actor,
    }
    sprites_ns = {
        "make": make_sprite,
        "frame": anim_frame,
    }
    input_ns = {
        "held": held,
        "pressed": pressed,
    }
    def audio_beep(freq=880, ms=80, volume=0.3):
        return AUDIO.beep(freq, ms, volume, tag=name)

    def audio_play(kind="click"):
        return AUDIO.play(kind)

    audio_ns = {
        "beep": audio_beep,
        "play": audio_play,
        "enabled": lambda: AUDIO_ENABLED and AUDIO.ok,
    }

    def screenshot(label="shot"):
        # снимок логического экрана в app_data/<app>/files/  (без модуля os)
        safe = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(label)[:24]) or "shot"
        fname = f"{safe}_{int(time.time())}.png"
        if not _safe_stem(fname.replace(".png", "")):
            fname = f"shot_{int(time.time())}.png"
        folder = "app_data/" + name + "/files"
        path = folder + "/" + fname
        try:
            _ensure_dir(folder)
            canvas = DISPLAY.canvas
            if canvas is None:
                canvas = pygame.display.get_surface()
            if canvas is None:
                return None
            pygame.image.save(canvas, path)
            return fname
        except Exception as e:
            klog("WARN", ErrorCode.E202, f"screenshot: {e}")
            return None
    game_ns = {
        "Actor": Actor,
        "Camera": Camera,
        "Scene": Scene,
        "held": held,
        "delta": delta_clamp,
        "overlap": overlap,
        "inside": inside,
    }
    # системный слой: шире, но Ring 3 — без kernel / реального fs / чужой памяти
    sys_ns = {
        "log": log,
        "notify": notify,
        "screen": screen_info,
        "logical_size": logical_size,
        "clipboard_get": clipboard_get,
        "clipboard_set": clipboard_set,
        "theme": app_theme,
        "emit": emit,
        "wrap_text": wrap_text,
        "icon_size": ICON_PX,
        "has_perm": has_perm,
        "can": can,
        "capabilities": lambda: frozenset(caps),
        "permissions": lambda: frozenset(granted),
        "app_name": name,
        "version": API_VERSION,
        "os_version": OS_VERSION,
        "mem_limit": MEM_LIMIT_BYTES,
        "screenshot": screenshot,
    }
    ui_ns = {
        "Button": Button,
        "TextField": TextField,
        "ListView": ListView,
        "Dialog": Dialog,
        "ContextMenu": ContextMenu,
        "DPad": DPad,
        "Builder": UIBuilder,
    }

    return {
        # мета
        "version": API_VERSION,
        "os_version": OS_VERSION,
        "capabilities": caps,

        # ---- простой слой (игры / декларативные приложения) ----
        "App": App,
        "AppBase": AppBase,          # sys-стиль, полный контроль хуков
        "Actor": Actor,
        "Camera": Camera,
        "Scene": Scene,
        "UI": UI,
        "app": app,
        "pack": pack,
        "held": held,
        "input": input_ns,
        "audio": audio_ns,
        "game": game_ns,

        "time": time_ns,
        "rand": rand_ns,
        "store": store_ns,
        "files": files_ns,
        "phys": phys_ns,
        "sprites": sprites_ns,
        "sys": sys_ns,
        "ui": ui_ns,

        # ярлыки
        "delta": delta_clamp,
        "fps": fps,
        "overlap": overlap,
        "inside": inside,
        "now": time.time,
        "ms": clock_ms,
        "screen": screen_info,
        "logical_size": logical_size,
        "screenshot": screenshot,

        # legacy 1.x
        "log": log,
        "theme": app_theme,
        "wrap_text": wrap_text,
        "icon_size": ICON_PX,
        "random_float": random_float,
        "random_int": random_int,
        "make_sprite": make_sprite,
        "anim_frame": anim_frame,
        "tilemap": tilemap,
        "ease": ease_fn,
        "lerp": lerp,
        "tween": tween,
        "body": body,
        "particles": particles,
        "clipboard_get": clipboard_get,
        "clipboard_set": clipboard_set,
        "notify": notify,
        "emit": emit,
        "flush": lambda: (need("store"), _flush())[1],
        "store_get": store_get,
        "store_set": store_set,
        "store_delete": store_delete,
        "store_clear": store_clear,
        "store_keys": store_keys,
        "file_list": file_list,
        "file_read": file_read,
        "file_exists": file_exists,
        "file_stat": file_stat,
        "file_write": file_write,
        "file_append": file_append,
        "file_delete": file_delete,
        "file_rename": file_rename,
        "clock_ms": clock_ms,
    }


APPS_ICON_DIR = "apps/icons"
ICON_FILE_MAX = 65536       # байт в PNG-файле
ICON_SRC_MAX = 512          # пикселей по каждой стороне исходника
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def _png_size(data):
    # размеры берутся из заголовка IHDR, до декодирования картинки
    if len(data) < 24 or data[:8] != PNG_MAGIC or data[12:16] != b"IHDR":
        return None
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def load_app_icon(name):
    # иконка приложения: apps/icons/<имя>.png; без подписи или с ошибкой — None
    path = APPS_ICON_DIR + "/" + name + ".png"
    try:
        with open(path, "rb") as f:
            data = f.read(ICON_FILE_MAX + 1)
    except FileNotFoundError:
        return None
    except OSError as e:
        klog("WARN", ErrorCode.E606, f"{path}: {e}")
        return None
    if len(data) > ICON_FILE_MAX:
        klog("WARN", ErrorCode.E606, f"{path}: файл больше {ICON_FILE_MAX} байт")
        return None
    size = _png_size(data)
    if size is None or max(size) > ICON_SRC_MAX or min(size) < 1:
        klog("WARN", ErrorCode.E606, f"{path}: не PNG или размер вне 1..{ICON_SRC_MAX}")
        return None
    if MANIFEST:
        if MANIFEST.get(path) != hashlib.sha256(data).hexdigest():
            klog("WARN", ErrorCode.E606, f"{path}: иконка не подписана или изменена")
            return None
    elif not DEV_MODE_ALLOW_UNSIGNED:
        klog("WARN", ErrorCode.E606, f"{path}: иконка без подписи")
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
        w, h = img.get_size()
        s = min(ICON_PX / w, ICON_PX / h, 1.0)   # только уменьшаем, пропорции сохраняем
        nw, nh = max(1, round(w * s)), max(1, round(h * s))
        if (nw, nh) != (w, h):
            img = pygame.transform.smoothscale(img, (nw, nh))
        out = pygame.Surface((ICON_PX, ICON_PX), pygame.SRCALPHA)
        out.blit(img, ((ICON_PX - nw) // 2, (ICON_PX - nh) // 2))
        return out
    except Exception as e:
        klog("WARN", ErrorCode.E606, f"{path}: не декодируется: {e}")
        return None


APPS_SPRITE_DIR = "apps/sprites"
SPRITE_FILE_MAX = 32768        # байт в PNG-спрайте
SPRITE_SIDE_MAX = 256          # пикселей по стороне для PNG-спрайта
SPRITE_MEM_MAX = 2 * 1024 * 1024   # декодированных пикселей (RGBA) на одно приложение
SPRITES_PER_APP = 32           # PNG-спрайтов на приложение
CODE_SPRITE_MAX = 16           # спрайтов, нарисованных кодом
CODE_SPRITE_SIDE = 64          # сторона кода-спрайта


def _safe_stem(s):
    return isinstance(s, str) and 0 < len(s) <= 32 and all(
        c.isascii() and (c.isalnum() or c == "_") for c in s)


def _sprite_index(name):
    # список PNG-файлов спрайтов модуля из apps/sprites/<имя>/index.json
    try:
        data = _read_json(APPS_SPRITE_DIR + "/" + name + "/index.json")
    except FileNotFoundError:
        return []
    except (json.JSONDecodeError, OSError) as e:
        klog("WARN", ErrorCode.E606, f"{name}: index спрайтов: {e}")
        return []
    if not isinstance(data, list):
        return []
    return [f for f in data[:SPRITES_PER_APP]
            if isinstance(f, str) and f.endswith(".png") and _safe_stem(f[:-4])]


def _sprite_paths(name):
    return [APPS_SPRITE_DIR + "/" + name + "/" + f for f in _sprite_index(name)]


def _png_checked(path, max_bytes, max_side):
    # общая проверка PNG: размер файла, заголовок, размеры, подпись
    try:
        with open(path, "rb") as f:
            data = f.read(max_bytes + 1)
    except OSError as e:
        klog("WARN", ErrorCode.E606, f"{path}: {e}")
        return None
    if len(data) > max_bytes:
        klog("WARN", ErrorCode.E606, f"{path}: больше {max_bytes} байт")
        return None
    size = _png_size(data)
    if size is None or max(size) > max_side or min(size) < 1:
        klog("WARN", ErrorCode.E606, f"{path}: не PNG или размер вне 1..{max_side}")
        return None
    if MANIFEST:
        if MANIFEST.get(path) != hashlib.sha256(data).hexdigest():
            klog("WARN", ErrorCode.E606, f"{path}: не подписан или изменён")
            return None
    elif not DEV_MODE_ALLOW_UNSIGNED:
        klog("WARN", ErrorCode.E606, f"{path}: без подписи")
        return None
    try:
        return pygame.image.load(path).convert_alpha()
    except Exception as e:
        klog("WARN", ErrorCode.E606, f"{path}: не декодируется: {e}")
        return None


def load_app_sprites(name):
    # PNG-спрайты приложения; общий бюджет памяти и количество ограничены
    out = {}
    used = 0
    for fname in _sprite_index(name):
        surf = _png_checked(APPS_SPRITE_DIR + "/" + name + "/" + fname,
                            SPRITE_FILE_MAX, SPRITE_SIDE_MAX)
        if surf is None:
            continue
        cost = surf.get_width() * surf.get_height() * 4
        if used + cost > SPRITE_MEM_MAX:
            klog("WARN", ErrorCode.E601, f"{name}: спрайты больше бюджета {SPRITE_MEM_MAX} байт")
            break
        used += cost
        out[fname[:-4]] = surf
    return out


class AppRegistry:
    def __init__(self):
        self.apps = []

    def load_index(self):
        try:
            data = _read_json(APPS_INDEX)
        except FileNotFoundError:
            _write_json_atomic(APPS_INDEX, [])
            return []
        except (json.JSONDecodeError, OSError) as e:
            klog("ERROR", ErrorCode.E606, f"index.json: {e}")
            return []
        if not isinstance(data, list):
            klog("ERROR", ErrorCode.E606, "index.json: ожидался список")
            return []
        return data

    def load_module(self, filename, kernel, wm, fs, kbd):
        try:
            if not valid_module_name(filename):
                raise KernelError(ErrorCode.E604, f"имя модуля недопустимо: {filename!r}")
            path = APPS_DIR + "/" + filename
            verify_module(path)
            src = _read_text(path)
            name = filename[:-3]
            # --- статический контроль ДО exec (не пускаем опасный код в процесс) ---
            ok_src, src_issues = ModuleVerifier.check_source(src, filename)
            if not ok_src:
                ModuleVerifier.report(kernel, filename, src_issues, "ERROR")
                raise KernelError(ErrorCode.E606,
                                  f"{filename}: отклонён verifier: {src_issues[0]}")
            env = {"__name__": name, "__builtins__": SAFE_BUILTINS}
            try:
                exec(compile(src, path, "exec"), env)
            except Exception as e:
                # падение при загрузке модуля — только модуль, ядро продолжает
                ModuleVerifier.report(kernel, filename, [f"exec: {e}"], "ERROR")
                raise KernelError(ErrorCode.E606, f"{filename}: ошибка загрузки: {e}")
            info = env.get("APP_INFO", {"permissions": []})
            if not isinstance(info, dict):
                raise KernelError(ErrorCode.E606, f"{filename}: APP_INFO должен быть словарём")
            perms = info.get("permissions", [])
            if not isinstance(perms, list) or not all(p in KNOWN_PERMISSIONS for p in perms):
                raise KernelError(ErrorCode.E606, f"{filename}: неизвестные права {perms}")
            need_api = info.get("api", (1, 0))
            if not (isinstance(need_api, tuple) and all(isinstance(x, int) for x in need_api)):
                raise KernelError(ErrorCode.E606, f"{filename}: api должен быть кортежем")
            if need_api > API_VERSION:
                raise KernelError(ErrorCode.E606, f"{filename}: нужен API {need_api}, есть {API_VERSION}")
            # 1.x приложения продолжают работать на рантайме 2.x (обратная совместимость)
            if need_api < (2, 0):
                klog("INFO", ErrorCode.E606,
                     f"{filename}: API {need_api[0]}.{need_api[1]} (legacy), рантайм {API_VERSION[0]}.{API_VERSION[1]}")
            sprites = load_app_sprites(name)
            api = make_api(name, kernel, fs, wm, kbd, frozenset(perms), sprites)
            reg = env.get("register")
            if not callable(reg):
                raise KernelError(ErrorCode.E606, f"{filename}: нет register(api)")
            try:
                entry = reg(api)
            except Exception as e:
                ModuleVerifier.report(kernel, filename, [f"register(): {e}"], "ERROR")
                raise KernelError(ErrorCode.E606, f"{filename}: register() упал: {e}")
            ok_ent, ent_issues = ModuleVerifier.check_entry(entry, filename)
            if not ok_ent:
                ModuleVerifier.report(kernel, filename, ent_issues, "ERROR")
                raise KernelError(ErrorCode.E606,
                                  f"{filename}: register отклонён: {ent_issues[0]}")
            if not isinstance(entry.get("window"), AppWindow):
                raise KernelError(ErrorCode.E606, f"{filename}: window должен быть AppWindow")
            entry["icon_png"] = load_app_icon(name)
            entry["window"].sprites = sprites
            if entry.get("icon") is not None and not callable(entry.get("icon")):
                entry["icon"] = None
            entry["api"] = need_api
            entry["file"] = filename
            entry["module"] = name
            wm.add(entry["window"])
            self.apps.append(entry)
            klog("INFO", ErrorCode.E606, f"загружен {filename}, права {sorted(perms)}")
            return entry
        except KernelError as e:
            klog("ERROR", e.code, e.detail)
            kernel.report(e)
        except Exception as e:
            klog("ERROR", ErrorCode.E606, f"{filename}: {e}")
            kernel.report(KernelError(ErrorCode.E606, f"{filename}: {e}"))
        return None

    def find_by_file(self, filename):
        for e in self.apps:
            if e.get("file") == filename or e.get("module") == filename.replace(".py", ""):
                return e
        return None

    def unload_module(self, filename, wm):
        # мягко выгружает окно модуля из WM и реестра
        entry = self.find_by_file(filename)
        if entry is None:
            # по имени файла без записи в registry
            stem = filename[:-3] if filename.endswith(".py") else filename
            for e in list(self.apps):
                if e.get("module") == stem or e.get("name") == stem:
                    entry = e
                    break
        if entry is None:
            return False
        win = entry.get("window")
        if win is not None:
            try:
                if hasattr(win, "terminate"):
                    win.terminate()
                else:
                    win.visible = False
                    if win in wm.windows:
                        wm.windows.remove(win)
            except Exception as e:
                klog("WARN", ErrorCode.E600, f"unload {filename}: {e}")
                try:
                    if win in wm.windows:
                        wm.windows.remove(win)
                except Exception:
                    pass
        if entry in self.apps:
            self.apps.remove(entry)
        klog("INFO", ErrorCode.E606, f"выгружен {filename}")
        return True

    def reload_module(self, filename, kernel, wm, fs, kbd):
        # hot-reload: unload + load без перезапуска ОС
        self.unload_module(filename, wm)
        entry = self.load_module(filename, kernel, wm, fs, kbd)
        if entry is not None:
            entry["window"].visible = False
            klog("INFO", ErrorCode.E606, f"перезагружен {filename}")
        return entry

    def load_builtin(self, mod_name, register_fn, kernel, wm, fs, kbd,
                     granted=None, os_ref=None):
        # системные / встроенные app через тот же register + verifier (без exec файла)
        if not isinstance(mod_name, str) or not mod_name or not callable(register_fn):
            raise KernelError(ErrorCode.E606, "load_builtin: имя и register_fn")
        # не дублируем
        existing = self.find_by_file("builtin:" + mod_name)
        if existing is not None:
            return existing
        granted = frozenset(granted or [])
        api = make_api(mod_name, kernel, fs, wm, kbd, granted, {})
        if os_ref is not None:
            api["_os_ref"] = os_ref  # только builtins; disk-модули этого не получают
        try:
            entry = register_fn(api)
        except Exception as e:
            ModuleVerifier.report(kernel, "builtin:" + mod_name, [f"register(): {e}"], "ERROR")
            raise KernelError(ErrorCode.E606, f"builtin:{mod_name}: register(): {e}")
        ok, issues = ModuleVerifier.check_entry(entry, "builtin:" + mod_name)
        if not ok:
            ModuleVerifier.report(kernel, "builtin:" + mod_name, issues, "ERROR")
            raise KernelError(ErrorCode.E606, f"builtin:{mod_name}: {issues[0]}")
        win = entry.get("window")
        if not isinstance(win, AppWindow):
            # LogViewer и т.п.: Process + Window
            if not (isinstance(win, Window) and isinstance(win, Process)):
                raise KernelError(ErrorCode.E606, f"builtin:{mod_name}: window не AppWindow/Process")
        entry["builtin"] = True
        entry["file"] = "builtin:" + mod_name
        entry["module"] = mod_name
        entry["api"] = API_VERSION
        if entry.get("icon") is not None and not callable(entry.get("icon")):
            entry["icon"] = None
        win = entry["window"]
        if not hasattr(win, "sprites"):
            try:
                win.sprites = {}
            except Exception:
                pass
        else:
            win.sprites = win.sprites or {}
        wm.add(win)
        self.apps.append(entry)
        entry["window"].visible = False
        klog("INFO", ErrorCode.E606, f"builtin загружен: {mod_name}")
        return entry

    def sign_missing(self):
        # подписывает только модули, которых ещё нет в манифесте.
        # подписанные модули не переподписываются: их изменение сообщается отдельно
        added, changed = 0, []
        for name in self.load_index():
            if not valid_module_name(name):
                continue
            path = APPS_DIR + "/" + name
            try:
                digest = file_sha256(path)
            except OSError:
                klog("WARN", ErrorCode.E606, f"{path}: не читается")
                continue
            if path in MANIFEST:
                if MANIFEST[path] != digest:
                    changed.append(name)
                continue
            MANIFEST[path] = digest
            added += 1
        for name in self.load_index():
            if not valid_module_name(name):
                continue
            ip = APPS_ICON_DIR + "/" + name[:-3] + ".png"
            if ip in MANIFEST:
                continue
            try:
                MANIFEST[ip] = file_sha256(ip)
                added += 1
            except OSError:
                pass
        for name in self.load_index():
            if not valid_module_name(name):
                continue
            for sp in _sprite_paths(name):
                if sp in MANIFEST:
                    continue
                try:
                    MANIFEST[sp] = file_sha256(sp)
                    added += 1
                except OSError:
                    pass
        if added:
            _write_json_atomic(APPS_MANIFEST, MANIFEST)
        return added, changed

    def load_all(self, kernel, wm, fs, kbd):
        broken = False
        try:
            if not os_exists_manifest():
                _write_json_atomic(APPS_MANIFEST, {})
            data = _read_json(APPS_MANIFEST)
            if isinstance(data, dict) and all(isinstance(k, str) and isinstance(v, str)
                                              for k, v in data.items()):
                MANIFEST.clear()
                MANIFEST.update(data)
            else:
                broken = True
                klog("ERROR", ErrorCode.E606, "manifest.json: неверный формат")
        except (json.JSONDecodeError, OSError) as e:
            broken = True
            klog("ERROR", ErrorCode.E606, f"manifest.json: {e}")
        except KernelError as e:
            broken = True
            klog("ERROR", e.code, e.detail)
        # повреждённый манифест не пересоздаём автоматически: иначе изменённые модули
        # получили бы новую подпись
        if AUTO_SIGN_NEW and not broken:
            try:
                self.sign_missing()
            except KernelError as e:
                klog("ERROR", e.code, e.detail)
        for name in self.load_index():
            self.load_module(name, kernel, wm, fs, kbd)


def os_exists_manifest():
    try:
        with open(APPS_MANIFEST, "rb"):
            return True
    except FileNotFoundError:
        return False


# ===== [ЗНАЧКИ ПРИЛОЖЕНИЙ (РИСУЮТСЯ КОДОМ)] =====
ICON_LIMIT_MS = 20.0        # дольше — предупреждение, иконка всё равно кэшируется


class Canvas:
    # холст иконки: рисует только внутри квадрата size x size; цвета проверяются
    def __init__(self, surface, size):
        self._s = surface
        self.size = size

    def _int(self, v, lo, hi):
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            raise KernelError(ErrorCode.E102, "icon: число ожидалось")
        return int(max(lo, min(hi, v)))

    def rect(self, color, x, y, w, h, radius=0, width=0):
        col = _parse_color(color)
        r = pygame.Rect(self._int(x, -self.size, 2 * self.size), self._int(y, -self.size, 2 * self.size),
                        self._int(w, 0, 2 * self.size), self._int(h, 0, 2 * self.size))
        r = r.clip(pygame.Rect(0, 0, self.size, self.size))
        if r.w > 0 and r.h > 0:
            pygame.draw.rect(self._s, col, r, self._int(width, 0, self.size),
                             border_radius=self._int(radius, 0, 12))

    def circle(self, color, cx, cy, radius, width=0):
        col = _parse_color(color)
        pygame.draw.circle(self._s, col, (self._int(cx, -self.size, 2 * self.size),
                                          self._int(cy, -self.size, 2 * self.size)),
                           self._int(radius, 0, self.size), self._int(width, 0, self.size))

    def line(self, color, x1, y1, x2, y2, width=1):
        col = _parse_color(color)
        pygame.draw.line(self._s, col,
                         (self._int(x1, -self.size, 2 * self.size), self._int(y1, -self.size, 2 * self.size)),
                         (self._int(x2, -self.size, 2 * self.size), self._int(y2, -self.size, 2 * self.size)),
                         self._int(width, 1, 8))



def _icon_editor(surf, r):
    box = r.inflate(-r.w // 3, -r.h // 4)
    pygame.draw.rect(surf, TEXT, box, 2, border_radius=3)
    for i in range(3):
        y = box.y + 8 + i * 6
        pygame.draw.line(surf, ACCENT, (box.x + 5, y), (box.right - 5, y), 2)


def _icon_files(surf, r):
    body = pygame.Rect(r.x + r.w // 5, r.y + r.h // 3, r.w * 3 // 5, r.h // 2)
    tab = pygame.Rect(r.x + r.w // 5, r.y + r.h // 3 - 6, r.w // 4, 8)
    pygame.draw.rect(surf, ACCENT, tab, border_radius=3)
    pygame.draw.rect(surf, ACCENT, body, border_radius=4)


def _icon_calc(surf, r):
    box = r.inflate(-r.w // 3, -r.h // 4)
    pygame.draw.rect(surf, TEXT, box, 2, border_radius=4)
    cw, ch = box.w // 3, box.h // 2
    for ry in range(2):
        for cx in range(3):
            cell = pygame.Rect(box.x + cx * cw + 3, box.y + ry * ch + 3, cw - 6, ch - 6)
            pygame.draw.rect(surf, ACCENT, cell, border_radius=2)


def _icon_log(surf, r):
    cy = r.centery
    for i, col in enumerate((GREEN, YELLOW, RED)):
        y = cy - 10 + i * 10
        pygame.draw.circle(surf, col, (r.x + r.w // 4, y), 3)
        pygame.draw.line(surf, TEXT, (r.x + r.w // 4 + 8, y), (r.right - r.w // 4, y), 2)


def _icon_default(surf, r):
    c = r.center
    pygame.draw.circle(surf, ACCENT, c, min(r.w, r.h) // 4, 2)
    pygame.draw.line(surf, ACCENT, (c[0] - 8, c[1]), (c[0] + 8, c[1]), 2)
    pygame.draw.line(surf, ACCENT, (c[0], c[1] - 8), (c[0], c[1] + 8), 2)


def _icon_store(surf, r):
    body = pygame.Rect(r.x + r.w // 5, r.y + r.h // 3, r.w * 3 // 5, r.h // 2)
    pygame.draw.rect(surf, ACCENT, body, border_radius=4)
    pygame.draw.arc(surf, TEXT, pygame.Rect(r.centerx - 8, r.y + 4, 16, 18), 0, 3.14, 2)


ICON_FUNCS = {
    "NovaStore": _icon_store,
    "Редактор": _icon_editor,
    "Файлы": _icon_files,
    "Калькулятор": _icon_calc,
    "Журнал": _icon_log,
}


# ===== [BOOTLOADER: ПРОВЕРКА, ВОССТАНОВЛЕНИЕ КОНФИГА, ЗАГРУЗКА] =====
DEFAULT_BOOT_CFG = {
    "boot_time": 3.0,
    "os_name": "NovaOS",
    "version": "1.4",
    "steps": ["check_config", "mount_fs", "init_wm", "init_ui"],
    "max_windows": DEFAULT_MAX_WINDOWS,
    "theme": DEFAULT_THEME,
    "dev_mode": False,
    "auto_sign": False,
    "show_fps": False,
    "watchdog_ms": 50,
    "log_level": "INFO",
    "fullscreen": False,
    "window_w": W,
    "window_h": H,
    "ui_lang": "ru",
    "audio": True,
}
BOOT_LIMITS = {
    "boot_time": (0.5, 10.0),
    "max_windows": (1, 20),
    "watchdog_ms": (10, 1000),
    "window_w": (MIN_WINDOW_W, 7680),
    "window_h": (MIN_WINDOW_H, 4320),
}
REQUIRED_STEPS = ["mount_fs", "init_wm", "init_ui"]
KNOWN_STEPS = ["check_config", "mount_fs", "init_wm", "init_ui"]


BOOT_SEQUENCE = ["check_config", "mount_fs", "init_wm", "init_ui"]


def _is_number(val):
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def validate_boot_cfg(cfg):
    for key, (lo, hi) in BOOT_LIMITS.items():
        val = cfg.get(key)
        if not _is_number(val) or not (lo <= val <= hi):
            klog("WARN", ErrorCode.E102, f"{key}={val!r} некорректно, взято по умолчанию")
            cfg[key] = DEFAULT_BOOT_CFG.get(key)
    steps = cfg.get("steps")
    if steps != BOOT_SEQUENCE:
        klog("WARN", ErrorCode.E103, f"steps={steps!r} отклонён, стандартный порядок")
        cfg["steps"] = list(BOOT_SEQUENCE)
    return cfg


class Bootloader:
    def __init__(self, kernel, cfg_path=BOOT_CFG):
        self.kernel = kernel
        self.cfg_path = cfg_path
        self.cfg = dict(DEFAULT_BOOT_CFG)
        self.log = []
        self.error = None
        self.result = {}
        self.done = False
        self.step_idx = 0
        self.t0 = time.time()

    def _check_config(self):
        try:
            user = _read_json(self.cfg_path)
            msg = "boot.json загружен"
        except FileNotFoundError:
            _write_json_atomic(self.cfg_path, DEFAULT_BOOT_CFG)
            user = dict(DEFAULT_BOOT_CFG)
            msg = "boot.json создан по умолчанию"
        except json.JSONDecodeError:
            try:
                user = _read_json(BOOT_BAK)
                _write_json_atomic(self.cfg_path, user)
                msg = "boot.json восстановлен из boot.json.bak"
                self.kernel.report(KernelError(ErrorCode.E101, "восстановлено из .bak"))
            except (FileNotFoundError, json.JSONDecodeError, OSError):
                raise KernelError(ErrorCode.E101, "основной и резервный не читаются")

        if not isinstance(user, dict):
            raise KernelError(ErrorCode.E102, "boot.json: корень не объект")
        self.cfg.update(validate_boot_cfg(dict(DEFAULT_BOOT_CFG, **user)))
        global DEV_MODE_ALLOW_UNSIGNED
        DEV_MODE_ALLOW_UNSIGNED = self.cfg.get("dev_mode") is True
        global AUTO_SIGN_NEW
        AUTO_SIGN_NEW = self.cfg.get("auto_sign") is True
        global WATCHDOG_MS, SHOW_FPS, LOG_LEVEL, UI_LANG, AUDIO_ENABLED
        WATCHDOG_MS = int(self.cfg.get("watchdog_ms", 50))
        SHOW_FPS = self.cfg.get("show_fps") is True
        LOG_LEVEL = self.cfg.get("log_level") if self.cfg.get("log_level") in ("INFO", "WARN", "ERROR") else "INFO"
        lang = self.cfg.get("ui_lang", "ru")
        UI_LANG = lang if lang in UI_STRINGS else "ru"
        AUDIO_ENABLED = self.cfg.get("audio") is not False
        try:
            set_theme(self.cfg.get("theme", DEFAULT_THEME))
        except KernelError:
            set_theme(DEFAULT_THEME)
        try:
            _write_json_atomic(BOOT_BAK, self.cfg)
        except KernelError:
            pass
        return msg

    def _mount_fs(self):
        fs = FileSystem(kernel=self.kernel)
        msg = "fs.json смонтирован"
        if fs.recovered:
            msg = "fs.json восстановлен из fs.json.bak"
            self.kernel.report(KernelError(ErrorCode.E201, "восстановлено из .bak"))
        self.result["fs"] = fs
        return msg

    def _init_wm(self):
        try:
            wm = WindowManager(self.kernel)
            wm.max_windows = int(self.cfg.get("max_windows", DEFAULT_MAX_WINDOWS))
            self.result["wm"] = wm
        except Exception as e:
            raise KernelError(ErrorCode.E300, str(e))
        return f"WM готов, лимит окон {wm.max_windows}"

    def _init_ui(self):
        try:
            kbd = OnScreenKeyboard()
            # Files/Calc/Editor создаёт NovaOS через load_builtin + verifier
            self.result.update(kbd=kbd)
        except Exception as e:
            raise KernelError(ErrorCode.E400, str(e))
        return "клавиатура готова"

    STEP_FUNCS = {
        "check_config": "_check_config",
        "mount_fs": "_mount_fs",
        "init_wm": "_init_wm",
        "init_ui": "_init_ui",
    }

    def run_step(self, name):
        func_name = self.STEP_FUNCS.get(name)
        if func_name is None:
            raise KernelError(ErrorCode.E103, name)
        return getattr(self, func_name)()

    def tick(self):
        if self.done or self.error:
            return
        steps = self.cfg["steps"]
        if self.step_idx < len(steps):
            name = steps[self.step_idx]
            try:
                msg = self.run_step(name)
                self.log.append((f"[OK] {name}: {msg}", GREEN))
            except KernelError as e:
                self.error = e
                self.log.append((f"[FAIL] {name}: {e.code[0]} {e.code[1]}", RED))
            except Exception as e:
                self.error = KernelError(ErrorCode.E900, str(e))
                self.log.append((f"[FAIL] {name}: E900 {e}", RED))
            self.step_idx += 1
        else:
            self.done = True
            self.log.append(("загрузка завершена", ACCENT))

    def progress(self):
        total = max(1, len(self.cfg["steps"]))
        return min(1.0, self.step_idx / total)

    def draw(self, surf, font, big):
        surf.fill(PANIC_BG if self.error else (20, 17, 24))
        surf.blit(font.render(f"{self.cfg['os_name']} BOOT v{self.cfg['version']}",
                              True, ACCENT), (30, 30))
        for i, (text, col) in enumerate(self.log[-14:]):
            surf.blit(font.render(text, True, col), (30, 66 + i * 22))
        bar = pygame.Rect(W // 2 - 150, H - 80, 300, 10)
        pygame.draw.rect(surf, DIM, bar, 1, border_radius=4)
        fill = pygame.Rect(bar.x + 2, bar.y + 2,
                           int((bar.w - 4) * self.progress()), bar.h - 4)
        pygame.draw.rect(surf, RED if self.error else ACCENT_SOFT, fill, border_radius=3)
        if self.error:
            hint = font.render(f"{self.error.code[0]}: {self.error.code[2]}", True, TEXT)
            surf.blit(hint, hint.get_rect(center=(W // 2, H - 40)))


EVENT_MAX_CHARS = 2000      # размер данных события в символах JSON
EVENT_DEPTH_MAX = 4         # вложенность данных события
EVENT_RATE = 20             # событий в секунду от одного приложения
EVENT_QUEUE_MAX = 200       # очередь ожидающих событий
SUB_MAX = 16                # подписок на одно окно


def _event_name_ok(name, from_app):
    if not isinstance(name, str) or not (0 < len(name) <= 40):
        return False
    if not all(c.isascii() and (c.isalnum() or c in "._") for c in name):
        return False
    return not (from_app and name.startswith("sys."))


def _event_copy(data):
    # данные события: только JSON-типы, ограничены по размеру и вложенности, копируются
    try:
        s = json.dumps(data, ensure_ascii=False)
    except (TypeError, ValueError):
        raise KernelError(ErrorCode.E604, "данные события: только JSON-типы")
    if len(s) > EVENT_MAX_CHARS:
        raise KernelError(ErrorCode.E601, f"событие: до {EVENT_MAX_CHARS} символов")
    depth = 0
    for ch in s:
        if ch in "[{":
            depth += 1
            if depth > EVENT_DEPTH_MAX:
                raise KernelError(ErrorCode.E601, f"событие: вложенность до {EVENT_DEPTH_MAX}")
        elif ch in "]}":
            depth -= 1
    return json.loads(s)


class EventBus:
    # очередь событий: отправка только ставит в очередь, доставка идёт из главного цикла
    def __init__(self):
        self.subs = {}      # имя -> [(владелец, функция)]
        self.queue = []     # [(имя, данные)]
        self.rate = {}      # источник -> времена отправки за последнюю секунду

    def subscribe(self, owner, name, fn):
        total = sum(1 for lst in self.subs.values() for o, _ in lst if o is owner)
        if total >= SUB_MAX:
            raise KernelError(ErrorCode.E605, f"не больше {SUB_MAX} подписок")
        lst = self.subs.setdefault(name, [])
        if any(o is owner and f == fn for o, f in lst):
            return
        lst.append((owner, fn))

    def unsubscribe_all(self, owner):
        for name in list(self.subs):
            self.subs[name] = [(o, f) for o, f in self.subs[name] if o is not owner]

    def post(self, name, data, source):
        # source: "kernel" для системных событий, иначе "app:<имя>"
        from_app = source != "kernel"
        if not _event_name_ok(name, from_app):
            raise KernelError(ErrorCode.E604, f"имя события: {name!r}")
        data = _event_copy(data)
        if from_app:
            now = time.time()
            recent = [t for t in self.rate.get(source, []) if now - t < 1.0]
            if len(recent) >= EVENT_RATE:
                raise KernelError(ErrorCode.E607, f"{source}: больше {EVENT_RATE} в секунду")
            recent.append(now)
            self.rate[source] = recent
        if len(self.queue) >= EVENT_QUEUE_MAX:
            raise KernelError(ErrorCode.E607, "очередь событий переполнена")
        self.queue.append((name, data))

    def pump(self, limit=50):
        # доставка из главного цикла; падение обработчика ловится safe_call владельца
        n = 0
        while self.queue and n < limit:
            name, data = self.queue.pop(0)
            for owner, fn in list(self.subs.get(name, [])):
                if owner.state == "running":
                    owner.safe_call(fn, data)
            n += 1


# ===== [KERNEL: ПАНИКА И ОТЧЁТЫ ОШИБОК] =====
class Kernel:
    def __init__(self):
        self.toast = None
        self.panic_info = None
        self.bus = EventBus()
        self.clip = ""
        self.reboot_requested = False
        self.fps = 0.0

    def report(self, err, level="info"):
        self.toast = (f"{err.code[0]} {err.code[1]}: {err.detail or err.code[2]}", time.time())
        self.toast_level = level if level in ("info", "warn", "error", "success") else "info"

    def panic(self, code, detail="", tb=""):
        self.panic_info = (code, detail, tb)

    def draw_toast(self, surf, font):
        if self.toast and time.time() - self.toast[1] < 3:
            text, _ = self.toast
            col = {"info": ACCENT, "warn": YELLOW, "error": RED, "success": GREEN}.get(
                getattr(self, "toast_level", "info"), ACCENT)
            t = font.render(text, True, TEXT)
            box = t.get_rect(center=(W // 2, H - TASKBAR_H - 20)).inflate(24, 10)
            pygame.draw.rect(surf, WIN_BAR, box, border_radius=8)
            pygame.draw.rect(surf, col, box, 1, border_radius=8)
            surf.blit(t, t.get_rect(center=box.center))

    def draw_panic(self, surf, font, big):
        code, detail, tb = self.panic_info
        surf.fill(PANIC_BG)
        surf.blit(big.render("KERNEL PANIC", True, TEXT), (30, 30))
        surf.blit(font.render(f"код: {code[0]}  {code[1]}", True, TEXT), (30, 100))
        surf.blit(font.render(code[2], True, TEXT), (30, 124))
        if detail:
            surf.blit(font.render(f"детали: {detail}", True, DIM), (30, 150))
        y = 190
        for line in tb.splitlines()[-12:]:
            surf.blit(font.render(line[:110], True, DIM), (30, y))
            y += 18
        surf.blit(font.render("Закрой окно, чтобы выйти", True, ACCENT), (30, H - 40))


TERM_MAX_LINES = 200
TERM_LINE_LEN = 80
TERM_START = time.time()


class Terminal(AppWindow):
    # системное приложение: работает напрямую с ядром, но только через перечисленные команды
    NAME = "terminal"

    def __init__(self, kernel, wm, fs, kbd, os_ref):
        AppWindow.__init__(self, kernel, wm, "terminal", "Терминал", 420, 280, kbd=kbd)
        self.fs = fs
        self.os = os_ref
        self.lines = []
        self.buf = ""
        self.say(tr("term_welcome"))

    def say(self, text):
        for part in str(text).split("\n"):
            self.lines.append(part[:TERM_LINE_LEN])
        del self.lines[:-TERM_MAX_LINES]

    def prompt(self):
        return "# " if DEV_MODE_ALLOW_UNSIGNED else "$ "

    def run_cmd(self, line):
        parts = line.strip().split()
        if not parts:
            return
        name, args = parts[0].lower(), parts[1:]
        spec = COMMANDS.get(name)
        if spec is None:
            self.say(tr("term_no_cmd") + ": " + name)
            return
        fn, dev_only, _ = spec
        if dev_only and not DEV_MODE_ALLOW_UNSIGNED:
            self.say(name + ": " + tr("term_dev_only"))
            return
        try:
            fn(self, args)
        except KernelError as e:
            self.say(f"{e.code[0]} {e.code[1]}: {e.detail or e.code[2]}")
        except Exception as e:
            self.say(f"ошибка: {e}")

    # --- команды для всех ---
    def cmd_help(self, args):
        for name in sorted(COMMANDS):
            _, dev_only, desc = COMMANDS[name]
            if dev_only and not DEV_MODE_ALLOW_UNSIGNED:
                continue
            self.say(f"{name:<13}{'[dev] ' if dev_only else ''}{desc}")

    def cmd_clear(self, args):
        self.lines = []

    def cmd_echo(self, args):
        self.say(" ".join(args))

    def cmd_date(self, args):
        self.say(time.strftime("%Y-%m-%d %H:%M:%S"))

    def cmd_uptime(self, args):
        s = int(time.time() - TERM_START)
        self.say(f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}")

    def cmd_ver(self, args):
        self.say(f"Nova OS {'.'.join(map(str, OS_VERSION))}, API {'.'.join(map(str, API_VERSION))}")

    def cmd_apps(self, args):
        for a in self.os.apps:
            self.say(a["name"])

    def _path(self, arg):
        parts = [p for p in arg.split("/") if p]
        if any(p in ("..", ".") for p in parts):
            raise KernelError(ErrorCode.E604, arg)
        return parts

    def cmd_ls(self, args):
        parts = self._path(args[0] if args else "")
        if self.fs.get_node(parts) is None:
            raise KernelError(ErrorCode.E203, "/".join(parts))
        for name, is_dir in self.fs.listdir(parts):
            self.say(("[" + name + "]") if is_dir else name)

    def cmd_cat(self, args):
        if not args:
            raise KernelError(ErrorCode.E203, "укажи файл")
        parts = self._path(args[0])
        node = self.fs.get_node(parts)
        if not isinstance(node, str):
            raise KernelError(ErrorCode.E203, args[0])
        for ln in node.split("\n")[:40]:
            self.say(ln)

    def cmd_log(self, args):
        try:
            n = max(1, min(50, int(args[0]) if args else 10))
        except ValueError:
            n = 10
        try:
            with open(KERNEL_LOG, "r", encoding="utf-8") as f:
                rows = f.read().splitlines()[-n:]
        except FileNotFoundError:
            rows = []
        for line in rows:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            self.say(f"{time.strftime('%H:%M:%S', time.localtime(r.get('t', 0)))} "
                     f"{r.get('lvl', '')} {r.get('code', '')} {r.get('detail', '')}")

    def cmd_wm(self, args):
        for w in self.os.wm.windows:
            state = ("видим" if w.visible else "скрыт") + (", свёрнут" if w.minimized else "")
            self.say(f"{w.title}: {state}")

    def cmd_reboot(self, args):
        self.say("перезагрузка...")
        self.kernel.reboot_requested = True
        self.os.running = False

    # --- только для dev_mode ---
    def cmd_manifest(self, args):
        self.say(f"записей в манифесте: {len(MANIFEST)}")
        for k in sorted(MANIFEST):
            self.say(k)

    def cmd_manifest_rm(self, args):
        if not args:
            raise KernelError(ErrorCode.E203, "укажи путь, например apps/notes.py")
        path = args[0]
        if path not in MANIFEST:
            raise KernelError(ErrorCode.E203, path)
        del MANIFEST[path]
        _write_json_atomic(APPS_MANIFEST, MANIFEST)
        self.say(f"удалено из манифеста: {path}. Модуль не загрузится, пока его не подпишут.")

    def cmd_sign(self, args):
        self.os.sign_modules()
        self.say("подпись запущена, результат в тосте и журнале")

    def cmd_fsck(self, args):
        try:
            text = _read_text(FS_FILE)
        except FileNotFoundError:
            raise KernelError(ErrorCode.E200, "fs.json не найден")
        ok = verify_fs_text(text)
        self.say("fs.json: хеш совпадает" if ok else "fs.json: хеш не совпадает или нет fs.sha256")

    def cmd_bus(self, args):
        n = sum(len(v) for v in self.kernel.bus.subs.values())
        self.say(f"подписок: {n}, в очереди: {len(self.kernel.bus.queue)}")

    # --- ввод ---
    def on_text(self, text):
        if len(self.buf) < 200:
            self.buf += text

    def on_key(self, name):
        if name == "enter":
            line = self.buf
            self.buf = ""
            self.say(self.prompt() + line)
            self.run_cmd(line)
        elif name == "backspace":
            self.buf = self.buf[:-1]

    def on_click(self, pos, c):
        self.keyboard_on()

    def draw_content(self, surf, font, c):
        surf.fill(WIN_BG, (c.x, c.y, c.w, c.h))
        body = pygame.Rect(c.x + 6, c.y + 6, c.w - 12, c.h - 40)
        pygame.draw.rect(surf, KEY_BG, body, border_radius=10)
        rows = max(1, (body.h - 8) // 16)
        y = body.y + 6
        for ln in self.lines[-rows:]:
            surf.blit(font.render(_fit(ln, font, body.w - 14), True, TEXT), (body.x + 8, y))
            y += 16
        inp = pygame.Rect(c.x + 6, c.bottom - 30, c.w - 12, 24)
        pygame.draw.rect(surf, BTN, inp, border_radius=8)
        pygame.draw.rect(surf, ACCENT, inp, 1, border_radius=8)
        text_line = self.prompt() + self.buf
        surf.blit(font.render(_fit(text_line, font, inp.w - 12), True, TEXT), (inp.x + 8, inp.y + 4))

COMMANDS = {
    "help": (Terminal.cmd_help, False, "список команд"),
    "clear": (Terminal.cmd_clear, False, "очистить экран"),
    "echo": (Terminal.cmd_echo, False, "вывести текст"),
    "date": (Terminal.cmd_date, False, "дата и время"),
    "uptime": (Terminal.cmd_uptime, False, "время работы"),
    "ver": (Terminal.cmd_ver, False, "версия системы"),
    "apps": (Terminal.cmd_apps, False, "список приложений"),
    "ls": (Terminal.cmd_ls, False, "ls [папка]"),
    "cat": (Terminal.cmd_cat, False, "cat файл"),
    "log": (Terminal.cmd_log, False, "log [n]"),
    "wm": (Terminal.cmd_wm, False, "окна на экране"),
    "reboot": (Terminal.cmd_reboot, False, "перезагрузка"),
    "manifest": (Terminal.cmd_manifest, True, "записи манифеста"),
    "manifest-rm": (Terminal.cmd_manifest_rm, True, "manifest-rm путь"),
    "sign": (Terminal.cmd_sign, True, "подписать новые модули"),
    "fsck": (Terminal.cmd_fsck, True, "проверить хеш fs.json"),
    "bus": (Terminal.cmd_bus, True, "подписки и очередь"),
}


def read_limited(path, max_bytes):
    try:
        with open(path, "rb") as f:
            data = f.read(max_bytes + 1)
    except FileNotFoundError:
        raise KernelError(ErrorCode.E203, path)
    except OSError as e:
        raise KernelError(ErrorCode.E202, str(e))
    if len(data) > max_bytes:
        raise KernelError(ErrorCode.E601, f"{path}: больше {max_bytes} байт")
    return data


STORE_ROOT = "NovaStore"
STORE_APPS = "NovaStore/StoreApps"
STORE_INDEX = "NovaStore/store_index.json"
STORE_PROFILE = "NovaStore/profile.json"
STORE_FILE_MAX = 65536
STORE_AUTHOR_MAX = 24


class NovaStore(AppWindow):
    # системное приложение: каталог, установка, обновления, профиль, публикация
    NAME = "novastore"
    TABS = ("catalog", "installed", "profile")
    TAB_LABEL = {"catalog": "Каталог", "installed": "Установл.", "profile": "Профиль"}
    ACTIONS = {
        "catalog": ("Установить", "Обновить"),
        "installed": ("Удалить", "+ Опубликовать"),
        "profile": ("Сохранить", "Очистить"),
    }

    def __init__(self, kernel, wm, fs, kbd, os_ref):
        AppWindow.__init__(self, kernel, wm, "novastore", "NovaStore", 380, 340, kbd=kbd)
        self.fs = fs
        self.os = os_ref
        self.tab = "catalog"
        self.sel = None
        self.entries = []
        self.pending = None
        self.status = ""
        self.lst = self.add_widget(ListView(10, 36, 360, 150, [], self.pick))
        self.name_field = self.add_widget(TextField(10, 36, 360, 26, "", STORE_AUTHOR_MAX))
        self.name_field.visible = False
        self.name_field.rect = pygame.Rect(80, 96, 280, 26)
        self.pub_count = 0
        self.btn_a = self.add_widget(Button(10, 194, 170, 26, "", self.action_a))
        self.btn_b = self.add_widget(Button(190, 194, 180, 26, "", self.action_b))
        self.tab_buttons = {}
        for k, t in enumerate(self.TABS):
            self.tab_buttons[t] = self.add_widget(
                Button(10 + k * 122, 262, 112, 26, "", lambda t=t: self.set_tab(t)))
        self.set_tab("catalog")

    # --- вкладки ---
    def set_tab(self, tab):
        self.tab = tab
        self.sel = None
        self.status = ""
        is_profile = tab == "profile"
        self.lst.visible = not is_profile
        self.name_field.visible = is_profile
        self.btn_a.label, self.btn_b.label = self.ACTIONS[tab]
        for k, b in self.tab_buttons.items():
            b.label = ("> " if k == tab else "") + self.TAB_LABEL[k]
        if is_profile:
            self.name_field.text = self.read_author()
            self.pub_count = self.count_published()
        else:
            self.refresh()

    def refresh(self):
        if self.tab == "catalog":
            self.entries = self.load_catalog()
            names = [e["name"] + "  v" + e["version"] + "  " + e["author"] for e in self.entries]
        else:
            self.entries = list(AppRegistry().load_index())
            names = list(self.entries)
        self.lst.set_items(names)
        self.lst.selected = -1

    def pick(self, idx, item):
        if 0 <= idx < len(self.entries):
            self.sel = self.entries[idx]
            self.status = ""

    def action_a(self):
        if self.tab == "catalog":
            self.install_ask(update=False)
        elif self.tab == "installed":
            self.remove_ask()
        else:
            self.save_profile()

    def action_b(self):
        if self.tab == "catalog":
            self.install_ask(update=True)
        elif self.tab == "installed":
            self.publish_ask()
        else:
            self.name_field.text = ""

    # --- каталог и профиль ---
    def load_catalog(self):
        try:
            data = _read_json(STORE_INDEX)
        except FileNotFoundError:
            return []
        except (json.JSONDecodeError, OSError) as e:
            self.status = "store_index.json: " + str(e)[:40]
            return []
        if not isinstance(data, list):
            return []
        return [e for e in data if entry_ok(e)]

    def read_author(self):
        try:
            d = _read_json(STORE_PROFILE)
        except (FileNotFoundError, json.JSONDecodeError, OSError):
            return ""
        a = d.get("author", "") if isinstance(d, dict) else ""
        return a if isinstance(a, str) else ""

    def count_published(self):
        me = self.read_author()
        return sum(1 for e in self.load_catalog() if me and e["author"] == me)

    def save_profile(self):
        nick = self.name_field.text.strip()[:STORE_AUTHOR_MAX]
        if not nick:
            self.status = "ник пустой"
            return
        old = self.read_author()
        try:
            _write_json_atomic(STORE_PROFILE, {"author": nick})
            if old and old != nick:
                cat = self.load_catalog()
                changed = False
                for e in cat:
                    if e["author"] == old:
                        e["author"] = nick
                        changed = True
                if changed:
                    _write_json_atomic(STORE_INDEX, cat)
            self.pub_count = self.count_published()
            self.status = "ник сохранён: " + nick
        except KernelError as e:
            self.status = self.hint(e)

    def hint(self, e):
        if e.code == ErrorCode.E202:
            return "создай папки NovaStore и NovaStore/StoreApps"
        return f"{e.code[0]}: {e.detail or e.code[2]}"

    # --- установка и обновление ---
    def installed_version(self, fname):
        if fname not in AppRegistry().load_index():
            return None
        try:
            data = read_limited(APPS_DIR + "/" + fname, STORE_FILE_MAX)
        except KernelError:
            return None
        info = parse_app_info(data.decode("utf-8", "replace"))
        return str(info.get("version", "0")) if info else None

    def install_check(self, entry, update):
        fname = entry["file"]
        cur = self.installed_version(fname)
        if not update and cur is not None:
            raise KernelError(ErrorCode.E606, f"{entry['name']}: уже установлено")
        if update and (cur is None or version_key(entry["version"]) <= version_key(cur)):
            raise KernelError(ErrorCode.E606, f"{entry['name']}: нет новой версии")
        data = read_limited(STORE_APPS + "/" + fname, STORE_FILE_MAX)
        try:
            src = data.decode("utf-8")
        except UnicodeDecodeError:
            raise KernelError(ErrorCode.E606, f"{entry['name']}: не UTF-8")
        info = parse_app_info(src)
        if info is None:
            raise KernelError(ErrorCode.E606, f"{entry['name']}: нет APP_INFO")
        need = info.get("api", (1, 0))
        if not isinstance(need, tuple) or need > API_VERSION:
            raise KernelError(ErrorCode.E606, f"{entry['name']}: нужен API {need}")
        perms = info.get("permissions", [])
        if not isinstance(perms, list) or not all(p in KNOWN_PERMISSIONS for p in perms):
            raise KernelError(ErrorCode.E606, f"{entry['name']}: неизвестные права {perms}")
        return data, perms

    def install_ask(self, update):
        if not isinstance(self.sel, dict):
            self.status = "выбери модуль в каталоге"
            return
        try:
            _, perms = self.install_check(self.sel, update)
        except KernelError as e:
            self.status = f"{e.code[0]}: {e.detail}"
            return
        self.pending = (self.sel, update)
        text = (self.sel["name"] + " v" + self.sel["version"] + " от " + self.sel["author"]
                + ". Права: " + (", ".join(perms) if perms else "нет"))
        self.dialog(Dialog("Обновление" if update else "Установка", text,
                           ["Отмена", "Готово"], self.install_answer))

    def install_answer(self, index):
        entry, update = self.pending if self.pending else (None, False)
        self.pending = None
        if index != 1 or entry is None:
            return
        try:
            data, _ = self.install_check(entry, update)
            path = APPS_DIR + "/" + entry["file"]
            _write_text(path, data.decode("utf-8"))
            idx = list(AppRegistry().load_index())
            if entry["file"] not in idx:
                idx.append(entry["file"])
                _write_json_atomic(APPS_INDEX, idx)
            MANIFEST[path] = file_sha256(path)
            _write_json_atomic(APPS_MANIFEST, MANIFEST)
            # hot-reload без полного reboot
            reloaded = None
            try:
                reloaded = self.os.reload_module(entry["file"])
            except Exception as e:
                klog("WARN", ErrorCode.E606, f"hot-reload {entry['file']}: {e}")
            if reloaded is not None:
                self.status = f"готово: {entry['name']} v{entry['version']} (загружено)"
            else:
                self.status = f"файл записан: {entry['name']}. Открой с рабочего стола"
            self.kernel.report(KernelError(("APP", "STORE", ""), "готово: " + entry["name"]), "success")
            try:
                AUDIO.play("ok")
            except Exception:
                pass
        except KernelError as e:
            self.status = self.hint(e)
        except OSError as e:
            self.status = f"ошибка записи: {e}"
        self.refresh()

    def remove_ask(self):
        if self.tab != "installed" or not isinstance(self.sel, str):
            self.status = "выбери установленный модуль"
            return
        self.pending = ("remove", self.sel)
        self.dialog(Dialog("Удаление", "Убрать " + self.sel + " из системы? Файл останется.",
                           ["Отмена", "Убрать"], self.answer))

    def answer(self, index):
        kind, payload = self.pending if self.pending else (None, None)
        self.pending = None
        if index != 1:
            return
        if kind == "publish":
            self.publish_answer(*payload)
            self.refresh()
            return
        if kind != "remove":
            return
        name = payload
        path = APPS_DIR + "/" + name
        try:
            _write_json_atomic(APPS_INDEX, [n for n in AppRegistry().load_index() if n != name])
            MANIFEST.pop(path, None)
            _write_json_atomic(APPS_MANIFEST, MANIFEST)
            try:
                self.os.unload_module(name)
            except Exception as e:
                klog("WARN", ErrorCode.E606, f"unload {name}: {e}")
            self.status = f"убрано: {name}"
            try:
                AUDIO.play("click")
            except Exception:
                pass
        except KernelError as e:
            self.status = self.hint(e)
        self.refresh()

    # --- публикация ---
    def publish_ask(self):
        if self.tab != "installed" or not isinstance(self.sel, str):
            self.status = "выбери установленный модуль"
            return
        author = self.read_author()
        if not author:
            self.status = "сначала укажи автора во вкладке Профиль"
            return
        try:
            data = read_limited(APPS_DIR + "/" + self.sel, STORE_FILE_MAX)
            info = parse_app_info(data.decode("utf-8"))
        except (KernelError, UnicodeDecodeError) as e:
            self.status = "не читается: " + str(getattr(e, "detail", e))[:40]
            return
        if info is None:
            self.status = "нет APP_INFO, публиковать нечего"
            return
        perms = info.get("permissions", [])
        if not isinstance(perms, list):
            self.status = "права в APP_INFO неверные"
            return
        name = self.sel[:-3]
        version = str(info.get("version", "1.0"))[:12]
        self.pending = ("publish", (name, author, version, perms, data))
        self.dialog(Dialog("Публикация", name + " v" + version + " от " + author + ". Опубликовать?",
                           ["Отмена", "Опубликовать"], self.answer))

    def publish_answer(self, name, author, version, perms, data):
        try:
            _write_text(STORE_APPS + "/" + name + ".py", data.decode("utf-8"))
            cat = [e for e in self.load_catalog() if e["name"] != name]
            cat.append({"name": name, "author": author, "version": version,
                        "file": name + ".py", "perms": perms})
            _write_json_atomic(STORE_INDEX, cat)
            self.status = f"опубликовано: {name} v{version}"
        except KernelError as e:
            self.status = self.hint(e)
        except UnicodeDecodeError:
            self.status = "не UTF-8"

    def draw_content(self, surf, font, c):
        surf.fill(WIN_BG, (c.x, c.y, c.w, c.h))
        title = {"catalog": "Каталог приложений", "installed": "Установленные",
                 "profile": "Профиль автора"}[self.tab]
        head = pygame.Rect(c.x + 8, c.y + 8, c.w - 16, 28)
        pygame.draw.rect(surf, KEY_BG, head, border_radius=8)
        surf.blit(font.render(title, True, TEXT), (head.x + 10, head.y + 6))
        if self.tab == "profile":
            pygame.draw.circle(surf, ACCENT, (c.x + 40, c.y + 70), 26)
            nick = self.name_field.text.strip()
            letter = font.render((nick[:1] or "?").upper(), True, WIN_BG)
            surf.blit(letter, letter.get_rect(center=(c.x + 40, c.y + 70)))
            surf.blit(font.render("Ник автора", True, DIM), (c.x + 80, c.y + 52))
            surf.blit(font.render("Опубликовано: " + str(self.pub_count), True, TEXT),
                      (c.x + 80, c.y + 132))
            surf.blit(font.render(_fit("Смена ника обновит твои публикации в каталоге",
                                       font, c.w - 24), True, DIM), (c.x + 12, c.y + 160))
        st = pygame.Rect(c.x + 8, c.bottom - 28, c.w - 16, 22)
        pygame.draw.rect(surf, KEY_BG, st, border_radius=8)
        status = self.status or "Выбери действие на вкладке"
        surf.blit(font.render(_fit(status, font, st.w - 12), True, DIM), (st.x + 8, st.y + 3))


def register_help(api):
    # системная справка API 2.0 — чистый Simple API, без доступа к ядру
    pages_ru = [
        "NovaOS API 2.0\n\nПростой слой: App, Actor, Scene,\nheld(), UI/app, audio, screenshot.\n\nSys: store, files, notify — по правам.",
        "Игра:\n  class G(api[\"App\"]):\n    def update(self, dt):\n      dt=api[\"delta\"](dt)\n      self.p.move(left=held(\"left\"), dt=dt)\n    def draw(self, g):\n      g.fill(\"#111\"); self.p.draw(g)",
        "Окно:\n  return api[\"app\"](\"Hi\", build=lambda ui:\n    ui.text(\"Привет\").button(\"OK\", on_click=fn))\n\nСкрин:\n  api[\"sys\"][\"screenshot\"](\"x\")",
        "Права APP_INFO:\n  notifications, store,\n  filesystem.read / write\n\nVerifier режет os/sys/eval/exec\nдо загрузки модуля.",
        "Совместимость:\n  api (1,x) работает на 2.0\n  новые app — пишите на 2.x\n\nПодробнее: api.txt / sys.txt",
    ]
    pages_en = [
        "NovaOS API 2.0\n\nSimple: App, Actor, Scene,\nheld(), UI/app, audio, screenshot.\n\nSys: store, files, notify — by perms.",
        "Game:\n  class G(api[\"App\"]):\n    def update(self, dt):\n      dt=api[\"delta\"](dt)\n      self.p.move(left=held(\"left\"), dt=dt)\n    def draw(self, g):\n      g.fill(\"#111\"); self.p.draw(g)",
        "Window:\n  return api[\"app\"](\"Hi\", build=lambda ui:\n    ui.text(\"Hello\").button(\"OK\", on_click=fn))\n\nShot:\n  api[\"sys\"][\"screenshot\"](\"x\")",
        "APP_INFO perms:\n  notifications, store,\n  filesystem.read / write\n\nVerifier blocks os/sys/eval/exec\nbefore load.",
        "Compat:\n  api (1,x) runs on 2.0\n  new apps → write 2.x\n\nSee api.txt / sys.txt",
    ]

    class Help(api["App"]):
        def __init__(self):
            api["App"].__init__(self, tr("help_title"), 420, 300)

        def start(self):
            self.page = 0

        def _pages(self):
            return pages_en if UI_LANG == "en" else pages_ru

        def key(self, name):
            pages = self._pages()
            if name == "left":
                self.page = max(0, self.page - 1)
            elif name == "right":
                self.page = min(len(pages) - 1, self.page + 1)

        def click(self, pos):
            pages = self._pages()
            self.page = min(len(pages) - 1, self.page + 1)

        def draw(self, g):
            pages = self._pages()
            g.fill(WIN_BG)
            body = pages[self.page] if pages else ""
            y = 12
            for line in body.split("\n"):
                g.text(TEXT, 14, y, line[:64])
                y += 18
            g.text(DIM, 14, self.rect.h - TITLE_H - 28,
                   f"{self.page + 1}/{len(pages)}  " + tr("help_hint")[:40])

    def icon(canvas, palette):
        canvas.rect(palette["accent"], 12, 8, 32, 40, radius=4)
        canvas.rect(palette["bg"], 18, 16, 20, 3)
        canvas.rect(palette["bg"], 18, 24, 20, 3)
        canvas.rect(palette["bg"], 18, 32, 14, 3)

    return api["pack"](tr("app_help"), Help(), icon=icon)




def register_files(api):
    os_ref = api.get("_os_ref")
    if os_ref is None:
        raise KernelError(ErrorCode.E606, "files: только builtin с _os_ref")
    win = Files(os_ref.wm, os_ref.fs, kernel=os_ref.kernel)
    return {"name": tr("app_files"), "window": win}


def register_calc(api):
    os_ref = api.get("_os_ref")
    if os_ref is None:
        raise KernelError(ErrorCode.E606, "calc: только builtin с _os_ref")
    win = Calc(os_ref.kernel, os_ref.wm)
    return {"name": tr("app_calc"), "window": win}


def register_editor(api):
    os_ref = api.get("_os_ref")
    if os_ref is None:
        raise KernelError(ErrorCode.E606, "editor: только builtin с _os_ref")
    win = Editor(os_ref.kernel, os_ref.wm, os_ref.fs, os_ref.kbd)
    return {"name": tr("app_editor"), "window": win}


def register_terminal(api):
    os_ref = api.get("_os_ref")
    if os_ref is None:
        raise KernelError(ErrorCode.E606, "terminal: только builtin с _os_ref")
    win = Terminal(os_ref.kernel, os_ref.wm, os_ref.fs, os_ref.kbd, os_ref)
    return {"name": tr("app_terminal"), "window": win}


def register_logviewer(api):
    os_ref = api.get("_os_ref")
    if os_ref is None:
        raise KernelError(ErrorCode.E606, "logviewer: только builtin с _os_ref")
    win = LogViewer(os_ref.kernel, os_ref.wm)
    return {"name": tr("app_log"), "window": win}


def register_novastore(api):
    os_ref = api.get("_os_ref")
    if os_ref is None:
        raise KernelError(ErrorCode.E606, "novastore: только builtin с _os_ref")
    win = NovaStore(os_ref.kernel, os_ref.wm, os_ref.fs, os_ref.kbd, os_ref)
    return {"name": tr("app_store"), "window": win}


def register_settings(api):
    # Settings как builtin: тот же register + verifier, os_ref только из load_builtin
    os_ref = api.get("_os_ref")
    if os_ref is None:
        raise KernelError(ErrorCode.E606, "settings: нет _os_ref (только builtin)")
    win = SettingsApp(os_ref.kernel, os_ref.wm, os_ref.kbd, os_ref)
    return {"name": tr("app_settings"), "window": win}


class SettingsApp(AppWindow):
    # системные настройки → boot.json
    NAME = "settings"

    def __init__(self, kernel, wm, kbd, os_ref):
        AppWindow.__init__(self, kernel, wm, "settings", tr("settings"), 360, 320, kbd=kbd)
        self.os = os_ref
        self.status = ""
        self._build()

    def _build(self):
        self.widgets.clear()
        y = 44
        self.btn_theme = self.add_widget(Button(16, y, 150, 28, tr("theme"), self.cycle_theme))
        self.btn_fs = self.add_widget(Button(180, y, 160, 28, tr("fullscreen"), self.toggle_fs))
        y += 40
        self.btn_fps = self.add_widget(Button(16, y, 150, 28, "FPS", self.toggle_fps))
        self.btn_audio = self.add_widget(Button(180, y, 160, 28, tr("audio"), self.toggle_audio))
        y += 40
        self.btn_lang = self.add_widget(Button(16, y, 150, 28, tr("language"), self.toggle_lang))
        self.btn_win_minus = self.add_widget(Button(180, y, 44, 28, "-", self.win_minus))
        self.btn_win_plus = self.add_widget(Button(296, y, 44, 28, "+", self.win_plus))
        y += 48
        self.btn_save = self.add_widget(Button(16, y, 150, 30, tr("save"), self.save))
        self.btn_beep = self.add_widget(Button(180, y, 160, 30, "Test beep", self.test_beep))
        self._refresh_labels()

    def _refresh_labels(self):
        self.title = tr("settings")
        self.btn_theme.label = tr("theme") + ": " + self.os.current_theme()
        self.btn_fs.label = tr("windowed") if DISPLAY.fullscreen else tr("fullscreen")
        self.btn_fps.label = tr("show_fps") + (": ON" if SHOW_FPS else ": OFF")
        self.btn_audio.label = tr("audio") + (": ON" if AUDIO_ENABLED else ": OFF")
        self.btn_lang.label = tr("language") + ": " + UI_LANG.upper()
        self.btn_save.label = tr("save")

    def cycle_theme(self):
        self.os.cycle_theme()
        self._refresh_labels()
        AUDIO.play("click")

    def toggle_fs(self):
        self.os.toggle_fullscreen()
        self._refresh_labels()
        AUDIO.play("click")

    def toggle_fps(self):
        global SHOW_FPS
        SHOW_FPS = not SHOW_FPS
        self._refresh_labels()
        AUDIO.play("click")

    def toggle_audio(self):
        global AUDIO_ENABLED
        AUDIO_ENABLED = not AUDIO_ENABLED
        self._refresh_labels()
        if AUDIO_ENABLED:
            AUDIO.play("ok")

    def toggle_lang(self):
        global UI_LANG
        UI_LANG = "en" if UI_LANG == "ru" else "ru"
        self._build()
        try:
            self.os.rebuild_apps()
        except Exception:
            pass
        self.status = tr("hint_settings")
        AUDIO.play("click")

    def win_minus(self):
        self.os.wm.max_windows = max(1, int(self.os.wm.max_windows) - 1)
        AUDIO.play("click")

    def win_plus(self):
        self.os.wm.max_windows = min(20, int(self.os.wm.max_windows) + 1)
        AUDIO.play("click")

    def test_beep(self):
        AUDIO.play("notify")
        self.status = "beep"

    def save(self):
        try:
            cfg = _read_json(BOOT_CFG)
        except (OSError, json.JSONDecodeError):
            cfg = dict(DEFAULT_BOOT_CFG)
        cfg["theme"] = self.os.current_theme()
        cfg["show_fps"] = bool(SHOW_FPS)
        cfg["max_windows"] = int(self.os.wm.max_windows)
        cfg["fullscreen"] = bool(DISPLAY.fullscreen)
        cfg["ui_lang"] = UI_LANG
        cfg["audio"] = bool(AUDIO_ENABLED)
        if not DISPLAY.fullscreen:
            cfg["window_w"] = DISPLAY.windowed_size[0]
            cfg["window_h"] = DISPLAY.windowed_size[1]
        try:
            _write_json_atomic(BOOT_CFG, cfg)
            _write_json_atomic(BOOT_BAK, cfg)
            self.status = tr("saved")
            AUDIO.play("ok")
            self.kernel.report(KernelError(("SYS", "SETTINGS", ""), tr("saved")), "success")
        except KernelError as e:
            self.status = e.detail or e.code[2]
            AUDIO.play("err")
        self._refresh_labels()

    def draw_content(self, surf, font, c):
        surf.fill(WIN_BG, (c.x, c.y, c.w, c.h))
        head = pygame.Rect(c.x + 10, c.y + 8, c.w - 20, 26)
        pygame.draw.rect(surf, KEY_BG, head, border_radius=8)
        surf.blit(font.render(tr("settings"), True, TEXT), (head.x + 10, head.y + 5))
        # max windows readout
        mw = f'{tr("max_windows")}: {self.os.wm.max_windows}'
        surf.blit(font.render(mw, True, DIM), (c.x + 230, c.y + 128))
        st = pygame.Rect(c.x + 10, c.bottom - 28, c.w - 20, 22)
        pygame.draw.rect(surf, KEY_BG, st, border_radius=8)
        msg = self.status or tr("hint_settings")
        surf.blit(font.render(msg[:48], True, DIM), (st.x + 8, st.y + 3))



class NovaOS:
    def __init__(self, modules):
        # рисуем в логический canvas; реальное окно масштабируется в Display.present()
        self.display = DISPLAY
        self.screen = self.display.canvas if self.display.canvas is not None else pygame.display.get_surface()
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 22)
        self.big = pygame.font.Font(None, 56)

        self.fs = modules["fs"]
        self.wm = modules["wm"]
        self.kbd = modules["kbd"]
        self.kernel = modules["kernel"]

        self.registry = AppRegistry()
        # все системные app — через register + ModuleVerifier
        self.help_app = None
        self.settings = None
        self.terminal = None
        self.logviewer = None
        self.novastore = None
        self.files = None
        self.calc = None
        self.editor = None

        def _boot_builtin(name, fn, granted=None):
            try:
                ent = self.registry.load_builtin(
                    name, fn, self.kernel, self.wm, self.fs, self.kbd,
                    granted=granted or [], os_ref=self)
                return ent["window"] if ent else None
            except KernelError as e:
                self.kernel.report(e)
                return None

        self.files = _boot_builtin("files", register_files)
        self.calc = _boot_builtin("calc", register_calc)
        self.editor = _boot_builtin("editor", register_editor)
        self.help_app = _boot_builtin("help", register_help)
        self.settings = _boot_builtin("settings", register_settings)
        self.terminal = _boot_builtin("terminal", register_terminal)
        self.logviewer = _boot_builtin("logviewer", register_logviewer)
        self.novastore = _boot_builtin("novastore", register_novastore)

        # fallback
        if self.files is None:
            self.files = Files(self.wm, self.fs, kernel=self.kernel)
            self.wm.add(self.files)
            self.files.visible = False
        if self.calc is None:
            self.calc = Calc(self.kernel, self.wm)
            self.wm.add(self.calc)
            self.calc.visible = False
        if self.editor is None:
            self.editor = Editor(self.kernel, self.wm, self.fs, self.kbd)
            self.wm.add(self.editor)
            self.editor.visible = False
        if self.settings is None:
            self.settings = SettingsApp(self.kernel, self.wm, self.kbd, self)
            self.wm.add(self.settings)
            self.settings.visible = False
        if self.terminal is None:
            self.terminal = Terminal(self.kernel, self.wm, self.fs, self.kbd, self)
            self.wm.add(self.terminal)
            self.terminal.visible = False
        if self.logviewer is None:
            self.logviewer = LogViewer(self.kernel, self.wm)
            self.wm.add(self.logviewer)
            self.logviewer.visible = False
        if self.novastore is None:
            self.novastore = NovaStore(self.kernel, self.wm, self.fs, self.kbd, self)
            self.wm.add(self.novastore)
            self.novastore.visible = False

        self.files.open_editor_cb = self.open_editor_with

        self.registry.load_all(self.kernel, self.wm, self.fs, self.kbd)
        for entry in self.registry.apps:
            entry["window"].visible = False

        self.running = True
        self.start_open = False
        self.apps = self._build_apps()

    def _build_apps(self):
        apps = [
            {"name": tr("app_editor"), "open": self.open_editor, "icon_key": "Редактор"},
            {"name": tr("app_files"), "open": self.open_files, "icon_key": "Файлы"},
            {"name": tr("app_calc"), "open": self.open_calc, "icon_key": "Калькулятор"},
            {"name": tr("app_log"), "open": self.open_logviewer, "icon_key": "Журнал"},
            {"name": tr("app_terminal"), "open": self.open_terminal, "icon_key": "Терминал"},
            {"name": tr("app_store"), "open": self.open_novastore, "icon_key": "NovaStore"},
            {"name": tr("app_settings"), "open": self.open_settings, "icon_key": "Settings"},
            {"name": tr("app_help"), "open": self.open_help, "icon_key": "Help"},
        ]
        for entry in self.registry.apps:
            win = entry["window"]
            apps.append({"name": entry["name"],
                         "open": (lambda w=win: self.wm.open_or_focus(w)),
                         "icon": entry.get("icon"),
                         "png": entry.get("icon_png")})
        return apps

    def start_items(self):
        items = [a["name"] for a in self.apps]
        fs_label = tr("windowed") if self.display.fullscreen else tr("fullscreen")
        items += [tr("sign"), tr("theme"), fs_label, tr("exit")]
        return items

    def toggle_fullscreen(self):
        state = self.display.toggle_fullscreen()
        # после смены режима canvas мог пересоздаться
        self.screen = self.display.canvas
        self.kernel.report(
            KernelError(("SYS", "DISPLAY", ""),
                        "fullscreen" if state else "оконный режим"),
            "info",
        )
        try:
            cfg = _read_json(BOOT_CFG)
        except (OSError, json.JSONDecodeError):
            cfg = dict(DEFAULT_BOOT_CFG)
        cfg["fullscreen"] = bool(state)
        if not state:
            cfg["window_w"] = self.display.windowed_size[0]
            cfg["window_h"] = self.display.windowed_size[1]
        try:
            _write_json_atomic(BOOT_CFG, cfg)
        except KernelError as e:
            self.kernel.report(e)

    def _recreate_editor(self, path=None):
        try:
            self.registry.unload_module("builtin:editor", self.wm)
        except Exception:
            pass
        try:
            ent = self.registry.load_builtin(
                "editor", register_editor, self.kernel, self.wm, self.fs, self.kbd,
                granted=[], os_ref=self)
            self.editor = ent["window"] if ent else None
        except KernelError as e:
            self.kernel.report(e)
            self.editor = Editor(self.kernel, self.wm, self.fs, self.kbd, path=path)
            self.wm.add(self.editor)
        if self.editor is not None and path is not None:
            self.editor.safe_call(self.editor._load, list(path))
        return self.editor

    def open_editor_with(self, path):
        visible = self.editor is not None and getattr(self.editor, "state", None) != "crashed" \
            and self.editor.visible and not self.editor.minimized
        if not visible and self.wm.open_count() >= self.wm.max_windows:
            self.kernel.report(KernelError(ErrorCode.E605, f"лимит {self.wm.max_windows}"))
            return
        if self.editor is None or getattr(self.editor, "state", None) != "running":
            self._recreate_editor(path=path)
        else:
            self.editor.safe_call(self.editor._load, list(path))
        if self.editor is not None:
            self.wm.open_or_focus(self.editor)

    def open_editor(self):
        if self.editor is None or getattr(self.editor, "state", None) != "running":
            self._recreate_editor()
        if self.editor is not None:
            self.wm.open_or_focus(self.editor)

    def open_files(self):
        if self.files is not None:
            self.wm.open_or_focus(self.files)

    def open_calc(self):
        if self.calc is not None:
            self.wm.open_or_focus(self.calc)

    def open_novastore(self):
        if self.novastore is not None:
            self.wm.open_or_focus(self.novastore)

    def open_settings(self):
        if self.settings is None:
            return
        if hasattr(self.settings, "_refresh_labels"):
            self.settings._refresh_labels()
        self.wm.open_or_focus(self.settings)

    def open_help(self):
        if self.help_app is not None:
            self.wm.open_or_focus(self.help_app)
        else:
            ent = self.registry.find_by_file("builtin:help")
            if ent and ent.get("window"):
                self.wm.open_or_focus(ent["window"])

    def rebuild_apps(self):
        # обновить ярлыки рабочего стола после install/remove/reload
        self.apps = self._build_apps()

    def reload_module(self, filename):
        entry = self.registry.reload_module(
            filename, self.kernel, self.wm, self.fs, self.kbd)
        self.rebuild_apps()
        return entry

    def unload_module(self, filename):
        ok = self.registry.unload_module(filename, self.wm)
        self.rebuild_apps()
        return ok

    def open_terminal(self):
        if self.terminal is not None:
            self.wm.open_or_focus(self.terminal)

    def open_logviewer(self):
        if self.logviewer is not None:
            self.wm.open_or_focus(self.logviewer)

    def icons(self):
        out = []
        usable_h = H - TASKBAR_H - ICON_Y0
        rows = max(1, usable_h // ICON_STEP)
        for i, app in enumerate(self.apps):
            col = i // rows
            row = i % rows
            rect = pygame.Rect(ICON_X + col * (ICON_W + ICON_COL_GAP),
                               ICON_Y0 + row * ICON_STEP, ICON_W, ICON_H)
            out.append((app["name"], rect, app["open"]))
        return out

    def _render_icon(self, label, func, png=None):
        surf = pygame.Surface((ICON_PX, ICON_PX), pygame.SRCALPHA)
        if png is not None:
            surf.blit(png, (0, 0))
            return surf
        if label in ICON_FUNCS:
            ICON_FUNCS[label](surf, pygame.Rect(0, 0, ICON_PX, ICON_PX))
            return surf
        if callable(func):
            palette = {"accent": ACCENT, "text": TEXT, "bg": WIN_BG, "dim": DIM, "btn": BTN}
            try:
                t0 = time.perf_counter()
                func(Canvas(surf, ICON_PX), palette)
                dt = (time.perf_counter() - t0) * 1000.0
                if dt > ICON_LIMIT_MS:
                    klog("WARN", ErrorCode.E603, f"иконка {label}: {dt:.1f} мс")
                return surf
            except Exception as e:
                klog("WARN", ErrorCode.E600, f"иконка {label}: {e}, взята стандартная")
                surf.fill((0, 0, 0, 0))
        _icon_default(surf, pygame.Rect(0, 0, ICON_PX, ICON_PX))
        return surf

    def icon_surface(self, app, label):
        theme = self.current_theme()
        if app.get("_surf") is None or app.get("_theme") != theme:
            app["_surf"] = self._render_icon(label, app.get("icon"), app.get("png"))
            app["_theme"] = theme
        return app["_surf"]

    def draw_desktop(self):
        self.screen.blit(_desktop_bg_surface(), (0, 0))
        for app, (label, rect, _) in zip(self.apps, self.icons()):
            if rect.bottom > H - TASKBAR_H:
                continue
            # карточка иконки: мягкая подложка + акцент снизу у активных тем
            pygame.draw.rect(self.screen, WIN_BG, rect, border_radius=14)
            pygame.draw.rect(self.screen, BTN, rect, 1, border_radius=14)
            pygame.draw.rect(self.screen, ACCENT, (rect.x + 16, rect.bottom - 3, rect.w - 32, 2), border_radius=1)
            surf = self.icon_surface(app, label)
            self.screen.blit(surf, surf.get_rect(midtop=(rect.centerx, rect.y + 8)))
            t = self.font.render(label, True, TEXT)
            self.screen.blit(t, t.get_rect(center=(rect.centerx, rect.bottom - 12)))

    def start_menu_rect(self):
        h = len(self.start_items()) * START_ITEM_H + START_PAD * 2
        return pygame.Rect(8, H - TASKBAR_H - h - 6, 220, h)

    def taskbar_buttons(self):
        btns, x = [], 118
        for w in self.wm.windows:
            if not w.visible:
                continue
            btns.append((pygame.Rect(x, H - 33, 128, 26), w))
            x += 134
        return btns

    def draw_taskbar(self):
        bar = pygame.Rect(0, H - TASKBAR_H, W, TASKBAR_H)
        pygame.draw.rect(self.screen, TASKBAR, bar)
        pygame.draw.line(self.screen, BTN, (0, H - TASKBAR_H), (W, H - TASKBAR_H), 1)
        start = pygame.Rect(10, H - 33, 96, 26)
        pygame.draw.rect(self.screen, ACCENT if self.start_open else BTN_HOT, start, border_radius=8)
        self.screen.blit(self.font.render(tr("start"), True, TEXT),
                         (start.x + 30, start.y + 6))
        top = self.wm.top()
        for r, w in self.taskbar_buttons():
            col = ACCENT_SOFT if w is top else BTN
            pygame.draw.rect(self.screen, col, r, border_radius=8)
            if w is top:
                pygame.draw.rect(self.screen, ACCENT, (r.x + 10, r.bottom - 3, r.w - 20, 2), border_radius=1)
            t = self.font.render(w.title[:14], True, TEXT)
            self.screen.blit(t, t.get_rect(center=r.center))
        # часы в «таблетке»
        clock = time.strftime("%H:%M:%S")
        cw, _ = self.font.size(clock)
        pill = pygame.Rect(W - cw - 28, H - 33, cw + 16, 26)
        pygame.draw.rect(self.screen, BTN, pill, border_radius=8)
        self.screen.blit(self.font.render(clock, True, TEXT), (pill.x + 8, pill.y + 6))
        if self.start_open:
            menu = self.start_menu_rect()
            pygame.draw.rect(self.screen, WIN_BG, menu, border_radius=12)
            pygame.draw.rect(self.screen, BTN, menu, 1, border_radius=12)
            for i, item in enumerate(self.start_items()):
                y = menu.y + START_PAD + i * START_ITEM_H
                row = pygame.Rect(menu.x + 6, y, menu.w - 12, START_ITEM_H - 2)
                # лёгкий hover-ready стиль: просто ровные пункты
                self.screen.blit(self.font.render(item, True, TEXT), (row.x + 12, row.y + 5))

    def sign_modules(self):
        try:
            added, changed = AppRegistry().sign_missing()
            msg = f"подписано новых: {added}"
            if changed:
                msg += ", изменены: " + ", ".join(changed)
                klog("WARN", ErrorCode.E606, f"подписанные модули изменены, не переподписаны: {changed}")
            self.kernel.report(KernelError(("APP", "SIGN", ""), msg), "warn" if changed else "info")
        except KernelError as e:
            klog("ERROR", e.code, e.detail)
            self.kernel.report(e)

    def current_theme(self):
        for name, pal in THEMES.items():
            if pal["ACCENT"] == ACCENT and pal["BG_TOP"] == BG_TOP:
                return name
        return DEFAULT_THEME

    def cycle_theme(self):
        cur = self.current_theme()
        nxt = THEME_ORDER[(THEME_ORDER.index(cur) + 1) % len(THEME_ORDER)]
        set_theme(nxt)
        self.kernel.bus.post("sys.theme_changed", {"theme": nxt}, "kernel")
        try:
            cfg = _read_json(BOOT_CFG)
        except (OSError, json.JSONDecodeError):
            cfg = dict(DEFAULT_BOOT_CFG)
        cfg["theme"] = nxt
        try:
            _write_json_atomic(BOOT_CFG, cfg)
        except KernelError as e:
            self.kernel.report(e)
        self.kernel.report(KernelError(ErrorCode.E103, f"тема: {nxt}"))

    def click_start_menu(self, pos):
        if not self.start_open:
            return False
        menu = self.start_menu_rect()
        if not menu.collidepoint(pos):
            return False
        idx = (pos[1] - menu.y - START_PAD) // START_ITEM_H
        items = self.start_items()
        if 0 <= idx < len(items):
            name = items[idx]
            if name in (tr("exit"), "Выход", "Exit"):
                self.running = False
            elif name in (tr("sign"), "Подпись", "Sign"):
                self.sign_modules()
            elif name in (tr("theme"), "Тема", "Theme"):
                self.cycle_theme()
            elif name in (tr("fullscreen"), tr("windowed"), "На весь экран", "Окно", "Fullscreen", "Windowed"):
                self.toggle_fullscreen()
            else:
                for app in self.apps:
                    if app["name"] == name:
                        app["open"]()
                        break
        self.start_open = False
        return True

    def click_taskbar(self, pos):
        for r, w in self.taskbar_buttons():
            if r.collidepoint(pos):
                if w is self.wm.top() and not w.minimized:
                    w.minimized = True
                    self.wm._hook(w, "on_minimize")
                else:
                    w.minimized = False
                    self.wm.focus(w)
                return True
        return False

    def handle_mouse_desktop(self, ev):
        if self.kbd.hit(ev.pos):
            return True
        if self.click_start_menu(ev.pos):
            return True
        if pygame.Rect(10, H - 33, 96, 26).collidepoint(ev.pos):
            self.start_open = not self.start_open
            return True
        if self.click_taskbar(ev.pos):
            return True
        self.start_open = False
        if any(w.visible and not w.minimized and w.rect.collidepoint(ev.pos) for w in self.wm.windows):
            return False
        for _, rect, action in self.icons():
            if rect.collidepoint(ev.pos) and rect.bottom <= H - TASKBAR_H:
                action()
                return True
        if self.kbd.visible and not self.kbd.area().collidepoint(ev.pos):
            top = self.wm.top()
            if not (top and top.rect.collidepoint(ev.pos) and isinstance(top, (Editor, AppWindow))):
                self.kbd.visible = False
        return False

    def handle_key(self, ev):
        # F11 — переключение fullscreen на уровне ОС
        if ev.key == pygame.K_F11:
            self.toggle_fullscreen()
            return
        top = self.wm.top()
        if isinstance(top, Editor):
            mods = pygame.key.get_mods()
            shift = bool(mods & pygame.KMOD_SHIFT)
            ctrl = bool(mods & pygame.KMOD_CTRL)
            if top.handle_combo(ev.key, shift, ctrl):
                return
            keymap = {pygame.K_RETURN: "enter", pygame.K_BACKSPACE: "backspace"}
            if ev.key in keymap:
                top.on_kbd(keymap[ev.key])
            elif ev.unicode and ev.unicode.isprintable() and not ctrl:
                top.on_kbd(ev.unicode)
            return
        if isinstance(top, AppWindow):
            arrows = {pygame.K_UP: "up", pygame.K_DOWN: "down",
                      pygame.K_LEFT: "left", pygame.K_RIGHT: "right"}
            if ev.key in arrows:
                top.press_key(arrows[ev.key])
                return
            if ev.key == pygame.K_SPACE:
                top.held.add("space")
            keymap = {pygame.K_RETURN: "enter", pygame.K_BACKSPACE: "backspace"}
            if ev.key in keymap:
                top.route_key(keymap[ev.key])
            elif ev.unicode and ev.unicode.isprintable() and not (pygame.key.get_mods() & pygame.KMOD_CTRL):
                top.route_text(ev.unicode)

    def handle_keyup(self, ev):
        top = self.wm.top()
        if not isinstance(top, AppWindow):
            return
        names = {pygame.K_UP: "up", pygame.K_DOWN: "down", pygame.K_LEFT: "left",
                 pygame.K_RIGHT: "right", pygame.K_SPACE: "space"}
        if ev.key in names:
            top.release_key(names[ev.key])

    def run(self):
        while self.running and not self.kernel.panic_info:
            try:
                # canvas мог обновиться после toggle fullscreen
                self.screen = self.display.canvas
                for ev in pygame.event.get():
                    if ev.type == pygame.QUIT:
                        self.running = False
                        break
                    if ev.type == pygame.VIDEORESIZE and not self.display.fullscreen:
                        self.display.on_resize(ev.size)
                        continue
                    if ev.type == pygame.KEYDOWN:
                        self.handle_key(ev)
                        continue
                    if ev.type == pygame.KEYUP:
                        self.handle_keyup(ev)
                        continue
                    # мышь → логические координаты (stretch)
                    lev = self.display.logical_event(ev)
                    if lev.type == pygame.MOUSEBUTTONUP:
                        self.kbd.release()
                    if lev.type == pygame.MOUSEBUTTONDOWN and getattr(lev, "button", 1) == 1:
                        if self.handle_mouse_desktop(lev):
                            continue
                    self.wm.handle_event(lev)

                self.kbd.tick()
                self.kernel.bus.pump()
                for win in self.wm.windows:
                    win.inertia_tick()
                    if isinstance(win, Process):
                        win.tick_timers()
                    if isinstance(win, AppWindow) and win.visible and not win.minimized:
                        win.safe_call(win.on_update, getattr(self, "frame_dt", 1 / 60))

                self.screen.set_clip(None)
                self.draw_desktop()
                for win in self.wm.windows:
                    if win.visible and not win.minimized:
                        if isinstance(win, Process):
                            win.safe_call(getattr(win, "draw_window", None) or win.draw, self.screen, self.font)
                        else:
                            (getattr(win, "draw_window", None) or win.draw)(self.screen, self.font)
                self.draw_taskbar()
                self.kbd.draw(self.screen, self.font)
                self.kernel.draw_toast(self.screen, self.font)
                if SHOW_FPS:
                    self.screen.blit(self.font.render(f"{self.clock.get_fps():.0f} fps", True, ACCENT), (8, 8))
                self.display.present()
                self.frame_dt = self.clock.tick(FPS) / 1000.0
                self.kernel.fps = self.clock.get_fps()
            except KernelError as e:
                self.kernel.panic(e.code, e.detail, traceback.format_exc())
            except Exception as e:
                self.kernel.panic(ErrorCode.E901, str(e), traceback.format_exc())

        if self.kernel.panic_info:
            self.panic_loop()
        self.wm.save_layout()
        if self.kernel.reboot_requested:
            return
        pygame.quit()
        sys.exit()

    def panic_loop(self):
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    return
            self.screen = self.display.canvas
            self.kernel.draw_panic(self.screen, self.font, self.big)
            self.display.present()
            self.clock.tick(FPS)


# ===== [ТОЧКА ВХОДА: ЗАЩИТА set_mode И ЗАГРУЗКА] =====
def open_display(cfg=None):
    cfg = cfg or {}
    fullscreen = cfg.get("fullscreen") is True
    ww = cfg.get("window_w", W)
    wh = cfg.get("window_h", H)
    if not _is_number(ww):
        ww = W
    if not _is_number(wh):
        wh = H
    return DISPLAY.open(size=(int(ww), int(wh)), fullscreen=fullscreen)


def main():
    pygame.init()
    kernel = Kernel()
    # boot.json читаем заранее только для размера окна; полный парсинг — в Bootloader
    early_cfg = dict(DEFAULT_BOOT_CFG)
    try:
        user = _read_json(BOOT_CFG)
        if isinstance(user, dict):
            early_cfg.update(user)
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        pass
    try:
        screen = open_display(early_cfg)
    except KernelError as e:
        print(f"{e.code[0]} {e.code[1]}: {e.detail}")
        return
    pygame.display.set_caption("NovaOS")
    font = pygame.font.Font(None, 22)
    big = pygame.font.Font(None, 56)
    clock = pygame.time.Clock()
    canvas = DISPLAY.canvas

    boot = Bootloader(kernel)
    while not boot.done and not boot.error:
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if ev.type == pygame.VIDEORESIZE and not DISPLAY.fullscreen:
                DISPLAY.on_resize(ev.size)
            if ev.type == pygame.KEYDOWN and ev.key == pygame.K_F11:
                DISPLAY.toggle_fullscreen()
                canvas = DISPLAY.canvas
        boot.tick()
        boot.draw(canvas, font, big)
        DISPLAY.present()
        clock.tick(FPS)
        if boot.done and time.time() - boot.t0 < boot.cfg["boot_time"]:
            boot.done = False
            boot.step_idx = len(boot.cfg["steps"])
            if time.time() - boot.t0 >= boot.cfg["boot_time"]:
                boot.done = True

    if boot.error:
        kernel.panic(boot.error.code, boot.error.detail, "")
        while True:
            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
            kernel.draw_panic(canvas, font, big)
            DISPLAY.present()
            clock.tick(FPS)

    boot.result["kernel"] = kernel
    NovaOS(boot.result).run()
    if kernel.reboot_requested:
        return main()


if __name__ == "__main__":
    main()
