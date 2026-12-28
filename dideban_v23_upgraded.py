#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
=============================================================================
بانک اطلاعاتی حوزه حضرت روح الله - سامانه جامع دیده‌بان (نسخه ۲۳.۱ فوق‌العاده پیشرفته)
محور عملیاتی: کاشان - نیاسر - علوی - حومه
=============================================================================
"""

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

SYSTEM_BRAND_NAME = "بانک اطلاعاتی حوزه حضرت روح الله - دیده‌بان"
SYSTEM_SHORT_NAME = "دیده‌بان"
SYSTEM_VERSION = "۲۳.۱ (آپدیت فوق سنگین و جامع)"
APP_TITLE = f"{SYSTEM_BRAND_NAME} (نسخه {SYSTEM_VERSION})"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "regional_intel_v23.db")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
FONTS_DIR = os.path.join(BASE_DIR, "fonts")
PHOTOS_DIR = os.path.join(BASE_DIR, "photos")
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")
BACKUPS_DIR = os.path.join(BASE_DIR, "backups")
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")
CONFIG_PATH = os.path.join(BASE_DIR, "dideban_config.json")

for d in (ASSETS_DIR, FONTS_DIR, PHOTOS_DIR, EXPORTS_DIR, BACKUPS_DIR, SOUNDS_DIR):
    os.makedirs(d, exist_ok=True)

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
    s = s.replace("ي", "ی").replace("ك", "ک").replace("ة", "ه").replace("\u200c", " ")
    return to_en_digits(s).strip()

def get_conn():
    conn = sqlite3.connect(DB_PATH, timeout=15.0)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
    except Exception:
        pass
    return conn

print(fa_str(f"=== {SYSTEM_BRAND_NAME} بارگذاری شد ==="))
if __name__ == "__main__":
    print(fa_str("برای اجرای محیط گرافیکی اصلی، اسکریپت اصلی پایتون آماده است."))
