import os
import re
import sys
import json
import math
import wave
import struct
import shutil
import sqlite3
import hashlib
import zipfile
import datetime
import pandas as pd
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

try:
    import jdatetime
    HAS_JDATETIME = True
except ImportError:
    HAS_JDATETIME = False

try:
    import networkx as nx
    HAS_NETWORKX = True
except ImportError:
    HAS_NETWORKX = False

try:
    from rapidfuzz import fuzz
    HAS_RAPIDFUZZ = True
except ImportError:
    HAS_RAPIDFUZZ = False

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# نام ثابت و رسمی سامانه در کل برنامه
SYSTEM_BRAND_NAME = "بانک اطلاعاتی حوزه حضرت روح الله - دیده‌بان"
SYSTEM_SHORT_NAME = "دیده‌بان"
import logging
import traceback

SYSTEM_VERSION = "۲۳.۱"
APP_TITLE = f"{SYSTEM_BRAND_NAME} (نسخه {SYSTEM_VERSION})"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(BASE_DIR, "app_errors.log")

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.ERROR,
    encoding="utf-8",
    format="%(asctime)s [%(levelname)s] %(message)s"
)

def log_exception(exc_type, exc_value, exc_tb):
    tb_str = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
    logging.error("Unhandled Exception:\n%s", tb_str)

sys.excepthook = log_exception

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "regional_intel_v22.db")
LEGACY_DBS = [
    os.path.join(BASE_DIR, "regional_intel_v22.db"),
    os.path.join(BASE_DIR, "regional_intel_v21.db"),
    os.path.join(BASE_DIR, "regional_intel_v20.db"),
    os.path.join(BASE_DIR, "regional_intel_v19.db"),
    os.path.join(BASE_DIR, "regional_intel_v18.db"),
    os.path.join(BASE_DIR, "regional_intel_v17.db"),
    os.path.join(BASE_DIR, "regional_intel_v16.db"),
    os.path.join(BASE_DIR, "regional_intel_v15.db"),
]
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
FONTS_DIR = os.path.join(BASE_DIR, "fonts")
PHOTOS_DIR = os.path.join(BASE_DIR, "photos")
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
BACKUPS_DIR = os.path.join(BASE_DIR, "backups")
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")
CONFIG_PATH = os.path.join(BASE_DIR, "dideban_config.json")

for d in (ASSETS_DIR, FONTS_DIR, PHOTOS_DIR, EXPORTS_DIR, BACKUPS_DIR, SOUNDS_DIR):
    os.makedirs(d, exist_ok=True)

# پالت طراحی مدرن و با کنتراست بالا
BG_MAIN = "#090D16"
BG_PANEL = "#0F172A"
BG_CARD = "#162238"
BG_INPUT = "#070B12"
BORDER_SUBTLE = "#24344D"
FG_TEXT = "#F8FAFC"
FG_MUTED = "#94A3B8"
ACCENT_GOLD = "#E5C158"
ACCENT_CREAM = "#FDE68A"
BTN_GREEN = "#15803D"
BTN_BLUE = "#1D4ED8"
BTN_RED = "#B91C1C"
BTN_PURPLE = "#6D28D9"
BTN_AMBER = "#B45309"
BTN_TEAL = "#0F766E"
BTN_GRAY = "#334155"

FONT_FAMILY = "Vazir"

PERSIAN_DIGITS_MAP = str.maketrans("0123456789٠١٢٣٤٥٦٧٨٩", "۰۱۲۳۴۵۶۷۸۹۰۱۲۳۴۵۶۷۸۹")
LATIN_DIGITS_MAP = str.maketrans({
    "۰": "0", "۱": "1", "۲": "2", "۳": "3", "۴": "4",
    "۵": "5", "۶": "6", "۷": "7", "۸": "8", "۹": "9",
    "٠": "0", "١": "1", "٢": "2", "٣": "3", "٤": "4",
    "٥": "5", "٦": "6", "٧": "7", "٨": "8", "٩": "9",
})


def _hash_secret(secret: str) -> str:
    return hashlib.sha256((secret or "").encode("utf-8")).hexdigest()


def load_app_config():
    default_cfg = {
        "sound_enabled": True,
        "last_section_key": "arazel",
        "auto_backup_on_exit": True,
        "custom_villages": [],
        "logo_path": "",
        "auth_username": "admin",
        "auth_password_hash": _hash_secret("110"),
    }
    if os.path.exists(CONFIG_PATH):
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                loaded = json.load(f)
                if isinstance(loaded, dict):
                    default_cfg.update(loaded)
        except Exception:
            pass
    return default_cfg


def save_app_config(cfg):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def resolve_sepah_logo_path(cfg=None):
    """یافتن فایل لوگوی سپاه در پوشه IRGC کنار برنامه، تنظیمات یا مسیرهای استاندارد"""
    candidates = []
    if isinstance(cfg, dict) and cfg.get("logo_path"):
        lp = cfg["logo_path"]
        candidates.append(lp if os.path.isabs(lp) else os.path.join(BASE_DIR, lp))
    irgc_dir = os.path.join(BASE_DIR, "IRGC")
    candidates.extend([
        os.path.join(irgc_dir, "لوگو سپاه پاسداران.png"),
        os.path.join(irgc_dir, "لوگو سپاه پاسداران.jpg"),
        os.path.join(irgc_dir, "لوگو سپاه پاسداران.jpeg"),
        os.path.join(irgc_dir, "sepah_logo.png"),
        os.path.join(irgc_dir, "sepah_logo.jpg"),
        os.path.join(irgc_dir, "logo.png"),
        os.path.join(ASSETS_DIR, "sepah_logo.png"),
        os.path.join(ASSETS_DIR, "sepah_logo.jpg"),
        os.path.join(ASSETS_DIR, "sepah_logo.jpeg"),
        os.path.join(ASSETS_DIR, "logo.png"),
        os.path.join(ASSETS_DIR, "logo.jpg"),
        os.path.join(BASE_DIR, "sepah_logo.png"),
        os.path.join(BASE_DIR, "sepah_logo.jpg"),
        os.path.join(BASE_DIR, "sepah_logo.jpeg"),
        os.path.join(BASE_DIR, "logo.png"),
        os.path.join(BASE_DIR, "logo.jpg"),
        os.path.join(PHOTOS_DIR, "sepah_logo.png"),
        os.path.join(PHOTOS_DIR, "logo.png"),
    ])
    for p in candidates:
        if p and os.path.exists(p) and os.path.isfile(p):
            return p
    if os.path.isdir(irgc_dir):
        for fn in sorted(os.listdir(irgc_dir)):
            if fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp", ".bmp")):
                fp = os.path.join(irgc_dir, fn)
                if os.path.isfile(fp):
                    return fp
    return ""


def to_fa_digits(val):
    if val is None:
        return ""
    return str(val).translate(PERSIAN_DIGITS_MAP)


def to_en_digits(val):
    if val is None:
        return ""
    return str(val).translate(LATIN_DIGITS_MAP)


def fa_str(text):
    return to_fa_digits(text)


def normalize_fa(text):
    if text is None:
        return ""
    s = str(text)
    s = (
        s.replace("ي", "ی")
        .replace("ك", "ک")
        .replace("ة", "ه")
        .replace("ؤ", "و")
        .replace("إ", "ا")
        .replace("أ", "ا")
        .replace("آ", "ا")
        .replace("\u200c", " ")
        .replace("\u200f", "")
        .replace("\u200e", "")
    )
    s = to_en_digits(s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def normalize_phone_number(phone_str):
    digits = re.sub(r"\D", "", to_en_digits(phone_str or ""))
    if not digits:
        return ""
    if digits.startswith("0098") and len(digits) >= 14:
        digits = "0" + digits[4:]
    elif digits.startswith("98") and len(digits) == 12 and digits[2] == "9":
        digits = "0" + digits[2:]
    elif len(digits) == 10 and digits.startswith("9"):
        digits = "0" + digits
    return digits


def wrap_fa_text(text, max_chars=58, force_rtl_mark=False):
    if not text:
        return ""
    rlm = "\u200f" if force_rtl_mark else ""
    out_lines = []
    for raw_line in str(text).replace("\u200f", "").replace("\u200e", "").splitlines():
        line = to_fa_digits(raw_line).strip()
        if not line:
            out_lines.append(f"{rlm}" if rlm else "")
            continue
        if len(line) <= max_chars:
            out_lines.append(f"{rlm}{line}")
            continue
        words = [w for w in line.split(" ") if w]
        cur = ""
        for w in words:
            if len(w) > max_chars:
                if cur:
                    out_lines.append(f"{rlm}{cur}")
                    cur = ""
                for idx in range(0, len(w), max_chars):
                    out_lines.append(f"{rlm}{w[idx:idx + max_chars]}")
                continue
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= max_chars:
                cur += " " + w
            else:
                out_lines.append(f"{rlm}{cur}")
                cur = w
        if cur:
            out_lines.append(f"{rlm}{cur}")
    return "\n".join(out_lines)


def make_rtl_text(parent, font=(FONT_FAMILY, 10), height=3, fg="white", bg=BG_INPUT,
                  padx=10, pady=8, wrap="word", relief="flat", highlightthickness=1,
                  highlightbackground=BORDER_SUBTLE, spacing1=4, spacing3=4,
                  show_guide=True, guide_max_chars=58):
    wrapper = tk.Frame(
        parent, bg=bg, highlightthickness=highlightthickness,
        highlightbackground=highlightbackground, highlightcolor=ACCENT_GOLD
    )

    if show_guide:
        guide_bar = tk.Frame(wrapper, bg=BG_CARD, padx=8, pady=2)
        guide_bar.pack(fill="x", side="top")
        lbl_guide = tk.Label(
            guide_bar,
            text=fa_str(f"مرز سطر استاندارد: حداکثر {guide_max_chars} کاراکتر در هر خط (شکست خودکار کلمه)"),
            bg=BG_CARD, fg=FG_MUTED, font=(FONT_FAMILY, 8), anchor="e", justify="right"
        )
        lbl_guide.pack(side="right")
        lbl_counter = tk.Label(
            guide_bar,
            text=fa_str(f"۰ / {guide_max_chars}"),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 8, "bold"), anchor="w"
        )
        lbl_counter.pack(side="left")
    else:
        lbl_counter = None

    body_frame = tk.Frame(wrapper, bg=bg)
    body_frame.pack(fill="both", expand=True)

    txt = tk.Text(
        body_frame, bg=bg, fg=fg, insertbackground=ACCENT_GOLD, font=font,
        height=height, width=guide_max_chars, padx=padx, pady=pady,
        wrap="word", relief="flat", bd=0, highlightthickness=0,
        spacing1=spacing1, spacing2=3, spacing3=spacing3,
        undo=True
    )
    txt.pack(side="right", fill="both", expand=True)

    if show_guide:
        margin_line = tk.Frame(body_frame, bg=ACCENT_GOLD, width=2)
        margin_line.pack(side="left", fill="y", padx=(4, 0), pady=4)

    txt.tag_configure("rtl", justify="right", spacing1=spacing1, spacing2=3, spacing3=spacing3)
    _guard = {"busy": False}

    def _apply_rtl_and_guide(event=None):
        if _guard["busy"]:
            return
        _guard["busy"] = True
        try:
            txt.tag_add("rtl", "1.0", "end")
            if lbl_counter is not None:
                cur_line = txt.get("insert linestart", "insert lineend")
                cur_len = len(cur_line)
                c_fg = "#f87171" if cur_len > guide_max_chars else (
                    ACCENT_GOLD if cur_len >= int(guide_max_chars * 0.85) else ACCENT_CREAM
                )
                lbl_counter.configure(text=fa_str(f"{cur_len} / {guide_max_chars}"), fg=c_fg)
        except Exception:
            pass
        finally:
            _guard["busy"] = False

    def _on_key_release(event=None):
        if _guard["busy"]:
            return
        keysym = getattr(event, "keysym", "") if event else ""
        if keysym not in (
            "BackSpace", "Delete", "Left", "Right", "Up", "Down",
            "Return", "Home", "End", "Shift_L", "Shift_R", "Control_L", "Control_R"
        ):
            try:
                cur_line = txt.get("insert linestart", "insert")
                rest_of_line = txt.get("insert", "insert lineend")
                if not rest_of_line and len(cur_line) > guide_max_chars:
                    _guard["busy"] = True
                    if " " in cur_line:
                        last_space = cur_line.rfind(" ")
                        if last_space > 0:
                            split_idx = f"insert linestart + {last_space} chars"
                            txt.delete(split_idx, f"{split_idx} + 1 chars")
                            txt.insert(split_idx, "\n")
                    else:
                        split_idx = f"insert linestart + {guide_max_chars} chars"
                        txt.insert(split_idx, "\n")
                    _guard["busy"] = False
            except Exception:
                _guard["busy"] = False
        _apply_rtl_and_guide()

    def _on_paste(event=None):
        def _clean_after_paste():
            if _guard["busy"]:
                return
            _guard["busy"] = True
            try:
                raw = txt.get("1.0", "end-1c").replace("\u200f", "")
                wrapped = wrap_fa_text(raw, max_chars=guide_max_chars)
                txt.delete("1.0", "end")
                txt.insert("1.0", wrapped)
                txt.tag_add("rtl", "1.0", "end")
            except Exception:
                pass
            finally:
                _guard["busy"] = False
                _apply_rtl_and_guide()
        txt.after(15, _clean_after_paste)

    txt.bind("<KeyRelease>", _on_key_release, add="+")
    txt.bind("<ButtonRelease-1>", _apply_rtl_and_guide, add="+")
    txt.bind("<FocusIn>", _apply_rtl_and_guide, add="+")
    txt.bind("<<Paste>>", _on_paste, add="+")

    txt._wrapper_frame = wrapper
    txt.pack_widget = lambda **kw: wrapper.pack(**kw)
    txt.grid_widget = lambda **kw: wrapper.grid(**kw)
    _apply_rtl_and_guide()
    return txt


def _write_tone_wav(filepath, freq_hz, duration_sec=0.09, volume=0.22, sample_rate=22050, sweep_to=None):
    n_samples = int(sample_rate * duration_sec)
    with wave.open(filepath, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            progress = i / max(1, n_samples - 1)
            cur_freq = freq_hz if sweep_to is None else (freq_hz + (sweep_to - freq_hz) * progress)
            env = min(1.0, i / max(1, int(sample_rate * 0.012)), (n_samples - 1 - i) / max(1, int(sample_rate * 0.018)))
            sample_val = int(32767 * volume * env * math.sin(2.0 * math.pi * cur_freq * t))
            frames.extend(struct.pack("<h", max(-32767, min(32767, sample_val))))
        wf.writeframes(bytes(frames))


_SOUND_PATHS_CACHE = None


def ensure_sound_assets():
    global _SOUND_PATHS_CACHE
    if _SOUND_PATHS_CACHE is not None:
        return _SOUND_PATHS_CACHE
    assets = {
        "save.wav": (660, 0.085, 0.20, 880),
        "alert.wav": (440, 0.14, 0.24, 330),
        "click.wav": (540, 0.045, 0.14, None),
        "delete.wav": (360, 0.11, 0.22, 220),
        "done.wav": (587, 0.09, 0.20, 784),
    }
    paths = {}
    for fname, (f0, dur, vol, f1) in assets.items():
        fp = os.path.join(SOUNDS_DIR, fname)
        if not os.path.exists(fp):
            try:
                _write_tone_wav(fp, f0, duration_sec=dur, volume=vol, sweep_to=f1)
            except Exception:
                pass
        paths[fname] = fp
    _SOUND_PATHS_CACHE = paths
    return paths


def play_ui_sound(sound_key, enabled=True):
    if not enabled or not sound_key:
        return
    key_norm = sound_key if str(sound_key).endswith(".wav") else f"{sound_key}.wav"
    paths = ensure_sound_assets()
    fp = paths.get(key_norm)
    if not fp or not os.path.exists(fp):
        return
    try:
        if sys.platform.startswith("win"):
            import winsound
            winsound.PlaySound(fp, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        else:
            import threading
            def _play_cmd():
                for cmd in (
                    ["aplay", "-q", fp],
                    ["paplay", fp],
                    ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", fp]
                ):
                    try:
                        import subprocess
                        subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                        break
                    except Exception:
                        continue
            threading.Thread(target=_play_cmd, daemon=True).start()
    except Exception:
        pass


def load_vazir_fonts_windows():
    if sys.platform.startswith("win"):
        try:
            import ctypes
            FR_PRIVATE = 0x10
            for root, _, files in os.walk(FONTS_DIR):
                for fn in files:
                    if fn.lower().endswith((".ttf", ".otf")):
                        fp = os.path.join(root, fn)
                        ctypes.windll.gdi32.AddFontResourceExW(fp, FR_PRIVATE, 0)
        except Exception:
            pass


VILLAGES_LIST = [
    "نیاسر", "باریکرسف", "علوی", "حسنارود", "چنار", "کله", "ارمک", "رهق",
    "ازناوه", "اسحاق آباد", "نشلج", "وادقان", "استرک", "جوشقان", "برزآباد",
    "علی آباد", "قزاآن", "کاشان", "قمصر", "برزک", "مشکات", "سایر مناطق"
]

VERIFY_LIST = [
    "تاییدشده میدانی",
    "نیاز به راستی‌آزمایی",
    "موقت / در حال بررسی",
    "قدیمی / نیازمند بازبینی"
]

PRIORITY_LIST = [
    "بسیار بالا (فوری)",
    "بالا",
    "متوسط",
    "عادی / تحت بررسی"
]

PROVINCES_LIST = ["اصفهان", "تهران", "قم", "مرکزی", "سایر استان‌ها"]
COUNTIES_LIST = ["کاشان", "آران و بیدگل", "نطنز", "اصفهان", "سایر شهرستان‌ها"]
PLATE_LETTERS = [
    "", "الف", "ب", "پ", "ت", "ث", "ج", "د", "ز", "س", "ش",
    "ص", "ط", "ع", "ف", "ق", "ک", "گ", "ل", "م", "ن", "و", "ه", "ی"
]
MOTO_TYPES = ["", "هوندا", "تریل", "اندرو", "کراس", "اسکوتر / کلیک", "پالس / سنگین", "سایر موتورها"]

SECTIONS = [
    {
        "key": "arazel",
        "title": "۱. ارازل و اوباش",
        "table": "arazel_va_obash",
        "min_code": 1000,
        "max_code": 2999,
        "start_code": 1001,
        "has_vehicle": True,
        "extra_fields": [
            ("پاتوق_یا_محدوده_فعالیت", "پاتوق / محدوده فعالیت", "entry", []),
            ("نوع_سابقه_و_شرارت", "نوع سابقه و شرارت", "entry", []),
            ("نحوه_درگیری_و_ابزار_همراه", "نحوه درگیری / ابزار همراه", "entry", []),
            ("وضعیت_فعلی", "وضعیت فعلی", "combo", ["تحت رصد", "آزاد", "بازداشت", "تحت پیگرد", "متواری"]),
            ("صفحات_مجازی_و_کانال", "صفحات مجازی / کانال", "entry", []),
            ("افراد_همراه_و_مرتبط", "افراد همراه و مرتبط", "text", [])
        ]
    },
    {
        "key": "weapons",
        "title": "۲. سلاح‌ها و افراد سلاح‌دار",
        "table": "selah_ha",
        "min_code": 3000,
        "max_code": 4999,
        "start_code": 3001,
        "has_vehicle": True,
        "extra_fields": [
            ("کد_سلاح", "کد سلاح", "entry", []),
            ("اسم_سلاح", "اسم سلاح", "entry", []),
            ("نوع_سلاح", "نوع سلاح", "combo", ["شکاری", "بادی", "جنگی / کمری", "سرد", "سایر"]),
            ("مدل_و_کالیبر", "مدل و کالیبر", "entry", []),
            ("شماره_سریال_سلاح", "شماره سریال سلاح", "entry", []),
            ("وضعیت_مجوز", "وضعیت مجوز", "combo", ["مجاز (دارای جواز)", "غیرمجاز (فاقد جواز)", "در حال بررسی", "توقیف‌شده"]),
            ("وضعیت_فعلی_سلاح", "وضعیت فعلی سلاح", "combo", ["همراه فرد", "مخفی در منزل / باغ", "منتقل‌شده", "توقیف‌شده", "نامعلوم"]),
            ("ویژگی_ظاهری_سلاح", "نشانه / ویژگی ظاهری سلاح", "entry", []),
            ("محل_نگهداری_یا_مخفیگاه", "محل نگهداری / مخفیگاه", "entry", []),
            ("افراد_همراه_و_مرتبط", "افراد همراه و مرتبط", "text", [])
        ]
    },
    {
        "key": "royalist",
        "title": "۳. سلطنت‌طلب‌ها",
        "table": "saltanat_talab_ha",
        "min_code": 5000,
        "max_code": 6999,
        "start_code": 5001,
        "has_vehicle": True,
        "extra_fields": [
            ("شغل_و_محل_کار", "شغل و محل کار", "entry", []),
            ("سطح_فعالیت", "سطح فعالیت", "combo", ["هوادار ساده", "فعال فضای مجازی", "لیدر / میدانی", "مرتبط با خارج"]),
            ("خط_مشی_و_محتوا", "نوع محتوای منتشرشده / خط مشی", "entry", []),
            ("صفحات_مجازی_و_کانال", "صفحات مجازی / کانال", "entry", []),
            ("نوع_فعالیت_و_ارتباطات", "نوع فعالیت و ارتباطات", "text", []),
            ("افراد_همراه_و_مرتبط", "افراد همراه و مرتبط", "text", [])
        ]
    },
    {
        "key": "influential",
        "title": "۴. افراد تأثیرگذار",
        "table": "afrad_tasirgozar",
        "min_code": 7000,
        "max_code": 8999,
        "start_code": 7001,
        "has_vehicle": True,
        "extra_fields": [
            ("عنوان_یا_جایگاه", "عنوان / جایگاه اجتماعی", "entry", []),
            ("حوزه_نفوذ_و_تاثیر", "حوزه نفوذ و تاثیر", "entry", []),
            ("نحوه_تعامل_و_همکاری", "نحوه تعامل", "combo", ["همکار و همراه", "مطلع", "خنثی", "نیازمند مراقبت"]),
            ("نقطه_اهرم_یا_کانال_ارتباطی", "نقطه اهرم / کانال ارتباطی اصلی", "entry", []),
            ("شبکه_مرتبطین_و_مجموعه", "شبکه مرتبطین / مجموعه", "text", [])
        ]
    },
    {
        "key": "services",
        "title": "۵. خدماتی‌ها",
        "table": "khadamati_ha",
        "min_code": 9000,
        "max_code": 10999,
        "start_code": 9001,
        "has_vehicle": True,
        "extra_fields": [
            ("نوع_مرکز_یا_اداره", "نوع مرکز / اداره", "combo", ["بانک", "پست", "اداره دولتی", "شهرداری / شورا", "مرکز درمانی", "سایر مراکز خدماتی"]),
            ("نام_اداره_یا_شعبه", "نام اداره یا شعبه", "entry", []),
            ("کارمند_شاغل_در_مرکز", "کارمند / پرسنل شاغل در مرکز", "entry", []),
            ("تلفن_ثابت_اداره", "تلفن ثابت اداره", "entry", []),
            ("امکانات_و_دسترسی_کلیدی", "امکانات / دسترسی‌های کلیدی", "entry", []),
            ("ساعات_فعالیت_و_نحوه_ارتباط", "ساعات کار و ارتباط", "entry", []),
            ("شبکه_مرتبطین_و_مجموعه", "سایر کارمندان و مرتبطین مرکز", "text", [])
        ]
    },
    {
        "key": "shops",
        "title": "۶. مغازه‌ها و اصناف",
        "table": "maghazeh_ha",
        "min_code": 11000,
        "max_code": 12999,
        "start_code": 11001,
        "has_vehicle": True,
        "extra_fields": [
            ("نام_مغازه", "نام مغازه / واحد صنفی", "entry", []),
            ("صنف_و_نوع_فعالیت", "صنف و نوع فعالیت", "entry", []),
            ("شاگرد_یا_همکار_مغازه", "شاگرد / همکار شاغل در مغازه", "entry", []),
            ("ساعات_شلوغی_و_پاتوق", "ساعات شلوغی / وضعیت پاتوق بودن", "entry", []),
            ("افراد_مرتبط_در_رفت_و_آمد", "شاگردان، کارگران و افراد مرتبط در رفت‌وآمد", "text", []),
            ("وضعیت_پروانه_و_نظارت", "وضعیت پروانه / نظارت", "entry", [])
        ]
    },
    {
        "key": "vehicles",
        "title": "۷. پلاک و وسایل نقلیه",
        "table": "pelak_va_vasayel",
        "min_code": 13000,
        "max_code": 14999,
        "start_code": 13001,
        "has_vehicle": True,
        "extra_fields": [
            ("مالک_وسیله_نقلیه", "مالک رسمی / فعلی وسیله نقلیه", "entry", []),
            ("راننده_یا_متصرف_فعلی", "راننده / راکب یا متصرف فعلی", "entry", []),
            ("نسبت_یا_ارتباط_مالک_و_راننده", "نسبت / ارتباط مالک و راننده", "combo", ["خود مالک راننده است", "همکار / شریک", "بستگان / خانواده", "اجاره / امانت", "نامشخص / مشکوک"]),
            ("وضعیت_پلاک_و_تردد", "وضعیت پلاک و تردد", "combo", ["پلاک اصلی و فعال", "تردد مشکوک / شبانه", "مخدوش / ناخوانا / فاقد پلاک", "توقیف / منتقل‌شده", "در حال بررسی"]),
            ("محل_تردد_یا_نگهداری_وسیله", "محل تردد یا پارکینگ / نگهداری", "entry", []),
            ("افراد_همراه_و_مرتبط", "سرنشینان و افراد مرتبط با وسیله", "text", [])
        ]
    },
    {
        "key": "individuals_bank",
        "title": "۸. بانک اطلاعات افراد",
        "table": "bank_ettelaat_afrad",
        "min_code": 15000,
        "max_code": 16999,
        "start_code": 15001,
        "has_vehicle": True,
        "extra_fields": [
            ("شغل_و_محل_فعالیت", "شغل و محل فعالیت", "entry", []),
            ("نسبت_های_خانوادگی_و_فامیلی", "نسبت‌های خانوادگی و فامیلی", "entry", []),
            ("حوزه_مورد_بررسی_یا_پرونده", "حوزه مورد بررسی / پرونده مرتبط", "entry", []),
            ("صفحات_مجازی_و_شناسه_ها", "صفحات مجازی و شناسه‌ها", "entry", []),
            ("افراد_همراه_و_مرتبط", "افراد همراه و مرتبط", "text", [])
        ]
    }
]


# =============================================================================
# اهداف و نیازمندی‌های اطلاعاتی ۱۴۰۴ (مستخرج از ۸ فایل اکسل و یکپارچه‌شده در فایل)
# =============================================================================
OBJECTIVE_DOMAINS_LIST = [
  "اجتماعی",
  "اقتصادی",
  "امنیت",
  "دین روحانیت",
  "سیاسی",
  "ضد جاسوسی",
  "علمی فناوری",
  "فرهنگی"
]

INTELLIGENCE_OBJECTIVES_1404 = {
  "اجتماعی": [
    {
      "objective": "ورزش",
      "priority": "3",
      "local_requirements": "رصد و کنترل چهره شاخص یا قهرمان ملی ،کشوری و بین المللی وفعالیت های \nمخرب ورزشی در محدوده استحفاظی حوزه"
    },
    {
      "objective": "بهداشت و سلامت",
      "priority": "1",
      "local_requirements": "رصد خانه های بهداشت درمانگاهها و داروخانه ها در محدوده استحفاظی"
    },
    {
      "objective": "اعتراضات و نارضایتی های اجتماعی",
      "priority": "1",
      "local_requirements": "اشرافیت حوزه باید در فضای مجازی و حقیقی خود بر افراد تاثیرگذار محدوده خود به حدی باشد که هرگونه فراخوان ونارضایتی قبل ازشکل گیری پیشگیری شود."
    },
    {
      "objective": "سایر اقوام و خرده های فرهنگ های قومی",
      "priority": "1",
      "local_requirements": "رصد و شناسایی کلیه قومیت های کرد،لر،بلوچ و فیوج در محدوده استحفاظی"
    },
    {
      "objective": "مواد مخدر",
      "priority": "2",
      "local_requirements": ""
    },
    {
      "objective": "جمعیت و زیست جنسی",
      "priority": "2",
      "local_requirements": ""
    },
    {
      "objective": "محیط زیست",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "میراث فرهنگی و گردشگری",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "اراذل و اوباش",
      "priority": "1",
      "local_requirements": "شناسایی و رصد اراذل و اوباش در محدوده استحفاظی حوزه/ محمد جارچی"
    },
    {
      "objective": "مشروبات الکلی",
      "priority": "2",
      "local_requirements": "رصد و شناسایی تولید کننده و توزیع کنندگان مشروبات الکلی در محدوده استحفاظی حوزه"
    },
    {
      "objective": "شهرداری و شورای شهر",
      "priority": "1",
      "local_requirements": "شهرداری و شورای شهر نیاسر"
    },
    {
      "objective": "بهزیستی ،کمیته امداد،بنیاد شهید،هلال احمر",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "زنان(فمنیست) و خانواده",
      "priority": "2",
      "local_requirements": ""
    },
    {
      "objective": "سمن ها",
      "priority": "3",
      "local_requirements": "رصد تحرکات سمن ها در محدوده استحفاظی حوزه"
    },
    {
      "objective": "ورزش",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "بهداشت و سلامت",
      "priority": "1",
      "local_requirements": "رصد خانه های بهداشت درمانگاهها و داروخانه ها در محدوده استحفاظی"
    },
    {
      "objective": "اعتراضات و نارضایتی های اجتماعی",
      "priority": "1",
      "local_requirements": "اشرافیت حوزه باید در فضای مجازی و حقیقی خود بر افراد تاثیرگذار محدوده خود به حدی باشد که هرگونه فراخوان ونارضایتی قبل ازشکل گیری پیشگیری شود."
    },
    {
      "objective": "سایر اقوام و خرده های فرهنگ های قومی",
      "priority": "2",
      "local_requirements": "رصد و شناسایی کلیه قومیت های کرد،لر،بلوچ و فیوج در محدوده استحفاظی"
    },
    {
      "objective": "مواد مخدر",
      "priority": "2",
      "local_requirements": ""
    },
    {
      "objective": "جمعیت و زیست جنسی",
      "priority": "1",
      "local_requirements": ""
    },
    {
      "objective": "محیط زیست",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "میراث فرهنگی و گردشگری",
      "priority": "3",
      "local_requirements": ""
    },
    {
      "objective": "اراذل و اوباش",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "مشروبات الکلی",
      "priority": "3",
      "local_requirements": "رصد و شناسایی تولید کننده و توزیع کنندگان مشروبات الکلی در محدوده استحفاظی حوزه"
    },
    {
      "objective": "شهرداری و شورای شهر",
      "priority": "1",
      "local_requirements": ""
    },
    {
      "objective": "بهزیستی ،کمیته امداد،بنیاد شهید،هلال احمر",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "زنان(فمنیست) و خانواده",
      "priority": "1",
      "local_requirements": ""
    },
    {
      "objective": "سمن ها",
      "priority": "3",
      "local_requirements": "رصد تحرکات سمن ها در محدوده استحفاظی حوزه"
    }
  ],
  "اقتصادی": [
    {
      "objective": "آب و برق",
      "priority": "2",
      "local_requirements": "رصد ، شناسایی و ارسال گزارشات مربوط به وضعیت آب کشاورزی و کمبود های احتمالی در اراضی کشاورزی شهر نیاسر و روستاهای تابعه -رصد وضعیت برق خانگی ( قطعی های مکرر) در 6ماهه اول سال جاری"
    },
    {
      "objective": "صمت ، کالاهای اساسی",
      "priority": "1",
      "local_requirements": "رصد ، شناسایی و ارسال گزارشات مربوط به فعالیت (کاهش یا افزایش) معادن سنگ جوشقان استرک و معدن سنگ آهن نیاسر (کاهش تولیدات معدنی ، تعطیلی و احیای واحدهای معدنی ) -رصد ، شناسایی و ارسال گزارشات مربوط به دفتر انبار گمرک واقع در شرکت ایران گلاب-مطابق با نیازمندی اطلاعاتی در محدوده استحفاظی (رصد قیمت انواع کالاها به ويژه کالاهای اساسی در فروشگاههای زنجیره ای و بزرگ محدوده از حیث کمبود های احتمالی و رصد قیمت ها)"
    },
    {
      "objective": "کشاورزی و تولید (منابع طبیعی ).",
      "priority": "1",
      "local_requirements": "رصد ، شناسایی و ارسال گزارشات مربوط به وضعیت تغییر کاربری اراضی کشاورزی (ساخت و ساز در اراضی کشاورزی) در شهر نیاسر و روستاهای تابعه (حسنارود ، علی آباد ، علوی ، کمال الملک ، ازناوه ، نشلج و .... ) رصد فعالیت واحدهای مرغداری (گوشتی و تخم گذار) در منطقه برزک .منابع طبیعی (رصد زمین خواری ، کوه خواری ، قاچاق چوب )."
    },
    {
      "objective": "فرآورده های نفتی",
      "priority": "2",
      "local_requirements": "رصد ، شناسایی و ارسال گزارشات مربوط به وضعیت عرضه انواع سوخت در جایگاههای سوخت محدوده ( بنزین ، گاز و گازوئیل) جایگاه سوخت ابتدای جاده نیاسر مانند : تعداد نازل های موجود در جایگاه ، تعداد نازل های فعال در جایگاه ، نارضایتی های ناشی از عملکرد جایگاههای سوخت ، رصد و شناسایی و علت یابی و ارسال گزارشات مربوط به ترافیک های مقطعی ایجاد شده در جایگاهها و رصد عرضه روغن های خودرو (کمبود روغن ، افزایش قیمت ، قاچاق )"
    },
    {
      "objective": "حمل و نقل",
      "priority": "2",
      "local_requirements": "رصد ، شناسایی و ارسال گزارشات مربوط به فعالیت ها و تحرکات تریلرهای حامل سنگهای معدنی معادن جوشقان و استرک از حیث دارابودن بارنامه یا بدون بارنامه بودن آن."
    }
  ],
  "امنیت": [
    {
      "objective": "گروه ها و جریان های تروریستی راست و سلطنت طلب",
      "priority": "-",
      "local_requirements": "شناسایی هوارداران سلطنت در فضای مجازی و جمع آوری مستمر در فضای حقیقی و مجازی پیرامون نامبردگان و جوانان و اراذل اوباش گرایش پیداکرده به سلطنت که در فضای مجازی از گروه ها و شخصیت های سلطنت طلب و شاه ملعون حمایت می کنند. شناسایی افراد و خانواده های وابسته به رژیم سابق اعم از حکومتی و ساواک"
    },
    {
      "objective": "گروه ها و جریان های تروریستی چپ مارکسیست",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "گروهک منافقین و جریان های مرتبط",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "گروه ها جریانهای سلفی و تکفیری",
      "priority": "-",
      "local_requirements": "شناسایی اکراد و افاغنه ساکن در روستای تابعه بخش نیاسر با گرایشات تند سلفی تکفیری- شناسایی بازگشتی های از داعش و گروهک های تروریستی- محل اشتغال افاغنه اهل تسنن ساکن در بخش نیاسر"
    },
    {
      "objective": "بیوتروریسم و تروریسم نوین",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "حفاظت و ضد خرابکاری(قاچاق سلاح ومهمات، جرائم سازمان یافته، اماکن و ..)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "قومیت ها",
      "priority": "2",
      "local_requirements": ""
    }
  ],
  "دین روحانیت": [
    {
      "objective": "استانداری و فرمانداری ها",
      "priority": "10",
      "local_requirements": "5"
    },
    {
      "objective": "کادرهای سیاسی(افراد و حلقه های تاثیرگذار وتصمیم ساز مساله دار)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "دادگستری ها",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "فتنه و اصلاحات و اعتدال",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "جریان اصولگرایی(عناصر نفوذی سیاسی و خودسر)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "جریان انحراف",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "نمایندگان مجلس شورای اسلامی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "شورای نگهبان",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "آموزش و پرورش",
      "priority": "12",
      "local_requirements": "6"
    },
    {
      "objective": "آموزش عالی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "فرهنگ عمومی وسبک زندگی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "هنر و ادبیات",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "صدا وسیما",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "رسانه های مجازی و مکتوب",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "هیئات مذهبی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "نهادهای فرهنگی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "نظام ارزی",
      "priority": "10",
      "local_requirements": "5"
    },
    {
      "objective": "سیاست گذاری های اقتصادی (اصل44، مناطق آزاد ویژه اقتصادی، بازار سرمایه و بورس، برنامه وبودجه، اموال تملیکی، مالیات)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "صنایع",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "کشاورزی و کالاهای اساسی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "منابع طبیعی(زمین خواری، تغییر کاربری و ...)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "احتکار",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "نارضایتی ها و اعتراضات اجتماعی",
      "priority": "38",
      "local_requirements": "19"
    },
    {
      "objective": "آسیب های اجتماعی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "خدمات رسانی اجتماعی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "شهرداری و شورای شهر",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "سمن ها",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "زنان(فمنیست) و خانواده",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "سازمان های دولتی اجتماعی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "ورزش",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "بهداشت و سلامت",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "جریانات هویت طلب و قومگرا",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "مواد مخدر",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "گروه ها و جریان های تروریستی راست",
      "priority": "10",
      "local_requirements": "5"
    },
    {
      "objective": "گروه ها و جریان های تروریستی چپ",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "گروهک منافقین و جریان های مرتبط",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "گروه ها جریانهای سلفی و تکفیری",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "بیوتروریسم و تروریسم نوین",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "حفاظت و ضد خرابکاری(قاچاق سلاح ومهمات، جرائم سازمان یافته، اماکن و ..)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "اتباع بیگانه و ضد جاسوسی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "دراویش",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "عرفان های نوظهور ؛ مسیحیت تبشیری",
      "priority": "2",
      "local_requirements": "جریان یمانی در اردهال و حومه"
    },
    {
      "objective": "بهائیت",
      "priority": "1",
      "local_requirements": "فتح آباد - وادقان"
    },
    {
      "objective": "اهل سنت",
      "priority": "2",
      "local_requirements": ""
    },
    {
      "objective": "یهود",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "جلسات شاخص یا مسئله دار",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "افراد شاخص یا مسئله دار",
      "priority": "2",
      "local_requirements": "رمضانی (علوی)"
    },
    {
      "objective": "کارگزاران عالی و مسئولین عالی حوزوی",
      "priority": "1",
      "local_requirements": "امام جمعه نیاسر و مشهد اردهال"
    }
  ],
  "سیاسی": [
    {
      "objective": "جریان فتنه و اصلاحات احزاب وابسته به فتنه و اصلاحات",
      "priority": "2",
      "local_requirements": "رصد ، جمع آوری و ارسال گزارشات مربوط به تحرکات افراد شاخص جریان اصلاحات (شیخ داود رمضانی علوی ، خاندان مصلحی و حسن زاده در وادقان ، و .... رصد جلسات احتمالی جریان اصلاحات وفتنه با عنایت به برگزاری انتخابات شورای اسلامی شهر و روستا و ریاست جمهوری در سال 1404"
    },
    {
      "objective": "حلقه انحراف",
      "priority": "2",
      "local_requirements": ""
    },
    {
      "objective": "جریان اصولگرایی و نفوذی های سیاسی و عناصر خود سر",
      "priority": "2",
      "local_requirements": "رصد ، جمع آوری و ارسال گزارشات مربوط بهتحرکات جریان و افراد شاخص آن ."
    },
    {
      "objective": "برانداز غیر مسلح",
      "priority": "3",
      "local_requirements": ""
    },
    {
      "objective": "فرمانداری ، بخشداری ها و کادرهای سیاسی مسئله دار تصمیم ساز و اثرگذار و دادگستری",
      "priority": "1",
      "local_requirements": "رصد ، جمع آوری و ارسال گزارشات مربوط به بخشدار نیاسر ( رصد دیدارها ، برگزاری جلسات در محل بخشداری و مکان های دیگر ، طرح های در دست بررسی و اقدام در حوزه های مختلف عمرانی و ....) و دهیاران روستاها و کارکنان مجموعه مذکور -ارسال اخبار پیرامون عملکرد کارمندان فرمانداری ، بخشداری ها ، کارکنان و کارمندان دادسرا ، دادگاههای حقوقی ، کیفری و خانواده در کاشان"
    },
    {
      "objective": "نماینده مجلس ، شورای نگهبان",
      "priority": "1",
      "local_requirements": "رصد ، جمع آوری و ارسال گزارشات مربوط به فعالیت های نماینده منتخب دوره دوازدهم مجلس شورای اسلامی در محدوده ."
    }
  ],
  "ضد جاسوسی": [
    {
      "objective": "افزایش اشراف اطلاعاتی و جلوگیری از نفوذ شبکه های جاسوسی و خرابکاری رژیم صهیونیستی و اتباع بیگانه در داخل کشور",
      "priority": "1",
      "local_requirements": "رصد حضور و تردد عناصر مشکوک در حوزه اهداف مورد نظر رژیم صهیونیستی(افراد،اماکن) در بین اراذل اوباش ،معسرین،بازاراملاک و شهرک های صنعتی در راستای مقابله با اقدامات رژیم صهیونیستی/ رصد جامعه یهودیان و بهائیت و تشکل ها و عناصر مرتبط / رصد مرتبطین و حامیان رژیم صهیونیستی در فضای مجازی / رصد شواهد و قرائن مرتبط با سرویس اطلاعاتی رژیم صهیونیستی / رصد مدرسین و متعلمین زبان عبری"
    },
    {
      "objective": "جمع آوری اط سرویس های کشورهای اروپایی،آمریکا و.... / اتباع بیگانه و مهاجرین",
      "priority": "1",
      "local_requirements": "رصد ایرانیان دو تابعیتی\nرصد موسسات،شرکت ها و سازمان های بین المللی و سازمان های مردم نهاد مرتبط با اتباع خارجی\nرصد اتباع بیگانه در پوشش گردشگری و کوچسرفینگ\nرصد اماکن مورد تردد اتباع بیگانه\nرصد ایرانیان متردد به خارج از کشور\nرصد ترددات دیپلمات های سفار های خارجی و کارکنان دفاتر سازمان ملل به استان ها\nرصد و اشرافیت بر مراکز آموزشی،فرهنگی،علمی،اقتصادی و اجتماعی مرتبط با اتباع بیگانه\nرصد و اشرافیت بر اتباع متردد و مقیم در اطراف مناطق مراکز مهم،حساس و حیاتی(لشکری و کشوری)\nرصد کارکنان جداشده، اخراج از نهادهای دولتی،حاکمیتی،مهم،حساس و حیاتی و تغییر هویت داده\nرصد موسسات اعزام دانشجو،مهاجرت و کاریابی خارجی\nرصد و اشرافیت بر هتل ها،مراکز بومگردی و گردشکری مورد تردد اتباع بیگانه\nرصد اتباع افغانی دارای سابقه نظامی و امنیتی\nرصد و شناسایی اتباع خارجی محرک یا شرکت کننده در آشوب های خیابانی و اغتشاشات\nرصد رصد و شناسایی اتباع افغانی که اقدام به مطالبه گری حقوق شهروندی می نمایند\nشناسایی شبکه قاچاق اتباع در کشور (شوتی ها، خوابگاه داران، جاعلان اسناد هویتی برای اتباع و قاچاق بران و...)"
    }
  ],
  "علمی فناوری": [
    {
      "objective": "استانداری و فرمانداری ها",
      "priority": "-",
      "local_requirements": "سهمیه حضرت روح‌الله (ره): 5"
    },
    {
      "objective": "کادرهای سیاسی(افراد و حلقه های تاثیرگذار وتصمیم ساز مساله دار)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "دادگستری ها",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "فتنه و اصلاحات و اعتدال",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "جریان اصولگرایی(عناصر نفوذی سیاسی و خودسر)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "جریان انحراف",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "نمایندگان مجلس شورای اسلامی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "شورای نگهبان",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "آموزش و پرورش",
      "priority": "-",
      "local_requirements": "سهمیه حضرت روح‌الله (ره): 6"
    },
    {
      "objective": "آموزش عالی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "فرهنگ عمومی وسبک زندگی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "هنر و ادبیات",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "صدا وسیما",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "رسانه های مجازی و مکتوب",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "هیئات مذهبی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "نهادهای فرهنگی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "نظام ارزی",
      "priority": "-",
      "local_requirements": "سهمیه حضرت روح‌الله (ره): 5"
    },
    {
      "objective": "سیاست گذاری های اقتصادی (اصل44، مناطق آزاد ویژه اقتصادی، بازار سرمایه و بورس، برنامه وبودجه، اموال تملیکی، مالیات)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "صنایع",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "کشاورزی و کالاهای اساسی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "منابع طبیعی(زمین خواری، تغییر کاربری و ...)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "احتکار",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "نارضایتی ها و اعتراضات اجتماعی",
      "priority": "-",
      "local_requirements": "سهمیه حضرت روح‌الله (ره): 19"
    },
    {
      "objective": "آسیب های اجتماعی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "خدمات رسانی اجتماعی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "شهرداری و شورای شهر",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "سمن ها",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "زنان(فمنیست) و خانواده",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "سازمان های دولتی اجتماعی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "ورزش",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "بهداشت و سلامت",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "جریانات هویت طلب و قومگرا",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "مواد مخدر",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "گروه ها و جریان های تروریستی راست",
      "priority": "-",
      "local_requirements": "سهمیه حضرت روح‌الله (ره): 5"
    },
    {
      "objective": "گروه ها و جریان های تروریستی چپ",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "گروهک منافقین و جریان های مرتبط",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "گروه ها جریانهای سلفی و تکفیری",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "بیوتروریسم و تروریسم نوین",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "حفاظت و ضد خرابکاری(قاچاق سلاح ومهمات، جرائم سازمان یافته، اماکن و ..)",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "اتباع بیگانه و ضد جاسوسی",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "افزایش اشراف اطلاعاتی و جلوگیری از نفوذ شبکه های جاسوسی و خرابکاری رژیم صهیونیستی و اتباع بیگانه در داخل کشور",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "جمع آوری اط سرویس های کشورهای اروپایی،آمریکا و.... / اتباع بیگانه و مهاجرین",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "مــد200",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "سایت هسته ای",
      "priority": "1",
      "local_requirements": "رصد و اشراف بر کارکنان سایت هسته ای / رصد و اشراف بر کارکنان سایت هسته ای و خانواده آنان / رصد واشراف بر پیمانکاران و افراد طرف قرارداد با مجموعه های مستقر در سایت هسته ای / رصد و اشراف بر اماکن مربوط به سایت هسته ای و تهدیدات متصور علیه آن"
    },
    {
      "objective": "استارت آپ ها و شرکت های دانش بنیان",
      "priority": "2",
      "local_requirements": "رصد و اشراف بر شرکت های دانش بنیان، استارتاپ ها و مدیران آن ها / جمع آوری اخبار در حوزه ارتباط شرکت های دانش بنیان، نوآور و مدیران آن ها با جریانات خارجی، ضدنظام و یا برانداز / هرگونه تخلف از سوی شرکت های دانش بنیان و یا علیه آن ها / رصد هرگونه فعالیت و یا جریان ناامیدسازی در بین نخبگان در راستای افزایش روند مهاجرت آنان در فضای حقیقی و مجازی"
    }
  ],
  "فرهنگی": [
    {
      "objective": "آموزش عالی",
      "priority": "1",
      "local_requirements": "رصد دانشجویان اساتید ،هیئت علمی و نخبگان در محدوده استحفاظی"
    },
    {
      "objective": "آموزش و پرورش",
      "priority": "1",
      "local_requirements": "رصد دانش آموزان ،کارمندان ،معلمان،مدیران مدارس در محدوده حوزه"
    },
    {
      "objective": "سبک زندگی",
      "priority": "2",
      "local_requirements": "کافه ها، آرایشگاه های مردانه، هیئات مذهبی مسئله دار در محدوده حوزه"
    },
    {
      "objective": "رسانه و مطبوعات",
      "priority": "1",
      "local_requirements": "رصد صفحات و شناسایی ادمین های صفحات مجازی در محدوده استحفاظی حوزه/ شهروند خبرنگار، واینرها، بلاگرها، سلبریتی ها در فضای مجازی"
    },
    {
      "objective": "هنر و ادبیات",
      "priority": "-",
      "local_requirements": ""
    },
    {
      "objective": "صداو سیما",
      "priority": "-",
      "local_requirements": ""
    }
  ]
}

COMMON_FIELDS = [
    ("کد_اختصاصی_بخش", "کد اختصاصی بخش", "entry", []),
    ("کد_ارجاع_یا_پیوند", "کد ارجاع / پیوند", "entry", []),
    ("نام", "نام", "entry", []),
    ("نام_خانوادگی", "نام خانوادگی", "entry", []),
    ("لقب_یا_نام_مستعار", "لقب / نام مستعار", "entry", []),
    ("نام_پدر", "نام پدر", "entry", []),
    ("نام_مادر", "نام مادر", "entry", []),
    ("کد_ملی", "کد ملی (اختیاری)", "entry", []),
    ("شماره_تماس", "شماره تماس اصلی", "entry", []),
    ("شماره_تماس_دوم", "شماره تماس دوم / خط کاری", "entry", []),
    ("کد_پستی", "کد پستی محل سکونت / فعالیت", "entry", []),
    ("نشانه_ظاهری_و_تشخیصی", "نشانه‌های ظاهری و تشخیصی", "entry", []),
    ("استان", "استان", "combo", PROVINCES_LIST),
    ("شهرستان", "شهرستان", "combo", COUNTIES_LIST),
    ("بخش_یا_شهر_یا_روستا", "بخش / شهر / روستا", "combo", VILLAGES_LIST),
    ("وضعیت_راستی_آزمایی", "وضعیت راستی‌آزمایی", "combo", VERIFY_LIST),
    ("تاریخ_بازبینی_مجدد", "زمان بازبینی مجدد / اعتبار", "entry", []),
    ("سطح_اولویت_و_خطر", "سطح اولویت / خطر", "combo", PRIORITY_LIST),
    ("منبع_اطلاعات_و_تاریخ_گزارش", "منبع و تاریخ گزارش", "entry", []),
    ("محل_زندگی_و_آدرس", "محل زندگی و آدرس", "text", []),
    ("حوزه_موضوعی_هدف", "حوزه موضوعی هدف (۱۴۰۴)", "combo", OBJECTIVE_DOMAINS_LIST),
    ("هدف_اطلاعاتی_مرتبط", "هدف اطلاعاتی مرتبط", "entry", []),
    ("اولویت_هدف_اطلاعاتی", "اولویت هدف اطلاعاتی", "combo", ["۱ (بسیار بالا)", "۲ (بالا)", "۳ (متوسط)"]),
    ("توضیحات_تکمیلی", "توضیحات تکمیلی", "text", [])
]

VEHICLE_FIELDS = [
    "نوع_وسیله_نقلیه",
    "نوع_و_مدل_خودرو", "رنگ_خودرو", "سال_ساخت_خودرو",
    "پلاک_خودرو_دو_رقم", "پلاک_خودرو_حرف", "پلاک_خودرو_سه_رقم", "پلاک_خودرو_ایران_کد",
    "نوع_و_مدل_خودرو_دوم", "رنگ_خودرو_دوم", "سال_ساخت_خودرو_دوم",
    "پلاک_خودرو_دوم_دو_رقم", "پلاک_خودرو_دوم_حرف", "پلاک_خودرو_دوم_سه_رقم", "پلاک_خودرو_دوم_ایران_کد",
    "نوع_و_سبک_موتور", "رنگ_موتور", "سال_یا_مدل_موتور",
    "پلاک_موتور_بالا", "پلاک_موتور_پایین",
    "نوع_و_سبک_موتور_دوم", "رنگ_موتور_دوم", "سال_یا_مدل_موتور_دوم",
    "پلاک_موتور_دوم_بالا", "پلاک_موتور_دوم_پایین"
]

ASSOCIATE_FIELDS = [
    "افراد_همراه_و_مرتبط",
    "شبکه_مرتبطین_و_مجموعه",
    "افراد_مرتبط_در_رفت_و_آمد",
    "کارمند_شاغل_در_مرکز",
    "شاگرد_یا_همکار_مغازه",
    "مالک_وسیله_نقلیه",
    "راننده_یا_متصرف_فعلی"
]

EVENT_TYPES_LIST = [
    "تماس تلفنی / پیامکی",
    "رصد میدانی و تردد",
    "جلسه / دیدار حضوری",
    "تراکنش / جابه‌جایی مالی یا ملکی",
    "فعالیت فضای مجازی",
    "گزارش مردمی / همکار",
    "تغییر پلاک / وسیله نقلیه",
    "سایر رویدادها"
]


def setup_treeview_sorting(tree, numeric_cols=None):
    numeric_cols = set(numeric_cols or [])
    sort_state = {}

    def _sort_key(val):
        s = to_en_digits(str(val or "")).strip()
        if not s or s == "-":
            return (1, "")
        num_clean = re.sub(r"[,،\s٪%]", "", s)
        if re.fullmatch(r"-?\d+(?:\.\d+)?", num_clean):
            return (0, float(num_clean))
        return (0, normalize_fa(s))

    def _on_heading_click(col):
        rev = sort_state.get(col, False)
        items = [(tree.set(k, col), k) for k in tree.get_children("")]
        items.sort(key=lambda t: _sort_key(t[0]), reverse=rev)
        for idx, (_, k) in enumerate(items):
            tree.move(k, "", idx)
        sort_state[col] = not rev

    for c in tree["columns"]:
        tree.heading(c, command=lambda col=c: _on_heading_click(col))


def score_match_reasons(reasons):
    score = 0
    for r in reasons:
        rn = normalize_fa(r)
        if "کد ملی" in rn:
            score += 5
        elif "شماره تماس" in rn:
            score += 4
        elif "پلاک" in rn:
            score += 4
        elif "کد پیوند" in rn:
            score += 3
        elif "کد پستی" in rn:
            score += 3
        elif "همراه" in rn or "لیست همراهان" in rn:
            score += 2
        elif "نام و نام خانوادگی" in rn:
            score += 2
        else:
            score += 1
    if score >= 5:
        level = "بسیار بالا"
    elif score >= 3:
        level = "متوسط تا بالا"
    else:
        level = "احتمالی"
    return score, level


def compute_behavioral_risk_profile(rd, cross_matches_count=0, events_count=0):
    score = 0
    tags = []

    prio = normalize_fa(rd.get("سطح_اولویت_و_خطر") or "")
    if "بسیار بالا" in prio:
        score += 35
        tags.append("اولویت فوری")
    elif "بالا" in prio:
        score += 24
        tags.append("اولویت بالا")
    elif "متوسط" in prio:
        score += 12

    ver = normalize_fa(rd.get("وضعیت_راستی_آزمایی") or "")
    if "تاییدشده" in ver:
        score += 10
        tags.append("تایید میدانی")
    elif "نیاز به راستی" in ver:
        tags.append("نیازمند راستی‌آزمایی")

    w_lic = normalize_fa(rd.get("وضعیت_مجوز") or "")
    if "غیرمجاز" in w_lic:
        score += 25
        tags.append("سلاح غیرمجاز")
    w_stat = normalize_fa(rd.get("وضعیت_فعلی_سلاح") or "")
    if "همراه فرد" in w_stat:
        score += 12
        tags.append("حمل سلاح")

    cur_st = normalize_fa(rd.get("وضعیت_فعلی") or "")
    if any(k in cur_st for k in ("تحت پیگرد", "متواری")):
        score += 22
        tags.append(cur_st)
    elif "تحت رصد" in cur_st:
        score += 10
        tags.append("تحت رصد")

    plate_st = normalize_fa(rd.get("وضعیت_پلاک_و_تردد") or "")
    if any(k in plate_st for k in ("مخدوش", "شبانه", "مشکوک")):
        score += 18
        tags.append("تردد/پلاک حساس")

    if cross_matches_count >= 3:
        score += 18
        tags.append(f"گره شبکه‌ای ({to_fa_digits(cross_matches_count)} پیوند)")
    elif cross_matches_count >= 1:
        score += 9
        tags.append(f"دارای پیوند ({to_fa_digits(cross_matches_count)})")

    if events_count >= 3:
        score += 12
        tags.append(f"پرتردد/پرتعامل ({to_fa_digits(events_count)} رویداد)")
    elif events_count >= 1:
        score += 5

    score = min(100, score)
    if score >= 65:
        level = "بحرانی / کانون توجه"
    elif score >= 40:
        level = "بالا / نیازمند پایش مستمر"
    elif score >= 20:
        level = "متوسط"
    else:
        level = "عادی / پایه"
    return score, level, tags


def get_field_suggestions(field_name, limit=40):
    if not field_name:
        return []
    seen = set()
    ordered = []
    conn = None
    try:
        conn = get_conn()
        cur = conn.cursor()
        for sec in SECTIONS:
            tbl = sec["table"]
            cur.execute(f'PRAGMA table_info("{tbl}")')
            cols = {r[1] for r in cur.fetchall()}
            if field_name not in cols:
                continue
            cur.execute(
                f'SELECT "{field_name}", COUNT(*) AS cnt FROM "{tbl}" '
                f'WHERE "{field_name}" IS NOT NULL AND TRIM("{field_name}") != "" '
                f'GROUP BY "{field_name}" ORDER BY cnt DESC LIMIT ?',
                (limit,)
            )
            for val, _ in cur.fetchall():
                v_clean = to_fa_digits(str(val).strip())
                if v_clean and v_clean not in seen:
                    seen.add(v_clean)
                    ordered.append(v_clean)
    except Exception:
        pass
    finally:
        if conn is not None:
            conn.close()
    return ordered[:limit]


PERSIAN_SHORTCUT_CHAR_MAP = {
    "س": "s",
    "ن": "n",
    "ف": "f",
    "ي": "e",
    "ی": "e",
    "گ": "g",
    "و": "u",
    "د": "d",
}


def resolve_shortcut_action(event):
    keysym = (getattr(event, "keysym", "") or "").lower()
    char = (getattr(event, "char", "") or "").lower()
    ctrl_code_map = {
        "\x13": "s",
        "\x0e": "n",
        "\x06": "f",
        "\x05": "e",
        "\x07": "g",
        "\x15": "u",
        "\x04": "d",
    }
    key = None
    if char in ctrl_code_map:
        key = ctrl_code_map[char]
    elif char in PERSIAN_SHORTCUT_CHAR_MAP:
        key = PERSIAN_SHORTCUT_CHAR_MAP[char]
    elif keysym in PERSIAN_SHORTCUT_CHAR_MAP:
        key = PERSIAN_SHORTCUT_CHAR_MAP[keysym]
    elif char in ("s", "n", "f", "e", "g", "u", "d", "o"):
        key = char
    elif keysym in ("s", "n", "f", "e", "g", "u", "d", "o"):
        key = keysym
    return key


FORBIDDEN_NATIONAL_IDS = {f"{d}" * 10 for d in range(10)}


def validate_iranian_national_id(nid_str):
    digits = to_en_digits(nid_str or "").strip()
    if not digits:
        return True, ""
    if not digits.isdigit() or len(digits) != 10:
        return False, "کد ملی واردشده ۱۰ رقم نیست."
    if digits in FORBIDDEN_NATIONAL_IDS or len(set(digits)) == 1:
        return False, "کد ملی با ارقام تکراری یا ممنوعه معتبر نیست."
    check = int(digits[9])
    total = sum(int(digits[i]) * (10 - i) for i in range(9))
    rem = total % 11
    expected = rem if rem < 2 else (11 - rem)
    if check != expected:
        return False, "رقم کنترلی کد ملی با الگوریتم استاندارد ایران مطابقت ندارد."
    return True, ""


JALALI_MONTH_NAMES = [
    "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
    "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند"
]
JALALI_WEEKDAYS_SHORT = ["ش", "ی", "د", "س", "چ", "پ", "ج"]


def gregorian_to_jalali_tuple(gy, gm, gd):
    if HAS_JDATETIME:
        jd = jdatetime.date.fromgregorian(year=gy, month=gm, day=gd)
        return (jd.year, jd.month, jd.day)
    g_d_m = [0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334]
    gy2 = gy + 1 if gm > 2 else gy
    days = 355666 + (365 * gy) + ((gy2 + 3) // 4) - ((gy2 + 99) // 100) + ((gy2 + 399) // 400) + gd + g_d_m[gm - 1]
    jy = -1595 + (33 * (days // 12053))
    days %= 12053
    jy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        jy += (days - 1) // 365
        days = (days - 1) % 365
    if days < 186:
        jm = 1 + (days // 31)
        jd = 1 + (days % 31)
    else:
        jm = 7 + ((days - 186) // 30)
        jd = 1 + ((days - 186) % 30)
    return (jy, jm, jd)


def jalali_to_gregorian_date(jy, jm, jd):
    if HAS_JDATETIME:
        return jdatetime.date(jy, jm, jd).togregorian()
    jy += 1595
    days = -355668 + (365 * jy) + ((jy // 33) * 8) + (((jy % 33) + 3) // 4) + jd + (
        (jm - 1) * 31 if jm < 7 else ((jm - 7) * 30) + 186
    )
    gy = 400 * (days // 146097)
    days %= 146097
    if days > 36524:
        days -= 1
        gy += 100 * (days // 36524)
        days %= 36524
        if days >= 365:
            days += 1
    gy += 4 * (days // 1461)
    days %= 1461
    if days > 365:
        gy += (days - 1) // 365
        days = (days - 1) % 365
    gd = days + 1
    sal_a = [
        0, 31, 29 if ((gy % 4 == 0 and gy % 100 != 0) or (gy % 400 == 0)) else 28,
        31, 30, 31, 30, 31, 31, 30, 31, 30, 31
    ]
    gm = 0
    while gm < 13 and gd > sal_a[gm]:
        gd -= sal_a[gm]
        gm += 1
    return datetime.date(gy, gm, gd)


def get_today_jalali_str(with_time=False):
    now = datetime.datetime.now()
    jy, jm, jd = gregorian_to_jalali_tuple(now.year, now.month, now.day)
    base = f"{jy:04d}/{jm:02d}/{jd:02d}"
    if with_time:
        base += f" - {now.strftime('%H:%M')}"
    return to_fa_digits(base)


def get_today_jalali_full_label():
    now = datetime.datetime.now()
    jy, jm, jd = gregorian_to_jalali_tuple(now.year, now.month, now.day)
    wd_names = ["دوشنبه", "سه‌شنبه", "چهارشنبه", "پنج‌شنبه", "جمعه", "شنبه", "یکشنبه"]
    wd = wd_names[now.weekday()]
    m_name = JALALI_MONTH_NAMES[jm - 1]
    return to_fa_digits(f"{wd} {jd} {m_name} {jy}")


def is_jalali_leap(jy):
    if HAS_JDATETIME:
        return jdatetime.date(jy, 1, 1).isleap()
    return (((((jy - 474) % 2820) + 474 + 38) * 682) % 2816) < 682


def jalali_month_days(jy, jm):
    if jm <= 6:
        return 31
    if jm <= 11:
        return 30
    return 30 if is_jalali_leap(jy) else 29


def open_jalali_calendar_dialog(parent, target_var, mode="date", title="انتخاب تاریخ خورشیدی"):
    today = datetime.date.today()
    ty, tm, td = gregorian_to_jalali_tuple(today.year, today.month, today.day)
    cur_y, cur_m, sel_d = ty, tm, td

    existing = to_en_digits(target_var.get() or "")
    m_exist = re.search(r"(1[34]\d{2})[-/](\d{1,2})[-/](\d{1,2})", existing)
    if m_exist:
        cur_y, cur_m, sel_d = int(m_exist.group(1)), int(m_exist.group(2)), int(m_exist.group(3))

    win = tk.Toplevel(parent)
    win.title(fa_str(f"{title} - {SYSTEM_BRAND_NAME}"))
    win.geometry("390x430")
    win.resizable(False, False)
    win.configure(bg=BG_PANEL)
    win.transient(parent)
    win.grab_set()

    state = {"y": cur_y, "m": cur_m, "d": sel_d}

    hdr = tk.Frame(win, bg=BG_CARD, pady=10, padx=10, highlightthickness=1, highlightbackground=ACCENT_GOLD)
    hdr.pack(fill="x", padx=10, pady=(10, 6))

    lbl_ym = tk.Label(hdr, text="", bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 12, "bold"))
    lbl_ym.pack(side="top", pady=(0, 6))

    nav_row = tk.Frame(hdr, bg=BG_CARD)
    nav_row.pack(fill="x")

    grid_frame = tk.Frame(win, bg=BG_PANEL, padx=10, pady=6)
    grid_frame.pack(fill="both", expand=True)

    def _select_day(day_num):
        state["d"] = day_num
        formatted = f"{state['y']:04d}/{state['m']:02d}/{day_num:02d}"
        if mode == "source_with_date":
            prev = (target_var.get() or "").strip()
            cleaned = re.sub(r"\s*[-–|]?\s*[۰-۹0-9]{4}/[۰-۹0-9]{1,2}/[۰-۹0-9]{1,2}\s*$", "", prev).strip()
            final_val = f"{cleaned} - {to_fa_digits(formatted)}" if cleaned else to_fa_digits(formatted)
            target_var.set(final_val)
        else:
            target_var.set(to_fa_digits(formatted))
        win.destroy()

    def _render_month():
        for w in grid_frame.winfo_children():
            w.destroy()
        y, m = state["y"], state["m"]
        lbl_ym.configure(text=fa_str(f"{JALALI_MONTH_NAMES[m - 1]}  {y}"))

        for idx, wd_name in enumerate(JALALI_WEEKDAYS_SHORT):
            col_i = 6 - idx
            fg_c = "#f87171" if wd_name == "ج" else ACCENT_CREAM
            tk.Label(
                grid_frame, text=wd_name, bg=BG_CARD, fg=fg_c,
                font=(FONT_FAMILY, 10, "bold"), width=4, pady=5
            ).grid(row=0, column=col_i, padx=2, pady=3, sticky="nsew")

        first_g = jalali_to_gregorian_date(y, m, 1)
        start_col_offset = (first_g.weekday() + 2) % 7
        total_days = jalali_month_days(y, m)

        row_i = 1
        col_offset = start_col_offset
        for d_num in range(1, total_days + 1):
            is_today = (y == ty and m == tm and d_num == td)
            is_selected = (d_num == state["d"])
            is_friday = (col_offset == 6)

            bg_c = ACCENT_GOLD if is_selected else (BTN_TEAL if is_today else BG_CARD)
            fg_c = "#090D16" if is_selected else ("#fca5a5" if is_friday else FG_TEXT)

            b = make_btn(
                grid_frame, text=to_fa_digits(d_num), bg=bg_c, fg=fg_c,
                font=(FONT_FAMILY, 10, "bold"), padx=6, pady=4, radius=8,
                command=lambda dn=d_num: _select_day(dn)
            )
            b.grid(row=row_i, column=6 - col_offset, padx=2, pady=2, sticky="nsew")

            col_offset += 1
            if col_offset >= 7:
                col_offset = 0
                row_i += 1

        for c in range(7):
            grid_frame.columnconfigure(c, weight=1)

    def _step_month(delta):
        m = state["m"] + delta
        y = state["y"]
        if m > 12:
            m = 1
            y += 1
        elif m < 1:
            m = 12
            y -= 1
        state["y"], state["m"] = y, m
        _render_month()

    def _step_year(delta):
        state["y"] += delta
        _render_month()

    make_btn(nav_row, text=fa_str("► سال قبل"), bg=BG_INPUT, fg=FG_MUTED, font=(FONT_FAMILY, 8, "bold"), padx=7, pady=3, radius=8, command=lambda: _step_year(-1)).pack(side="right", padx=2)
    make_btn(nav_row, text=fa_str("► ماه قبل"), bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 8, "bold"), padx=8, pady=3, radius=8, command=lambda: _step_month(-1)).pack(side="right", padx=2)
    make_btn(nav_row, text=fa_str("امروز"), bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 8, "bold"), padx=10, pady=3, radius=8, command=lambda: (state.update({"y": ty, "m": tm, "d": td}), _select_day(td))).pack(side="right", padx=4)
    make_btn(nav_row, text=fa_str("ماه بعد ◄"), bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 8, "bold"), padx=8, pady=3, radius=8, command=lambda: _step_month(1)).pack(side="left", padx=2)
    make_btn(nav_row, text=fa_str("سال بعد ◄"), bg=BG_INPUT, fg=FG_MUTED, font=(FONT_FAMILY, 8, "bold"), padx=7, pady=3, radius=8, command=lambda: _step_year(1)).pack(side="left", padx=2)

    footer_f = tk.Frame(win, bg=BG_PANEL, pady=8, padx=10)
    footer_f.pack(fill="x", side="bottom")
    make_btn(footer_f, text=fa_str("بستن تقویم"), bg=BTN_GRAY, fg="white", font=(FONT_FAMILY, 9, "bold"), padx=14, pady=4, radius=8, command=win.destroy).pack(side="left")
    tk.Label(footer_f, text=fa_str(f"امروز: {get_today_jalali_str()}"), bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 9, "bold")).pack(side="right")

    _render_month()


def parse_review_date_status(date_str):
    raw = to_en_digits(date_str or "").strip()
    if not raw:
        return None
    m = re.search(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", raw)
    if not m:
        return None
    y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if not (1 <= mo <= 12 and 1 <= d <= 31):
        return None

    today = datetime.date.today()
    cur_jalali_tuple = gregorian_to_jalali_tuple(today.year, today.month, today.day)

    if 1900 <= y <= 2100:
        try:
            _ = datetime.date(y, mo, d)
            target_tuple = gregorian_to_jalali_tuple(y, mo, d)
        except ValueError:
            return None
    elif 1300 <= y <= 1499:
        target_tuple = (y, mo, d)
    else:
        return None

    if target_tuple < cur_jalali_tuple:
        return "overdue"
    elif target_tuple == cur_jalali_tuple:
        return "due_today"
    return "upcoming"


def matches_multi_query(haystack_norm, query_norm):
    q = (query_norm or "").strip().lower()
    if not q:
        return True
    terms = [t for t in re.split(r"\s+", q) if t]
    if not terms:
        return True
    h = (haystack_norm or "").lower()
    if all(term in h for term in terms):
        return True
    if HAS_RAPIDFUZZ and len(q) >= 4:
        return fuzz.partial_ratio(q, h) >= 88
    return False


def extract_associates_set(text):
    if not text:
        return set()
    norm = normalize_fa(text)
    norm_clean = re.sub(r"\([^)]*\)", " ", norm)
    parts = re.split(r"[,،;\n\r/|\-]+|\bو\b", norm_clean)
    result = set()
    for p in parts:
        p_clean = re.sub(r"\s+", " ", p).strip()
        if len(p_clean) >= 3:
            result.add(p_clean)
    return result


def get_person_tokens(name, family):
    n = re.sub(r"\([^)]*\)", "", normalize_fa(name)).strip()
    f = re.sub(r"\([^)]*\)", "", normalize_fa(family)).strip()
    tokens = set()
    full = f"{n} {f}".strip()
    if len(full) >= 4:
        tokens.add(full)
    if len(f) >= 4:
        tokens.add(f)
    return tokens


def format_single_car_plate(d, suffix=""):
    p2 = to_fa_digits(str(d.get(f"پلاک_خودرو{suffix}_دو_رقم") or "").strip())
    pl = str(d.get(f"پلاک_خودرو{suffix}_حرف") or "").strip()
    p3 = to_fa_digits(str(d.get(f"پلاک_خودرو{suffix}_سه_رقم") or "").strip())
    pi = to_fa_digits(str(d.get(f"پلاک_خودرو{suffix}_ایران_کد") or "").strip())
    if not any([p2, pl, p3, pi]):
        return ""
    return f"ایران {pi} | {p3} | {pl} | {p2}".strip()


def format_car_plate(d):
    p1 = format_single_car_plate(d, "")
    p2 = format_single_car_plate(d, "_دوم")
    return "  ||  ".join([x for x in (p1, p2) if x])


def format_single_moto_plate(d, suffix=""):
    pt = to_fa_digits(str(d.get(f"پلاک_موتور{suffix}_بالا") or "").strip())
    pb = to_fa_digits(str(d.get(f"پلاک_موتور{suffix}_پایین") or "").strip())
    if not any([pt, pb]):
        return ""
    return f"{pt} / {pb}".strip(" /")


def format_moto_plate(d):
    m1 = format_single_moto_plate(d, "")
    m2 = format_single_moto_plate(d, "_دوم")
    return "  ||  ".join([x for x in (m1, m2) if x])


def bind_plate_autofocus(entry_widget, var, max_len, next_widget=None, prev_widget=None, digits_only=True):
    def _on_key_release(event=None):
        keysym = getattr(event, "keysym", "") if event else ""
        if keysym in ("Tab", "Shift_L", "Shift_R", "Left", "Right", "Up", "Down", "Delete"):
            return
        if keysym == "BackSpace":
            if not (var.get() or "") and prev_widget is not None:
                try:
                    prev_widget.focus_set()
                    if hasattr(prev_widget, "icursor"):
                        prev_widget.icursor("end")
                except Exception:
                    pass
            return

        raw = var.get() or ""
        if digits_only:
            en = re.sub(r"[^0-9]", "", to_en_digits(raw))
            cleaned = to_fa_digits(en[:max_len])
        else:
            cleaned = raw.strip()[:max_len]

        if cleaned != raw:
            var.set(cleaned)

        if len(cleaned) >= max_len and next_widget is not None:
            def _jump():
                try:
                    next_widget.focus_set()
                    if hasattr(next_widget, "selection_range"):
                        next_widget.selection_range(0, "end")
                except Exception:
                    pass
            entry_widget.after(10, _jump)

    entry_widget.bind("<KeyRelease>", _on_key_release, add="+")


def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=15.0)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA busy_timeout = 10000;")
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
    except Exception as e:
        logging.error("SQLite PRAGMA warning: %s", e)
    return conn


def checkpoint_db_wal():
    if not os.path.exists(DB_PATH):
        return
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA wal_checkpoint(TRUNCATE);")
        conn.commit()
    except Exception:
        pass
    finally:
        if conn is not None:
            conn.close()


def init_db():
    if not os.path.exists(DB_PATH):
        for old_db in LEGACY_DBS:
            if os.path.exists(old_db):
                try:
                    shutil.copy2(old_db, DB_PATH)
                    break
                except Exception:
                    pass

    conn = get_conn()
    cur = conn.cursor()

    for sec in SECTIONS:
        tbl = sec["table"]
        required_cols = [
            "id", "مسیر_عکس", "تاریخ_ثبت", "آخرین_ویرایش", "تاریخچه_تغییرات"
        ]
        for f_name, _, _, _ in COMMON_FIELDS:
            required_cols.append(f_name)
        for f_name, _, _, _ in sec["extra_fields"]:
            required_cols.append(f_name)
        if sec["has_vehicle"]:
            for vf in VEHICLE_FIELDS:
                required_cols.append(vf)

        cols_def = ["id INTEGER PRIMARY KEY AUTOINCREMENT"] + [f'"{c}" TEXT' for c in required_cols if c != "id"]
        cur.execute(f'CREATE TABLE IF NOT EXISTS "{tbl}" ({", ".join(cols_def)});')

        cur.execute(f'PRAGMA table_info("{tbl}")')
        existing_cols = {r[1] for r in cur.fetchall()}
        for col_name in required_cols:
            if col_name not in existing_cols:
                cur.execute(f'ALTER TABLE "{tbl}" ADD COLUMN "{col_name}" TEXT')

    cur.execute(
        "CREATE TABLE IF NOT EXISTS field_scratchpad ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "عنوان TEXT, "
        "محدوده_یا_روستا TEXT, "
        "بخش_پیشنهادی TEXT, "
        "متن_سرنخ TEXT, "
        "وضعیت TEXT, "
        "تاریخ_ثبت TEXT)"
    )

    cur.execute(
        "CREATE TABLE IF NOT EXISTS entity_events ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "section_key TEXT, "
        "record_id INTEGER, "
        "record_code TEXT, "
        "subject_name TEXT, "
        "event_type TEXT, "
        "event_datetime TEXT, "
        "location TEXT, "
        "counterparty TEXT, "
        "details TEXT, "
        "created_at TEXT)"
    )
    cur.execute('CREATE INDEX IF NOT EXISTS "idx_events_sec_rec" ON "entity_events" ("section_key", "record_id");')
    cur.execute('CREATE INDEX IF NOT EXISTS "idx_events_counterparty" ON "entity_events" ("counterparty");')

    for sec in SECTIONS:
        tbl = sec["table"]
        for idx_col in (
            "کد_اختصاصی_بخش", "کد_ارجاع_یا_پیوند", "کد_ملی",
            "شماره_تماس", "شماره_تماس_دوم", "کد_پستی", "نام", "نام_خانوادگی",
            "بخش_یا_شهر_یا_روستا", "سطح_اولویت_و_خطر"
        ):
            idx_name = f"idx_{tbl}_{idx_col}"
            cur.execute(f'CREATE INDEX IF NOT EXISTS "{idx_name}" ON "{tbl}" ("{idx_col}");')

    cur.execute("PRAGMA integrity_check;")
    _ = cur.fetchone()
    conn.commit()
    conn.close()


def _create_rounded_rect_points(x1, y1, x2, y2, r=10):
    r = max(0, min(r, (x2 - x1) / 2.0, (y2 - y1) / 2.0))
    return [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1, x2, y1 + r,
        x2, y2 - r,
        x2, y2, x2 - r, y2,
        x1 + r, y2,
        x1, y2, x1, y2 - r,
        x1, y1 + r,
        x1, y1
    ]


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text="", bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 9, "bold"),
                 padx=12, pady=5, radius=10, cursor="hand2", command=None, fill_x=False, **kwargs):
        kwargs.pop("relief", None)
        kwargs.pop("bd", None)
        kwargs.pop("highlightthickness", None)
        parent_bg = BG_PANEL
        try:
            parent_bg = parent.cget("bg")
        except Exception:
            pass
        self._bg_color = bg
        self._fg_color = fg
        self._font = font
        self._text = str(text)
        self._padx = padx
        self._pady = pady
        self._radius = radius
        self._command = command
        self._fill_x = fill_x

        tmp_lbl = tk.Label(parent, text=self._text, font=self._font)
        req_w = tmp_lbl.winfo_reqwidth() + self._padx * 2 + 4
        req_h = tmp_lbl.winfo_reqheight() + self._pady * 2 + 2
        tmp_lbl.destroy()

        super().__init__(
            parent, width=max(36, req_w), height=max(24, req_h),
            bg=parent_bg, bd=0, highlightthickness=0, cursor=cursor, **kwargs
        )
        self._draw(self._bg_color)
        self.bind("<Configure>", lambda e: self._draw(self._bg_color))
        self.bind("<Enter>", lambda e: self._draw(self._shade(self._bg_color, 1.12)))
        self.bind("<Leave>", lambda e: self._draw(self._bg_color))
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    @staticmethod
    def _shade(hex_color, factor):
        try:
            h = hex_color.lstrip("#")
            if len(h) != 6:
                return hex_color
            r = min(255, int(int(h[0:2], 16) * factor))
            g = min(255, int(int(h[2:4], 16) * factor))
            b = min(255, int(int(h[4:6], 16) * factor))
            return f"#{r:02x}{g:02x}{b:02x}"
        except Exception:
            return hex_color

    def _draw(self, color):
        self.delete("all")
        w = max(12, self.winfo_width() if self.winfo_width() > 1 else int(self["width"]))
        h = max(12, self.winfo_height() if self.winfo_height() > 1 else int(self["height"]))
        pts = _create_rounded_rect_points(1, 1, w - 1, h - 1, r=self._radius)
        self.create_polygon(pts, smooth=True, fill=color, outline=color)
        self.create_text(w / 2.0, h / 2.0, text=self._text, fill=self._fg_color, font=self._font)

    def _on_press(self, event):
        self._draw(self._shade(self._bg_color, 0.85))

    def _on_release(self, event):
        self._draw(self._shade(self._bg_color, 1.12))
        w = self.winfo_width()
        h = self.winfo_height()
        if 0 <= event.x <= w and 0 <= event.y <= h and callable(self._command):
            self._command()

    def configure(self, cnf=None, **kw):
        merged = {}
        if isinstance(cnf, dict):
            merged.update(cnf)
        merged.update(kw)
        recalc_size = False
        if "text" in merged:
            self._text = str(merged.pop("text"))
            recalc_size = True
        if "bg" in merged:
            self._bg_color = merged.pop("bg")
        if "fg" in merged:
            self._fg_color = merged.pop("fg")
        if "font" in merged:
            self._font = merged.pop("font")
            recalc_size = True
        if "command" in merged:
            self._command = merged.pop("command")
        merged.pop("relief", None)
        merged.pop("bd", None)
        if recalc_size:
            tmp_lbl = tk.Label(self.master, text=self._text, font=self._font)
            req_w = tmp_lbl.winfo_reqwidth() + self._padx * 2 + 4
            req_h = tmp_lbl.winfo_reqheight() + self._pady * 2 + 2
            tmp_lbl.destroy()
            merged.setdefault("width", max(36, req_w))
            merged.setdefault("height", max(24, req_h))
        if merged:
            super().configure(**merged)
        self._draw(self._bg_color)

    config = configure


def make_btn(parent, **kwargs):
    kwargs.setdefault("radius", 10)
    return RoundedButton(parent, **kwargs)


class LoginScreen(tk.Frame):
    """صفحه ورود اولیه: لوگوی سپاه در سمت چپ و فرم یوزر و پسورد در سمت راست"""
    def __init__(self, parent, app_cfg, on_authenticated):
        super().__init__(parent, bg=BG_MAIN)
        self.app_cfg = app_cfg
        self.on_authenticated = on_authenticated
        self._logo_img_ref = None
        self._build()

    def _render_logo_box(self, box_lbl):
        logo_file = resolve_sepah_logo_path(self.app_cfg)
        if logo_file and HAS_PIL:
            try:
                img = Image.open(logo_file)
                img.thumbnail((230, 230))
                self._logo_img_ref = ImageTk.PhotoImage(img)
                box_lbl.configure(image=self._logo_img_ref, text="", width=235, height=235)
                return
            except Exception:
                pass
        if logo_file:
            box_lbl.configure(image="", text=fa_str(f"لوگو بارگذاری شد:\n{os.path.basename(logo_file)}"), width=26, height=11)
            return
        box_lbl.configure(
            image="",
            text=fa_str("جایگاه لوگوی سپاه\n\nفایل لوگو را در پوشه assets\nبا نام sepah_logo.png قرار دهید\nیا از دکمه زیر انتخاب کنید"),
            width=28,
            height=11
        )

    def _choose_logo_file(self, box_lbl):
        p = filedialog.askopenfilename(
            title=fa_str("انتخاب لوگوی سپاه"),
            filetypes=[(fa_str("تصاویر"), "*.png *.jpg *.jpeg *.webp *.bmp"), (fa_str("همه فایل‌ها"), "*.*")]
        )
        if not p:
            return
        ext = os.path.splitext(p)[1].lower() or ".png"
        dest = os.path.join(ASSETS_DIR, f"sepah_logo{ext}")
        try:
            shutil.copy2(p, dest)
            self.app_cfg["logo_path"] = os.path.join("assets", f"sepah_logo{ext}")
            save_app_config(self.app_cfg)
            self._render_logo_box(box_lbl)
        except Exception as e:
            messagebox.showerror(fa_str("خطا"), fa_str(f"امکان ذخیره فایل لوگو وجود ندارد:\n{e}"))

    def _build(self):
        top_hdr = tk.Frame(self, bg=BG_PANEL, pady=14, padx=24, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        top_hdr.pack(fill="x", padx=24, pady=(20, 12))

        tk.Label(
            top_hdr,
            text=fa_str(SYSTEM_BRAND_NAME),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 16, "bold"), anchor="e"
        ).pack(side="right")

        tk.Label(
            top_hdr,
            text=fa_str(get_today_jalali_full_label()),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold"), padx=12, pady=4
        ).pack(side="left")

        center_wrap = tk.Frame(self, bg=BG_MAIN)
        center_wrap.pack(fill="both", expand=True, padx=28, pady=12)

        card = tk.Frame(center_wrap, bg=BG_PANEL, padx=24, pady=24, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        card.place(relx=0.5, rely=0.47, anchor="center", relwidth=0.88, relheight=0.78)

        left_logo_col = tk.Frame(card, bg=BG_CARD, padx=22, pady=22, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        left_logo_col.pack(side="left", fill="both", expand=True, padx=(0, 14))

        tk.Label(
            left_logo_col,
            text=fa_str("نشان / لوگوی سپاه"),
            bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 12, "bold")
        ).pack(pady=(0, 12))

        logo_frame = tk.Frame(left_logo_col, bg=BG_INPUT, padx=10, pady=10, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        logo_frame.pack(pady=6)

        lbl_logo = tk.Label(logo_frame, bg=BG_INPUT, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10), justify="center")
        lbl_logo.pack()
        self._render_logo_box(lbl_logo)

        make_btn(
            left_logo_col,
            text=fa_str("انتخاب / تغییر فایل لوگو"),
            bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=14, pady=6, radius=9,
            command=lambda b=lbl_logo: self._choose_logo_file(b)
        ).pack(pady=(14, 4))

        tk.Label(
            left_logo_col,
            text=fa_str("مسیر خودکار: assets/sepah_logo.png"),
            bg=BG_CARD, fg=FG_MUTED, font=(FONT_FAMILY, 8)
        ).pack()

        right_auth_col = tk.Frame(card, bg=BG_CARD, padx=28, pady=24, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        right_auth_col.pack(side="right", fill="both", expand=True, padx=(14, 0))

        tk.Label(
            right_auth_col,
            text=fa_str("ورود به سامانه"),
            bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 14, "bold"), anchor="e"
        ).pack(fill="x", pady=(0, 4))

        tk.Label(
            right_auth_col,
            text=fa_str(SYSTEM_BRAND_NAME),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold"), anchor="e"
        ).pack(fill="x", pady=(0, 18))

        tk.Label(
            right_auth_col,
            text=fa_str(": نام کاربری"),
            bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold"), anchor="e"
        ).pack(fill="x", pady=(4, 4))

        user_var = tk.StringVar(value=self.app_cfg.get("auth_username", "admin"))
        ent_user = tk.Entry(
            right_auth_col, textvariable=user_var, bg=BG_INPUT, fg="white",
            insertbackground=ACCENT_GOLD, font=(FONT_FAMILY, 11), justify="right",
            highlightthickness=1, highlightbackground=BORDER_SUBTLE, relief="flat"
        )
        ent_user.pack(fill="x", ipady=6, pady=(0, 12))

        tk.Label(
            right_auth_col,
            text=fa_str(": رمز عبور"),
            bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold"), anchor="e"
        ).pack(fill="x", pady=(4, 4))

        pass_var = tk.StringVar()
        ent_pass = tk.Entry(
            right_auth_col, textvariable=pass_var, show="•", bg=BG_INPUT, fg="white",
            insertbackground=ACCENT_GOLD, font=(FONT_FAMILY, 11), justify="right",
            highlightthickness=1, highlightbackground=BORDER_SUBTLE, relief="flat"
        )
        ent_pass.pack(fill="x", ipady=6, pady=(0, 8))

        show_pw_var = tk.BooleanVar(value=False)

        def _toggle_pw():
            ent_pass.configure(show="" if show_pw_var.get() else "•")

        tk.Checkbutton(
            right_auth_col, text=fa_str("نمایش رمز عبور"), variable=show_pw_var,
            command=_toggle_pw, bg=BG_CARD, fg=FG_MUTED, selectcolor=BG_INPUT,
            activebackground=BG_CARD, activeforeground=FG_TEXT, font=(FONT_FAMILY, 9)
        ).pack(anchor="e", pady=(0, 14))

        lbl_err = tk.Label(right_auth_col, text="", bg=BG_CARD, fg="#f87171", font=(FONT_FAMILY, 9, "bold"), anchor="e")
        lbl_err.pack(fill="x", pady=(0, 8))

        def _attempt_login(event=None):
            u_in = normalize_fa(user_var.get()).strip()
            p_in = to_en_digits(pass_var.get() or "").strip()
            expected_user = normalize_fa(self.app_cfg.get("auth_username", "admin")).strip()
            expected_hash = self.app_cfg.get("auth_password_hash", _hash_secret("110"))
            if u_in == expected_user and _hash_secret(p_in) == expected_hash:
                lbl_err.configure(text="")
                self.on_authenticated(u_in)
            else:
                lbl_err.configure(text=fa_str("نام کاربری یا رمز عبور نادرست است."))

        btn_row = tk.Frame(right_auth_col, bg=BG_CARD)
        btn_row.pack(fill="x", pady=(4, 0))

        make_btn(
            btn_row, text=fa_str("ورود به سامانه"), bg=BTN_GREEN, fg="white",
            font=(FONT_FAMILY, 11, "bold"), padx=20, pady=7, radius=10,
            command=_attempt_login
        ).pack(side="right")

        make_btn(
            btn_row, text=fa_str("خروج"), bg=BTN_GRAY, fg="white",
            font=(FONT_FAMILY, 10, "bold"), padx=14, pady=7, radius=10,
            command=self.winfo_toplevel().destroy
        ).pack(side="left")

        ent_pass.bind("<Return>", _attempt_login)
        ent_user.bind("<Return>", lambda e: ent_pass.focus_set())
        ent_user.focus_set()


class IntelApp(tk.Tk):
    def __init__(self):
        load_vazir_fonts_windows()
        super().__init__()
        self.app_cfg = load_app_config()
        self.title(fa_str(APP_TITLE))
        scr_w = self.winfo_screenwidth()
        scr_h = self.winfo_screenheight()
        win_w = min(1540, max(1160, scr_w - 40))
        win_h = min(930, max(720, scr_h - 70))
        self.geometry(f"{win_w}x{win_h}")
        self.minsize(min(1180, win_w), min(720, win_h))
        self.configure(bg=BG_MAIN)

        last_key = self.app_cfg.get("last_section_key", "arazel")
        self.current_sec = next((s for s in SECTIONS if s["key"] == last_key), SECTIONS[0])
        self.editing_record_id = None
        self.current_photo_path = ""
        self.photo_preview_ref = None
        self.last_saved_snapshot = {}
        self.widgets = {}
        self.tab_buttons = {}
        self.form_canvas = None
        self.sound_enabled = bool(self.app_cfg.get("sound_enabled", True))
        self.right_panel = None
        self.active_user = ""
        self._right_drawer_frame = None
        self._dossiers_win = None

        self.setup_styles()
        self.protocol("WM_DELETE_WINDOW", self.on_close_with_auto_backup)

        self.report_callback_exception = self._handle_tk_callback_exception
        self._active_after_ids = set()
        self.login_screen = LoginScreen(self, self.app_cfg, on_authenticated=self._on_login_success)
        self.login_screen.pack(fill="both", expand=True)

    def _on_login_success(self, username):
        self.active_user = username
        if hasattr(self, "login_screen") and self.login_screen.winfo_exists():
            self.login_screen.destroy()
        self.build_menu_bar()
        self.build_ui()
        self.setup_smart_mousewheel()
        self.switch_section(self.current_sec)
        play_ui_sound("done", self.sound_enabled)
        self.set_status(f"کاربر «{self.active_user}» وارد {SYSTEM_BRAND_NAME} شد.", "#34d399")

    def build_menu_bar(self):
        """ایجاد منو بار حرفه‌ای در بالای پنجره"""
        menubar = tk.Menu(
            self, bg=BG_PANEL, fg=FG_TEXT,
            activebackground=ACCENT_GOLD, activeforeground="#090D16",
            font=(FONT_FAMILY, 9, "bold"), tearoff=0
        )

        m_records = tk.Menu(menubar, tearoff=0, bg=BG_CARD, fg=FG_TEXT, activebackground=BTN_BLUE, activeforeground="white", font=(FONT_FAMILY, 9))
        m_records.add_command(label=fa_str("📂 صفحه اختصاصی پرونده‌ها (Ctrl+D)"), command=self.open_all_dossiers_page)
        m_records.add_separator()
        m_records.add_command(label=fa_str("رکورد جدید در بخش جاری (Ctrl+N)"), command=self.reset_form)
        m_records.add_command(label=fa_str("ذخیره تغییرات رکورد جاری (Ctrl+S)"), command=lambda: self.save_record(clear_after=False))
        m_records.add_command(label=fa_str("مشاهده پرونده جامع رکورد جاری"), command=self.open_dossier_window)
        m_records.add_command(label=fa_str("ثبت لاگ تماس / تردد رکورد جاری"), command=self.open_entity_events_window)
        m_records.add_separator()
        m_records.add_command(label=fa_str("تغییر نام کاربری و رمز عبور"), command=self.open_security_settings_window)
        m_records.add_command(label=fa_str("خروج از سامانه و پشتیبان خودکار"), command=self.on_close_with_auto_backup)
        menubar.add_cascade(label=fa_str("پرونده‌ها و عملیات"), menu=m_records)

        m_sections = tk.Menu(menubar, tearoff=0, bg=BG_CARD, fg=FG_TEXT, activebackground=BTN_BLUE, activeforeground="white", font=(FONT_FAMILY, 9))
        for sec in SECTIONS:
            m_sections.add_command(
                label=fa_str(f"{sec['title']} ({sec['min_code']} تا {sec['max_code']})"),
                command=lambda s=sec: self.switch_section(s)
            )
        menubar.add_cascade(label=fa_str("بخش‌های اطلاعاتی"), menu=m_sections)

        m_tools = tk.Menu(menubar, tearoff=0, bg=BG_CARD, fg=FG_TEXT, activebackground=BTN_BLUE, activeforeground="white", font=(FONT_FAMILY, 9))
        m_tools.add_command(label=fa_str("جست‌وجوی سراسری (Ctrl+F)"), command=self.open_global_search_window)
        m_tools.add_command(label=fa_str("پروفایل واحد سوژه (Ctrl+U)"), command=self.open_unified_entity_hub)
        m_tools.add_command(label=fa_str("گراف بصری شبکه (Ctrl+G)"), command=self.open_visual_graph_window)
        m_tools.add_command(label=fa_str("پیوندهای مشترک"), command=self.open_network_map_window)
        m_tools.add_command(label=fa_str("کشف رکوردهای تکراری"), command=self.open_duplicates_audit_window)
        m_tools.add_command(label=fa_str("ورود دسته‌ای داده (اکسل / CSV)"), command=self.open_batch_ingestion_window)
        menubar.add_cascade(label=fa_str("تحلیل و جست‌وجو"), menu=m_tools)

        m_sys = tk.Menu(menubar, tearoff=0, bg=BG_CARD, fg=FG_TEXT, activebackground=BTN_BLUE, activeforeground="white", font=(FONT_FAMILY, 9))
        m_sys.add_command(label=fa_str("یادآور بازبینی"), command=self.open_review_reminders_window)
        m_sys.add_command(label=fa_str("دفترچه سرنخ موقت"), command=self.open_scratchpad_window)
        m_sys.add_command(label=fa_str("داشبورد تحلیلی و ریسک"), command=self.open_analytics_window)
        m_sys.add_separator()
        m_sys.add_command(label=fa_str("خروجی اکسل بخش جاری (Ctrl+E)"), command=self.export_current_filtered_excel)
        m_sys.add_command(label=fa_str("خروجی اکسل جامع"), command=self.export_all_excel)
        m_sys.add_command(label=fa_str("پشتیبان زیپ سریع"), command=self.backup_full_zip)
        m_sys.add_command(label=fa_str("بازیابی زیپ"), command=self.restore_full_zip)
        m_sys.add_command(label=fa_str("راهنمای میانبرها و عیب‌یابی"), command=self.open_shortcuts_and_health_window)
        menubar.add_cascade(label=fa_str("مدیریت و پشتیبان"), menu=m_sys)

        self.configure(menu=menubar)

    def setup_styles(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Treeview",
            background=BG_INPUT,
            foreground=FG_TEXT,
            fieldbackground=BG_INPUT,
            rowheight=34,
            borderwidth=0,
            font=(FONT_FAMILY, 10)
        )
        style.configure(
            "Treeview.Heading",
            background=BG_PANEL,
            foreground=ACCENT_GOLD,
            relief="flat",
            padding=(6, 6),
            font=(FONT_FAMILY, 10, "bold")
        )
        style.map("Treeview", background=[("selected", BTN_BLUE)], foreground=[("selected", "#ffffff")])
        style.configure(
            "RTL.TCombobox",
            fieldbackground=BG_INPUT,
            background=BG_CARD,
            foreground=FG_TEXT,
            selectbackground=BTN_BLUE,
            selectforeground="#ffffff",
            arrowcolor=ACCENT_GOLD,
            padding=(6, 4)
        )
        style.map(
            "RTL.TCombobox",
            fieldbackground=[("readonly", BG_INPUT), ("!disabled", BG_INPUT)],
            foreground=[("readonly", FG_TEXT), ("!disabled", FG_TEXT)]
        )
        self.option_add("*TCombobox*Listbox.justify", "right")
        self.option_add("*TCombobox*Listbox.font", (FONT_FAMILY, 10))
        self.option_add("*TCombobox*Listbox.background", BG_INPUT)
        self.option_add("*TCombobox*Listbox.foreground", FG_TEXT)
        self.option_add("*TCombobox*Listbox.selectBackground", BTN_BLUE)
        self.option_add("*TCombobox*Listbox.selectForeground", "#ffffff")

    def setup_smart_mousewheel(self):
        def _find_scrollable_under_pointer(widget):
            w = widget
            while w is not None:
                if isinstance(w, RoundedButton):
                    w = w.master
                    continue
                if isinstance(w, tk.Canvas) and not isinstance(w, RoundedButton):
                    if w.cget("scrollregion"):
                        return ("canvas", w)
                if isinstance(w, ttk.Treeview):
                    return ("tree", w)
                if isinstance(w, tk.Text):
                    return ("text", w)
                w = w.master
            return (None, None)

        def _on_wheel(event):
            target_under_mouse = self.winfo_containing(self.winfo_pointerx(), self.winfo_pointery())
            kind, target = _find_scrollable_under_pointer(target_under_mouse)
            delta = int(-1 * (event.delta / 120)) if getattr(event, "delta", 0) else (-1 if getattr(event, "num", 0) == 5 else 1)
            if kind == "canvas" and target is not None:
                target.yview_scroll(delta * 2, "units")
                return "break"
            elif kind == "tree" and target is not None:
                target.yview_scroll(delta * 2, "units")
                return "break"
            elif kind == "text" and target is not None:
                target.yview_scroll(delta * 2, "units")
                return "break"
            return None

        self.bind_all("<MouseWheel>", _on_wheel)
        self.bind_all("<Button-4>", _on_wheel)
        self.bind_all("<Button-5>", _on_wheel)
        self.bind_all("<Control-Key>", self._handle_unified_ctrl_shortcut)

    def _handle_unified_ctrl_shortcut(self, event):
        action = resolve_shortcut_action(event)
        if action == "s":
            self.save_record(clear_after=False)
            return "break"
        if action == "n":
            self.reset_form()
            return "break"
        if action == "f":
            self.open_global_search_window()
            return "break"
        if action == "e":
            self.export_current_filtered_excel()
            return "break"
        if action == "g":
            self.open_visual_graph_window()
            return "break"
        if action == "u":
            self.open_unified_entity_hub()
            return "break"
        if action == "d":
            self.open_all_dossiers_page()
            return "break"
        if action == "o":
            self.open_objectives_hub_window()
            return "break"
        return None

    def set_status(self, msg, color=FG_MUTED):
        if hasattr(self, "lbl_status_msg") and self.lbl_status_msg.winfo_exists():
            now_t = to_fa_digits(datetime.datetime.now().strftime("%H:%M:%S"))
            self.lbl_status_msg.configure(text=fa_str(f"[{now_t}]  {msg}"), fg=color)

    def update_live_clock(self):
        if hasattr(self, "lbl_live_clock") and self.lbl_live_clock.winfo_exists():
            try:
                now_hms = to_fa_digits(datetime.datetime.now().strftime("%H:%M:%S"))
                self.lbl_live_clock.configure(text=fa_str(f"{get_today_jalali_full_label()}  |  {now_hms}"))
                aid = self.after(1000, self.update_live_clock)
                if hasattr(self, "_active_after_ids"):
                    self._active_after_ids.add(aid)
            except Exception as e:
                logging.error("Clock update error: %s", e)

    def toggle_sound(self):
        self.sound_enabled = not self.sound_enabled
        self.app_cfg["sound_enabled"] = self.sound_enabled
        save_app_config(self.app_cfg)
        if hasattr(self, "btn_sound_toggle"):
            if self.sound_enabled:
                self.btn_sound_toggle.configure(text=fa_str("صدا: روشن"), bg=BTN_TEAL)
                play_ui_sound("click", enabled=True)
            else:
                self.btn_sound_toggle.configure(text=fa_str("صدا: خاموش"), bg=BTN_GRAY)

    def _close_right_drawer(self):
        drawer = getattr(self, "_right_drawer_frame", None)
        if drawer is not None and drawer.winfo_exists():
            try:
                drawer.place_forget()
                drawer.destroy()
            except Exception:
                pass
        self._right_drawer_frame = None

    def _popup_hamburger_menu(self):
        """باز شدن منوی کشویی اختصاصی از سمت راست پنجره"""
        existing = getattr(self, "_right_drawer_frame", None)
        if existing is not None and existing.winfo_exists():
            self._close_right_drawer()
            return

        self.update_idletasks()
        win_w = max(self.winfo_width(), 900)
        win_h = max(self.winfo_height(), 600)
        drawer_w = 330

        drawer = tk.Frame(
            self,
            bg=BG_PANEL,
            bd=0,
            highlightthickness=2,
            highlightbackground=ACCENT_GOLD
        )
        self._right_drawer_frame = drawer

        hdr = tk.Frame(drawer, bg=BG_CARD, padx=14, pady=12)
        hdr.pack(fill="x")

        tk.Label(
            hdr,
            text=fa_str("☰  منوی سامانه دیده‌بان"),
            bg=BG_CARD, fg=ACCENT_GOLD,
            font=(FONT_FAMILY, 11, "bold"), anchor="e"
        ).pack(side="right")

        make_btn(
            hdr,
            text=fa_str("✕ بستن"),
            bg=BTN_RED, fg="white",
            font=(FONT_FAMILY, 8, "bold"),
            padx=8, pady=3, radius=7,
            command=self._close_right_drawer
        ).pack(side="left")

        tk.Frame(drawer, bg=ACCENT_GOLD, height=2).pack(fill="x")

        canvas = tk.Canvas(drawer, bg=BG_PANEL, highlightthickness=0, bd=0)
        sb = ttk.Scrollbar(drawer, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas, bg=BG_PANEL, padx=12, pady=10)

        win_id = canvas.create_window((0, 0), window=body, anchor="ne")
        body.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>", lambda e: (canvas.itemconfigure(win_id, width=e.width), canvas.coords(win_id, e.width, 0)))
        canvas.configure(yscrollcommand=sb.set)

        canvas.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

        def _run_and_close(cmd):
            self._close_right_drawer()
            self.after(20, cmd)

        def _add_group_title(title_txt):
            tk.Label(
                body,
                text=fa_str(title_txt),
                bg=BG_PANEL, fg=ACCENT_GOLD,
                font=(FONT_FAMILY, 9, "bold"),
                anchor="e", justify="right", pady=4
            ).pack(fill="x", pady=(8, 3))

        def _add_drawer_item(label_txt, cmd, accent=False):
            btn = make_btn(
                body,
                text=fa_str(label_txt),
                bg=ACCENT_GOLD if accent else BG_CARD,
                fg="#090D16" if accent else FG_TEXT,
                font=(FONT_FAMILY, 10, "bold"),
                padx=12, pady=7, radius=8,
                command=lambda c=cmd: _run_and_close(c)
            )
            btn.pack(fill="x", pady=3)

        due_cnt = len(self.get_due_reviews())

        _add_group_title("پرونده‌ها و مشاهده")
        _add_drawer_item("📂 بخش پرونده‌ها (صفحه اختصاصی)", self.open_all_dossiers_page, accent=True)
        _add_drawer_item("🎯 اهداف و نیازمندی‌های ۱۴۰۴ (Ctrl+O)", self.open_objectives_hub_window)
        _add_drawer_item("📄 مشاهده پرونده جامع رکورد جاری", self.open_dossier_window)
        _add_drawer_item("🧭 پروفایل واحد سوژه (Ctrl+U)", self.open_unified_entity_hub)
        _add_drawer_item("🔎 جست‌وجوی سراسری (Ctrl+F)", self.open_global_search_window)

        _add_group_title("تحلیل و شبکه ارتباطی")
        _add_drawer_item("🕸️ گراف بصری شبکه (Ctrl+G)", self.open_visual_graph_window)
        _add_drawer_item("🔗 پیوندهای مشترک", self.open_network_map_window)
        _add_drawer_item("📊 داشبورد تحلیلی و ریسک", self.open_analytics_window)
        _add_drawer_item("🧹 کشف تکراری و ادغام", self.open_duplicates_audit_window)

        _add_group_title("مدیریت، یادآور و پشتیبان")
        _add_drawer_item(f"⏰ یادآور بازبینی ({to_fa_digits(due_cnt)})", self.open_review_reminders_window)
        _add_drawer_item("📝 دفترچه سرنخ موقت", self.open_scratchpad_window)
        _add_drawer_item("📥 ورود داده (اکسل / CSV)", self.open_batch_ingestion_window)
        _add_drawer_item("📤 خروجی اکسل جامع", self.export_all_excel)
        _add_drawer_item("💾 پشتیبان زیپ", self.backup_full_zip)
        _add_drawer_item("♻️ بازیابی زیپ", self.restore_full_zip)
        _add_drawer_item("🔐 تنظیمات امنیتی و رمز عبور", self.open_security_settings_window)

        target_x = max(0, win_w - drawer_w)
        start_x = win_w
        steps = 8

        def _animate(step=1):
            if not drawer.winfo_exists():
                return
            cur_x = int(start_x - (start_x - target_x) * (step / steps))
            drawer.place(x=cur_x, y=0, width=drawer_w, height=win_h)
            drawer.lift()
            if step < steps:
                self.after(14, lambda: _animate(step + 1))

        _animate(1)

    def build_ui(self):
        # نوار بالای خلوت و مدرن: دکمه منوی همبرگری در سمت راست + دکمه ورود به بخش پرونده‌ها + ابزارهای کلیدی
        top_bar = tk.Frame(self, bg=BG_PANEL, bd=0, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        top_bar.pack(fill="x", side="top")

        top_row = tk.Frame(top_bar, bg=BG_PANEL)
        top_row.pack(fill="x", padx=14, pady=8)

        # دکمه منوی همبرگری در سمت راست
        self.btn_hamburger = make_btn(
            top_row,
            text=fa_str("☰  منو"),
            bg=ACCENT_GOLD, fg="#090D16",
            font=(FONT_FAMILY, 10, "bold"),
            padx=12, pady=5, radius=9,
            command=self._popup_hamburger_menu
        )
        self.btn_hamburger.pack(side="right", padx=(0, 8))

        # دکمه اختصاصی ورود به بخش پرونده‌ها در نوار منو
        self.btn_open_dossiers = make_btn(
            top_row,
            text=fa_str("📂 بخش پرونده‌ها (۰)"),
            bg=BTN_PURPLE, fg="white",
            font=(FONT_FAMILY, 10, "bold"),
            padx=14, pady=5, radius=9,
            command=self.open_all_dossiers_page
        )
        self.btn_open_dossiers.pack(side="right", padx=(0, 10))

        self.btn_open_objectives = make_btn(
            top_row,
            text=fa_str("🎯 اهداف ۱۴۰۴"),
            bg=BTN_AMBER, fg="white",
            font=(FONT_FAMILY, 10, "bold"),
            padx=12, pady=5, radius=9,
            command=self.open_objectives_hub_window
        )
        self.btn_open_objectives.pack(side="right", padx=(0, 8))

        # عنوان ثابت برنامه در سمت راست کنار منو
        title_wrap = tk.Frame(top_row, bg=BG_PANEL)
        title_wrap.pack(side="right", padx=4)
        tk.Frame(title_wrap, bg=ACCENT_GOLD, width=4, height=26).pack(side="right", padx=(8, 0))
        tk.Label(
            title_wrap,
            text=fa_str(SYSTEM_BRAND_NAME),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 13, "bold"), anchor="e"
        ).pack(side="right")

        # اطلاعات وضعیت و ساعت در سمت چپ هدر
        self.lbl_live_clock = tk.Label(
            top_row,
            text=fa_str(f"{get_today_jalali_full_label()}  |  {to_fa_digits(datetime.datetime.now().strftime('%H:%M:%S'))}"),
            bg=BG_INPUT, fg=ACCENT_CREAM, font=(FONT_FAMILY, 9, "bold"),
            padx=10, pady=4, highlightthickness=1, highlightbackground=BORDER_SUBTLE
        )
        self.lbl_live_clock.pack(side="left", padx=3)
        self.update_live_clock()

        self.lbl_global_total = tk.Label(
            top_row,
            text=fa_str("کل پرونده‌ها: ۰"),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 9, "bold"),
            padx=10, pady=4, highlightthickness=1, highlightbackground=BORDER_SUBTLE
        )
        self.lbl_global_total.pack(side="left", padx=3)

        self.btn_sound_toggle = make_btn(
            top_row,
            text=fa_str("صدا: روشن" if self.sound_enabled else "صدا: خاموش"),
            bg=BTN_TEAL if self.sound_enabled else BTN_GRAY, fg="white",
            font=(FONT_FAMILY, 9, "bold"),
            padx=10, pady=4, radius=9, command=self.toggle_sound
        )
        self.btn_sound_toggle.pack(side="left", padx=3)

        # نوار تب‌های ۸ بخش
        tabs_bar = tk.Frame(self, bg=BG_INPUT, pady=7, padx=14, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        tabs_bar.pack(fill="x", side="top")

        for sec in reversed(SECTIONS):
            btn = make_btn(
                tabs_bar,
                text=fa_str(f'{sec["title"]} ({sec["min_code"]}–{sec["max_code"]})'),
                bg=BG_PANEL, fg=FG_TEXT,
                font=(FONT_FAMILY, 9, "bold"),
                padx=8, pady=5, radius=8,
                command=lambda s=sec: self.switch_section(s)
            )
            btn.pack(side="right", padx=2)
            self.tab_buttons[sec["key"]] = btn

        # نوار وضعیت پرونده فعلی
        self.stats_bar = tk.Frame(self, bg=BG_MAIN, pady=5, padx=16)
        self.stats_bar.pack(fill="x", side="top")

        self.lbl_completeness = tk.Label(self.stats_bar, text=fa_str("غنای اطلاعات پرونده فعلی: ۰٪"), bg=BG_CARD, fg="#38bdf8", font=(FONT_FAMILY, 9, "bold"), padx=12, pady=4, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        self.lbl_completeness.pack(side="left", padx=4)

        self.lbl_mode_badge = tk.Label(self.stats_bar, text=fa_str("حالت: ثبت رکورد جدید"), bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 9, "bold"), padx=12, pady=4)
        self.lbl_mode_badge.pack(side="left", padx=4)

        self.lbl_sec_count_badge = tk.Label(self.stats_bar, text=fa_str("پرونده‌های این بخش: ۰"), bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 9, "bold"), padx=12, pady=4, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        self.lbl_sec_count_badge.pack(side="right", padx=4)

        # نوار وضعیت پایین صفحه
        status_footer = tk.Frame(self, bg=BG_PANEL, height=28, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        status_footer.pack(fill="x", side="bottom")
        self.lbl_status_msg = tk.Label(
            status_footer,
            text=fa_str(f"{SYSTEM_BRAND_NAME} آماده بهره‌برداری است."),
            bg=BG_PANEL, fg=FG_MUTED, font=(FONT_FAMILY, 9), anchor="e", justify="right", padx=14, pady=3
        )
        self.lbl_status_msg.pack(side="right", fill="x", expand=True)

        # بخش ورود اطلاعات کل فضای صفحه اصلی را در اختیار می‌گیرد
        right_panel = tk.Frame(self, bg=BG_PANEL, bd=0, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        self.right_panel = right_panel
        right_panel.pack(fill="both", expand=True, padx=14, pady=6)

        action_bar = tk.Frame(right_panel, bg=BG_CARD, pady=8, padx=12)
        action_bar.pack(fill="x", side="top")

        make_btn(
            action_bar, text=fa_str("ثبت و پاک‌سازی (رکورد بعدی)"), bg=BTN_GREEN, fg="white",
            font=(FONT_FAMILY, 10, "bold"), padx=14, pady=6,
            command=lambda: self.save_record(clear_after=True)
        ).pack(side="right", padx=4)

        make_btn(
            action_bar, text=fa_str("ذخیره تغییرات همین رکورد"), bg=BTN_BLUE, fg="white",
            font=(FONT_FAMILY, 10, "bold"), padx=12, pady=6,
            command=lambda: self.save_record(clear_after=False)
        ).pack(side="right", padx=4)

        make_btn(
            action_bar, text=fa_str("رکورد جدید (پاک‌سازی فرم)"), bg=BTN_TEAL, fg="white",
            font=(FONT_FAMILY, 9, "bold"), padx=12, pady=6,
            command=self.reset_form
        ).pack(side="right", padx=4)

        make_btn(
            action_bar, text=fa_str("کپی مشخصات مشترک از قبلی"), bg="#4338ca", fg="white",
            font=(FONT_FAMILY, 9, "bold"), padx=10, pady=6,
            command=self.copy_common_from_previous
        ).pack(side="right", padx=4)

        make_btn(
            action_bar, text=fa_str("📂 مشاهده لیست پرونده‌ها"), bg=BTN_PURPLE, fg="white",
            font=(FONT_FAMILY, 9, "bold"), padx=12, pady=6,
            command=self.open_all_dossiers_page
        ).pack(side="left", padx=4)

        make_btn(
            action_bar, text=fa_str("بررسی پیوندها"), bg=BTN_AMBER, fg="white",
            font=(FONT_FAMILY, 9, "bold"), padx=10, pady=6,
            command=self.check_cross_matches_manual
        ).pack(side="left", padx=4)

        self.form_canvas = tk.Canvas(right_panel, bg=BG_PANEL, highlightthickness=0)
        scrollbar = ttk.Scrollbar(right_panel, orient="vertical", command=self.form_canvas.yview)
        self.form_container = tk.Frame(self.form_canvas, bg=BG_PANEL)

        self.form_window_id = self.form_canvas.create_window((0, 0), window=self.form_container, anchor="ne")

        def _on_frame_configure(event):
            self.form_canvas.configure(scrollregion=self.form_canvas.bbox("all"))

        def _on_canvas_configure(event):
            self.form_canvas.itemconfigure(self.form_window_id, width=event.width)
            self.form_canvas.coords(self.form_window_id, event.width, 0)

        self.form_container.bind("<Configure>", _on_frame_configure)
        self.form_canvas.bind("<Configure>", _on_canvas_configure)
        self.form_canvas.configure(yscrollcommand=scrollbar.set)

        self.form_canvas.pack(side="left", fill="both", expand=True, padx=10, pady=6)
        scrollbar.pack(side="right", fill="y")

    def _open_dossier_for_record(self, sec_obj, record_id):
        """باز کردن پنجره پرونده جامع برای هر رکورد از هر بخش"""
        tbl = sec_obj["table"]
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(f'SELECT * FROM "{tbl}" WHERE id = ?', (int(record_id),))
            fetched = cur.fetchone()
        finally:
            conn.close()
        if fetched is None:
            messagebox.showerror(fa_str("خطا"), fa_str("این رکورد در دیتابیس یافت نشد."))
            return

        row = dict(fetched)
        win = tk.Toplevel(self)
        win.title(fa_str(f"پرونده جامع - کد {row.get('کد_اختصاصی_بخش', '')} - {SYSTEM_BRAND_NAME}"))
        win.geometry("1100x860")
        win.minsize(900, 660)
        win.configure(bg=BG_MAIN)

        top_banner = tk.Frame(win, bg=BG_PANEL, padx=18, pady=12, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        top_banner.pack(fill="x", padx=12, pady=(12, 6))

        full_subject = fa_str(
            f"{row.get('نام') or ''} {row.get('نام_خانوادگی') or ''}".strip()
            or (row.get("لقب_یا_نام_مستعار") or row.get("اسم_سلاح") or row.get("نام_مغازه") or "مورد ثبت‌شده")
        )
        tk.Label(
            top_banner,
            text=fa_str(f"پرونده رسمی اطلاعاتی | {sec_obj['title']} | کد پرونده: {row.get('کد_اختصاصی_بخش', '-')}"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 13, "bold")
        ).pack(side="right")

        prio_val = fa_str(row.get("سطح_اولویت_و_خطر") or "متوسط")
        ver_val = fa_str(row.get("وضعیت_راستی_آزمایی") or "نامشخص")
        tk.Label(
            top_banner,
            text=fa_str(f"اولویت: {prio_val}  |  راستی‌آزمایی: {ver_val}"),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold"), padx=12, pady=4
        ).pack(side="left")

        body_wrap = tk.Frame(win, bg=BG_MAIN)
        body_wrap.pack(fill="both", expand=True, padx=12, pady=6)

        txt = make_rtl_text(
            body_wrap, bg=BG_INPUT, fg=FG_TEXT, font=(FONT_FAMILY, 10),
            padx=16, pady=14, height=32, wrap="word", spacing1=4,
            show_guide=False, guide_max_chars=85
        )
        txt.pack_widget(fill="both", expand=True)

        sep_line = "─" * 68
        desc_raw = to_fa_digits(row.get("توضیحات_تکمیلی") or "ثبت نشده")
        lines = [
            f"عنوان پرونده / سوژه: {full_subject}",
            f"بخش اطلاعاتی: {sec_obj['title']}   |   کد اختصاصی: {to_fa_digits(row.get('کد_اختصاصی_بخش', '-'))}",
            f"کد ارجاع / پیوند: {to_fa_digits(row.get('کد_ارجاع_یا_پیوند') or '-')}   |   کد ملی: {to_fa_digits(row.get('کد_ملی') or '-')}",
            f"نام پدر: {row.get('نام_پدر') or '-'}   |   نام مادر: {row.get('نام_مادر') or '-'}   |   لقب: {row.get('لقب_یا_نام_مستعار') or '-'}",
            f"شماره تماس اول: {to_fa_digits(row.get('شماره_تماس') or '-')}   |   شماره تماس دوم: {to_fa_digits(row.get('شماره_تماس_دوم') or '-')}",
            f"استان: {row.get('استان') or '-'}   |   شهرستان: {row.get('شهرستان') or '-'}   |   منطقه / روستا: {row.get('بخش_یا_شهر_یا_روستا') or '-'}",
            f"محل زندگی و آدرس: {row.get('محل_زندگی_و_آدرس') or '-'}   |   کد پستی: {to_fa_digits(row.get('کد_پستی') or '-')}",
            f"نشانه‌های ظاهری و تشخیصی: {row.get('نشانه_ظاهری_و_تشخیصی') or '-'}",
            f"منبع و تاریخ گزارش: {to_fa_digits(row.get('منبع_اطلاعات_و_تاریخ_گزارش') or '-')}   |   بازبینی مجدد: {to_fa_digits(row.get('تاریخ_بازبینی_مجدد') or '-')}",
            sep_line,
            "اطلاعات تخصصی بخش:"
        ]
        for fname, flabel, _, _ in sec_obj["extra_fields"]:
            val = to_fa_digits(str(row.get(fname) or "").strip() or "-")
            lines.append(f"• {flabel}: {val}")

        if sec_obj.get("has_vehicle"):
            car_p = format_car_plate(row)
            moto_p = format_moto_plate(row)
            lines.append(sep_line)
            lines.append(f"• خودرو: {row.get('نوع_و_مدل_خودرو') or '-'} | رنگ: {row.get('رنگ_خودرو') or '-'} | پلاک: {car_p or '-'}")
            lines.append(f"• موتور: {row.get('نوع_و_سبک_موتور') or '-'} | رنگ: {row.get('رنگ_موتور') or '-'} | پلاک: {moto_p or '-'}")

        lines.append(sep_line)
        lines.append("شرح و جزئیات تکمیلی:\n" + desc_raw)

        evs = self._get_record_events(sec_obj["key"], int(record_id))
        if evs:
            lines.append(sep_line)
            lines.append(f"رویدادها و لاگ‌های ثبت‌شده ({to_fa_digits(len(evs))} مورد):")
            for ev in evs[:25]:
                lines.append(f"  - [{to_fa_digits(ev.get('event_datetime') or '')}] {ev.get('event_type') or ''}: {ev.get('details') or ''}")

        txt.insert("1.0", fa_str("\n".join(lines)))
        txt.tag_add("rtl", "1.0", "end")
        txt.configure(state="disabled")

        foot = tk.Frame(win, bg=BG_PANEL, padx=14, pady=8)
        foot.pack(fill="x", padx=12, pady=(0, 10))
        make_btn(
            foot, text=fa_str("ویرایش این پرونده در فرم اصلی"),
            bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=12, pady=5, radius=8,
            command=lambda: (win.destroy(), self.jump_to_record(sec_obj, int(record_id)))
        ).pack(side="right", padx=4)
        make_btn(
            foot, text=fa_str("بستن"),
            bg=BTN_GRAY, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=12, pady=5, radius=8,
            command=win.destroy
        ).pack(side="left", padx=4)

    def open_objectives_hub_window(self):
        """پنجره اختصاصی اهداف و نیازمندی‌های اطلاعاتی ۱۴۰۴ (مستخرج از ۸ فایل اکسل)"""
        win = tk.Toplevel(self)
        win.title(fa_str(f"اهداف و نیازمندی‌های اطلاعاتی ۱۴۰۴ - {SYSTEM_BRAND_NAME}"))
        win.geometry("1280x780")
        win.minsize(1000, 620)
        win.configure(bg=BG_MAIN)

        hdr = tk.Frame(win, bg=BG_PANEL, padx=16, pady=12, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        hdr.pack(fill="x", padx=14, pady=(12, 8))

        tk.Label(
            hdr,
            text=fa_str("🎯 بانک اهداف و نیازمندی‌های اطلاعاتی ۱۴۰۴ (یکپارچه با ۸ فایل اکسل)"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 13, "bold"), anchor="e"
        ).pack(side="right")

        lbl_stats = tk.Label(
            hdr,
            text=fa_str(""),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold"),
            padx=12, pady=4, highlightthickness=1, highlightbackground=BORDER_SUBTLE
        )
        lbl_stats.pack(side="left")

        filter_bar = tk.Frame(win, bg=BG_CARD, padx=14, pady=10, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        filter_bar.pack(fill="x", padx=14, pady=(0, 8))

        tk.Label(filter_bar, text=fa_str(": حوزه موضوعی"), bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 9, "bold")).pack(side="right", padx=4)
        dom_var = tk.StringVar(value=fa_str("همه حوزه‌ها"))
        cb_dom = ttk.Combobox(
            filter_bar, textvariable=dom_var,
            values=[fa_str("همه حوزه‌ها")] + [fa_str(d) for d in OBJECTIVE_DOMAINS_LIST],
            font=(FONT_FAMILY, 9, "bold"), width=20, justify="right", state="readonly", style="RTL.TCombobox"
        )
        cb_dom.pack(side="right", padx=4)

        tk.Label(filter_bar, text=fa_str(": جست‌وجو در اهداف"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).pack(side="right", padx=(10, 4))
        q_var = tk.StringVar()
        ent_q = tk.Entry(filter_bar, textvariable=q_var, bg=BG_INPUT, fg="white", insertbackground="white", font=(FONT_FAMILY, 10), justify="right", width=28)
        ent_q.pack(side="right", fill="x", expand=True, padx=4, ipady=3)

        table_wrap = tk.Frame(win, bg=BG_PANEL, padx=10, pady=10, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        table_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        cols = ("domain", "priority", "linked_cnt", "objective", "requirements")
        tv = ttk.Treeview(table_wrap, columns=cols, show="headings", selectmode="browse")
        tv.heading("domain", text=fa_str("حوزه موضوعی ⇅"))
        tv.heading("priority", text=fa_str("اولویت ⇅"))
        tv.heading("linked_cnt", text=fa_str("پرونده متصل ⇅"))
        tv.heading("objective", text=fa_str("هدف اطلاعاتی ⇅"))
        tv.heading("requirements", text=fa_str("اهداف بومی / نیازمندی‌های اطلاعاتی"))

        tv.column("domain", width=130, anchor="center")
        tv.column("priority", width=75, anchor="center")
        tv.column("linked_cnt", width=95, anchor="center")
        tv.column("objective", width=260, anchor="e")
        tv.column("requirements", width=620, anchor="e")
        setup_treeview_sorting(tv, numeric_cols=("linked_cnt",))

        ysb = ttk.Scrollbar(table_wrap, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=ysb.set)
        tv.pack(side="left", fill="both", expand=True)
        ysb.pack(side="right", fill="y")

        def _count_linked_records():
            counts = {}
            conn = get_conn()
            try:
                cur = conn.cursor()
                for sec in SECTIONS:
                    tbl = sec["table"]
                    cur.execute(f'PRAGMA table_info("{tbl}")')
                    cols_s = {r[1] for r in cur.fetchall()}
                    if "هدف_اطلاعاتی_مرتبط" in cols_s:
                        cur.execute(f'SELECT "هدف_اطلاعاتی_مرتبط", COUNT(*) FROM "{tbl}" WHERE TRIM(COALESCE("هدف_اطلاعاتی_مرتبط", '')) != '' GROUP BY "هدف_اطلاعاتی_مرتبط"')
                        for obj_t, cnt in cur.fetchall():
                            k = normalize_fa(obj_t)
                            counts[k] = counts.get(k, 0) + cnt
            finally:
                conn.close()
            return counts

        def _populate():
            for it in tv.get_children():
                tv.delete(it)
            linked_map = _count_linked_records()
            sel_dom = normalize_fa(dom_var.get())
            q = normalize_fa(q_var.get()).lower()
            shown = 0
            for dom in OBJECTIVE_DOMAINS_LIST:
                if sel_dom != normalize_fa("همه حوزه‌ها") and normalize_fa(dom) != sel_dom:
                    continue
                for item in INTELLIGENCE_OBJECTIVES_1404.get(dom, []):
                    obj_txt = item["objective"]
                    prio_txt = item["priority"]
                    req_txt = item["local_requirements"].replace("\n", " | ")
                    hay = normalize_fa(f"{dom} {obj_txt} {prio_txt} {req_txt}").lower()
                    if q and not matches_multi_query(hay, q):
                        continue
                    lcnt = linked_map.get(normalize_fa(obj_txt), 0)
                    shown += 1
                    tv.insert("", "end", values=(
                        fa_str(dom),
                        to_fa_digits(prio_txt),
                        to_fa_digits(lcnt),
                        fa_str(obj_txt),
                        fa_str(req_txt[:220] + ("..." if len(req_txt) > 220 else ""))
                    ))
            lbl_stats.configure(text=fa_str(f"تعداد اهداف نمایش‌داده‌شده: {to_fa_digits(shown)}"))

        def _tag_new_record():
            sel = tv.selection()
            if not sel:
                messagebox.showinfo(fa_str("انتخاب هدف"), fa_str("ابتدا یک هدف اطلاعاتی را از لیست انتخاب کنید."))
                return
            vals = tv.item(sel[0], "values")
            dom_v, prio_v, _, obj_v, _ = vals
            win.destroy()
            self.reset_form()
            if "حوزه_موضوعی_هدف" in self.widgets:
                self.widgets["حوزه_موضوعی_هدف"][1].set(dom_v)
            if "هدف_اطلاعاتی_مرتبط" in self.widgets:
                self.widgets["هدف_اطلاعاتی_مرتبط"][1].set(obj_v)
            if "اولویت_هدف_اطلاعاتی" in self.widgets:
                p_clean = to_en_digits(str(prio_v)).strip()
                if p_clean == "1":
                    self.widgets["اولویت_هدف_اطلاعاتی"][1].set(fa_str("۱ (بسیار بالا)"))
                elif p_clean == "2":
                    self.widgets["اولویت_هدف_اطلاعاتی"][1].set(fa_str("۲ (بالا)"))
                elif p_clean == "3":
                    self.widgets["اولویت_هدف_اطلاعاتی"][1].set(fa_str("۳ (متوسط)"))
            self.set_status(f"فرم جدید برای هدف «{obj_v}» ({dom_v}) آماده شد.", ACCENT_GOLD)

        cb_dom.bind("<<ComboboxSelected>>", lambda e: _populate())
        q_var.trace_add("write", lambda *a: _populate())
        tv.bind("<Double-1>", lambda e: _tag_new_record())

        foot = tk.Frame(win, bg=BG_PANEL, padx=14, pady=10, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        foot.pack(fill="x", padx=14, pady=(0, 12))

        make_btn(
            foot, text=fa_str("➕ ثبت پرونده جدید برای این هدف"),
            bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 10, "bold"),
            padx=14, pady=6, radius=8, command=_tag_new_record
        ).pack(side="right", padx=4)

        make_btn(
            foot, text=fa_str("بستن پنجره"),
            bg=BTN_GRAY, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=12, pady=6, radius=8, command=win.destroy
        ).pack(side="left", padx=4)

        _populate()
        ent_q.focus_set()

    def open_all_dossiers_page(self):
        """صفحه اختصاصی بخش پرونده‌ها (جایگزین پنل جدول سمت چپ صفحه اصلی)"""
        if self._dossiers_win is not None and self._dossiers_win.winfo_exists():
            self._dossiers_win.lift()
            self._dossiers_win.focus_force()
            return

        win = tk.Toplevel(self)
        self._dossiers_win = win
        win.title(fa_str(f"بخش پرونده‌ها - {SYSTEM_BRAND_NAME}"))
        win.geometry("1340x820")
        win.minsize(1060, 650)
        win.configure(bg=BG_MAIN)

        hdr = tk.Frame(win, bg=BG_PANEL, padx=16, pady=12, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        hdr.pack(fill="x", padx=14, pady=(12, 8))

        tk.Label(
            hdr,
            text=fa_str("📂 بخش اختصاصی پرونده‌ها و مدیریت سوابق سامانه دیده‌بان"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 13, "bold"), anchor="e"
        ).pack(side="right")

        lbl_count = tk.Label(
            hdr,
            text=fa_str("در حال بارگذاری..."),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold"),
            padx=12, pady=4, highlightthickness=1, highlightbackground=BORDER_SUBTLE
        )
        lbl_count.pack(side="left")

        filter_bar = tk.Frame(win, bg=BG_CARD, padx=14, pady=10, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        filter_bar.pack(fill="x", padx=14, pady=(0, 8))

        tk.Label(filter_bar, text=fa_str(": بخش"), bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 9, "bold")).pack(side="right", padx=(4, 4))
        sec_filter_var = tk.StringVar(value=fa_str("همه بخش‌ها"))
        cb_sec = ttk.Combobox(
            filter_bar,
            textvariable=sec_filter_var,
            values=[fa_str("همه بخش‌ها")] + [fa_str(s["title"]) for s in SECTIONS],
            font=(FONT_FAMILY, 9, "bold"), width=22, justify="right", state="readonly", style="RTL.TCombobox"
        )
        cb_sec.pack(side="right", padx=3)

        tk.Label(filter_bar, text=fa_str(": منطقه"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).pack(side="right", padx=(8, 4))
        area_filter_var = tk.StringVar(value=fa_str("همه مناطق"))
        cb_area = ttk.Combobox(
            filter_bar,
            textvariable=area_filter_var,
            values=[fa_str("همه مناطق")] + [fa_str(v) for v in VILLAGES_LIST],
            font=(FONT_FAMILY, 9), width=14, justify="right", state="readonly", style="RTL.TCombobox"
        )
        cb_area.pack(side="right", padx=3)

        tk.Label(filter_bar, text=fa_str(": اولویت"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).pack(side="right", padx=(8, 4))
        prio_filter_var = tk.StringVar(value=fa_str("همه اولویت‌ها"))
        cb_prio = ttk.Combobox(
            filter_bar,
            textvariable=prio_filter_var,
            values=[fa_str("همه اولویت‌ها")] + [fa_str(p) for p in PRIORITY_LIST],
            font=(FONT_FAMILY, 9), width=15, justify="right", state="readonly", style="RTL.TCombobox"
        )
        cb_prio.pack(side="right", padx=3)

        tk.Label(filter_bar, text=fa_str(": جست‌وجو"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).pack(side="right", padx=(8, 4))
        q_var = tk.StringVar()
        ent_q = tk.Entry(filter_bar, textvariable=q_var, bg=BG_INPUT, fg="white", insertbackground="white", font=(FONT_FAMILY, 10), justify="right", width=24)
        ent_q.pack(side="right", fill="x", expand=True, padx=4, ipady=3)

        def _clear_filters():
            sec_filter_var.set(fa_str("همه بخش‌ها"))
            area_filter_var.set(fa_str("همه مناطق"))
            prio_filter_var.set(fa_str("همه اولویت‌ها"))
            q_var.set("")

        make_btn(
            filter_bar, text=fa_str("پاک کردن فیلتر"), bg=BTN_GRAY, fg="white",
            font=(FONT_FAMILY, 8, "bold"), padx=8, pady=4, radius=8, command=_clear_filters
        ).pack(side="left", padx=2)

        table_wrap = tk.Frame(win, bg=BG_PANEL, padx=10, pady=10, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        table_wrap.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        cols = ("sec_key", "rec_id", "section", "code", "fullname", "father", "nid", "phone", "plate", "area", "prio", "date")
        tv = ttk.Treeview(table_wrap, columns=cols, show="headings", selectmode="extended")
        tv.heading("sec_key", text="")
        tv.heading("rec_id", text=fa_str("شناسه ⇅"))
        tv.heading("section", text=fa_str("بخش اطلاعاتی ⇅"))
        tv.heading("code", text=fa_str("کد پرونده ⇅"))
        tv.heading("fullname", text=fa_str("نام و نام خانوادگی / عنوان ⇅"))
        tv.heading("father", text=fa_str("نام پدر ⇅"))
        tv.heading("nid", text=fa_str("کد ملی ⇅"))
        tv.heading("phone", text=fa_str("شماره تماس ⇅"))
        tv.heading("plate", text=fa_str("پلاک / ویژگی"))
        tv.heading("area", text=fa_str("محدوده / روستا ⇅"))
        tv.heading("prio", text=fa_str("سطح اولویت ⇅"))
        tv.heading("date", text=fa_str("تاریخ ثبت ⇅"))

        tv.column("sec_key", width=0, minwidth=0, stretch=False)
        tv.column("rec_id", width=58, anchor="center")
        tv.column("section", width=155, anchor="e")
        tv.column("code", width=78, anchor="center")
        tv.column("fullname", width=180, anchor="e")
        tv.column("father", width=95, anchor="e")
        tv.column("nid", width=100, anchor="center")
        tv.column("phone", width=110, anchor="center")
        tv.column("plate", width=140, anchor="center")
        tv.column("area", width=105, anchor="e")
        tv.column("prio", width=105, anchor="center")
        tv.column("date", width=95, anchor="center")

        setup_treeview_sorting(tv, numeric_cols=("rec_id", "code"))
        tv.tag_configure("prio_urgent", background="#3b1219", foreground="#fecaca")
        tv.tag_configure("prio_high", background="#362312", foreground="#fde68a")
        tv.tag_configure("prio_normal", background=BG_INPUT, foreground=FG_TEXT)

        ysb = ttk.Scrollbar(table_wrap, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=ysb.set)
        tv.pack(side="left", fill="both", expand=True)
        ysb.pack(side="right", fill="y")

        def _populate():
            if not tv.winfo_exists():
                return
            for it in tv.get_children():
                tv.delete(it)
            sel_sec = normalize_fa(sec_filter_var.get())
            sel_area = normalize_fa(area_filter_var.get())
            sel_prio = normalize_fa(prio_filter_var.get())
            q = normalize_fa(q_var.get()).lower()
            total_shown = 0

            conn = get_conn()
            try:
                cur = conn.cursor()
                for sec in SECTIONS:
                    if sel_sec != normalize_fa("همه بخش‌ها") and normalize_fa(sec["title"]) != sel_sec:
                        continue
                    cur.execute(f'SELECT * FROM "{sec["table"]}" ORDER BY id DESC')
                    for r in cur.fetchall():
                        rd = dict(r)
                        if sel_area != normalize_fa("همه مناطق"):
                            if normalize_fa(rd.get("بخش_یا_شهر_یا_روستا") or "") != sel_area:
                                continue
                        if sel_prio != normalize_fa("همه اولویت‌ها"):
                            if normalize_fa(rd.get("سطح_اولویت_و_خطر") or "") != sel_prio:
                                continue
                        cp = format_car_plate(rd)
                        mp = format_moto_plate(rd)
                        plate_or_feat = "  ||  ".join([x for x in (cp, mp) if x]) or rd.get("نشانه_ظاهری_و_تشخیصی") or "-"
                        fn = (
                            f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}".strip()
                            or rd.get("لقب_یا_نام_مستعار")
                            or rd.get("اسم_سلاح")
                            or rd.get("نام_مغازه")
                            or rd.get("نام_اداره_یا_شعبه")
                            or "-"
                        )
                        if q:
                            hay = normalize_fa(" ".join([str(v or "") for v in rd.values()] + [sec["title"], fn, cp, mp])).lower()
                            if not matches_multi_query(hay, q):
                                continue
                        total_shown += 1
                        prio_norm = normalize_fa(rd.get("سطح_اولویت_و_خطر") or "")
                        row_tag = "prio_urgent" if "بسیار بالا" in prio_norm else ("prio_high" if "بالا" in prio_norm else "prio_normal")
                        tv.insert(
                            "", "end",
                            tags=(row_tag,),
                            values=(
                                sec["key"],
                                to_fa_digits(rd["id"]),
                                fa_str(sec["title"]),
                                to_fa_digits(rd.get("کد_اختصاصی_بخش") or "-"),
                                fa_str(fn),
                                fa_str(rd.get("نام_پدر") or "-"),
                                to_fa_digits(rd.get("کد_ملی") or "-"),
                                to_fa_digits(rd.get("شماره_تماس") or "-"),
                                to_fa_digits(plate_or_feat),
                                fa_str(rd.get("بخش_یا_شهر_یا_روستا") or "-"),
                                fa_str(rd.get("سطح_اولویت_و_خطر") or "-"),
                                to_fa_digits((rd.get("تاریخ_ثبت") or "").split(" ")[0]),
                            )
                        )
            finally:
                conn.close()
            lbl_count.configure(text=fa_str(f"تعداد پرونده‌های نمایش‌داده‌شده: {to_fa_digits(total_shown)}"))

        def _get_selected_sec_and_id():
            sel = tv.selection()
            if not sel:
                messagebox.showinfo(fa_str("انتخاب پرونده"), fa_str("ابتدا یک پرونده را از لیست انتخاب کنید."))
                return None, None
            vals = tv.item(sel[0], "values")
            s_key = vals[0]
            r_id = int(to_en_digits(vals[1]))
            s_obj = next((s for s in SECTIONS if s["key"] == s_key), None)
            return s_obj, r_id

        def _open_selected():
            s_obj, r_id = _get_selected_sec_and_id()
            if s_obj:
                self._open_dossier_for_record(s_obj, r_id)

        def _edit_selected():
            s_obj, r_id = _get_selected_sec_and_id()
            if s_obj:
                win.destroy()
                self.jump_to_record(s_obj, r_id)

        def _log_event_selected():
            s_obj, r_id = _get_selected_sec_and_id()
            if not s_obj:
                return
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute(f'SELECT * FROM "{s_obj["table"]}" WHERE id = ?', (r_id,))
                fetched = cur.fetchone()
            finally:
                conn.close()
            if fetched:
                self.open_entity_events_window(override_sec=s_obj, override_row=dict(fetched))

        def _unified_selected():
            sel = tv.selection()
            if not sel:
                self.open_unified_entity_hub()
                return
            vals = tv.item(sel[0], "values")
            phone_v = str(vals[7] or "").strip()
            name_v = str(vals[4] or "").replace("-", "").strip()
            seed_q = phone_v if (phone_v and phone_v != "-") else name_v
            self.open_unified_entity_hub(initial_query=seed_q)

        def _delete_selected():
            sel = tv.selection()
            if not sel:
                messagebox.showinfo(fa_str("انتخاب پرونده"), fa_str("ابتدا یک یا چند پرونده را برای حذف انتخاب کنید."))
                return
            targets = []
            for s in sel:
                vals = tv.item(s, "values")
                s_obj = next((x for x in SECTIONS if x["key"] == vals[0]), None)
                r_id = int(to_en_digits(vals[1]))
                if s_obj:
                    targets.append((s_obj, r_id))
            if not targets:
                return
            msg = (
                f"آیا از حذف دائمی پرونده شماره {to_fa_digits(targets[0][1])} از بخش «{targets[0][0]['title']}» مطمئن هستید؟"
                if len(targets) == 1
                else f"آیا از حذف دائمی {to_fa_digits(len(targets))} پرونده انتخاب‌شده مطمئن هستید؟"
            )
            if not messagebox.askyesno(fa_str("تایید حذف پرونده"), fa_str(msg)):
                return
            conn = get_conn()
            try:
                cur = conn.cursor()
                for s_obj, r_id in targets:
                    cur.execute(f'DELETE FROM "{s_obj["table"]}" WHERE id = ?', (r_id,))
                    if s_obj["key"] == self.current_sec["key"] and self.editing_record_id == r_id:
                        self.reset_form()
                conn.commit()
            finally:
                conn.close()
            play_ui_sound("delete", self.sound_enabled)
            self.refresh_stats()
            _populate()
            self.set_status(f"{to_fa_digits(len(targets))} پرونده حذف شد.", "#f87171")

        def _export_shown_excel():
            items = tv.get_children()
            if not items:
                messagebox.showinfo(fa_str("بدون داده"), fa_str("هیچ پرونده‌ای در لیست فعلی برای خروجی اکسل وجود ندارد."))
                return
            rows_export = []
            for it in items:
                vals = tv.item(it, "values")
                rows_export.append({
                    "بخش اطلاعاتی": vals[2],
                    "کد پرونده": vals[3],
                    "نام و نام خانوادگی / عنوان": vals[4],
                    "نام پدر": vals[5],
                    "کد ملی": vals[6],
                    "شماره تماس": vals[7],
                    "پلاک / ویژگی": vals[8],
                    "محدوده / روستا": vals[9],
                    "سطح اولویت": vals[10],
                    "تاریخ ثبت": vals[11],
                })
            out_path = filedialog.asksaveasfilename(
                initialdir=EXPORTS_DIR,
                defaultextension=".xlsx",
                initialfile=f"Dossiers_List_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                filetypes=[(fa_str("فایل اکسل"), "*.xlsx")]
            )
            if out_path:
                pd.DataFrame(rows_export).to_excel(out_path, index=False)
                play_ui_sound("done", self.sound_enabled)
                messagebox.showinfo(fa_str("خروجی اکسل موفق"), fa_str(f"لیست پرونده‌ها در مسیر زیر ذخیره شد:\n{out_path}"))

        ctx_menu = tk.Menu(win, tearoff=0, bg=BG_CARD, fg=FG_TEXT, activebackground=BTN_BLUE, activeforeground="white", font=(FONT_FAMILY, 9))
        ctx_menu.add_command(label=fa_str("📄 مشاهده پرونده جامع"), command=_open_selected)
        ctx_menu.add_command(label=fa_str("✏️ ویرایش در فرم اصلی"), command=_edit_selected)
        ctx_menu.add_command(label=fa_str("🕒 ثبت لاگ تماس / تردد"), command=_log_event_selected)
        ctx_menu.add_command(label=fa_str("🧭 پروفایل واحد سوژه"), command=_unified_selected)
        ctx_menu.add_separator()
        ctx_menu.add_command(label=fa_str("🗑️ حذف پرونده(های) انتخابی"), command=_delete_selected)

        def _on_right_click(event):
            row_iid = tv.identify_row(event.y)
            if row_iid and row_iid not in tv.selection():
                tv.selection_set(row_iid)
            try:
                ctx_menu.tk_popup(event.x_root, event.y_root)
            finally:
                ctx_menu.grab_release()

        cb_sec.bind("<<ComboboxSelected>>", lambda e: _populate())
        cb_area.bind("<<ComboboxSelected>>", lambda e: _populate())
        cb_prio.bind("<<ComboboxSelected>>", lambda e: _populate())
        q_var.trace_add("write", lambda *a: _populate())
        tv.bind("<Double-1>", lambda e: _open_selected())
        tv.bind("<Button-3>", _on_right_click)
        tv.bind("<Delete>", lambda e: _delete_selected())

        foot = tk.Frame(win, bg=BG_PANEL, padx=14, pady=10, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        foot.pack(fill="x", padx=14, pady=(0, 12))

        make_btn(
            foot, text=fa_str("📄 مشاهده پرونده جامع"),
            bg=ACCENT_GOLD, fg="#090D16", font=(FONT_FAMILY, 10, "bold"),
            padx=14, pady=6, radius=8, command=_open_selected
        ).pack(side="right", padx=4)

        make_btn(
            foot, text=fa_str("✏️ باز کردن و ویرایش در فرم اصلی"),
            bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 10, "bold"),
            padx=14, pady=6, radius=8, command=_edit_selected
        ).pack(side="right", padx=4)

        make_btn(
            foot, text=fa_str("🕒 ثبت لاگ تماس/تردد"),
            bg=BTN_AMBER, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=12, pady=6, radius=8, command=_log_event_selected
        ).pack(side="right", padx=4)

        make_btn(
            foot, text=fa_str("🧭 پروفایل واحد سوژه"),
            bg=BTN_TEAL, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=12, pady=6, radius=8, command=_unified_selected
        ).pack(side="right", padx=4)

        make_btn(
            foot, text=fa_str("📤 خروجی اکسل لیست"),
            bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=12, pady=6, radius=8, command=_export_shown_excel
        ).pack(side="left", padx=4)

        make_btn(
            foot, text=fa_str("🗑️ حذف پرونده"),
            bg=BTN_RED, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=12, pady=6, radius=8, command=_delete_selected
        ).pack(side="left", padx=4)

        make_btn(
            foot, text=fa_str("بستن صفحه"),
            bg=BTN_GRAY, fg="white", font=(FONT_FAMILY, 9, "bold"),
            padx=12, pady=6, radius=8, command=win.destroy
        ).pack(side="left", padx=4)

        _populate()
        ent_q.focus_set()

    def switch_section(self, sec):
        self.current_sec = sec
        self.editing_record_id = None
        self.app_cfg["last_section_key"] = sec["key"]
        save_app_config(self.app_cfg)
        for k, b in self.tab_buttons.items():
            if k == sec["key"]:
                b.configure(bg=ACCENT_GOLD, fg="#090D16")
            else:
                b.configure(bg=BG_PANEL, fg=FG_TEXT)
        self.build_dynamic_form()
        self.reset_form()
        play_ui_sound("click", self.sound_enabled)
        self.refresh_stats()
        self.set_status(f"بخش «{self.current_sec['title']}» فعال شد.", ACCENT_GOLD)

    def get_next_section_code(self):
        conn = get_conn()
        try:
            cur = conn.cursor()
            tbl = self.current_sec["table"]
            min_c = self.current_sec["min_code"]
            max_c = self.current_sec["max_code"]
            cur.execute(f'SELECT "کد_اختصاصی_بخش" FROM "{tbl}"')
            max_found = self.current_sec["start_code"] - 1
            for row in cur.fetchall():
                val = normalize_fa(row[0] or "")
                if val.isdigit():
                    num = int(val)
                    if min_c <= num <= max_c and num > max_found:
                        max_found = num
            return str(max_found + 1)
        finally:
            conn.close()

    def build_dynamic_form(self):
        for w in self.form_container.winfo_children():
            w.destroy()
        self.widgets.clear()

        top_grid = tk.Frame(self.form_container, bg=BG_PANEL)
        top_grid.pack(fill="x", padx=8, pady=4)

        photo_card = tk.Frame(top_grid, bg=BG_CARD, bd=0, highlightthickness=1, highlightbackground=ACCENT_GOLD, padx=12, pady=12)
        photo_card.pack(side="left", anchor="n", padx=(6, 18), pady=4)

        tk.Label(photo_card, text=fa_str("عکس شناسایی (۳×۴ پرتره)"), bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 10, "bold")).pack(pady=(0, 6))

        self.lbl_photo_box = tk.Label(
            photo_card, text=fa_str("بدون عکس\n(انتخاب از سیستم)"),
            bg=BG_INPUT, fg=FG_MUTED, font=(FONT_FAMILY, 10),
            width=24, height=12
        )
        self.lbl_photo_box.pack(pady=4)

        make_btn(
            photo_card, text=fa_str("انتخاب / تغییر عکس"), bg=BTN_BLUE, fg="white",
            font=(FONT_FAMILY, 9, "bold"), padx=10, pady=4,
            command=self.choose_photo
        ).pack(fill="x", pady=(6, 3))

        make_btn(
            photo_card, text=fa_str("حذف عکس"), bg=BTN_GRAY, fg="white",
            font=(FONT_FAMILY, 9), padx=10, pady=3,
            command=self.clear_photo
        ).pack(fill="x")

        fields_col = tk.Frame(top_grid, bg=BG_PANEL)
        fields_col.pack(side="right", fill="both", expand=True)

        all_fields = list(COMMON_FIELDS) + list(self.current_sec["extra_fields"])
        for f_name, f_label, f_type, f_opts in all_fields:
            row_f = tk.Frame(fields_col, bg=BG_PANEL)
            row_f.pack(fill="x", pady=3)

            lbl = tk.Label(
                row_f, text=fa_str(": " + f_label), bg=BG_PANEL, fg=FG_TEXT,
                font=(FONT_FAMILY, 10, "bold"), width=28, anchor="e", justify="right"
            )
            lbl.pack(side="right", padx=(8, 4))

            if f_type == "combo":
                var = tk.StringVar()
                var.trace_add("write", lambda *a: self.update_completeness_indicator())
                cb = ttk.Combobox(
                    row_f, textvariable=var, values=[fa_str(x) for x in f_opts],
                    font=(FONT_FAMILY, 10), justify="right", style="RTL.TCombobox"
                )
                cb.pack(side="right", fill="x", expand=True)
                self.widgets[f_name] = ("combo", var, cb)
            elif f_type == "text":
                txt = make_rtl_text(
                    row_f, bg=BG_INPUT, fg="white", font=(FONT_FAMILY, 10), height=3,
                    padx=8, pady=4, wrap="word", show_guide=True, guide_max_chars=74
                )
                txt.pack_widget(side="right", fill="x", expand=True)
                txt.bind("<KeyRelease>", lambda event: self.update_completeness_indicator(), add="+")
                self.widgets[f_name] = ("text", txt)
            else:
                var = tk.StringVar()
                var.trace_add("write", lambda *a: self.update_completeness_indicator())
                suggest_fields = {
                    "منبع_اطلاعات_و_تاریخ_گزارش",
                    "پاتوق_یا_محدوده_فعالیت", "نوع_سابقه_و_شرارت", "اسم_سلاح",
                    "شغل_و_محل_کار", "عنوان_یا_جایگاه", "صنف_و_نوع_فعالیت"
                }
                if f_name == "تاریخ_بازبینی_مجدد":
                    make_btn(
                        row_f, text=fa_str("تقویم خورشیدی"), bg=BTN_TEAL, fg="white",
                        font=(FONT_FAMILY, 9, "bold"), padx=10, pady=4, radius=9,
                        command=lambda v=var: open_jalali_calendar_dialog(
                            self, v, mode="date", title="انتخاب تاریخ خورشیدی بازبینی مجدد"
                        )
                    ).pack(side="left", padx=(0, 6))
                    ent = tk.Entry(
                        row_f, textvariable=var, bg=BG_INPUT, fg=ACCENT_CREAM, insertbackground="white",
                        font=(FONT_FAMILY, 10, "bold"), justify="right", highlightthickness=1, highlightbackground=BORDER_SUBTLE, relief="flat"
                    )
                    ent.pack(side="right", fill="x", expand=True, ipady=4)
                    self.widgets[f_name] = ("entry", var, ent)
                elif f_name == "منبع_اطلاعات_و_تاریخ_گزارش":
                    make_btn(
                        row_f, text=fa_str("تقویم خورشیدی"), bg=BTN_AMBER, fg="white",
                        font=(FONT_FAMILY, 9, "bold"), padx=10, pady=4, radius=9,
                        command=lambda v=var: open_jalali_calendar_dialog(
                            self, v, mode="source_with_date", title="درج تاریخ خورشیدی گزارش"
                        )
                    ).pack(side="left", padx=(0, 6))
                    cb_s = ttk.Combobox(
                        row_f, textvariable=var, values=[],
                        font=(FONT_FAMILY, 10), justify="right", style="RTL.TCombobox"
                    )
                    cb_s.bind("<Button-1>", lambda e, fn=f_name, w=cb_s: w.configure(values=get_field_suggestions(fn)), add="+")
                    cb_s.pack(side="right", fill="x", expand=True)
                    self.widgets[f_name] = ("combo", var, cb_s)
                elif f_name in suggest_fields:
                    cb_s = ttk.Combobox(
                        row_f, textvariable=var, values=[],
                        font=(FONT_FAMILY, 10), justify="right", style="RTL.TCombobox"
                    )
                    cb_s.bind("<Button-1>", lambda e, fn=f_name, w=cb_s: w.configure(values=get_field_suggestions(fn)), add="+")
                    cb_s.pack(side="right", fill="x", expand=True)
                    self.widgets[f_name] = ("combo", var, cb_s)
                else:
                    ent = tk.Entry(
                        row_f, textvariable=var, bg=BG_INPUT, fg="white", insertbackground="white",
                        font=(FONT_FAMILY, 10), justify="right", highlightthickness=1, highlightbackground=BORDER_SUBTLE, relief="flat"
                    )
                    ent.pack(side="right", fill="x", expand=True, ipady=4)
                    self.widgets[f_name] = ("entry", var, ent)

        if self.current_sec["has_vehicle"]:
            self.show_second_car = False
            self.show_second_moto = False

            veh_box = tk.LabelFrame(
                self.form_container,
                text=fa_str(" مشخصات وسیله نقلیه و پلاک "),
                bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 10, "bold"),
                padx=12, pady=10
            )
            veh_box.pack(fill="x", padx=12, pady=10)

            sel_row = tk.Frame(veh_box, bg=BG_PANEL)
            sel_row.pack(fill="x", pady=4)
            tk.Label(sel_row, text=fa_str(": نوع وسیله نقلیه"), bg=BG_PANEL, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold"), width=20, anchor="e").pack(side="right", padx=6)

            v_type_var = tk.StringVar(value=fa_str("خودرو"))
            v_combo = ttk.Combobox(
                sel_row, textvariable=v_type_var,
                values=[fa_str(x) for x in ["خودرو", "موتورسیکلت", "هر دو (خودرو و موتور)", "فاقد وسیله نقلیه"]],
                font=(FONT_FAMILY, 10, "bold"), justify="right", width=32, state="readonly", style="RTL.TCombobox"
            )
            v_combo.pack(side="right", padx=6)
            self.widgets["نوع_وسیله_نقلیه"] = ("combo", v_type_var, v_combo)

            def _build_ir_flag_strip(parent):
                strip = tk.Frame(parent, bg="#003399", width=44)
                strip.pack(side="left", fill="y")
                strip.pack_propagate(False)
                flag_box = tk.Frame(strip, bg="#003399", pady=4)
                flag_box.pack(side="top", fill="x", padx=5)
                tk.Frame(flag_box, bg="#239f40", height=5).pack(fill="x")
                tk.Frame(flag_box, bg="#ffffff", height=5).pack(fill="x")
                tk.Frame(flag_box, bg="#da0000", height=5).pack(fill="x")
                tk.Label(
                    strip, text="I.R.\nIRAN", bg="#003399", fg="#ffffff",
                    font=("Arial", 7, "bold"), justify="left", anchor="sw"
                ).pack(side="bottom", fill="x", padx=4, pady=(0, 3))

            def _build_car_block(parent, suffix, title_text, with_plus_btn=False):
                card = tk.Frame(parent, bg=BG_CARD, padx=10, pady=8, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
                hdr = tk.Frame(card, bg=BG_CARD)
                hdr.pack(fill="x", pady=(0, 6))
                tk.Label(hdr, text=fa_str(title_text), bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 10, "bold")).pack(side="right")

                btn_ref = None
                if with_plus_btn:
                    btn_ref = make_btn(
                        hdr, text=fa_str("+ افزودن پلاک خودرو دوم"), bg=BTN_GREEN, fg="white",
                        font=(FONT_FAMILY, 9, "bold"), padx=10, pady=2,
                        command=self.toggle_second_car_block
                    )
                    btn_ref.pack(side="left", padx=4)

                r_car1 = tk.Frame(card, bg=BG_CARD)
                r_car1.pack(fill="x", pady=3)
                for fname, flabel in [
                    (f"نوع_و_مدل_خودرو{suffix}", "نوع و مدل خودرو:"),
                    (f"رنگ_خودرو{suffix}", "رنگ خودرو:"),
                    (f"سال_ساخت_خودرو{suffix}", "سال ساخت:")
                ]:
                    v = tk.StringVar()
                    tk.Label(r_car1, text=fa_str(flabel), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold")).pack(side="right", padx=4)
                    e = tk.Entry(r_car1, textvariable=v, bg=BG_INPUT, fg="white", insertbackground="white", font=(FONT_FAMILY, 10), width=18, justify="right")
                    e.pack(side="right", padx=6, ipady=2)
                    self.widgets[fname] = ("entry", v, e)

                r_car_plate = tk.Frame(card, bg=BG_CARD)
                r_car_plate.pack(fill="x", pady=6)
                tk.Label(r_car_plate, text=fa_str(": پلاک خودرو"), bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold")).pack(side="right", padx=(8, 4))

                plate_outer = tk.Frame(r_car_plate, bg="#000000", bd=2, relief="solid", height=68)
                plate_outer.pack(side="right", padx=4)

                _build_ir_flag_strip(plate_outer)

                main_body = tk.Frame(plate_outer, bg="#ffffff", padx=8, pady=4)
                main_body.pack(side="left", fill="y")

                v_p2 = tk.StringVar()
                e_p2 = tk.Entry(
                    main_body, textvariable=v_p2, bg="#f1f5f9", fg="#000000", insertbackground="#000000",
                    font=(FONT_FAMILY, 16, "bold"), width=3, justify="center", relief="solid", bd=1
                )
                e_p2.pack(side="left", padx=4, ipady=4)
                self.widgets[f"پلاک_خودرو{suffix}_دو_رقم"] = ("entry", v_p2, e_p2)

                v_plet = tk.StringVar()
                cb_plet = ttk.Combobox(
                    main_body, textvariable=v_plet, values=PLATE_LETTERS,
                    font=(FONT_FAMILY, 13, "bold"), width=4, justify="center", style="RTL.TCombobox"
                )
                cb_plet.pack(side="left", padx=4, ipady=3)
                self.widgets[f"پلاک_خودرو{suffix}_حرف"] = ("combo", v_plet, cb_plet)

                v_p3 = tk.StringVar()
                e_p3 = tk.Entry(
                    main_body, textvariable=v_p3, bg="#f1f5f9", fg="#000000", insertbackground="#000000",
                    font=(FONT_FAMILY, 16, "bold"), width=4, justify="center", relief="solid", bd=1
                )
                e_p3.pack(side="left", padx=4, ipady=4)
                self.widgets[f"پلاک_خودرو{suffix}_سه_رقم"] = ("entry", v_p3, e_p3)

                tk.Frame(plate_outer, bg="#000000", width=2).pack(side="left", fill="y")

                iran_box = tk.Frame(plate_outer, bg="#ffffff", padx=8, pady=2)
                iran_box.pack(side="left", fill="y")
                tk.Label(iran_box, text=fa_str("ایران"), bg="#ffffff", fg="#000000", font=(FONT_FAMILY, 9, "bold")).pack(side="top")
                v_piran = tk.StringVar()
                e_piran = tk.Entry(
                    iran_box, textvariable=v_piran, bg="#f1f5f9", fg="#000000", insertbackground="#000000",
                    font=(FONT_FAMILY, 14, "bold"), width=3, justify="center", relief="solid", bd=1
                )
                e_piran.pack(side="bottom", pady=(0, 3), ipady=1)
                self.widgets[f"پلاک_خودرو{suffix}_ایران_کد"] = ("entry", v_piran, e_piran)

                bind_plate_autofocus(e_p2, v_p2, max_len=2, next_widget=cb_plet, prev_widget=None, digits_only=True)
                cb_plet.bind("<<ComboboxSelected>>", lambda e, nw=e_p3: nw.focus_set(), add="+")
                bind_plate_autofocus(cb_plet, v_plet, max_len=1, next_widget=e_p3, prev_widget=e_p2, digits_only=False)
                bind_plate_autofocus(e_p3, v_p3, max_len=3, next_widget=e_piran, prev_widget=cb_plet, digits_only=True)
                bind_plate_autofocus(e_piran, v_piran, max_len=2, next_widget=None, prev_widget=e_p3, digits_only=True)

                return card, btn_ref

            def _build_moto_block(parent, suffix, title_text, with_plus_btn=False):
                card = tk.Frame(parent, bg=BG_CARD, padx=10, pady=8, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
                hdr = tk.Frame(card, bg=BG_CARD)
                hdr.pack(fill="x", pady=(0, 6))
                tk.Label(hdr, text=fa_str(title_text), bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 10, "bold")).pack(side="right")

                btn_ref = None
                if with_plus_btn:
                    btn_ref = make_btn(
                        hdr, text=fa_str("+ افزودن پلاک موتور دوم"), bg=BTN_GREEN, fg="white",
                        font=(FONT_FAMILY, 9, "bold"), padx=10, pady=2,
                        command=self.toggle_second_moto_block
                    )
                    btn_ref.pack(side="left", padx=4)

                r_m1 = tk.Frame(card, bg=BG_CARD)
                r_m1.pack(fill="x", pady=3)

                tk.Label(r_m1, text=fa_str(": سبک موتور"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold")).pack(side="right", padx=4)
                v_mtype = tk.StringVar()
                cb_mtype = ttk.Combobox(
                    r_m1, textvariable=v_mtype, values=[fa_str(x) for x in MOTO_TYPES],
                    font=(FONT_FAMILY, 10), width=16, justify="right", style="RTL.TCombobox"
                )
                cb_mtype.pack(side="right", padx=6)
                self.widgets[f"نوع_و_سبک_موتور{suffix}"] = ("combo", v_mtype, cb_mtype)

                for fname, flabel in [
                    (f"رنگ_موتور{suffix}", "رنگ موتور:"),
                    (f"سال_یا_مدل_موتور{suffix}", "سال / مدل:")
                ]:
                    v = tk.StringVar()
                    tk.Label(r_m1, text=fa_str(flabel), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold")).pack(side="right", padx=4)
                    e = tk.Entry(r_m1, textvariable=v, bg=BG_INPUT, fg="white", insertbackground="white", font=(FONT_FAMILY, 10), width=16, justify="right")
                    e.pack(side="right", padx=6, ipady=2)
                    self.widgets[fname] = ("entry", v, e)

                r_m_plate = tk.Frame(card, bg=BG_CARD)
                r_m_plate.pack(fill="x", pady=6)
                tk.Label(r_m_plate, text=fa_str(": پلاک موتورسیکلت"), bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold")).pack(side="right", padx=(8, 4))

                moto_outer = tk.Frame(r_m_plate, bg="#000000", bd=2, relief="solid")
                moto_outer.pack(side="right", padx=4)

                moto_top_row = tk.Frame(moto_outer, bg="#ffffff")
                moto_top_row.pack(side="top", fill="x")
                _build_ir_flag_strip(moto_top_row)

                top_digits_wrap = tk.Frame(moto_top_row, bg="#ffffff", padx=18, pady=5)
                top_digits_wrap.pack(side="left", fill="both", expand=True)
                v_mtop = tk.StringVar()
                e_mtop = tk.Entry(
                    top_digits_wrap, textvariable=v_mtop, bg="#f1f5f9", fg="#000000", insertbackground="#000000",
                    font=(FONT_FAMILY, 16, "bold"), width=5, justify="center", relief="solid", bd=1
                )
                e_mtop.pack(ipady=2)
                self.widgets[f"پلاک_موتور{suffix}_بالا"] = ("entry", v_mtop, e_mtop)

                moto_bot_row = tk.Frame(moto_outer, bg="#ffffff", padx=14, pady=5)
                moto_bot_row.pack(side="top", fill="x")
                v_mbot = tk.StringVar()
                e_mbot = tk.Entry(
                    moto_bot_row, textvariable=v_mbot, bg="#f1f5f9", fg="#000000", insertbackground="#000000",
                    font=(FONT_FAMILY, 17, "bold"), width=8, justify="center", relief="solid", bd=1
                )
                e_mbot.pack(ipady=2)
                self.widgets[f"پلاک_موتور{suffix}_پایین"] = ("entry", v_mbot, e_mbot)

                bind_plate_autofocus(e_mtop, v_mtop, max_len=3, next_widget=e_mbot, prev_widget=None, digits_only=True)
                bind_plate_autofocus(e_mbot, v_mbot, max_len=5, next_widget=None, prev_widget=e_mtop, digits_only=True)

                return card, btn_ref

            self.car_group = tk.Frame(veh_box, bg=BG_PANEL)
            self.car_frame, self.btn_add_car2 = _build_car_block(
                self.car_group, "", "مشخصات خودرو اول و پلاک خودرویی", with_plus_btn=True
            )
            self.car_frame.pack(fill="x", pady=3)
            self.car2_frame, _ = _build_car_block(
                self.car_group, "_دوم", "مشخصات خودرو دوم و پلاک خودرویی دوم", with_plus_btn=False
            )

            self.moto_group = tk.Frame(veh_box, bg=BG_PANEL)
            self.moto_frame, self.btn_add_moto2 = _build_moto_block(
                self.moto_group, "", "مشخصات موتورسیکلت اول و پلاک موتوری", with_plus_btn=True
            )
            self.moto_frame.pack(fill="x", pady=3)
            self.moto2_frame, _ = _build_moto_block(
                self.moto_group, "_دوم", "مشخصات موتورسیکلت دوم و پلاک موتوری دوم", with_plus_btn=False
            )

            v_combo.bind("<<ComboboxSelected>>", lambda e: self.toggle_vehicle_frames())
            self.toggle_vehicle_frames()

    def toggle_second_car_block(self):
        if not self.current_sec["has_vehicle"]:
            return
        self.show_second_car = not self.show_second_car
        if self.show_second_car:
            self.car2_frame.pack(fill="x", pady=(4, 2))
            self.btn_add_car2.configure(text=fa_str("- بستن خودرو دوم"), bg=BTN_GRAY)
        else:
            self.car2_frame.pack_forget()
            self.btn_add_car2.configure(text=fa_str("+ افزودن پلاک خودرو دوم"), bg=BTN_GREEN)

    def toggle_second_moto_block(self):
        if not self.current_sec["has_vehicle"]:
            return
        self.show_second_moto = not self.show_second_moto
        if self.show_second_moto:
            self.moto2_frame.pack(fill="x", pady=(4, 2))
            self.btn_add_moto2.configure(text=fa_str("- بستن موتور دوم"), bg=BTN_GRAY)
        else:
            self.moto2_frame.pack_forget()
            self.btn_add_moto2.configure(text=fa_str("+ افزودن پلاک موتور دوم"), bg=BTN_GREEN)

    def toggle_vehicle_frames(self):
        if not self.current_sec["has_vehicle"]:
            return
        val = normalize_fa(self.widgets["نوع_وسیله_نقلیه"][1].get())
        self.car_group.pack_forget()
        self.moto_group.pack_forget()
        if val == "خودرو":
            self.car_group.pack(fill="x", pady=4)
        elif val == "موتورسیکلت":
            self.moto_group.pack(fill="x", pady=4)
        elif "هر دو" in val:
            self.car_group.pack(fill="x", pady=4)
            self.moto_group.pack(fill="x", pady=4)

        if self.show_second_car:
            self.car2_frame.pack(fill="x", pady=(4, 2))
            self.btn_add_car2.configure(text=fa_str("- بستن خودرو دوم"), bg=BTN_GRAY)
        else:
            self.car2_frame.pack_forget()
            self.btn_add_car2.configure(text=fa_str("+ افزودن پلاک خودرو دوم"), bg=BTN_GREEN)

        if self.show_second_moto:
            self.moto2_frame.pack(fill="x", pady=(4, 2))
            self.btn_add_moto2.configure(text=fa_str("- بستن موتور دوم"), bg=BTN_GRAY)
        else:
            self.moto2_frame.pack_forget()
            self.btn_add_moto2.configure(text=fa_str("+ افزودن پلاک موتور دوم"), bg=BTN_GREEN)

    def update_completeness_indicator(self):
        if not self.widgets:
            return
        key_fields = [
            "نام", "نام_خانوادگی", "لقب_یا_نام_مستعار", "شماره_تماس",
            "بخش_یا_شهر_یا_روستا", "محل_زندگی_و_آدرس", "منبع_اطلاعات_و_تاریخ_گزارش",
            "نشانه_ظاهری_و_تشخیصی"
        ]
        filled = 0
        total = len(key_fields) + 1
        for kf in key_fields:
            if kf in self.widgets:
                item = self.widgets[kf]
                val = item[1].get("1.0", "end").strip() if item[0] == "text" else item[1].get().strip()
                if val:
                    filled += 1
        if self.current_photo_path:
            filled += 1
        pct = int((filled / total) * 100)
        color = "#34d399" if pct >= 70 else ("#fbbf24" if pct >= 40 else "#f87171")
        self.lbl_completeness.configure(text=fa_str(f"غنای اطلاعات پرونده فعلی: {pct}٪"), fg=color)

    def copy_common_from_previous(self):
        if not self.last_saved_snapshot:
            messagebox.showinfo(fa_str("رکورد قبلی موجود نیست"), fa_str("ابتدا یک رکورد ثبت کنید تا مشخصات مشترک آن برای نفر بعدی قابل کپی باشد."))
            return
        shared_keys = [
            "کد_ارجاع_یا_پیوند", "استان", "شهرستان", "بخش_یا_شهر_یا_روستا",
            "وضعیت_راستی_آزمایی", "منبع_اطلاعات_و_تاریخ_گزارش", "سطح_اولویت_و_خطر"
        ]
        for k in shared_keys:
            if k in self.widgets and k in self.last_saved_snapshot:
                self.widgets[k][1].set(to_fa_digits(self.last_saved_snapshot[k]))
        messagebox.showinfo(fa_str("کپی انجام شد"), fa_str("کد پیوند، منطقه/روستا، منبع گزارش و اولویت از آخرین رکورد کپی شد."))

    def choose_photo(self):
        path = filedialog.askopenfilename(
            title=fa_str("انتخاب عکس شناسایی فرد / مورد"),
            filetypes=[(fa_str("تصاویر"), "*.jpg *.jpeg *.png *.bmp *.webp"), (fa_str("همه فایل‌ها"), "*.*")]
        )
        if not path:
            return
        ext = os.path.splitext(path)[1].lower()
        new_name = f"{self.current_sec['key']}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
        dest = os.path.join(PHOTOS_DIR, new_name)
        try:
            shutil.copy2(path, dest)
            self.current_photo_path = os.path.join("photos", new_name)
            self.render_photo_preview(dest)
            self.update_completeness_indicator()
        except Exception as e:
            messagebox.showerror(fa_str("خطا در کپی عکس"), fa_str(str(e)))

    def clear_photo(self):
        self.current_photo_path = ""
        self.photo_preview_ref = None
        self.lbl_photo_box.configure(image="", text=fa_str("بدون عکس\n(انتخاب از سیستم)"), width=24, height=12)
        self.update_completeness_indicator()

    def render_photo_preview(self, full_path):
        if not full_path or not os.path.exists(full_path):
            self.clear_photo()
            return
        if HAS_PIL:
            try:
                self.photo_preview_ref = None
                img = Image.open(full_path)
                img.thumbnail((185, 225))
                self.photo_preview_ref = ImageTk.PhotoImage(img)
                self.lbl_photo_box.configure(image=self.photo_preview_ref, text="", width=185, height=225)
                return
            except Exception:
                pass
        self.lbl_photo_box.configure(image="", text=fa_str(f"عکس انتخاب شد:\n{os.path.basename(full_path)}"), width=24, height=12)

    def reset_form(self):
        self.editing_record_id = None
        self.lbl_mode_badge.configure(text=fa_str("حالت: ثبت رکورد جدید"), bg=BTN_GREEN)
        for fname, item in self.widgets.items():
            if item[0] == "text":
                item[1].delete("1.0", "end")
            else:
                item[1].set("")

        if "کد_اختصاصی_بخش" in self.widgets:
            self.widgets["کد_اختصاصی_بخش"][1].set(to_fa_digits(self.get_next_section_code()))
        if "استان" in self.widgets:
            self.widgets["استان"][1].set(fa_str("اصفهان"))
        if "شهرستان" in self.widgets:
            self.widgets["شهرستان"][1].set(fa_str("کاشان"))
        if "بخش_یا_شهر_یا_روستا" in self.widgets:
            self.widgets["بخش_یا_شهر_یا_روستا"][1].set(fa_str("نیاسر"))
        if "وضعیت_راستی_آزمایی" in self.widgets:
            self.widgets["وضعیت_راستی_آزمایی"][1].set(fa_str("تاییدشده میدانی"))
        if "نسبت_یا_ارتباط_مالک_و_راننده" in self.widgets:
            self.widgets["نسبت_یا_ارتباط_مالک_و_راننده"][1].set(fa_str("خود مالک راننده است"))
        if "وضعیت_پلاک_و_تردد" in self.widgets:
            self.widgets["وضعیت_پلاک_و_تردد"][1].set(fa_str("پلاک اصلی و فعال"))
        if "سطح_اولویت_و_خطر" in self.widgets:
            self.widgets["سطح_اولویت_و_خطر"][1].set(fa_str("متوسط"))
        if self.current_sec["has_vehicle"] and "نوع_وسیله_نقلیه" in self.widgets:
            self.show_second_car = False
            self.show_second_moto = False
            self.widgets["نوع_وسیله_نقلیه"][1].set(fa_str("خودرو"))
            self.toggle_vehicle_frames()

        self.clear_photo()
        self.update_completeness_indicator()

    def collect_form_data(self):
        data = {}
        for fname, item in self.widgets.items():
            if item[0] == "text":
                raw_t = item[1].get("1.0", "end").replace("\u200f", "").strip()
                data[fname] = wrap_fa_text(to_fa_digits(raw_t), max_chars=74)
            else:
                val_clean = item[1].get().replace("\u200f", "").strip()
                if fname in ("شماره_تماس", "شماره_تماس_دوم"):
                    norm_ph = normalize_phone_number(val_clean)
                    val_clean = norm_ph if norm_ph else val_clean
                data[fname] = to_fa_digits(val_clean)

        if self.current_sec.get("has_vehicle"):
            v_type = normalize_fa(data.get("نوع_وسیله_نقلیه", ""))
            has_car = (v_type == "خودرو") or ("هر دو" in v_type)
            has_moto = (v_type == "موتورسیکلت") or ("هر دو" in v_type)
            car_keys = [
                "نوع_و_مدل_خودرو", "رنگ_خودرو", "سال_ساخت_خودرو",
                "پلاک_خودرو_دو_رقم", "پلاک_خودرو_حرف", "پلاک_خودرو_سه_رقم", "پلاک_خودرو_ایران_کد",
                "نوع_و_مدل_خودرو_دوم", "رنگ_خودرو_دوم", "سال_ساخت_خودرو_دوم",
                "پلاک_خودرو_دوم_دو_رقم", "پلاک_خودرو_دوم_حرف", "پلاک_خودرو_دوم_سه_رقم", "پلاک_خودرو_دوم_ایران_کد",
            ]
            moto_keys = [
                "نوع_و_سبک_موتور", "رنگ_موتور", "سال_یا_مدل_موتور",
                "پلاک_موتور_بالا", "پلاک_موتور_پایین",
                "نوع_و_سبک_موتور_دوم", "رنگ_موتور_دوم", "سال_یا_مدل_موتور_دوم",
                "پلاک_موتور_دوم_بالا", "پلاک_موتور_دوم_پایین",
            ]
            if not has_car:
                for ck in car_keys:
                    if ck in data:
                        data[ck] = ""
            if not has_moto:
                for mk in moto_keys:
                    if mk in data:
                        data[mk] = ""

        data["مسیر_عکس"] = self.current_photo_path
        return data

    @staticmethod
    def _build_candidate_where(data, cols_set):
        clauses = []
        params = []

        raw_phones = [data.get("شماره_تماس", ""), data.get("شماره_تماس_دوم", "")]
        phone_variants = set()
        for rp in raw_phones:
            np = normalize_phone_number(rp) or normalize_fa(rp)
            if np:
                phone_variants.add(np)
                phone_variants.add(to_fa_digits(np))
        for pcol in ("شماره_تماس", "شماره_تماس_دوم"):
            if pcol in cols_set and phone_variants:
                ph_list = sorted(phone_variants)
                placeholders = ", ".join("?" for _ in ph_list)
                clauses.append(f'"{pcol}" IN ({placeholders})')
                params.extend(ph_list)

        nid_raw = (data.get("کد_ملی") or "").strip()
        nid_norm = normalize_fa(nid_raw)
        nid_digits = re.sub(r"\D", "", nid_norm)
        if "کد_ملی" in cols_set and len(nid_digits) >= 5:
            nid_vars = sorted({nid_raw, nid_norm, nid_digits, to_fa_digits(nid_digits)})
            placeholders = ", ".join("?" for _ in nid_vars)
            clauses.append(f'("کد_ملی" IN ({placeholders}) OR "کد_ملی" LIKE ? OR "کد_ملی" LIKE ?)')
            params.extend(nid_vars)
            params.extend([f"%{nid_digits}%", f"%{to_fa_digits(nid_digits)}%"])

        zip_digits = re.sub(r"\D", "", normalize_fa(data.get("کد_پستی") or ""))
        if "کد_پستی" in cols_set and len(zip_digits) >= 5:
            z_vars = sorted({zip_digits, to_fa_digits(zip_digits)})
            placeholders = ", ".join("?" for _ in z_vars)
            clauses.append(f'"کد_پستی" IN ({placeholders})')
            params.extend(z_vars)

        ref_raw = (data.get("کد_ارجاع_یا_پیوند") or "").strip()
        ref_norm = normalize_fa(ref_raw)
        if "کد_ارجاع_یا_پیوند" in cols_set and ref_norm:
            ref_vars = sorted({ref_raw, ref_norm, to_fa_digits(ref_norm)})
            placeholders = ", ".join("?" for _ in ref_vars)
            clauses.append(f'("کد_ارجاع_یا_پیوند" IN ({placeholders}) OR "کد_ارجاع_یا_پیوند" LIKE ? OR "کد_ارجاع_یا_پیوند" LIKE ?)')
            params.extend(ref_vars)
            params.extend([f"%{ref_norm}%", f"%{to_fa_digits(ref_norm)}%"])

        last_name = re.sub(r"\([^)]*\)", "", normalize_fa(data.get("نام_خانوادگی", ""))).strip()
        if "نام_خانوادگی" in cols_set and len(last_name) >= 3:
            clauses.append('"نام_خانوادگی" LIKE ?')
            params.append(f"%{last_name}%")

        first_name = re.sub(r"\([^)]*\)", "", normalize_fa(data.get("نام", ""))).strip()
        if "نام" in cols_set and len(first_name) >= 2:
            clauses.append('"نام" LIKE ?')
            params.append(f"%{first_name}%")

        for af in ASSOCIATE_FIELDS:
            if af in cols_set:
                for assoc_tok in list(extract_associates_set(data.get(af, "")))[:6]:
                    if len(assoc_tok) >= 3:
                        clauses.append(f'"{af}" LIKE ?')
                        params.append(f"%{assoc_tok}%")

        if not clauses:
            return None, []
        return " OR ".join(clauses), params

    def find_cross_matches(self, data, exclude_table=None, exclude_id=None):
        matches = []
        phones = {
            normalize_phone_number(data.get("شماره_تماس", "")) or normalize_fa(data.get("شماره_تماس", "")),
            normalize_phone_number(data.get("شماره_تماس_دوم", "")) or normalize_fa(data.get("شماره_تماس_دوم", ""))
        } - {""}
        national_id = normalize_fa(data.get("کد_ملی", ""))
        zip_code = re.sub(r"\D", "", normalize_fa(data.get("کد_پستی", "")))
        ref_code = normalize_fa(data.get("کد_ارجاع_یا_پیوند", ""))
        full_name = re.sub(r"\([^)]*\)", "", normalize_fa(f"{data.get('نام', '')} {data.get('نام_خانوادگی', '')}")).strip()
        person_tokens = get_person_tokens(data.get("نام", ""), data.get("نام_خانوادگی", ""))
        has_any_car_plate = bool(normalize_fa(format_single_car_plate(data, "")) or normalize_fa(format_single_car_plate(data, "_دوم")))
        has_any_moto_plate = bool(normalize_fa(format_single_moto_plate(data, "")) or normalize_fa(format_single_moto_plate(data, "_دوم")))

        cur_assoc_set = set()
        for af in ASSOCIATE_FIELDS:
            if af in data:
                cur_assoc_set |= extract_associates_set(data.get(af, ""))

        conn = get_conn()
        try:
            cur = conn.cursor()
            for sec in SECTIONS:
                tbl = sec["table"]
                cur.execute(f'PRAGMA table_info("{tbl}")')
                cols_set = {c_info[1] for c_info in cur.fetchall()}
                where_sql, params = self._build_candidate_where(data, cols_set)

                if where_sql is None and not (sec["has_vehicle"] and (has_any_car_plate or has_any_moto_plate)):
                    continue

                if where_sql is not None:
                    sql = f'SELECT * FROM "{tbl}" WHERE ({where_sql})'
                    if tbl == exclude_table and exclude_id is not None:
                        sql += ' AND id != ?'
                        params.append(exclude_id)
                    cur.execute(sql, params)
                    rows = cur.fetchall()
                else:
                    car_conds = []
                    if has_any_car_plate and "پلاک_خودرو_سه_رقم" in cols_set:
                        car_conds.append('TRIM(COALESCE("پلاک_خودرو_سه_رقم", \'\')) != \'\'')
                        car_conds.append('TRIM(COALESCE("پلاک_خودرو_دوم_سه_رقم", \'\')) != \'\'')
                    if has_any_moto_plate and "پلاک_موتور_پایین" in cols_set:
                        car_conds.append('TRIM(COALESCE("پلاک_موتور_پایین", \'\')) != \'\'')
                        car_conds.append('TRIM(COALESCE("پلاک_موتور_دوم_پایین", \'\')) != \'\'')
                    if not car_conds:
                        continue
                    sql = f'SELECT * FROM "{tbl}" WHERE ({" OR ".join(car_conds)})'
                    if tbl == exclude_table and exclude_id is not None:
                        sql += ' AND id != ?'
                        cur.execute(sql, [exclude_id])
                    else:
                        cur.execute(sql)
                    rows = cur.fetchall()

                for r in rows:
                    rd = dict(r)
                    if tbl == exclude_table and rd["id"] == exclude_id:
                        continue
                    reasons = []

                    r_phones = {
                        normalize_phone_number(rd.get("شماره_تماس", "")) or normalize_fa(rd.get("شماره_تماس", "")),
                        normalize_phone_number(rd.get("شماره_تماس_دوم", "")) or normalize_fa(rd.get("شماره_تماس_دوم", ""))
                    } - {""}
                    common_p = sorted(phones & r_phones)
                    if common_p:
                        reasons.append(fa_str(f"شماره تماس مشترک ({', '.join(common_p)})"))

                    if national_id and len(national_id) >= 5 and normalize_fa(rd.get("کد_ملی", "")) == national_id:
                        reasons.append(fa_str(f"کد ملی ({national_id})"))

                    r_zip = re.sub(r"\D", "", normalize_fa(rd.get("کد_پستی", "")))
                    if zip_code and len(zip_code) >= 5 and r_zip == zip_code:
                        reasons.append(fa_str(f"کد پستی / محل سکونت مشترک ({zip_code})"))

                    if ref_code and normalize_fa(rd.get("کد_ارجاع_یا_پیوند", "")) == ref_code:
                        reasons.append(fa_str(f"کد پیوند ({ref_code})"))

                    r_full = re.sub(r"\([^)]*\)", "", normalize_fa(f"{rd.get('نام', '')} {rd.get('نام_خانوادگی', '')}")).strip()
                    if len(full_name) >= 4 and r_full == full_name:
                        reasons.append(fa_str(f"نام و نام خانوادگی ({full_name})"))
                    elif HAS_RAPIDFUZZ and len(full_name) >= 5 and len(r_full) >= 5:
                        if fuzz.ratio(full_name, r_full) >= 88:
                            reasons.append(fa_str(f"تشابه نزدیک نام ({full_name} ≈ {r_full})"))

                    r_person_tokens = get_person_tokens(rd.get("نام", ""), rd.get("نام_خانوادگی", ""))

                    for role_col, role_lbl in [
                        ("مالک_وسیله_نقلیه", "مالک وسیله نقلیه"),
                        ("راننده_یا_متصرف_فعلی", "راننده وسیله نقلیه"),
                        ("کارمند_شاغل_در_مرکز", "کارمند مرکز خدماتی"),
                        ("شاگرد_یا_همکار_مغازه", "شاگرد مغازه")
                    ]:
                        r_role_val = normalize_fa(rd.get(role_col, ""))
                        if full_name and len(full_name) >= 4 and r_role_val:
                            role_parts = extract_associates_set(r_role_val) | {r_role_val}
                            if full_name in role_parts:
                                reasons.append(fa_str(f"ثبت‌شده به عنوان {role_lbl} در پرونده مقابل ({r_role_val})"))

                    r_assoc_set = set()
                    for af in ASSOCIATE_FIELDS:
                        if af in rd:
                            r_assoc_set |= extract_associates_set(rd.get(af, ""))

                    common_assoc = sorted(cur_assoc_set & r_assoc_set)
                    if common_assoc:
                        reasons.append(fa_str(f"افراد همراه یا مرتبط مشترک ({'، '.join(common_assoc)})"))

                    common_p_in_r = sorted(person_tokens & r_assoc_set)
                    if common_p_in_r:
                        reasons.append(fa_str(f"نام این سوژه در لیست همراهان پرونده مقابل ({'، '.join(common_p_in_r)})"))
                    common_rp_in_cur = sorted(r_person_tokens & cur_assoc_set)
                    if common_rp_in_cur:
                        reasons.append(fa_str(f"نام سوژه مقابل در لیست همراهان این پرونده ({'، '.join(common_rp_in_cur)})"))

                    if sec["has_vehicle"]:
                        cur_cars = {normalize_fa(format_single_car_plate(data, "")), normalize_fa(format_single_car_plate(data, "_دوم"))} - {""}
                        rd_cars = {normalize_fa(format_single_car_plate(rd, "")), normalize_fa(format_single_car_plate(rd, "_دوم"))} - {""}
                        common_cars = sorted(cur_cars & rd_cars)
                        if common_cars:
                            reasons.append(fa_str(f"پلاک خودرو ({' ، '.join(common_cars)})"))

                        cur_motos = {normalize_fa(format_single_moto_plate(data, "")), normalize_fa(format_single_moto_plate(data, "_دوم"))} - {""}
                        rd_motos = {normalize_fa(format_single_moto_plate(rd, "")), normalize_fa(format_single_moto_plate(rd, "_دوم"))} - {""}
                        common_motos = sorted(cur_motos & rd_motos)
                        if common_motos:
                            reasons.append(fa_str(f"پلاک موتور ({' ، '.join(common_motos)})"))

                    if reasons:
                        _, conf_level = score_match_reasons(reasons)
                        disp_name = r_full or rd.get("لقب_یا_نام_مستعار") or rd.get("اسم_سلاح") or rd.get("نام_مغازه") or "بدون نام"
                        line_txt = fa_str(f"• [اطمینان: {conf_level}] بخش «{sec['title']}» | کد {rd.get('کد_اختصاصی_بخش', '-')} | {disp_name} ← {' ؛ '.join(reasons)}")
                        matches.append(wrap_fa_text(line_txt, max_chars=74))
        finally:
            conn.close()
        return matches

    def check_cross_matches_manual(self):
        data = self.collect_form_data()
        matches = self.find_cross_matches(data, self.current_sec["table"], self.editing_record_id)
        if matches:
            play_ui_sound("alert", self.sound_enabled)
            messagebox.showwarning(fa_str("هشدار تطابق و پیوند"), fa_str("سوابق مرتبط زیر در سیستم پیدا شد:\n\n") + "\n".join(matches))
        else:
            messagebox.showinfo(fa_str("نتیجه بررسی پیوند"), fa_str("هیچ رکورد مرتبطی در سایر بخش‌ها پیدا نشد."))

    def save_record(self, clear_after=True):
        data = self.collect_form_data()
        code_val = normalize_fa(data.get("کد_اختصاصی_بخش", ""))
        if not code_val.isdigit():
            messagebox.showwarning(fa_str("کد نامعتبر"), fa_str("کد اختصاصی بخش باید عدد باشد."))
            return
        num_code = int(code_val)
        if not (self.current_sec["min_code"] <= num_code <= self.current_sec["max_code"]):
            messagebox.showwarning(
                fa_str("خارج از بازه مجاز"),
                fa_str(f"کد اختصاصی این بخش باید بین {self.current_sec['min_code']} تا {self.current_sec['max_code']} باشد.")
            )
            return

        nid_ok, nid_msg = validate_iranian_national_id(data.get("کد_ملی", ""))
        if not nid_ok:
            play_ui_sound("alert", self.sound_enabled)
            cont_nid = messagebox.askyesno(
                fa_str("هشدار دقت کد ملی"),
                fa_str(f"{nid_msg}\n\nآیا مایل هستید با همین مقدار ذخیره شود؟")
            )
            if not cont_nid:
                return

        matches = self.find_cross_matches(data, self.current_sec["table"], self.editing_record_id)
        if matches:
            play_ui_sound("alert", self.sound_enabled)
            proceed = messagebox.askyesno(
                fa_str("هشدار هوشمند تطابق"),
                fa_str("اطلاعات واردشده با سوابق موجود در سامانه اشتراک دارد:\n\n")
                + "\n".join(matches[:8])
                + fa_str("\n\nآیا ادامه می‌دهید و رکورد ثبت شود؟")
            )
            if not proceed:
                return

        now_str = get_today_jalali_str(with_time=True)
        tbl = self.current_sec["table"]
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(f'SELECT id, "کد_اختصاصی_بخش", "نام", "نام_خانوادگی" FROM "{tbl}"')
            dup_codes = []
            for r_chk in cur.fetchall():
                if self.editing_record_id is not None and r_chk["id"] == self.editing_record_id:
                    continue
                if normalize_fa(r_chk["کد_اختصاصی_بخش"] or "") == code_val:
                    fn_chk = f"{r_chk['نام'] or ''} {r_chk['نام_خانوادگی'] or ''}".strip() or "بدون نام"
                    dup_codes.append(f"ردیف {r_chk['id']} ({fn_chk})")
            if dup_codes:
                play_ui_sound("alert", self.sound_enabled)
                warn_msg = (
                    f"کد اختصاصی {to_fa_digits(code_val)} قبلاً در این بخش ثبت شده است:\n"
                    + "\n".join(dup_codes[:5])
                    + "\n\nآیا مایل هستید با همین کد ذخیره شود؟"
                )
                if not messagebox.askyesno(fa_str("هشدار کد اختصاصی تکراری"), fa_str(warn_msg)):
                    return

            if self.editing_record_id is None:
                data["تاریخ_ثبت"] = now_str
                data["آخرین_ویرایش"] = now_str
                data["تاریخچه_تغییرات"] = fa_str(f"[{now_str}] ایجاد اولیه پرونده در «{SYSTEM_BRAND_NAME}» (وضعیت: {data.get('وضعیت_راستی_آزمایی', '-')})")
                cols = [f'"{k}"' for k in data.keys()]
                placeholders = ["?" for _ in data.keys()]
                cur.execute(f'INSERT INTO "{tbl}" ({", ".join(cols)}) VALUES ({", ".join(placeholders)})', list(data.values()))
            else:
                cur.execute(f'SELECT * FROM "{tbl}" WHERE id = ?', (self.editing_record_id,))
                fetched = cur.fetchone()
                if fetched is None:
                    messagebox.showerror(fa_str("خطای رکورد"), fa_str("رکورد انتخاب‌شده در دیتابیس یافت نشد."))
                    self.reset_form()
                    return
                old_row = dict(fetched)
                changed_fields = []
                for k, new_v in data.items():
                    old_v = str(old_row.get(k) or "").strip()
                    if old_v != str(new_v or "").strip() and k not in ("آخرین_ویرایش", "تاریخچه_تغییرات"):
                        changed_fields.append(k.replace("_", " "))
                old_hist = str(old_row.get("تاریخچه_تغییرات") or "").strip()
                new_log = fa_str(f"[{now_str}] ویرایش فیلدهای: {', '.join(changed_fields) if changed_fields else 'بدون تغییر متنی'}")
                data["آخرین_ویرایش"] = now_str
                data["تاریخچه_تغییرات"] = (old_hist + "\n" + new_log).strip()
                set_clause = ", ".join([f'"{k}" = ?' for k in data.keys()])
                cur.execute(f'UPDATE "{tbl}" SET {set_clause} WHERE id = ?', list(data.values()) + [self.editing_record_id])

            conn.commit()
        finally:
            conn.close()
        play_ui_sound("save", self.sound_enabled)

        self.last_saved_snapshot = dict(data)
        self.refresh_stats()
        self.set_status(f"رکورد کد {data.get('کد_اختصاصی_بخش', '')} در بخش «{self.current_sec['title']}» ذخیره شد.", "#34d399")

        if clear_after:
            self.reset_form()
            messagebox.showinfo(fa_str("ثبت موفق"), fa_str("اطلاعات با موفقیت ثبت شد و فرم برای رکورد بعدی آماده گردید."))
        else:
            if self.editing_record_id is not None:
                self.lbl_mode_badge.configure(
                    text=fa_str(f"حالت: ویرایش رکورد شماره {self.editing_record_id} (کد {data.get('کد_اختصاصی_بخش', '')})"),
                    bg=BTN_BLUE
                )
            messagebox.showinfo(fa_str("ذخیره تغییرات"), fa_str("تغییرات و تاریخچه پرونده ذخیره شد."))

    def get_due_reviews(self):
        due_list = []
        conn = get_conn()
        try:
            cur = conn.cursor()
            for sec in SECTIONS:
                cur.execute(f'SELECT * FROM "{sec["table"]}"')
                for r in cur.fetchall():
                    rd = dict(r)
                    rev_raw = rd.get("تاریخ_بازبینی_مجدد") or ""
                    st = parse_review_date_status(rev_raw)
                    if st in ("overdue", "due_today"):
                        due_list.append((sec, rd, st))
        finally:
            conn.close()
        return due_list

    def refresh_stats(self):
        tbl = self.current_sec["table"]
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(f'SELECT COUNT(*) FROM "{tbl}"')
            sec_total = cur.fetchone()[0]

            global_total = 0
            for sec in SECTIONS:
                cur.execute(f'SELECT COUNT(*) FROM "{sec["table"]}"')
                global_total += cur.fetchone()[0]
        finally:
            conn.close()

        if hasattr(self, "lbl_sec_count_badge"):
            self.lbl_sec_count_badge.configure(text=fa_str(f"پرونده‌های بخش «{self.current_sec['title']}»: {to_fa_digits(sec_total)}"))
        if hasattr(self, "lbl_global_total"):
            self.lbl_global_total.configure(text=fa_str(f"کل پرونده‌ها: {to_fa_digits(global_total)}"))
        if hasattr(self, "btn_open_dossiers"):
            self.btn_open_dossiers.configure(text=fa_str(f"📂 بخش پرونده‌ها ({to_fa_digits(global_total)})"))

    def open_review_reminders_window(self):
        due_items = self.get_due_reviews()
        win = tk.Toplevel(self)
        win.title(fa_str(f"یادآور بازبینی - {SYSTEM_BRAND_NAME}"))
        win.geometry("1040x600")
        win.configure(bg=BG_MAIN)

        tk.Label(
            win,
            text=fa_str("پرونده‌هایی که تاریخ بازبینی مجدد آن‌ها امروز است یا سررسیدشان گذشته است (دابل‌کلیک برای باز کردن)"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 12, "bold"), pady=10
        ).pack(fill="x")

        cols = ("status", "rev_date", "sec", "code", "name", "phone", "loc", "prio")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        hmap = {
            "status": fa_str("وضعیت سررسید ⇅"),
            "rev_date": fa_str("تاریخ بازبینی ⇅"),
            "sec": fa_str("بخش ⇅"),
            "code": fa_str("کد بخش ⇅"),
            "name": fa_str("نام / عنوان سوژه ⇅"),
            "phone": fa_str("شماره تماس"),
            "loc": fa_str("محدوده / روستا ⇅"),
            "prio": fa_str("اولویت ⇅")
        }
        for c in cols:
            tree.heading(c, text=hmap[c])
            tree.column(c, width=125, anchor="center")
        setup_treeview_sorting(tree, numeric_cols=("code",))
        tree.pack(fill="both", expand=True, padx=12, pady=12)

        row_meta = {}
        if not due_items:
            tree.insert("", "end", values=(fa_str("همه به‌روز هستند"), "-", "-", "-", fa_str("پرونده منقضی‌شده‌ای وجود ندارد"), "-", "-", "-"))
        else:
            for sec, rd, st in due_items:
                st_label = fa_str("گذشته از موعد") if st == "overdue" else fa_str("سررسید امروز")
                fn = f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}".strip() or (rd.get("لقب_یا_نام_مستعار") or rd.get("اسم_سلاح") or rd.get("نام_مغازه") or "-")
                iid = tree.insert("", "end", values=(
                    st_label,
                    fa_str(rd.get("تاریخ_بازبینی_مجدد") or "-"),
                    fa_str(sec["title"]),
                    fa_str(rd.get("کد_اختصاصی_بخش") or "-"),
                    fa_str(fn),
                    fa_str(rd.get("شماره_تماس") or "-"),
                    fa_str(rd.get("بخش_یا_شهر_یا_روستا") or "-"),
                    fa_str(rd.get("سطح_اولویت_و_خطر") or "-")
                ))
                row_meta[iid] = (sec, rd["id"])

        def _on_rem_dbl(event):
            sel_i = tree.selection()
            if sel_i and sel_i[0] in row_meta:
                sec_obj, rec_pk = row_meta[sel_i[0]]
                win.destroy()
                self.jump_to_record(sec_obj, rec_pk)

        tree.bind("<Double-1>", _on_rem_dbl)

    def _get_record_events(self, sec_key, rec_id):
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(
                'SELECT * FROM entity_events WHERE section_key = ? AND record_id = ? ORDER BY id DESC',
                (sec_key, int(rec_id))
            )
            return [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

    def open_entity_events_window(self, override_sec=None, override_row=None, on_event_saved=None):
        sec = override_sec or self.current_sec
        if override_row is not None:
            row = override_row
            rec_id = int(row["id"])
        else:
            if self.editing_record_id is None:
                messagebox.showinfo(fa_str("انتخاب پرونده"), fa_str("ابتدا یک پرونده را از «بخش پرونده‌ها» باز کنید یا در فرم بارگذاری نمایید."))
                return
            rec_id = int(self.editing_record_id)
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute(f'SELECT * FROM "{sec["table"]}" WHERE id = ?', (rec_id,))
                fetched = cur.fetchone()
            finally:
                conn.close()
            if not fetched:
                return
            row = dict(fetched)

        subj_name = f"{row.get('نام') or ''} {row.get('نام_خانوادگی') or ''}".strip() or (
            row.get("لقب_یا_نام_مستعار") or row.get("اسم_سلاح") or row.get("نام_مغازه") or "بدون عنوان"
        )
        rec_code = str(row.get("کد_اختصاصی_بخش") or "-")

        win = tk.Toplevel(self)
        win.title(fa_str(f"خط زمانی رویدادها | {subj_name} - {SYSTEM_BRAND_NAME}"))
        win.geometry("1080x680")
        win.configure(bg=BG_MAIN)

        hdr = tk.Frame(win, bg=BG_PANEL, padx=14, pady=10, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        hdr.pack(fill="x", padx=12, pady=(10, 6))
        tk.Label(
            hdr,
            text=fa_str(f"ثبت و ردیابی رویدادهای زمانی | بخش: {sec['title']} | کد: {rec_code} | سوژه: {subj_name}"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 11, "bold")
        ).pack(side="right")

        form_f = tk.Frame(win, bg=BG_CARD, padx=12, pady=10, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        form_f.pack(fill="x", padx=12, pady=4)

        tk.Label(form_f, text=fa_str(": نوع رویداد"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).grid(row=0, column=7, padx=4, pady=4, sticky="e")
        v_etype = tk.StringVar(value=fa_str(EVENT_TYPES_LIST[0]))
        ttk.Combobox(form_f, textvariable=v_etype, values=[fa_str(x) for x in EVENT_TYPES_LIST], font=(FONT_FAMILY, 9), width=20, justify="right", state="readonly", style="RTL.TCombobox").grid(row=0, column=6, padx=4, pady=4)

        tk.Label(form_f, text=fa_str(": زمان وقوع"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).grid(row=0, column=5, padx=4, pady=4, sticky="e")
        v_edt = tk.StringVar(value=get_today_jalali_str(with_time=True))
        tk.Entry(form_f, textvariable=v_edt, bg=BG_INPUT, fg=ACCENT_CREAM, font=(FONT_FAMILY, 9, "bold"), width=18, justify="center").grid(row=0, column=4, padx=4, pady=4)

        tk.Label(form_f, text=fa_str(": مکان / محدوده"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).grid(row=0, column=3, padx=4, pady=4, sticky="e")
        v_eloc = tk.StringVar(value=fa_str(row.get("بخش_یا_شهر_یا_روستا") or ""))
        ttk.Combobox(form_f, textvariable=v_eloc, values=[fa_str(x) for x in VILLAGES_LIST], font=(FONT_FAMILY, 9), width=14, justify="right", style="RTL.TCombobox").grid(row=0, column=2, padx=4, pady=4)

        tk.Label(form_f, text=fa_str(": طرف مقابل / شماره"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).grid(row=0, column=1, padx=4, pady=4, sticky="e")
        v_ecp = tk.StringVar()
        tk.Entry(form_f, textvariable=v_ecp, bg=BG_INPUT, fg="white", font=(FONT_FAMILY, 9), width=18, justify="right").grid(row=0, column=0, padx=4, pady=4)

        tk.Label(form_f, text=fa_str(": شرح دقیق رویداد"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).grid(row=1, column=7, padx=4, pady=4, sticky="e")
        v_edet = tk.StringVar()
        tk.Entry(form_f, textvariable=v_edet, bg=BG_INPUT, fg="white", font=(FONT_FAMILY, 10), justify="right").grid(row=1, column=0, columnspan=7, sticky="ew", padx=4, pady=4, ipady=3)
        form_f.columnconfigure(0, weight=1)

        cols = ("id", "dt", "etype", "loc", "cp", "det")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for c, h, w in [
            ("id", "ردیف", 55),
            ("dt", "زمان وقوع", 140),
            ("etype", "نوع رویداد", 160),
            ("loc", "مکان / محدوده", 130),
            ("cp", "طرف مقابل / شماره / پلاک", 175),
            ("det", "شرح و جزئیات", 370),
        ]:
            tree.heading(c, text=fa_str(h))
            tree.column(c, width=w, anchor="e" if c in ("etype", "cp", "det") else "center")
        setup_treeview_sorting(tree, numeric_cols=("id",))
        tree.pack(fill="both", expand=True, padx=12, pady=8)

        def _load_events():
            for it in tree.get_children():
                tree.delete(it)
            for ev in self._get_record_events(sec["key"], rec_id):
                tree.insert("", "end", values=(
                    to_fa_digits(ev["id"]),
                    to_fa_digits(ev.get("event_datetime") or "-"),
                    fa_str(ev.get("event_type") or "-"),
                    fa_str(ev.get("location") or "-"),
                    to_fa_digits(ev.get("counterparty") or "-"),
                    fa_str(ev.get("details") or "-"),
                ))
            if callable(on_event_saved):
                try:
                    on_event_saved()
                except Exception:
                    pass

        def _add_event():
            det_txt = v_edet.get().strip()
            cp_txt = v_ecp.get().strip()
            if not det_txt and not cp_txt:
                messagebox.showwarning(fa_str("اطلاعات ناقص"), fa_str("لطفاً حداقل شرح رویداد یا طرف مقابل/شماره را وارد کنید."))
                return
            cp_norm = normalize_phone_number(cp_txt) or cp_txt
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO entity_events (section_key, record_id, record_code, subject_name, event_type, event_datetime, location, counterparty, details, created_at) "
                    "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        sec["key"], rec_id, to_fa_digits(rec_code), fa_str(subj_name),
                        fa_str(v_etype.get()), to_fa_digits(v_edt.get().strip() or get_today_jalali_str(with_time=True)),
                        fa_str(v_eloc.get().strip()), to_fa_digits(cp_norm),
                        fa_str(det_txt), get_today_jalali_str(with_time=True)
                    )
                )
                conn.commit()
            finally:
                conn.close()
            play_ui_sound("save", self.sound_enabled)
            v_ecp.set("")
            v_edet.set("")
            v_edt.set(get_today_jalali_str(with_time=True))
            _load_events()

        def _del_event():
            s = tree.selection()
            if not s:
                return
            ev_id = int(to_en_digits(tree.item(s[0], "values")[0]))
            conn = get_conn()
            try:
                conn.execute("DELETE FROM entity_events WHERE id = ?", (ev_id,))
                conn.commit()
            finally:
                conn.close()
            play_ui_sound("delete", self.sound_enabled)
            _load_events()

        b_bar = tk.Frame(win, bg=BG_MAIN, padx=12, pady=8)
        b_bar.pack(fill="x")
        make_btn(b_bar, text=fa_str("ثبت رویداد در خط زمانی"), bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=14, pady=5, command=_add_event).pack(side="right", padx=4)
        make_btn(b_bar, text=fa_str("حذف رویداد انتخابی"), bg=BTN_RED, fg="white", font=(FONT_FAMILY, 9, "bold"), padx=12, pady=5, command=_del_event).pack(side="left", padx=4)

        _load_events()

    def open_dossier_window(self):
        if self.editing_record_id is None:
            self.open_all_dossiers_page()
            return
        rec_id = int(self.editing_record_id)
        tbl = self.current_sec["table"]
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(f'SELECT * FROM "{tbl}" WHERE id = ?', (rec_id,))
            fetched = cur.fetchone()
        finally:
            conn.close()
        if fetched is None:
            messagebox.showerror(fa_str("خطا"), fa_str("این رکورد در دیتابیس یافت نشد."))
            return
        row = dict(fetched)

        win = tk.Toplevel(self)
        win.title(fa_str(f"پرونده جامع - کد {row.get('کد_اختصاصی_بخش', '')} - {SYSTEM_BRAND_NAME}"))
        win.geometry("1100x860")
        win.minsize(900, 660)
        win.configure(bg=BG_MAIN)

        top_banner = tk.Frame(win, bg=BG_PANEL, padx=18, pady=12, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        top_banner.pack(fill="x", padx=12, pady=(12, 6))

        full_subject = fa_str(f"{row.get('نام') or ''} {row.get('نام_خانوادگی') or ''}".strip() or (row.get("لقب_یا_نام_مستعار") or row.get("اسم_سلاح") or row.get("نام_مغازه") or "مورد ثبت‌شده"))
        tk.Label(
            top_banner,
            text=fa_str(f"پرونده رسمی اطلاعاتی | {self.current_sec['title']} | کد پرونده: {row.get('کد_اختصاصی_بخش', '-')}"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 13, "bold")
        ).pack(side="right")

        prio_val = fa_str(row.get("سطح_اولویت_و_خطر") or "متوسط")
        ver_val = fa_str(row.get("وضعیت_راستی_آزمایی") or "نامشخص")
        tk.Label(
            top_banner,
            text=fa_str(f"اولویت: {prio_val}   |   وضعیت: {ver_val}"),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10, "bold"), padx=12, pady=4
        ).pack(side="left")

        canvas = tk.Canvas(win, bg=BG_MAIN, highlightthickness=0)
        vbar = ttk.Scrollbar(win, orient="vertical", command=canvas.yview)
        body = tk.Frame(canvas, bg=BG_MAIN)
        win_id = canvas.create_window((0, 0), window=body, anchor="ne")

        def _on_body_cfg(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        def _on_can_cfg(event):
            canvas.itemconfigure(win_id, width=event.width)
            canvas.coords(win_id, event.width, 0)

        body.bind("<Configure>", _on_body_cfg)
        canvas.bind("<Configure>", _on_can_cfg)
        canvas.configure(yscrollcommand=vbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=6)
        vbar.pack(side="right", fill="y", padx=(0, 8), pady=6)

        def _on_dossier_wheel(event):
            if not canvas.winfo_exists():
                return "break"
            under = win.winfo_containing(win.winfo_pointerx(), win.winfo_pointery())
            delta = int(-1 * (event.delta / 120)) if getattr(event, "delta", 0) else (-1 if getattr(event, "num", 0) == 5 else 1)
            w = under
            while w is not None and w != win:
                if isinstance(w, RoundedButton):
                    w = w.master
                    continue
                if isinstance(w, tk.Text):
                    w.yview_scroll(delta * 2, "units")
                    return "break"
                w = w.master
            canvas.yview_scroll(delta * 3, "units")
            return "break"

        win.bind("<MouseWheel>", _on_dossier_wheel)
        win.bind("<Button-4>", _on_dossier_wheel)
        win.bind("<Button-5>", _on_dossier_wheel)
        win.protocol("WM_DELETE_WINDOW", lambda: (win.unbind("<MouseWheel>"), win.destroy()))

        id_card = tk.Frame(body, bg=BG_CARD, padx=16, pady=14, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        id_card.pack(fill="x", padx=10, pady=6)

        p_box = tk.Frame(id_card, bg=BG_INPUT, padx=8, pady=8, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        p_box.pack(side="left", anchor="n", padx=(14, 4))
        rel_photo = str(row.get("مسیر_عکس") or "")
        full_photo = os.path.join(BASE_DIR, rel_photo) if rel_photo else ""
        if full_photo and os.path.exists(full_photo) and HAS_PIL:
            try:
                img = Image.open(full_photo)
                img.thumbnail((155, 195))
                d_img = ImageTk.PhotoImage(img)
                lbl_img = tk.Label(p_box, image=d_img, bg=BG_INPUT)
                lbl_img.image = d_img
                lbl_img.pack()
            except Exception:
                tk.Label(p_box, text=fa_str("خطا در نمایش عکس"), bg=BG_INPUT, fg=FG_MUTED, font=(FONT_FAMILY, 9), width=18, height=9).pack()
        else:
            tk.Label(p_box, text=fa_str("بدون عکس شناسایی"), bg=BG_INPUT, fg=FG_MUTED, font=(FONT_FAMILY, 9), width=18, height=9).pack()

        info_right = tk.Frame(id_card, bg=BG_CARD)
        info_right.pack(side="right", fill="both", expand=True)

        tk.Label(
            info_right,
            text=fa_str(f"عنوان / نام سوژه: {full_subject}"),
            bg=BG_CARD, fg=ACCENT_CREAM, font=(FONT_FAMILY, 13, "bold"), anchor="e"
        ).pack(fill="x", pady=(0, 6))

        meta_grid = tk.Frame(info_right, bg=BG_CARD)
        meta_grid.pack(fill="x")
        meta_pairs = [
            ("کد اختصاصی:", row.get("کد_اختصاصی_بخش") or "-"),
            ("کد پیوند:", row.get("کد_ارجاع_یا_پیوند") or "-"),
            ("تماس اصلی:", row.get("شماره_تماس") or "-"),
            ("تماس دوم:", row.get("شماره_تماس_دوم") or "-"),
            ("کد پستی:", row.get("کد_پستی") or "-"),
            ("محدوده / روستا:", f"{row.get('شهرستان') or ''} - {row.get('بخش_یا_شهر_یا_روستا') or ''}"),
        ]
        for idx, (mk, mv) in enumerate(meta_pairs):
            r_i, c_i = divmod(idx, 2)
            cell = tk.Frame(meta_grid, bg=BG_PANEL, padx=8, pady=4, highlightthickness=1, highlightbackground=BORDER_SUBTLE)
            cell.grid(row=r_i, column=1 - c_i, sticky="ew", padx=4, pady=3)
            meta_grid.columnconfigure(0, weight=1)
            meta_grid.columnconfigure(1, weight=1)
            tk.Label(cell, text=fa_str(f"{mk} {mv}"), bg=BG_PANEL, fg=FG_TEXT, font=(FONT_FAMILY, 10), anchor="e").pack(fill="x")

        car_p = format_car_plate(row)
        moto_p = format_moto_plate(row)
        if car_p or moto_p:
            plate_banner = tk.Frame(info_right, bg=BG_CARD, pady=8)
            plate_banner.pack(fill="x", pady=(8, 0))
            if car_p:
                f_cp = tk.Frame(plate_banner, bg="#f8fafc", bd=2, relief="solid")
                f_cp.pack(side="right", padx=6)
                tk.Label(
                    f_cp,
                    text=fa_str(f"  {car_p}  "),
                    bg="white", fg="#0f172a", font=(FONT_FAMILY, 12, "bold"), pady=5
                ).pack(side="right")
            if moto_p:
                f_mp = tk.Frame(plate_banner, bg="#f8fafc", bd=2, relief="solid")
                f_mp.pack(side="right", padx=6)
                tk.Label(
                    f_mp,
                    text=fa_str("پلاک موتور"),
                    bg="#1d4ed8", fg="white", font=(FONT_FAMILY, 9, "bold"), padx=8, pady=6
                ).pack(side="right")
                tk.Label(
                    f_mp,
                    text=fa_str(f"  {moto_p}  "),
                    bg="white", fg="#0f172a", font=(FONT_FAMILY, 11, "bold"), pady=5
                ).pack(side="right")

        matches = self.find_cross_matches(row, tbl, int(rec_id))
        events_list = self._get_record_events(self.current_sec["key"], int(rec_id))
        r_score, r_level, r_tags = compute_behavioral_risk_profile(row, len(matches), len(events_list))

        risk_strip = tk.Frame(body, bg="#172033", padx=14, pady=9, highlightthickness=1, highlightbackground="#38bdf8")
        risk_strip.pack(fill="x", padx=10, pady=(2, 6))
        tags_str = " ، ".join(r_tags) if r_tags else "بدون شاخص ویژه"
        lbl_risk_info = tk.Label(
            risk_strip,
            text=fa_str(f"شاخص تحلیل رفتاری و حساسیت: {to_fa_digits(r_score)} از ۱۰۰ ({r_level})   |   برچسب‌ها: {tags_str}"),
            bg="#172033", fg="#38bdf8", font=(FONT_FAMILY, 10, "bold"), anchor="e"
        )
        lbl_risk_info.pack(fill="x")

        spec_card = tk.LabelFrame(
            body,
            text=fa_str(" شرح کامل مشخصات، سوابق و متن پرونده "),
            bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 11, "bold"),
            padx=14, pady=10
        )
        spec_card.pack(fill="x", padx=10, pady=6)

        spec_lines = []
        for k, v in row.items():
            if k in ("id", "مسیر_عکس", "تاریخچه_تغییرات") or not v:
                continue
            wrapped_val = wrap_fa_text(v, max_chars=66)
            if "\n" in wrapped_val:
                spec_lines.append(fa_str(f"▪ {k.replace('_', ' ')}:\n{wrapped_val}"))
            else:
                spec_lines.append(fa_str(f"▪ {k.replace('_', ' ')}:  {wrapped_val}"))

        txt_specs = make_rtl_text(
            spec_card, bg=BG_INPUT, fg=FG_TEXT, font=(FONT_FAMILY, 11),
            padx=14, pady=10, height=14, wrap="word", spacing1=4, spacing3=4,
            show_guide=False, guide_max_chars=66
        )
        txt_specs.pack_widget(fill="both", expand=True)
        txt_specs.insert("1.0", "\n".join(spec_lines) if spec_lines else fa_str("اطلاعات تکمیلی ثبت نشده است."))
        txt_specs.tag_add("rtl", "1.0", "end")

        link_card = tk.LabelFrame(
            body,
            text=fa_str(" تحلیل پیوندها و اشتراکات در سایر بخش‌ها "),
            bg=BG_CARD, fg="#34d399", font=(FONT_FAMILY, 11, "bold"),
            padx=14, pady=10
        )
        link_card.pack(fill="x", padx=10, pady=6)

        txt_links = make_rtl_text(
            link_card, bg=BG_INPUT, fg=ACCENT_CREAM, font=(FONT_FAMILY, 10),
            padx=14, pady=8, height=7, wrap="word", spacing1=3,
            show_guide=False, guide_max_chars=72
        )
        txt_links.pack_widget(fill="both", expand=True)
        txt_links.insert("1.0", "\n".join(matches) if matches else fa_str("• مورد مشترکی با سایر پرونده‌ها یافت نشد."))
        txt_links.tag_add("rtl", "1.0", "end")

        ev_card = tk.LabelFrame(
            body,
            text=fa_str(f" خط زمانی رویدادها، تماس‌ها و ترددهای ثبت‌شده ({to_fa_digits(len(events_list))} مورد) "),
            bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 11, "bold"),
            padx=14, pady=10
        )
        ev_card.pack(fill="x", padx=10, pady=6)

        txt_evs = make_rtl_text(
            ev_card, bg=BG_INPUT, fg=FG_TEXT, font=(FONT_FAMILY, 10),
            padx=14, pady=8, height=6, wrap="word", spacing1=3,
            show_guide=False, guide_max_chars=74
        )
        txt_evs.pack_widget(fill="both", expand=True)

        def _refresh_dossier_events():
            cur_evs = self._get_record_events(self.current_sec["key"], int(rec_id))
            cur_sc, cur_lvl, cur_tgs = compute_behavioral_risk_profile(row, len(matches), len(cur_evs))
            t_s = " ، ".join(cur_tgs) if cur_tgs else "بدون شاخص ویژه"
            lbl_risk_info.configure(text=fa_str(f"شاخص تحلیل رفتاری و حساسیت: {to_fa_digits(cur_sc)} از ۱۰۰ ({cur_lvl})   |   برچسب‌ها: {t_s}"))
            ev_card.configure(text=fa_str(f" خط زمانی رویدادها، تماس‌ها و ترددهای ثبت‌شده ({to_fa_digits(len(cur_evs))} مورد) "))
            lines_e = [
                fa_str(
                    f"• [{ev.get('event_datetime') or '-'}] ({ev.get('event_type') or '-'}) "
                    f"مکان: {ev.get('location') or '-'} | طرف مقابل: {ev.get('counterparty') or '-'} ← {ev.get('details') or '-'}"
                )
                for ev in cur_evs
            ]
            txt_evs.delete("1.0", "end")
            txt_evs.insert("1.0", "\n".join(lines_e) if lines_e else fa_str("• هنوز رویداد یا تماس مستقلی در خط زمانی این پرونده ثبت نشده است."))
            txt_evs.tag_add("rtl", "1.0", "end")

        _refresh_dossier_events()

        hist_card = tk.LabelFrame(
            body,
            text=fa_str(" تاریخچه ثبت، بازبینی و تغییرات پرونده "),
            bg=BG_CARD, fg="#38bdf8", font=(FONT_FAMILY, 11, "bold"),
            padx=14, pady=10
        )
        hist_card.pack(fill="x", padx=10, pady=(6, 14))

        hist_wrapped = wrap_fa_text(row.get("تاریخچه_تغییرات") or fa_str("بدون سابقه ویرایش"), max_chars=74)
        txt_hist = make_rtl_text(
            hist_card, bg=BG_INPUT, fg=FG_TEXT, font=(FONT_FAMILY, 10),
            padx=14, pady=8, height=6, wrap="word", spacing1=3,
            show_guide=False, guide_max_chars=74
        )
        txt_hist.pack_widget(fill="both", expand=True)
        txt_hist.insert("1.0", hist_wrapped)
        txt_hist.tag_add("rtl", "1.0", "end")

        footer = tk.Frame(win, bg=BG_PANEL, padx=14, pady=8)
        footer.pack(fill="x", side="bottom")

        def _build_full_report_text():
            latest_evs = self._get_record_events(self.current_sec["key"], int(rec_id))
            l_sc, l_lvl, _ = compute_behavioral_risk_profile(row, len(matches), len(latest_evs))
            e_lines = [
                fa_str(f"• [{ev.get('event_datetime') or '-'}] {ev.get('event_type') or '-'} | {ev.get('counterparty') or '-'} ← {ev.get('details') or '-'}")
                for ev in latest_evs
            ]
            return fa_str(
                f"{SYSTEM_BRAND_NAME} (نسخه {SYSTEM_VERSION}) | پرونده رسمی: {self.current_sec['title']} | کد: {row.get('کد_اختصاصی_بخش', '-')}\n"
                f"شاخص تحلیل رفتاری: {to_fa_digits(l_sc)}/۱۰۰ ({l_lvl})\n"
                + "=" * 50 + "\n"
                + "\n".join(spec_lines)
                + "\n\nپیوندها:\n"
                + ("\n".join(matches) if matches else "مورد مشترکی یافت نشد.")
                + "\n\nخط زمانی رویدادها و تماس‌ها:\n"
                + ("\n".join(e_lines) if e_lines else "رویدادی ثبت نشده است.")
                + "\n\nتاریخچه:\n"
                + hist_wrapped
            )

        def _copy_report():
            win.clipboard_clear()
            win.clipboard_append(_build_full_report_text())
            messagebox.showinfo(fa_str("کپی شد"), fa_str("متن کامل پرونده در کلیپ‌بورد کپی شد."))

        def _save_txt():
            out_p = filedialog.asksaveasfilename(
                defaultextension=".txt",
                initialfile=f"Parvandeh_{to_en_digits(row.get('کد_اختصاصی_بخش', rec_id))}.txt",
                filetypes=[(fa_str("فایل متنی"), "*.txt")]
            )
            if out_p:
                with open(out_p, "w", encoding="utf-8") as f:
                    f.write(_build_full_report_text())
                messagebox.showinfo(fa_str("ذخیره شد"), fa_str(f"گزارش پرونده در مسیر زیر ذخیره شد:\n{out_p}"))

        make_btn(footer, text=fa_str("کپی متن کامل پرونده"), bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=12, pady=5, command=_copy_report).pack(side="right", padx=4)
        make_btn(footer, text=fa_str("ذخیره به‌صورت فایل متنی"), bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=12, pady=5, command=_save_txt).pack(side="right", padx=4)
        make_btn(footer, text=fa_str("افزودن لاگ تماس/تردد"), bg=BTN_AMBER, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=12, pady=5, command=lambda: self.open_entity_events_window(self.current_sec, row, on_event_saved=_refresh_dossier_events)).pack(side="right", padx=4)
        make_btn(footer, text=fa_str("بستن پرونده"), bg=BTN_GRAY, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=12, pady=5, command=win.destroy).pack(side="left", padx=4)

    def open_unified_entity_hub(self, initial_query=""):
        win = tk.Toplevel(self)
        win.title(fa_str(f"پروفایل واحد سوژه - {SYSTEM_BRAND_NAME}"))
        win.geometry("1160x760")
        win.configure(bg=BG_MAIN)

        top = tk.Frame(win, bg=BG_PANEL, padx=14, pady=12, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        top.pack(fill="x", padx=12, pady=(10, 6))

        tk.Label(
            top,
            text=fa_str("ادغام هوشمند سوابق: با ورود یک شماره موبایل، کد ملی، پلاک، کد پیوند یا نام، تمام ردپاها یکپارچه می‌شود"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 10, "bold")
        ).pack(side="top", anchor="e", pady=(0, 8))

        q_row = tk.Frame(top, bg=BG_PANEL)
        q_row.pack(fill="x")

        q_var = tk.StringVar(value=to_fa_digits(initial_query or ""))
        ent_q = tk.Entry(q_row, textvariable=q_var, bg=BG_INPUT, fg="white", insertbackground="white", font=(FONT_FAMILY, 12, "bold"), justify="right")
        ent_q.pack(side="right", fill="x", expand=True, padx=(8, 4), ipady=5)

        txt_profile = make_rtl_text(
            win, bg=BG_INPUT, fg=FG_TEXT, font=(FONT_FAMILY, 11),
            padx=16, pady=12, height=24, wrap="word", spacing1=4, spacing3=4,
            show_guide=False, guide_max_chars=86
        )
        txt_profile.pack_widget(fill="both", expand=True, padx=12, pady=(4, 12))

        def _synthesize_profile(*args):
            raw_q = q_var.get().strip()
            q_norm = normalize_fa(raw_q).lower()
            q_phone = normalize_phone_number(raw_q)
            txt_profile.configure(state="normal")
            txt_profile.delete("1.0", "end")
            if len(q_norm) < 2:
                txt_profile.insert("1.0", fa_str("لطفاً حداقل ۲ کاراکتر (شماره تماس، کد ملی، پلاک یا نام) وارد کنید تا پروفایل یکپارچه ساخته شود."))
                txt_profile.tag_add("rtl", "1.0", "end")
                return

            matched_records = []
            all_names = set()
            all_phones = set()
            all_nids = set()
            all_plates = set()
            all_areas = set()
            all_associates = set()
            all_socials = set()
            max_risk = 0

            conn = get_conn()
            try:
                cur = conn.cursor()
                for sec in SECTIONS:
                    cur.execute(f'SELECT * FROM "{sec["table"]}"')
                    for r in cur.fetchall():
                        rd = dict(r)
                        cp = format_car_plate(rd)
                        mp = format_moto_plate(rd)
                        ph1_n = normalize_phone_number(rd.get("شماره_تماس") or "")
                        ph2_n = normalize_phone_number(rd.get("شماره_تماس_دوم") or "")
                        hay = normalize_fa(" ".join([str(v or "") for v in rd.values()] + [cp, mp, ph1_n, ph2_n])).lower()
                        is_hit = matches_multi_query(hay, q_norm) or (q_phone and q_phone in (ph1_n, ph2_n))
                        if is_hit:
                            evs = self._get_record_events(sec["key"], rd["id"])
                            sc, _, _ = compute_behavioral_risk_profile(rd, 1, len(evs))
                            max_risk = max(max_risk, sc)
                            matched_records.append((sec, rd, evs, sc))

                            fn = f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}".strip()
                            if fn:
                                all_names.add(fn)
                            if rd.get("لقب_یا_نام_مستعار"):
                                all_names.add(f"لقب: {rd['لقب_یا_نام_مستعار']}")
                            for p_raw in (rd.get("شماره_تماس"), rd.get("شماره_تماس_دوم")):
                                if p_raw:
                                    all_phones.add(to_fa_digits(p_raw))
                            if rd.get("کد_ملی"):
                                all_nids.add(to_fa_digits(rd["کد_ملی"]))
                            if cp:
                                all_plates.add(f"خودرو: {cp}")
                            if mp:
                                all_plates.add(f"موتور: {mp}")
                            loc_s = f"{rd.get('شهرستان') or ''} - {rd.get('بخش_یا_شهر_یا_روستا') or ''}".strip(" -")
                            if loc_s:
                                all_areas.add(loc_s)
                            if rd.get("صفحات_مجازی_و_کانال"):
                                all_socials.add(rd["صفحات_مجازی_و_کانال"])
                            for af in ASSOCIATE_FIELDS:
                                if rd.get(af):
                                    all_associates |= extract_associates_set(rd[af])

                cur.execute("SELECT * FROM entity_events ORDER BY id DESC")
                matched_events = []
                for ev in cur.fetchall():
                    evd = dict(ev)
                    ev_hay = normalize_fa(" ".join([str(v or "") for v in evd.values()])).lower()
                    if matches_multi_query(ev_hay, q_norm) or (q_phone and q_phone in normalize_phone_number(evd.get("counterparty") or "")):
                        matched_events.append(evd)
            finally:
                conn.close()

            if not matched_records and not matched_events:
                txt_profile.insert("1.0", fa_str("هیچ سابقه یا رویدادی مطابق با کلید جست‌وجو در سامانه یافت نشد."))
                txt_profile.tag_add("rtl", "1.0", "end")
                return

            out = [
                fa_str(f"══ پروفایل یکپارچه برای کلید: «{raw_q}» ══"),
                fa_str(f"• تعداد پرونده‌های ادغام‌شده در ۸ بخش: {to_fa_digits(len(matched_records))} پرونده   |   بالاترین شاخص حساسیت: {to_fa_digits(max_risk)} از ۱۰۰"),
                fa_str(f"• هویت‌ها و القاب شناسایی‌شده: {' ، '.join(sorted(all_names)) or 'ثبت نشده'}"),
                fa_str(f"• کدهای ملی: {' ، '.join(sorted(all_nids)) or 'ثبت نشده'}   |   شماره‌های تماس: {' ، '.join(sorted(all_phones)) or 'ثبت نشده'}"),
                fa_str(f"• وسایل نقلیه و پلاک‌ها: {'  ||  '.join(sorted(all_plates)) or 'ثبت نشده'}"),
                fa_str(f"• محدوده‌های جغرافیایی و پاتوق‌ها: {' ، '.join(sorted(all_areas)) or 'ثبت نشده'}"),
                fa_str(f"• صفحات مجازی / کانال‌ها: {' ، '.join(sorted(all_socials)) or 'ثبت نشده'}"),
                fa_str(f"• شبکه افراد همراه و مرتبط تجمیع‌شده ({to_fa_digits(len(all_associates))} نفر): {' ، '.join(sorted(all_associates)[:25]) or 'ثبت نشده'}"),
                "",
                fa_str("── جزئیات حضور در بخش‌های مختلف سامانه ──")
            ]
            for sec, rd, evs, sc in matched_records:
                fn = f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}".strip() or (rd.get("لقب_یا_نام_مستعار") or rd.get("اسم_سلاح") or rd.get("نام_مغازه") or "بدون نام")
                out.append(fa_str(
                    f"▪ [{sec['title']}] کد {rd.get('کد_اختصاصی_بخش', '-')} | {fn} | اولویت: {rd.get('سطح_اولویت_و_خطر') or '-'} "
                    f"| وضعیت: {rd.get('وضعیت_راستی_آزمایی') or '-'} | شاخص ریسک: {to_fa_digits(sc)}"
                ))
                if rd.get("محل_زندگی_و_آدرس"):
                    out.append(fa_str(f"   آدرس: {rd['محل_زندگی_و_آدرس']}"))
                if rd.get("توضیحات_تکمیلی"):
                    out.append(fa_str(f"   شرح: {rd['توضیحات_تکمیلی']}"))

            if matched_events:
                out.append("")
                out.append(fa_str(f"── خط زمانی رویدادها و تماس‌های مرتبط ({to_fa_digits(len(matched_events))} مورد) ──"))
                for evd in matched_events[:25]:
                    out.append(fa_str(
                        f"• [{evd.get('event_datetime') or '-'}] {evd.get('event_type') or '-'} | سوژه: {evd.get('subject_name') or '-'} "
                        f"| مکان: {evd.get('location') or '-'} | طرف مقابل: {evd.get('counterparty') or '-'} ← {evd.get('details') or '-'}"
                    ))

            txt_profile.insert("1.0", "\n".join(out))
            txt_profile.tag_add("rtl", "1.0", "end")

        make_btn(q_row, text=fa_str("تجمیع و ساخت پروفایل"), bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=14, pady=5, command=_synthesize_profile).pack(side="left", padx=4)
        ent_q.bind("<Return>", _synthesize_profile)
        ent_q.focus_set()
        if initial_query and len(normalize_fa(initial_query)) >= 2:
            win.after(80, _synthesize_profile)

    def open_duplicates_audit_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"کشف رکوردهای احتمالی تکراری - {SYSTEM_BRAND_NAME}"))
        win.geometry("1120x660")
        win.configure(bg=BG_MAIN)

        tk.Label(
            win,
            text=fa_str("گزارش خودکار موارد هم‌پوشان و احتمالاً تکراری در سراسر بخش‌ها (دابل‌کلیک برای باز کردن پرونده)"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 11, "bold"), pady=10
        ).pack(fill="x")

        cols = ("key_type", "key_val", "sec", "code", "name", "phone")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for c, h, w in [
            ("key_type", "نوع هم‌پوشانی ⇅", 165),
            ("key_val", "مقدار مشترک ⇅", 200),
            ("sec", "بخش ⇅", 175),
            ("code", "کد بخش ⇅", 90),
            ("name", "نام / عنوان ⇅", 250),
            ("phone", "شماره تماس", 150),
        ]:
            tree.heading(c, text=fa_str(h))
            tree.column(c, width=w, anchor="center")
        setup_treeview_sorting(tree, numeric_cols=("code",))
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        buckets = {}
        conn = get_conn()
        try:
            cur = conn.cursor()
            for sec in SECTIONS:
                cur.execute(f'SELECT * FROM "{sec["table"]}"')
                for r in cur.fetchall():
                    rd = dict(r)
                    fn = f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}".strip() or (rd.get("لقب_یا_نام_مستعار") or rd.get("اسم_سلاح") or "-")
                    item_info = (sec, rd, fn)

                    nid = normalize_fa(rd.get("کد_ملی") or "")
                    if len(nid) >= 8:
                        buckets.setdefault(("کد ملی تکراری", to_fa_digits(nid)), []).append(item_info)

                    for pf in ("شماره_تماس", "شماره_تماس_دوم"):
                        ph = normalize_phone_number(rd.get(pf) or "")
                        if len(ph) >= 10:
                            buckets.setdefault(("شماره تماس تکراری", to_fa_digits(ph)), []).append(item_info)

                    if sec["has_vehicle"]:
                        for sfx in ("", "_دوم"):
                            cp = format_single_car_plate(rd, sfx)
                            if cp:
                                buckets.setdefault(("پلاک خودرو مشترک", cp), []).append(item_info)
                            mp = format_single_moto_plate(rd, sfx)
                            if mp:
                                buckets.setdefault(("پلاک موتور مشترک", mp), []).append(item_info)

                    full_n = re.sub(r"\([^)]*\)", "", normalize_fa(f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}")).strip()
                    if len(full_n) >= 5:
                        buckets.setdefault(("نام و نام خانوادگی یکسان", full_n), []).append(item_info)
        finally:
            conn.close()

        meta = {}
        for (kt, kv), items in buckets.items():
            if len(items) >= 2:
                for sec_o, rd_o, fn_o in items:
                    iid = tree.insert("", "end", values=(
                        fa_str(kt),
                        fa_str(kv),
                        fa_str(sec_o["title"]),
                        fa_str(rd_o.get("کد_اختصاصی_بخش") or "-"),
                        fa_str(fn_o),
                        fa_str(rd_o.get("شماره_تماس") or "-")
                    ))
                    meta[iid] = (sec_o, rd_o["id"])

        if not meta:
            tree.insert("", "end", values=("-", "-", "-", "-", fa_str("مورد تکراری مشکوکی یافت نشد."), "-"))

        def _on_dup_dbl(event):
            s = tree.selection()
            if s and s[0] in meta:
                sec_o, rid_o = meta[s[0]]
                win.destroy()
                self.jump_to_record(sec_o, rid_o)

        tree.bind("<Double-1>", _on_dup_dbl)

    def open_visual_graph_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"گراف بصری تعاملی شبکه - {SYSTEM_BRAND_NAME}"))
        win.geometry("1220x780")
        win.configure(bg=BG_MAIN)

        hdr = tk.Frame(win, bg=BG_PANEL, padx=12, pady=8, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        hdr.pack(fill="x", padx=10, pady=(8, 4))

        tk.Label(
            hdr,
            text=fa_str("گراف تعاملی شبکه (دابل‌کلیک روی دایره طلایی: باز کردن پرونده | دایره‌های آبی: نقاط اتصال مشترک)"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 10, "bold")
        ).pack(side="right")

        filter_f = tk.Frame(win, bg=BG_MAIN, padx=12, pady=4)
        filter_f.pack(fill="x")
        tk.Label(filter_f, text=fa_str(": فیلتر گره یا نام"), bg=BG_MAIN, fg=FG_TEXT, font=(FONT_FAMILY, 9, "bold")).pack(side="right", padx=4)
        g_filter_var = tk.StringVar()
        tk.Entry(filter_f, textvariable=g_filter_var, bg=BG_INPUT, fg="white", font=(FONT_FAMILY, 10), width=28, justify="right").pack(side="right", padx=6, ipady=3)

        g_canvas = tk.Canvas(win, bg="#070B12", highlightthickness=1, highlightbackground=BORDER_SUBTLE)
        g_canvas.pack(fill="both", expand=True, padx=10, pady=(4, 10))

        conn = get_conn()
        hub_to_records = {}
        record_nodes = {}
        try:
            cur = conn.cursor()
            for sec in SECTIONS:
                cur.execute(f'SELECT * FROM "{sec["table"]}"')
                for r in cur.fetchall():
                    rd = dict(r)
                    rec_key = f"{sec['key']}_{rd['id']}"
                    fn = f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}".strip()
                    title = fn or rd.get("لقب_یا_نام_مستعار") or rd.get("اسم_سلاح") or rd.get("نام_مغازه") or f"کد {rd.get('کد_اختصاصی_بخش', '-')}"
                    record_nodes[rec_key] = {
                        "label": fa_str(f"{title} ({rd.get('کد_اختصاصی_بخش', '-')})"),
                        "sec_title": fa_str(sec["title"]),
                        "sec": sec,
                        "rec_id": rd["id"]
                    }

                    ref = normalize_fa(rd.get("کد_ارجاع_یا_پیوند") or "")
                    if ref:
                        hub_to_records.setdefault(f"پیوند: {to_fa_digits(ref)}", set()).add(rec_key)

                    for pf in ("شماره_تماس", "شماره_تماس_دوم"):
                        ph = normalize_phone_number(rd.get(pf) or "") or normalize_fa(rd.get(pf) or "")
                        if len(ph) >= 7:
                            hub_to_records.setdefault(f"تماس: {to_fa_digits(ph)}", set()).add(rec_key)

                    if sec["has_vehicle"]:
                        for sfx in ("", "_دوم"):
                            cp = format_single_car_plate(rd, sfx)
                            if cp:
                                hub_to_records.setdefault(f"پلاک: {cp}", set()).add(rec_key)
                            mp = format_single_moto_plate(rd, sfx)
                            if mp:
                                hub_to_records.setdefault(f"موتور: {mp}", set()).add(rec_key)

                    for af in ASSOCIATE_FIELDS:
                        for tok in extract_associates_set(rd.get(af, "")):
                            if len(tok) >= 4:
                                hub_to_records.setdefault(f"فرد: {tok}", set()).add(rec_key)
        finally:
            conn.close()

        active_hubs = {h: recs for h, recs in hub_to_records.items() if len(recs) >= 2}

        def _render_graph(*args):
            g_canvas.delete("all")
            w = max(860, g_canvas.winfo_width() or 1160)
            h = max(560, g_canvas.winfo_height() or 650)

            qf = normalize_fa(g_filter_var.get()).lower()
            filtered_hubs = {}
            for hub_lbl, rec_set in active_hubs.items():
                if not qf:
                    filtered_hubs[hub_lbl] = rec_set
                else:
                    hub_match = qf in normalize_fa(hub_lbl).lower()
                    rec_match = any(qf in normalize_fa(record_nodes[rk]["label"]).lower() for rk in rec_set if rk in record_nodes)
                    if hub_match or rec_match:
                        filtered_hubs[hub_lbl] = rec_set

            if not filtered_hubs:
                g_canvas.create_text(
                    w // 2, h // 2,
                    text=fa_str("گره مشترکی مطابق با فیلتر فعلی برای ترسیم شبکه یافت نشد."),
                    fill=ACCENT_CREAM, font=(FONT_FAMILY, 13, "bold")
                )
                return

            hubs_sorted = sorted(filtered_hubs.items(), key=lambda x: len(x[1]), reverse=True)[:16]
            involved_recs = set()
            for _, rset in hubs_sorted:
                involved_recs |= rset

            node_pos = {}
            if HAS_NETWORKX:
                G = nx.Graph()
                for hub_lbl, rset in hubs_sorted:
                    G.add_node(("hub", hub_lbl))
                    for rk in rset:
                        G.add_node(("rec", rk))
                        G.add_edge(("hub", hub_lbl), ("rec", rk))
                pos = nx.spring_layout(G, k=1.35, iterations=65, seed=42)
                for nd, (px, py) in pos.items():
                    cx = int(w * 0.5 + px * (w * 0.40))
                    cy = int(h * 0.5 + py * (h * 0.38))
                    node_pos[nd] = (cx, cy)
            else:
                cx0, cy0 = w // 2, h // 2
                r_hub = min(w, h) * 0.22
                r_rec = min(w, h) * 0.41
                for i, (hub_lbl, _) in enumerate(hubs_sorted):
                    ang = (2 * math.pi * i) / max(1, len(hubs_sorted))
                    node_pos[("hub", hub_lbl)] = (int(cx0 + r_hub * math.cos(ang)), int(cy0 + r_hub * math.sin(ang)))
                rec_list = sorted(involved_recs)
                for j, rk in enumerate(rec_list):
                    ang = (2 * math.pi * j) / max(1, len(rec_list))
                    node_pos[("rec", rk)] = (int(cx0 + r_rec * math.cos(ang)), int(cy0 + r_rec * math.sin(ang)))

            for hub_lbl, rset in hubs_sorted:
                hx, hy = node_pos[("hub", hub_lbl)]
                for rk in rset:
                    if ("rec", rk) in node_pos:
                        rx, ry = node_pos[("rec", rk)]
                        g_canvas.create_line(hx, hy, rx, ry, fill="#334155", width=2)

            for hub_lbl, rset in hubs_sorted:
                hx, hy = node_pos[("hub", hub_lbl)]
                tag_h = f"hub_{hash(hub_lbl)}"
                g_canvas.create_oval(hx - 24, hy - 24, hx + 24, hy + 24, fill=BTN_BLUE, outline="#38bdf8", width=2, tags=(tag_h, "draggable"))
                g_canvas.create_text(hx, hy + 34, text=fa_str(hub_lbl), fill="#7dd3fc", font=(FONT_FAMILY, 9, "bold"), tags=(tag_h,))

            for rk in involved_recs:
                if ("rec", rk) not in node_pos or rk not in record_nodes:
                    continue
                rx, ry = node_pos[("rec", rk)]
                info = record_nodes[rk]
                tag_r = f"rec_{rk}"
                g_canvas.create_oval(rx - 20, ry - 20, rx + 20, ry + 20, fill=ACCENT_GOLD, outline="#fef08a", width=2, tags=(tag_r, "rec_node"))
                g_canvas.create_text(rx, ry - 30, text=info["label"], fill=FG_TEXT, font=(FONT_FAMILY, 9, "bold"), tags=(tag_r,))
                g_canvas.create_text(rx, ry + 30, text=info["sec_title"], fill=FG_MUTED, font=(FONT_FAMILY, 8), tags=(tag_r,))

                def _open_node_rec(event, s_obj=info["sec"], r_pk=info["rec_id"]):
                    win.destroy()
                    self.jump_to_record(s_obj, r_pk)

                g_canvas.tag_bind(tag_r, "<Double-1>", _open_node_rec)

        g_filter_var.trace_add("write", _render_graph)
        g_canvas.bind("<Configure>", lambda e: _render_graph())
        win.after(80, _render_graph)

    def open_global_search_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"جست‌وجوی سراسری - {SYSTEM_BRAND_NAME}"))
        win.geometry("1160x660")
        win.configure(bg=BG_MAIN)

        top_f = tk.Frame(win, bg=BG_PANEL, pady=12, padx=14)
        top_f.pack(fill="x")

        tk.Label(top_f, text=fa_str(": جست‌وجوی هم‌زمان در تمام بخش‌ها (کد، نام، شماره، پلاک، آدرس و توضیحات)"), bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 11, "bold")).pack(side="right", padx=6)
        q_var = tk.StringVar()
        ent = tk.Entry(top_f, textvariable=q_var, bg=BG_INPUT, fg="white", insertbackground="white", font=(FONT_FAMILY, 12), justify="right", width=44)
        ent.pack(side="right", padx=6, ipady=4)

        cols = ("sec", "code", "name", "family", "alias", "phone", "plate", "village", "prio")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        hmap = {
            "sec": fa_str("بخش ⇅"),
            "code": fa_str("کد بخش ⇅"),
            "name": fa_str("نام ⇅"),
            "family": fa_str("نام خانوادگی ⇅"),
            "alias": fa_str("لقب / عنوان ⇅"),
            "phone": fa_str("شماره تماس"),
            "plate": fa_str("پلاک / ویژگی"),
            "village": fa_str("شهر / روستا ⇅"),
            "prio": fa_str("اولویت ⇅")
        }
        for c in cols:
            tree.heading(c, text=hmap[c])
            tree.column(c, width=120, anchor="center")
        setup_treeview_sorting(tree, numeric_cols=("code",))
        tree.pack(fill="both", expand=True, padx=12, pady=10)

        row_meta = {}

        def _do_global_search(*args):
            if not tree.winfo_exists():
                return
            for i in tree.get_children():
                tree.delete(i)
            row_meta.clear()
            q = normalize_fa(q_var.get()).lower()
            if len(q) < 2:
                return
            conn = get_conn()
            try:
                cur = conn.cursor()
                for sec in SECTIONS:
                    cur.execute(f'SELECT * FROM "{sec["table"]}"')
                    for r in cur.fetchall():
                        rd = dict(r)
                        cp = format_car_plate(rd)
                        mp = format_moto_plate(rd)
                        plate_s = "  ||  ".join([x for x in (cp, mp) if x]) or rd.get("نشانه_ظاهری_و_تشخیصی") or "-"
                        hay = normalize_fa(" ".join([str(v or "") for v in rd.values()] + [cp, mp])).lower()
                        if matches_multi_query(hay, q):
                            iid = tree.insert("", "end", values=(
                                fa_str(sec["title"]),
                                fa_str(rd.get("کد_اختصاصی_بخش") or "-"),
                                fa_str(rd.get("نام") or "-"),
                                fa_str(rd.get("نام_خانوادگی") or "-"),
                                fa_str(rd.get("لقب_یا_نام_مستعار") or rd.get("اسم_سلاح") or rd.get("نام_مغازه") or "-"),
                                fa_str(rd.get("شماره_تماس") or "-"),
                                fa_str(plate_s),
                                fa_str(rd.get("بخش_یا_شهر_یا_روستا") or "-"),
                                fa_str(rd.get("سطح_اولویت_و_خطر") or "-")
                            ))
                            row_meta[iid] = (sec, rd["id"])
            finally:
                conn.close()

        def _on_dbl(event):
            sel_i = tree.selection()
            if sel_i and sel_i[0] in row_meta:
                sec_obj, rec_pk = row_meta[sel_i[0]]
                win.destroy()
                self.jump_to_record(sec_obj, rec_pk)

        q_var.trace_add("write", _do_global_search)
        tree.bind("<Double-1>", _on_dbl)
        ent.focus_set()

    def open_network_map_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"نقشه پیوندهای مشترک - {SYSTEM_BRAND_NAME}"))
        win.geometry("1120x680")
        win.configure(bg=BG_MAIN)

        tk.Label(
            win,
            text=fa_str("گزارش هوشمند پیوندها: شناسایی خودکار افراد، شماره‌ها، پلاک‌ها و همراهان مشترک بین بخش‌ها"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 12, "bold"), pady=10
        ).pack(fill="x")

        txt = make_rtl_text(
            win, bg=BG_INPUT, fg=FG_TEXT, font=(FONT_FAMILY, 11),
            padx=16, pady=12, height=28, wrap="word", spacing1=4,
            show_guide=False, guide_max_chars=82
        )
        txt.pack_widget(fill="both", expand=True, padx=14, pady=12)

        conn = get_conn()
        ref_groups = {}
        phone_groups = {}
        plate_groups = {}
        assoc_groups = {}
        try:
            cur = conn.cursor()
            for sec in SECTIONS:
                cur.execute(f'SELECT * FROM "{sec["table"]}"')
                for r in cur.fetchall():
                    rd = dict(r)
                    full_n = re.sub(r"\([^)]*\)", "", normalize_fa(f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}")).strip()
                    label = fa_str(f"[{sec['title']}] کد {rd.get('کد_اختصاصی_بخش', '-')} - {full_n or rd.get('لقب_یا_نام_مستعار') or rd.get('اسم_سلاح') or rd.get('نام_مغازه') or 'بدون نام'}")

                    ref = normalize_fa(rd.get("کد_ارجاع_یا_پیوند") or "")
                    if ref:
                        ref_groups.setdefault(ref, []).append(label)

                    for pf in ("شماره_تماس", "شماره_تماس_دوم"):
                        ph = normalize_phone_number(rd.get(pf) or "") or normalize_fa(rd.get(pf) or "")
                        if ph:
                            phone_groups.setdefault(ph, []).append(label)

                    if sec["has_vehicle"]:
                        for sfx in ("", "_دوم"):
                            cp = format_single_car_plate(rd, sfx)
                            if cp:
                                plate_groups.setdefault(f"خودرو: {cp}", []).append(label)
                            mp = format_single_moto_plate(rd, sfx)
                            if mp:
                                plate_groups.setdefault(f"موتور: {mp}", []).append(label)

                    if len(full_n) >= 4:
                        assoc_groups.setdefault(full_n, []).append(f"{label} (صاحب پرونده)")
                    for af in ASSOCIATE_FIELDS:
                        if af in rd:
                            for assoc_name in extract_associates_set(rd.get(af, "")):
                                assoc_groups.setdefault(assoc_name, []).append(f"{label} (در لیست مرتبطین)")
        finally:
            conn.close()

        lines = []
        for title_grp, grp_dict in [
            ("۱. پیوند بر اساس کد ارجاع مشترک", ref_groups),
            ("۲. پیوند بر اساس شماره تماس مشترک", phone_groups),
            ("۳. پیوند بر اساس پلاک خودرو یا موتورسیکلت مشترک", plate_groups),
            ("۴. پیوند بر اساس نام افراد همراه و مرتبط بین پرونده‌ها", assoc_groups),
        ]:
            lines.append(fa_str(f"=== {title_grp} ==="))
            found_any = False
            for k, items in grp_dict.items():
                unique_items = list(dict.fromkeys(items))
                if len(unique_items) >= 2:
                    found_any = True
                    lines.append(fa_str(f"  کلید مشترک: {k}"))
                    for it in unique_items:
                        lines.append(wrap_fa_text(f"      ← {it}", max_chars=78))
            if not found_any:
                lines.append(fa_str("  مورد مشترکی ثبت نشده است."))
            lines.append("")

        txt.insert("1.0", "\n".join(lines))
        txt.tag_add("rtl", "1.0", "end")
        txt.configure(state="disabled")

    def open_analytics_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"داشبورد تحلیلی - {SYSTEM_BRAND_NAME}"))
        win.geometry("980x640")
        win.configure(bg=BG_MAIN)

        tk.Label(
            win,
            text=fa_str(f"گزارش آماری و توزیع جغرافیایی پرونده‌های «{SYSTEM_BRAND_NAME}»"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 12, "bold"), pady=10
        ).pack(fill="x")

        txt = make_rtl_text(
            win, bg=BG_INPUT, fg=FG_TEXT, font=(FONT_FAMILY, 11),
            padx=18, pady=14, height=26, wrap="word", spacing1=4,
            show_guide=False, guide_max_chars=78
        )
        txt.pack_widget(fill="both", expand=True, padx=14, pady=12)

        conn = get_conn()
        sec_counts = []
        area_counts = {}
        prio_counts = {}
        verify_counts = {}
        top_risk_entities = []
        total_all = 0
        try:
            cur = conn.cursor()
            for sec in SECTIONS:
                cur.execute(f'SELECT * FROM "{sec["table"]}"')
                rows = cur.fetchall()
                sec_counts.append((sec["title"], len(rows)))
                total_all += len(rows)
                for r in rows:
                    rd = dict(r)
                    area = fa_str(rd.get("بخش_یا_شهر_یا_روستا") or "نامشخص")
                    prio = fa_str(rd.get("سطح_اولویت_و_خطر") or "نامشخص")
                    ver = fa_str(rd.get("وضعیت_راستی_آزمایی") or "نامشخص")
                    area_counts[area] = area_counts.get(area, 0) + 1
                    prio_counts[prio] = prio_counts.get(prio, 0) + 1
                    verify_counts[ver] = verify_counts.get(ver, 0) + 1

                    evs = self._get_record_events(sec["key"], rd["id"])
                    sc, lvl, _ = compute_behavioral_risk_profile(rd, 0, len(evs))
                    fn = f"{rd.get('نام') or ''} {rd.get('نام_خانوادگی') or ''}".strip() or (rd.get("لقب_یا_نام_مستعار") or rd.get("اسم_سلاح") or rd.get("نام_مغازه") or "-")
                    top_risk_entities.append((sc, lvl, sec["title"], rd.get("کد_اختصاصی_بخش") or "-", fn, area))
        finally:
            conn.close()

        lines = [
            fa_str(f"تعداد کل پرونده‌های ثبت‌شده در سامانه: {total_all} پرونده"),
            "",
            fa_str("۱. تفکیک پرونده‌ها به تفکیک بخش‌های هشت‌گانه:")
        ]
        for stitle, cnt in sec_counts:
            bar = "█" * min(24, cnt)
            lines.append(fa_str(f"  • {stitle}: {cnt} پرونده   {bar}"))

        lines.append("")
        lines.append(fa_str("۲. توزیع جغرافیایی بر اساس بخش / شهر / روستا (بیشترین فراوانی):"))
        for area, cnt in sorted(area_counts.items(), key=lambda x: x[1], reverse=True):
            lines.append(fa_str(f"  • {area}: {cnt} مورد"))

        lines.append("")
        lines.append(fa_str("۳. وضعیت راستی‌آزمایی داده‌ها:"))
        for ver, cnt in sorted(verify_counts.items(), key=lambda x: x[1], reverse=True):
            lines.append(fa_str(f"  • {ver}: {cnt} مورد"))

        lines.append("")
        lines.append(fa_str("۴. سطح اولویت و حساسیت پرونده‌ها:"))
        for prio, cnt in sorted(prio_counts.items(), key=lambda x: x[1], reverse=True):
            lines.append(fa_str(f"  • {prio}: {cnt} مورد"))

        lines.append("")
        lines.append(fa_str("۵. فهرست کانون‌های توجه (بالاترین شاخص تحلیل رفتاری و ریسک):"))
        top_risk_entities.sort(key=lambda x: x[0], reverse=True)
        for sc, lvl, stitle, code_s, fn, area in top_risk_entities[:10]:
            if sc > 0:
                lines.append(fa_str(f"  • امتیاز {to_fa_digits(sc)}/۱۰۰ ({lvl}) | [{stitle}] کد {code_s} - {fn} ({area})"))

        txt.insert("1.0", "\n".join(lines))
        txt.tag_add("rtl", "1.0", "end")
        txt.configure(state="disabled")

    def open_scratchpad_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"دفترچه سرنخ موقت - {SYSTEM_BRAND_NAME}"))
        win.geometry("1040x640")
        win.configure(bg=BG_MAIN)

        tk.Label(
            win,
            text=fa_str("دفترچه سرنخ‌های خام (ثبت سریع اطلاعات تاییدنشده و تبدیل به پرونده رسمی با یک کلیک)"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 11, "bold"), pady=10
        ).pack(fill="x")

        form_f = tk.Frame(win, bg=BG_CARD, padx=12, pady=10)
        form_f.pack(fill="x", padx=12, pady=8)

        tk.Label(form_f, text=fa_str(": عنوان سرنخ"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold")).grid(row=0, column=5, padx=4, pady=4, sticky="e")
        v_title = tk.StringVar()
        tk.Entry(form_f, textvariable=v_title, bg=BG_INPUT, fg="white", font=(FONT_FAMILY, 10), width=22, justify="right").grid(row=0, column=4, padx=4, pady=4)

        tk.Label(form_f, text=fa_str(": روستا / محدوده"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold")).grid(row=0, column=3, padx=4, pady=4, sticky="e")
        v_area = tk.StringVar(value=fa_str("نیاسر"))
        ttk.Combobox(form_f, textvariable=v_area, values=[fa_str(x) for x in VILLAGES_LIST], font=(FONT_FAMILY, 10), width=16, justify="right", style="RTL.TCombobox").grid(row=0, column=2, padx=4, pady=4)

        tk.Label(form_f, text=fa_str(": بخش پیشنهادی"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold")).grid(row=0, column=1, padx=4, pady=4, sticky="e")
        v_sec = tk.StringVar(value=fa_str(SECTIONS[0]["title"]))
        ttk.Combobox(form_f, textvariable=v_sec, values=[fa_str(s["title"]) for s in SECTIONS], font=(FONT_FAMILY, 10), width=20, justify="right", state="readonly", style="RTL.TCombobox").grid(row=0, column=0, padx=4, pady=4)

        tk.Label(form_f, text=fa_str(": شرح سرنخ"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold")).grid(row=1, column=5, padx=4, pady=4, sticky="ne")
        txt_clue = make_rtl_text(form_f, bg=BG_INPUT, fg="white", font=(FONT_FAMILY, 10), height=3, width=70, wrap="word", show_guide=True, guide_max_chars=66)
        txt_clue.grid_widget(row=1, column=0, columnspan=5, padx=4, pady=4, sticky="ew")

        cols = ("id", "title", "area", "sec", "clue", "date")
        tree = ttk.Treeview(win, columns=cols, show="headings")
        for c, h, w in [
            ("id", "ردیف", 55),
            ("title", "عنوان سرنخ", 160),
            ("area", "محدوده", 120),
            ("sec", "بخش پیشنهادی", 160),
            ("clue", "شرح سرنخ", 360),
            ("date", "تاریخ ثبت", 130)
        ]:
            tree.heading(c, text=fa_str(h))
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True, padx=12, pady=8)

        def _load_clues():
            for i in tree.get_children():
                tree.delete(i)
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute("SELECT * FROM field_scratchpad ORDER BY id DESC")
                for r in cur.fetchall():
                    tree.insert("", "end", values=(
                        to_fa_digits(r["id"]),
                        fa_str(r["عنوان"] or "-"),
                        fa_str(r["محدوده_یا_روستا"] or "-"),
                        fa_str(r["بخش_پیشنهادی"] or "-"),
                        fa_str(r["متن_سرنخ"] or "-"),
                        fa_str(r["تاریخ_ثبت"] or "-")
                    ))
            finally:
                conn.close()

        def _save_clue():
            clue_text = txt_clue.get("1.0", "end").replace("\u200f", "").strip()
            if not v_title.get().strip() and not clue_text:
                messagebox.showwarning(fa_str("متن خالی"), fa_str("عنوان یا شرح سرنخ را وارد کنید."))
                return
            conn = get_conn()
            try:
                cur = conn.cursor()
                cur.execute(
                    "INSERT INTO field_scratchpad (عنوان, محدوده_یا_روستا, بخش_پیشنهادی, متن_سرنخ, وضعیت, تاریخ_ثبت) VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        fa_str(v_title.get().strip()),
                        fa_str(v_area.get().strip()),
                        fa_str(v_sec.get().strip()),
                        wrap_fa_text(to_fa_digits(clue_text), max_chars=74),
                        fa_str("در انتظار بررسی"),
                        get_today_jalali_str(with_time=True)
                    )
                )
                conn.commit()
            finally:
                conn.close()
            v_title.set("")
            txt_clue.delete("1.0", "end")
            _load_clues()

        def _convert_to_record():
            sel = tree.selection()
            if not sel:
                messagebox.showinfo(fa_str("انتخاب سرنخ"), fa_str("ابتدا یک سرنخ را از لیست انتخاب کنید."))
                return
            vals = tree.item(sel[0], "values")
            target_sec_title = normalize_fa(vals[3])
            target_sec = next((s for s in SECTIONS if normalize_fa(s["title"]) == target_sec_title), SECTIONS[0])
            win.destroy()
            self.switch_section(target_sec)
            if "بخش_یا_شهر_یا_روستا" in self.widgets:
                self.widgets["بخش_یا_شهر_یا_روستا"][1].set(vals[2])
            if "وضعیت_راستی_آزمایی" in self.widgets:
                self.widgets["وضعیت_راستی_آزمایی"][1].set(fa_str("نیاز به راستی‌آزمایی"))
            if "توضیحات_تکمیلی" in self.widgets:
                self.widgets["توضیحات_تکمیلی"][1].insert("1.0", fa_str(f"سرنخ اولیه ({vals[1]}): {vals[4]}"))
                self.widgets["توضیحات_تکمیلی"][1].tag_add("rtl", "1.0", "end")
            self.update_completeness_indicator()

        def _delete_clue():
            sel = tree.selection()
            if not sel:
                return
            cid = int(to_en_digits(tree.item(sel[0], "values")[0]))
            conn = get_conn()
            try:
                conn.execute("DELETE FROM field_scratchpad WHERE id = ?", (cid,))
                conn.commit()
            finally:
                conn.close()
            _load_clues()

        btns = tk.Frame(win, bg=BG_MAIN, padx=12, pady=8)
        btns.pack(fill="x")
        make_btn(btns, text=fa_str("ثبت سرنخ موقت"), bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=14, pady=5, command=_save_clue).pack(side="right", padx=4)
        make_btn(btns, text=fa_str("انتقال و تبدیل به پرونده رسمی"), bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=14, pady=5, command=_convert_to_record).pack(side="right", padx=4)
        make_btn(btns, text=fa_str("حذف سرنخ انتخابی"), bg=BTN_RED, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=14, pady=5, command=_delete_clue).pack(side="left", padx=4)

        _load_clues()

    def open_batch_ingestion_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"ورود دسته‌ای داده - {SYSTEM_BRAND_NAME}"))
        win.geometry("1120x680")
        win.configure(bg=BG_MAIN)

        tk.Label(
            win,
            text=fa_str("وارد کردن دسته‌ای سوابق از فایل Excel یا CSV با بررسی خودکار تطابق قبل از درج"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 11, "bold"), pady=10
        ).pack(fill="x")

        ctrl = tk.Frame(win, bg=BG_CARD, padx=12, pady=10)
        ctrl.pack(fill="x", padx=12, pady=8)

        tk.Label(ctrl, text=fa_str(": بخش مقصد"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold")).pack(side="right", padx=6)
        sec_var = tk.StringVar(value=fa_str(self.current_sec["title"]))
        ttk.Combobox(ctrl, textvariable=sec_var, values=[fa_str(s["title"]) for s in SECTIONS], font=(FONT_FAMILY, 10), width=24, justify="right", state="readonly", style="RTL.TCombobox").pack(side="right", padx=6)

        loaded_df = {"df": None}
        lbl_file = tk.Label(ctrl, text=fa_str("فایلی انتخاب نشده است"), bg=BG_CARD, fg=FG_MUTED, font=(FONT_FAMILY, 9))
        lbl_file.pack(side="left", padx=8)

        tree = ttk.Treeview(win, show="headings")
        tree.pack(fill="both", expand=True, padx=12, pady=8)

        def _pick_file():
            fp = filedialog.askopenfilename(
                title=fa_str("انتخاب فایل اکسل یا CSV"),
                filetypes=[(fa_str("فایل‌های اکسل و CSV"), "*.xlsx *.xls *.csv")]
            )
            if not fp:
                return
            try:
                if fp.lower().endswith(".csv"):
                    df = pd.read_csv(fp, dtype=str).fillna("")
                else:
                    df = pd.read_excel(fp, dtype=str).fillna("")
                loaded_df["df"] = df
                lbl_file.configure(text=fa_str(f"{os.path.basename(fp)} ({len(df)} ردیف)"))
                for i in tree.get_children():
                    tree.delete(i)
                cols_preview = list(df.columns[:9])
                tree["columns"] = cols_preview
                for c in cols_preview:
                    tree.heading(c, text=fa_str(c))
                    tree.column(c, width=120, anchor="center")
                for _, r in df.head(40).iterrows():
                    tree.insert("", "end", values=[fa_str(r[c]) for c in cols_preview])
            except Exception as e:
                messagebox.showerror(fa_str("خطا در خواندن فایل"), fa_str(str(e)))

        def _import_now():
            df = loaded_df["df"]
            if df is None or df.empty:
                messagebox.showinfo(fa_str("بدون داده"), fa_str("ابتدا یک فایل معتبر انتخاب کنید."))
                return
            target_sec = next((s for s in SECTIONS if normalize_fa(s["title"]) == normalize_fa(sec_var.get())), self.current_sec)
            tbl = target_sec["table"]

            conn = get_conn()
            inserted = 0
            cross_hits = 0
            try:
                cur = conn.cursor()
                cur.execute(f'PRAGMA table_info("{tbl}")')
                valid_cols = {r[1] for r in cur.fetchall()}

                cur.execute(f'SELECT "کد_اختصاصی_بخش" FROM "{tbl}"')
                max_c = target_sec["start_code"] - 1
                for r in cur.fetchall():
                    v = normalize_fa(r[0] or "")
                    if v.isdigit() and target_sec["min_code"] <= int(v) <= target_sec["max_code"]:
                        max_c = max(max_c, int(v))

                now_s = get_today_jalali_str(with_time=True)
                for _, row in df.iterrows():
                    rec = {}
                    for col_raw in df.columns:
                        col_clean = str(col_raw).strip().replace(" ", "_")
                        if col_clean in valid_cols and col_clean != "id":
                            val_s = to_fa_digits(str(row[col_raw]).strip())
                            if col_clean in ("شماره_تماس", "شماره_تماس_دوم"):
                                np = normalize_phone_number(val_s)
                                val_s = to_fa_digits(np) if np else val_s
                            rec[col_clean] = val_s

                    if not rec:
                        continue
                    if not normalize_fa(rec.get("کد_اختصاصی_بخش", "")).isdigit():
                        max_c += 1
                        rec["کد_اختصاصی_بخش"] = to_fa_digits(max_c)
                    rec.setdefault("استان", fa_str("اصفهان"))
                    rec.setdefault("شهرستان", fa_str("کاشان"))
                    rec.setdefault("وضعیت_راستی_آزمایی", fa_str("نیاز به راستی‌آزمایی"))
                    rec.setdefault("سطح_اولویت_و_خطر", fa_str("متوسط"))
                    rec["تاریخ_ثبت"] = now_s
                    rec["آخرین_ویرایش"] = now_s
                    rec["تاریخچه_تغییرات"] = fa_str(f"[{now_s}] ورود دسته‌ای از فایل اکسل/CSV به «{SYSTEM_BRAND_NAME}»")

                    if self.find_cross_matches(rec):
                        cross_hits += 1

                    cols_q = [f'"{k}"' for k in rec.keys()]
                    phs = ["?" for _ in rec.keys()]
                    cur.execute(f'INSERT INTO "{tbl}" ({", ".join(cols_q)}) VALUES ({", ".join(phs)})', list(rec.values()))
                    inserted += 1
                conn.commit()
            finally:
                conn.close()

            self.refresh_stats()
            messagebox.showinfo(
                fa_str("ورود دسته‌ای انجام شد"),
                fa_str(f"تعداد {inserted} پرونده به بخش «{target_sec['title']}» اضافه شد.\nتعداد موارد دارای پیوند/تطابق با سوابق قبلی: {cross_hits} مورد.")
            )
            win.destroy()

        make_btn(ctrl, text=fa_str("انتخاب فایل اکسل / CSV"), bg=BTN_BLUE, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=12, pady=5, command=_pick_file).pack(side="right", padx=6)
        make_btn(ctrl, text=fa_str("اجرای ورود دسته‌ای به دیتابیس"), bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=14, pady=5, command=_import_now).pack(side="right", padx=6)

    def jump_to_record(self, target_sec, record_id):
        if isinstance(target_sec, str):
            target_sec = next((s for s in SECTIONS if s["key"] == target_sec), self.current_sec)
        self.switch_section(target_sec)
        tbl = self.current_sec["table"]
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(f'SELECT * FROM "{tbl}" WHERE id = ?', (record_id,))
            row = cur.fetchone()
        finally:
            conn.close()
        if row is None:
            return
        d = dict(row)
        self.editing_record_id = int(record_id)
        self.lbl_mode_badge.configure(
            text=fa_str(f"حالت: ویرایش رکورد شماره {record_id} (کد {d.get('کد_اختصاصی_بخش', '')})"),
            bg=BTN_BLUE
        )
        for fname, item in self.widgets.items():
            val = d.get(fname, "") or ""
            if item[0] == "text":
                item[1].delete("1.0", "end")
                item[1].insert("1.0", wrap_fa_text(val, max_chars=74))
                item[1].tag_add("rtl", "1.0", "end")
            else:
                item[1].set(to_fa_digits(val))

        if self.current_sec["has_vehicle"]:
            has_car2 = any((d.get(f"پلاک_خودرو_دوم_{p}") or d.get(f"{p}_خودرو_دوم")) for p in ["دو_رقم", "حرف", "سه_رقم", "ایران_کد", "نوع_و_مدل", "رنگ", "سال_ساخت"])
            has_moto2 = any((d.get(f"پلاک_موتور_دوم_{p}") or d.get(f"{p}_موتور_دوم")) for p in ["بالا", "پایین", "نوع_و_سبک", "رنگ", "سال_یا_مدل"])
            self.show_second_car = bool(has_car2)
            self.show_second_moto = bool(has_moto2)
            self.toggle_vehicle_frames()

        rel_photo = d.get("مسیر_عکس", "") or ""
        if rel_photo:
            self.current_photo_path = rel_photo
            self.render_photo_preview(os.path.join(BASE_DIR, rel_photo))
        else:
            self.clear_photo()
        self.update_completeness_indicator()
        self.set_status(f"پرونده کد {d.get('کد_اختصاصی_بخش', '')} در فرم اصلی بارگذاری شد.", "#38bdf8")

    def export_current_filtered_excel(self):
        tbl = self.current_sec["table"]
        conn = get_conn()
        try:
            cur = conn.cursor()
            cur.execute(f'SELECT * FROM "{tbl}" ORDER BY id DESC')
            rows = [dict(r) for r in cur.fetchall()]
        finally:
            conn.close()

        if not rows:
            messagebox.showinfo(fa_str("بدون داده"), fa_str("در این بخش رکوردی برای خروجی وجود ندارد."))
            return

        out_path = filedialog.asksaveasfilename(
            initialdir=EXPORTS_DIR,
            defaultextension=".xlsx",
            initialfile=f"{self.current_sec['table']}_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
            filetypes=[(fa_str("فایل اکسل"), "*.xlsx")]
        )
        if not out_path:
            return
        df = pd.DataFrame(rows)
        df.to_excel(out_path, index=False)
        play_ui_sound("done", self.sound_enabled)
        messagebox.showinfo(fa_str("خروجی اکسل موفق"), fa_str(f"خروجی اکسل بخش در مسیر زیر ذخیره شد:\n{out_path}"))

    def export_all_excel(self):
        out_path = filedialog.asksaveasfilename(
            initialdir=EXPORTS_DIR,
            defaultextension=".xlsx",
            initialfile=f"Dideban_Bank_All_8_Sections_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
            filetypes=[(fa_str("فایل اکسل"), "*.xlsx")]
        )
        if not out_path:
            return
        conn = get_conn()
        try:
            with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
                for sec in SECTIONS:
                    df = pd.read_sql_query(f'SELECT * FROM "{sec["table"]}" ORDER BY id DESC', conn)
                    sheet_name = sec["title"].replace(".", "").replace("/", "-")[:30]
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
        finally:
            conn.close()
        play_ui_sound("done", self.sound_enabled)
        messagebox.showinfo(fa_str("خروجی اکسل جامع"), fa_str(f"فایل اکسل جامع ۸ بخش در مسیر زیر ایجاد شد:\n{out_path}"))

    def backup_full_zip(self):
        out_zip = filedialog.asksaveasfilename(
            initialdir=BACKUPS_DIR,
            defaultextension=".zip",
            initialfile=f"Dideban_Backup_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.zip",
            filetypes=[(fa_str("فایل پشتیبان زیپ"), "*.zip")]
        )
        if not out_zip:
            return
        checkpoint_db_wal()
        with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED) as zf:
            if os.path.exists(DB_PATH):
                zf.write(DB_PATH, arcname=os.path.basename(DB_PATH))
            if os.path.exists(CONFIG_PATH):
                zf.write(CONFIG_PATH, arcname=os.path.basename(CONFIG_PATH))
            if os.path.exists(PHOTOS_DIR):
                for root, _, files in os.walk(PHOTOS_DIR):
                    for fn in files:
                        fp = os.path.join(root, fn)
                        arc = os.path.relpath(fp, BASE_DIR)
                        zf.write(fp, arcname=arc)
        play_ui_sound("done", self.sound_enabled)
        self.set_status(f"پشتیبان زیپ کامل ذخیره شد: {os.path.basename(out_zip)}", "#34d399")
        messagebox.showinfo(fa_str("پشتیبان‌گیری موفق"), fa_str(f"نسخه پشتیبان کامل دیتابیس، تنظیمات و عکس‌ها ذخیره شد:\n{out_zip}"))

    def open_security_settings_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"تنظیمات امنیتی و تغییر رمز عبور - {SYSTEM_BRAND_NAME}"))
        win.geometry("460x360")
        win.resizable(False, False)
        win.configure(bg=BG_PANEL)
        win.transient(self)
        win.grab_set()

        card = tk.Frame(win, bg=BG_CARD, padx=20, pady=18, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        card.pack(fill="both", expand=True, padx=16, pady=16)

        tk.Label(card, text=fa_str("🔐 تغییر نام کاربری و رمز عبور ورود"), bg=BG_CARD, fg=ACCENT_GOLD, font=(FONT_FAMILY, 12, "bold"), anchor="e").pack(fill="x", pady=(0, 12))

        tk.Label(card, text=fa_str(": نام کاربری جدید"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold"), anchor="e").pack(fill="x", pady=(2, 3))
        v_user = tk.StringVar(value=self.app_cfg.get("auth_username", "admin"))
        tk.Entry(card, textvariable=v_user, bg=BG_INPUT, fg="white", insertbackground=ACCENT_GOLD, font=(FONT_FAMILY, 10), justify="right").pack(fill="x", ipady=4, pady=(0, 8))

        tk.Label(card, text=fa_str(": رمز عبور فعلی"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold"), anchor="e").pack(fill="x", pady=(2, 3))
        v_old = tk.StringVar()
        tk.Entry(card, textvariable=v_old, show="•", bg=BG_INPUT, fg="white", insertbackground=ACCENT_GOLD, font=(FONT_FAMILY, 10), justify="right").pack(fill="x", ipady=4, pady=(0, 8))

        tk.Label(card, text=fa_str(": رمز عبور جدید"), bg=BG_CARD, fg=FG_TEXT, font=(FONT_FAMILY, 10, "bold"), anchor="e").pack(fill="x", pady=(2, 3))
        v_new = tk.StringVar()
        tk.Entry(card, textvariable=v_new, show="•", bg=BG_INPUT, fg="white", insertbackground=ACCENT_GOLD, font=(FONT_FAMILY, 10), justify="right").pack(fill="x", ipady=4, pady=(0, 12))

        def _save_creds():
            old_p = to_en_digits(v_old.get() or "").strip()
            new_u = normalize_fa(v_user.get()).strip()
            new_p = to_en_digits(v_new.get() or "").strip()
            if _hash_secret(old_p) != self.app_cfg.get("auth_password_hash", _hash_secret("110")):
                messagebox.showerror(fa_str("خطا"), fa_str("رمز عبور فعلی نادرست است."))
                return
            if not new_u or len(new_p) < 3:
                messagebox.showwarning(fa_str("اطلاعات ناقص"), fa_str("نام کاربری نباید خالی باشد و رمز عبور جدید حداقل ۳ کاراکتر باشد."))
                return
            self.app_cfg["auth_username"] = new_u
            self.app_cfg["auth_password_hash"] = _hash_secret(new_p)
            save_app_config(self.app_cfg)
            self.active_user = new_u
            play_ui_sound("save", self.sound_enabled)
            messagebox.showinfo(fa_str("ذخیره شد"), fa_str("نام کاربری و رمز عبور جدید با موفقیت ذخیره شد."))
            win.destroy()

        row_b = tk.Frame(card, bg=BG_CARD)
        row_b.pack(fill="x", pady=(6, 0))
        make_btn(row_b, text=fa_str("ذخیره تغییرات"), bg=BTN_GREEN, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=14, pady=6, command=_save_creds).pack(side="right")
        make_btn(row_b, text=fa_str("انصراف"), bg=BTN_GRAY, fg="white", font=(FONT_FAMILY, 10, "bold"), padx=14, pady=6, command=win.destroy).pack(side="left")

    def _handle_tk_callback_exception(self, exc, val, tb):
        tb_str = "".join(traceback.format_exception(exc, val, tb))
        logging.error("Tkinter Callback Error:\n%s", tb_str)
        try:
            self.set_status(f"خطای کنترل‌شده ثبت شد (جزئیات در app_errors.log): {val}", "#f87171")
        except Exception:
            pass

    def on_close_with_auto_backup(self):
        try:
            for aid in list(getattr(self, "_active_after_ids", set())):
                try:
                    self.after_cancel(aid)
                except Exception:
                    pass
            if hasattr(self, "_active_after_ids"):
                self._active_after_ids.clear()
            checkpoint_db_wal()
            if self.app_cfg.get("auto_backup_on_exit", True) and os.path.exists(DB_PATH):
                today_tag = datetime.datetime.now().strftime("%Y%m%d")
                auto_zip = os.path.join(BACKUPS_DIR, f"AutoBackup_{today_tag}.zip")
                with zipfile.ZipFile(auto_zip, "w", zipfile.ZIP_DEFLATED) as zf:
                    zf.write(DB_PATH, arcname=os.path.basename(DB_PATH))
                    if os.path.exists(CONFIG_PATH):
                        zf.write(CONFIG_PATH, arcname=os.path.basename(CONFIG_PATH))
                auto_files = sorted(
                    [os.path.join(BACKUPS_DIR, fn) for fn in os.listdir(BACKUPS_DIR) if fn.startswith("AutoBackup_") and fn.endswith(".zip")],
                    key=os.path.getmtime,
                    reverse=True
                )
                for old_fp in auto_files[10:]:
                    try:
                        os.remove(old_fp)
                    except Exception:
                        pass
        except Exception:
            pass
        self.destroy()

    def restore_full_zip(self):
        in_zip = filedialog.askopenfilename(
            initialdir=BACKUPS_DIR,
            title=fa_str("انتخاب فایل پشتیبان زیپ برای بازیابی"),
            filetypes=[(fa_str("فایل پشتیبان زیپ"), "*.zip")]
        )
        if not in_zip:
            return
        if not messagebox.askyesno(
            fa_str("تایید بازیابی"),
            fa_str("با بازیابی این فایل، دیتابیس و عکس‌های فعلی جایگزین می‌شوند. ادامه می‌دهید؟")
        ):
            return
        try:
            checkpoint_db_wal()
            for suffix in ("-wal", "-shm"):
                sidecar = DB_PATH + suffix
                if os.path.exists(sidecar):
                    try:
                        os.remove(sidecar)
                    except Exception:
                        pass
            with zipfile.ZipFile(in_zip, "r") as zf:
                for member in zf.namelist():
                    if member.endswith(".db"):
                        with zf.open(member) as src, open(DB_PATH, "wb") as dst:
                            shutil.copyfileobj(src, dst)
                    elif member.startswith("photos/") and not member.endswith("/"):
                        target_p = os.path.join(BASE_DIR, member)
                        os.makedirs(os.path.dirname(target_p), exist_ok=True)
                        with zf.open(member) as src, open(target_p, "wb") as dst:
                            shutil.copyfileobj(src, dst)
            init_db()
            self.refresh_stats()
            self.reset_form()
            play_ui_sound("done", self.sound_enabled)
            self.set_status("بازیابی کامل اطلاعات از فایل پشتیبان با موفقیت انجام شد.", "#34d399")
            messagebox.showinfo(fa_str("بازیابی موفق"), fa_str("اطلاعات و عکس‌ها با موفقیت بازیابی شدند."))
        except Exception as e:
            messagebox.showerror(fa_str("خطای بازیابی"), fa_str(str(e)))


    def open_shortcuts_and_health_window(self):
        win = tk.Toplevel(self)
        win.title(fa_str(f"راهنمای میانبرها و وضعیت سلامت - {SYSTEM_BRAND_NAME}"))
        win.geometry("680x460")
        win.configure(bg=BG_MAIN)

        hdr = tk.Frame(win, bg=BG_PANEL, padx=14, pady=10, highlightthickness=1, highlightbackground=ACCENT_GOLD)
        hdr.pack(fill="x", padx=12, pady=(12, 8))
        tk.Label(
            hdr, text=fa_str("میانبرهای صفحه‌کلید و وضعیت پایداری سامانه"),
            bg=BG_PANEL, fg=ACCENT_GOLD, font=(FONT_FAMILY, 12, "bold")
        ).pack(side="right")

        txt = make_rtl_text(
            win, bg=BG_INPUT, fg=FG_TEXT, font=(FONT_FAMILY, 10),
            padx=14, pady=12, height=16, wrap="word", show_guide=False
        )
        txt.pack_widget(fill="both", expand=True, padx=12, pady=(0, 10))

        log_exists = os.path.exists(LOG_PATH)
        log_size = os.path.getsize(LOG_PATH) if log_exists else 0
        info_lines = [
            "• Ctrl + S : ذخیره رکورد جاری",
            "• Ctrl + N : پاک‌سازی فرم برای رکورد جدید",
            "• Ctrl + F : باز کردن جست‌وجوی سراسری",
            "• Ctrl + E : خروجی اکسل بخش جاری",
            "• Ctrl + U : باز کردن پروفایل واحد سوژه",
            "• Ctrl + G : باز کردن گراف بصری شبکه",
            "• Ctrl + D : باز کردن صفحه اختصاصی پرونده‌ها",
            "",
            fa_str(f"• وضعیت فایل ثبت خطا (app_errors.log): {'فعال' if log_exists else 'آماده'} ({to_fa_digits(log_size)} بایت)"),
            fa_str("• پشتیبان‌گیری خودکار هنگام خروج: فعال (نگهداری ۱۰ نسخه اخیر)")
        ]
        txt.insert("1.0", "\n".join(info_lines))
        txt.tag_add("rtl", "1.0", "end")
        txt.configure(state="disabled")


if __name__ == "__main__":
    try:
        init_db()
        app = IntelApp()
        app.mainloop()
    except Exception:
        logging.error("Fatal App Crash:\n%s", traceback.format_exc())
        raise
