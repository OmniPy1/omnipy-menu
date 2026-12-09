# ==============================================================================
# OmniPy Menu (v1.0) - Universal Mod + Auto-Walkthrough for Ren'Py 7 & 8
# Drop this file directly into your game's "game/" folder.
# Remove this file at any time to completely uninstall.
# ==============================================================================

# Built-in startup crash guard for games where a script shadows "_" or "_p"
init -999 python hide:
    import renpy as _rpkg
    _orig_funcs = {}
    _ms = getattr(_rpkg, "minstore", None)
    for _n in ("_", "_p"):
        _fn = globals().get(_n)
        if not callable(_fn) and _ms is not None:
            _fn = getattr(_ms, _n, None)
        if callable(_fn):
            _orig_funcs[_n] = _fn

    _ast_mod = getattr(_rpkg, "ast", None)
    _def_cls = getattr(_ast_mod, "Define", None) if _ast_mod is not None else None
    if _def_cls is not None and hasattr(_def_cls, "redefine"):
        _orig_redefine = _def_cls.redefine

        def _um85_safe_redefine(self, *args, **kwargs):
            _py_mod = getattr(_rpkg, "python", None)
            _sdicts = getattr(_py_mod, "store_dicts", None) if _py_mod is not None else None
            _sd = _sdicts.get("store", globals()) if isinstance(_sdicts, dict) else globals()
            _saved = {}
            for _n in ("_", "_p"):
                if _n in _sd and not callable(_sd[_n]):
                    _saved[_n] = _sd[_n]
                    _sd[_n] = _orig_funcs.get(_n, lambda s: s)
            try:
                return _orig_redefine(self, *args, **kwargs)
            except TypeError:
                if getattr(self, "filename", "").endswith("options.rpy"):
                    return
                raise
            finally:
                for _n, _v in _saved.items():
                    _sd[_n] = _v

        _def_cls.redefine = _um85_safe_redefine


init -50 python in um85:
    import ast as py_ast
    import json
    import os
    import re
    import struct
    import time
    import zlib
    import types
    import renpy as _rpkg

    _rx = getattr(_rpkg, "exports", renpy)
    _AST_CONST = getattr(py_ast, "Constant", None)

    try:
        _STR_TYPES = (basestring,)
        _INT_TYPES = (int, long)
        _NUM_TYPES = (int, long, float)
        _TEXT_TYPE = unicode
        _IS_PY2 = True
    except NameError:
        _STR_TYPES = (str,)
        _INT_TYPES = (int,)
        _NUM_TYPES = (int, float)
        _TEXT_TYPE = str
        _IS_PY2 = False

    VERSION = "1.0"

    def _restart():
        fn = getattr(_rx, "restart_interaction", None) or getattr(renpy, "restart_interaction", None)
        if callable(fn):
            fn()

    def to_text(val):
        if val is None:
            return u"" if _IS_PY2 else ""
        if isinstance(val, _TEXT_TYPE):
            return val
        if _IS_PY2 and isinstance(val, str):
            try:
                return val.decode("utf-8", "replace")
            except Exception:
                return repr(val).decode("ascii", "replace")
        try:
            return _TEXT_TYPE(val)
        except Exception:
            try:
                return str(val).decode("utf-8", "replace") if _IS_PY2 else str(val)
            except Exception:
                return u"<unreadable>" if _IS_PY2 else "<unreadable>"

    def is_num(val):
        return isinstance(val, _NUM_TYPES) and not isinstance(val, bool)

    def is_menu_open():
        fn = getattr(_rx, "get_screen", None) or getattr(renpy, "get_screen", None)
        if not callable(fn):
            return False
        try:
            return (fn("um85_menu") is not None) or (fn("um85_media_viewer") is not None)
        except Exception:
            return False

    def is_in_replay():
        try:
            return bool(getattr(_rpkg.store, "_in_replay", False))
        except Exception:
            return False

    def disable_subst():
        try:
            _rpkg.config.screen_substitute = False
        except Exception:
            pass

    THEMES = {
        "slate": {
            "name": "Slate Blue",
            "bg": "#0f172af4",
            "card": "#1e293b",
            "input": "#090f1d",
            "border": "#33415599",
            "accent": "#2563eb",
            "accent_h": "#3b82f6",
            "btn": "#334155",
            "btn_h": "#475569",
            "pos": "#15803d",
            "pos_h": "#16a34a",
            "info": "#0369a1",
            "info_h": "#0284c7",
            "warn": "#b45309",
            "warn_h": "#d97706",
            "danger": "#991b1b",
            "danger_h": "#dc2626",
            "special": "#7c3aed",
            "special_h": "#8b5cf6",
            "fab": "#121926d8",
            "fab_subtle": "#12192666",
            "on_fab": "#f8fafc",
            "on_fab_subtle": "#cbd5e199",
            "hud": "#000000aa",
            "wt_bg": "#090f1de0",
            "text": "#f8fafc",
            "muted": "#94a3b8",
            "hi": "#38bdf8",
            "on_accent": "#ffffff",
            "on_btn": "#ffffff",
            "on_pos": "#ffffff",
            "on_info": "#ffffff",
            "on_warn": "#ffffff",
            "on_danger": "#ffffff",
            "on_special": "#ffffff",
        },
        "amoled": {
            "name": "AMOLED Black",
            "bg": "#000000f6",
            "card": "#121216",
            "input": "#050507",
            "border": "#2a2a36aa",
            "accent": "#0284c7",
            "accent_h": "#0ea5e9",
            "btn": "#1f1f27",
            "btn_h": "#2e2e3a",
            "pos": "#15803d",
            "pos_h": "#16a34a",
            "info": "#0369a1",
            "info_h": "#0284c7",
            "warn": "#b45309",
            "warn_h": "#d97706",
            "danger": "#991b1b",
            "danger_h": "#dc2626",
            "special": "#7c3aed",
            "special_h": "#8b5cf6",
            "fab": "#050508e2",
            "fab_subtle": "#05050866",
            "on_fab": "#f8fafc",
            "on_fab_subtle": "#cbd5e199",
            "hud": "#000000cc",
            "wt_bg": "#050508e8",
            "text": "#f8fafc",
            "muted": "#9ca3af",
            "hi": "#38bdf8",
            "on_accent": "#ffffff",
            "on_btn": "#ffffff",
            "on_pos": "#ffffff",
            "on_info": "#ffffff",
            "on_warn": "#ffffff",
            "on_danger": "#ffffff",
            "on_special": "#ffffff",
        },
        "crimson": {
            "name": "Crimson",
            "bg": "#140b10f4",
            "card": "#26141d",
            "input": "#0d060a",
            "border": "#4c2436aa",
            "accent": "#be123c",
            "accent_h": "#e11d48",
            "btn": "#3f1d2b",
            "btn_h": "#59283c",
            "pos": "#15803d",
            "pos_h": "#16a34a",
            "info": "#0369a1",
            "info_h": "#0284c7",
            "warn": "#b45309",
            "warn_h": "#d97706",
            "danger": "#991b1b",
            "danger_h": "#dc2626",
            "special": "#7c3aed",
            "special_h": "#8b5cf6",
            "fab": "#26141de0",
            "fab_subtle": "#26141d66",
            "on_fab": "#fff1f2",
            "on_fab_subtle": "#fecdd399",
            "hud": "#140b10cc",
            "wt_bg": "#140b10e4",
            "text": "#fff1f2",
            "muted": "#cbd5e1",
            "hi": "#fb7185",
            "on_accent": "#ffffff",
            "on_btn": "#ffffff",
            "on_pos": "#ffffff",
            "on_info": "#ffffff",
            "on_warn": "#ffffff",
            "on_danger": "#ffffff",
            "on_special": "#ffffff",
        },
        "emerald": {
            "name": "Emerald",
            "bg": "#071713f4",
            "card": "#112b24",
            "input": "#040f0c",
            "border": "#1f4d40aa",
            "accent": "#059669",
            "accent_h": "#10b981",
            "btn": "#1c4036",
            "btn_h": "#275749",
            "pos": "#15803d",
            "pos_h": "#16a34a",
            "info": "#0369a1",
            "info_h": "#0284c7",
            "warn": "#b45309",
            "warn_h": "#d97706",
            "danger": "#991b1b",
            "danger_h": "#dc2626",
            "special": "#7c3aed",
            "special_h": "#8b5cf6",
            "fab": "#112b24e0",
            "fab_subtle": "#112b2466",
            "on_fab": "#ecfdf5",
            "on_fab_subtle": "#a7f3d099",
            "hud": "#071713cc",
            "wt_bg": "#071713e4",
            "text": "#ecfdf5",
            "muted": "#a7f3d0",
            "hi": "#34d399",
            "on_accent": "#ffffff",
            "on_btn": "#ffffff",
            "on_pos": "#ffffff",
            "on_info": "#ffffff",
            "on_warn": "#ffffff",
            "on_danger": "#ffffff",
            "on_special": "#ffffff",
        },
        "glass": {
            "name": "iPhone Glass",
            "bg": "#121826b8",
            "card": "#ffffff24",
            "input": "#0b101cc4",
            "border": "#ffffff66",
            "accent": "#7dd3fc",
            "accent_h": "#bae6fd",
            "btn": "#ffffff2e",
            "btn_h": "#ffffff44",
            "pos": "#6ee7b7",
            "pos_h": "#a7f3d0",
            "info": "#93c5fd",
            "info_h": "#bfdbfe",
            "warn": "#fcd34d",
            "warn_h": "#fde68a",
            "danger": "#fda4af",
            "danger_h": "#fecdd3",
            "special": "#c4b5fd",
            "special_h": "#ddd6fe",
            "fab": "#ffffff38",
            "fab_subtle": "#ffffff1c",
            "on_fab": "#f8fafc",
            "on_fab_subtle": "#cbd5e1cc",
            "hud": "#0f172aa8",
            "wt_bg": "#0f172ab8",
            "text": "#f8fafc",
            "muted": "#cbd5e1",
            "hi": "#7dd3fc",
            "on_accent": "#082f49",
            "on_btn": "#f8fafc",
            "on_pos": "#064e3b",
            "on_info": "#172554",
            "on_warn": "#451a03",
            "on_danger": "#4c0519",
            "on_special": "#2e1065",
        },
    }

    GLASS_TINT_ORDER = ["clear", "sky", "orchid", "amber"]
    GLASS_TINTS = {
        "clear": {
            "label": "Clear Frosted",
            "bg": "#121826b8",
            "card": "#ffffff24",
            "input": "#0b101cc4",
            "border": "#ffffff66",
            "accent": "#7dd3fc",
            "accent_h": "#bae6fd",
            "btn": "#ffffff2e",
            "btn_h": "#ffffff44",
            "fab": "#ffffff38",
            "hud": "#0f172aa8",
            "wt_bg": "#0f172ab8",
            "hi": "#7dd3fc",
            "on_accent": "#082f49",
        },
        "sky": {
            "label": "iOS Sky Glass",
            "bg": "#0b1f33b8",
            "card": "#38bdf829",
            "input": "#071321c4",
            "border": "#bae6fd70",
            "accent": "#38bdf8",
            "accent_h": "#7dd3fc",
            "btn": "#38bdf833",
            "btn_h": "#38bdf84d",
            "fab": "#38bdf83d",
            "hud": "#0a192fa8",
            "wt_bg": "#0a192fb8",
            "hi": "#7dd3fc",
            "on_accent": "#062336",
        },
        "orchid": {
            "label": "iOS Iris Glass",
            "bg": "#1d1430b8",
            "card": "#c084fc29",
            "input": "#120c1ec4",
            "border": "#e9d5ff70",
            "accent": "#d8b4fe",
            "accent_h": "#f3e8ff",
            "btn": "#c084fc33",
            "btn_h": "#c084fc4d",
            "fab": "#c084fc3d",
            "hud": "#18102ba8",
            "wt_bg": "#18102bb8",
            "hi": "#e9d5ff",
            "on_accent": "#2e1065",
        },
        "amber": {
            "label": "iOS Warm Glass",
            "bg": "#26190db8",
            "card": "#fbbf2426",
            "input": "#170f07c4",
            "border": "#fde68a70",
            "accent": "#fbbf24",
            "accent_h": "#fde68a",
            "btn": "#fbbf2430",
            "btn_h": "#fbbf244a",
            "fab": "#fbbf243a",
            "hud": "#1f140aa8",
            "wt_bg": "#1f140ab8",
            "hi": "#fde68a",
            "on_accent": "#451a03",
        },
    }

    M3_SEEDS = {
        "orchid": {
            "name": "Orchid",
            "bg": "#14121cf5",
            "card": "#231f2e",
            "input": "#100d17",
            "border": "#524963b0",
            "accent": "#d0bcff",
            "accent_h": "#e5d8ff",
            "btn": "#3c354d",
            "btn_h": "#4e4564",
            "pos": "#8de0aa",
            "pos_h": "#abf0c3",
            "info": "#f2b8d4",
            "info_h": "#ffd1e7",
            "warn": "#f7c97e",
            "warn_h": "#ffdda3",
            "danger": "#93000a",
            "danger_h": "#b3261e",
            "special": "#b69df8",
            "special_h": "#d0bcff",
            "fab": "#d0bcffeb",
            "fab_subtle": "#2b253899",
            "on_fab": "#381e72",
            "on_fab_subtle": "#e8def8aa",
            "hud": "#1a1624d0",
            "wt_bg": "#181421eb",
            "text": "#eee8f5",
            "muted": "#c9c0d6",
            "hi": "#d0bcff",
            "on_accent": "#381e72",
            "on_btn": "#ede5ff",
            "on_pos": "#08381d",
            "on_info": "#4f1e37",
            "on_warn": "#452b00",
            "on_danger": "#ffdad6",
            "on_special": "#2b125e",
        },
        "berry": {
            "name": "Berry",
            "bg": "#1b1116f5",
            "card": "#2b1c23",
            "input": "#140b0f",
            "border": "#60414fb0",
            "accent": "#ffb0ca",
            "accent_h": "#ffcadb",
            "btn": "#4a2e3b",
            "btn_h": "#5e3b4b",
            "pos": "#91dfa8",
            "pos_h": "#b0f0c3",
            "info": "#f7bd8f",
            "info_h": "#ffd4b2",
            "warn": "#f7cc7e",
            "warn_h": "#ffe0a3",
            "danger": "#93000a",
            "danger_h": "#b3261e",
            "special": "#e6a4f5",
            "special_h": "#f3c5ff",
            "fab": "#ffb0caeb",
            "fab_subtle": "#36202a99",
            "on_fab": "#5c1130",
            "on_fab_subtle": "#ffd9e5aa",
            "hud": "#21141ad0",
            "wt_bg": "#1e1218eb",
            "text": "#f7eaf0",
            "muted": "#d9c2cb",
            "hi": "#ffb0ca",
            "on_accent": "#5c1130",
            "on_btn": "#ffdbe7",
            "on_pos": "#08381c",
            "on_info": "#4c2708",
            "on_warn": "#452b00",
            "on_danger": "#ffdad6",
            "on_special": "#471157",
        },
        "matcha": {
            "name": "Matcha",
            "bg": "#111611f5",
            "card": "#1d251d",
            "input": "#0b100b",
            "border": "#425242b0",
            "accent": "#a6d887",
            "accent_h": "#c0eba5",
            "btn": "#303e2f",
            "btn_h": "#3f523e",
            "pos": "#b5e48c",
            "pos_h": "#cef2ac",
            "info": "#8fd6d6",
            "info_h": "#b0eaea",
            "warn": "#f2cf7e",
            "warn_h": "#ffe19e",
            "danger": "#93000a",
            "danger_h": "#b3261e",
            "special": "#a0d6b4",
            "special_h": "#bfeacc",
            "fab": "#a6d887eb",
            "fab_subtle": "#222e2299",
            "on_fab": "#173804",
            "on_fab_subtle": "#d8f0ccaa",
            "hud": "#141c14d0",
            "wt_bg": "#121a12eb",
            "text": "#ebf3e8",
            "muted": "#bfd0bc",
            "hi": "#a6d887",
            "on_accent": "#173804",
            "on_btn": "#dcf2d0",
            "on_pos": "#1a3700",
            "on_info": "#003737",
            "on_warn": "#422c00",
            "on_danger": "#ffdad6",
            "on_special": "#093822",
        },
        "pixel": {
            "name": "Pixel Sky",
            "bg": "#10141cf5",
            "card": "#1c2332",
            "input": "#0a0e16",
            "border": "#404e69b0",
            "accent": "#a8c7fa",
            "accent_h": "#c6dcff",
            "btn": "#2d3950",
            "btn_h": "#3c4b68",
            "pos": "#8be0b0",
            "pos_h": "#aaf0ca",
            "info": "#d7bdfe",
            "info_h": "#e8d6ff",
            "warn": "#f7cb7e",
            "warn_h": "#ffdfa3",
            "danger": "#93000a",
            "danger_h": "#b3261e",
            "special": "#9ccaff",
            "special_h": "#bddcff",
            "fab": "#a8c7faeb",
            "fab_subtle": "#202a3d99",
            "on_fab": "#062e6f",
            "on_fab_subtle": "#dbe7ffaa",
            "hud": "#131924d0",
            "wt_bg": "#121824eb",
            "text": "#ebf0fa",
            "muted": "#bfc9dc",
            "hi": "#a8c7fa",
            "on_accent": "#062e6f",
            "on_btn": "#dde8ff",
            "on_pos": "#053820",
            "on_info": "#3a1e63",
            "on_warn": "#452b00",
            "on_danger": "#ffdad6",
            "on_special": "#042c5c",
        },
        "sunset": {
            "name": "Sunset",
            "bg": "#1a130ef5",
            "card": "#2a2018",
            "input": "#130d09",
            "border": "#5d4836b0",
            "accent": "#ffba69",
            "accent_h": "#ffd199",
            "btn": "#483729",
            "btn_h": "#5e4835",
            "pos": "#a9db8f",
            "pos_h": "#c4ecad",
            "info": "#f2b8b5",
            "info_h": "#ffd3d0",
            "warn": "#ffd166",
            "warn_h": "#ffe299",
            "danger": "#93000a",
            "danger_h": "#b3261e",
            "special": "#f7a88f",
            "special_h": "#ffc5b2",
            "fab": "#ffba69eb",
            "fab_subtle": "#36281c99",
            "on_fab": "#472a00",
            "on_fab_subtle": "#ffe2c2aa",
            "hud": "#201710d0",
            "wt_bg": "#1e150feb",
            "text": "#f7efe8",
            "muted": "#d6c5b7",
            "hi": "#ffba69",
            "on_accent": "#472a00",
            "on_btn": "#ffe4c7",
            "on_pos": "#193805",
            "on_info": "#551e1c",
            "on_warn": "#472f00",
            "on_danger": "#ffdad6",
            "on_special": "#571e0c",
        },
    }
    M3_SEED_ORDER = ["wallpaper", "orchid", "berry", "matcha", "pixel", "sunset"]
    M3_SEEDS["wallpaper"] = dict(M3_SEEDS["orchid"])
    M3_SEEDS["wallpaper"]["name"] = "Phone Wallpaper"
    THEME_ORDER = ["slate", "m3", "amoled", "crimson", "emerald"]

    WT_MODES = [
        ("balanced", "Smart Best"),
        ("content", "Max Scenes"),
        ("stats", "Max Stats"),
        ("safe", "Safe Path"),
        ("focus", "Focus"),
    ]

    class _State(object):
        def __init__(self):
            # Navigation
            self.tab = "vars"               # vars, radar, media, audio, chars, scenes, saves, tools
            self.radar_sub = "walkthrough"  # walkthrough, feed, branches, history, pinfrz
            self.saves_sub = "slots"        # slots, profiles
            self.tools_sub = "ui"           # ui, unlocks, screens
            self.scope = "store"            # store, persistent

            # Auto-Walkthrough & Route Advisor
            self.wt_overlay = True
            self.wt_expanded = True
            self.wt_pos = 0                 # 0=Top-Center, 1=Bottom-Center, 2=Left
            self.wt_mode = "balanced"       # balanced, content, stats, safe, focus
            self.wt_focus = ""

            # Filters & Inputs
            self.search = ""
            self.media_search = ""
            self.audio_search = ""
            self.char_search = ""
            self.label_search = ""
            self.edit_input = ""
            self.char_input = ""
            self.save_slot_input = "mod-1"
            self.save_desc_input = "Mod Save"
            self.preset_name_input = "MyStats"
            self.py_input = ""

            # Pagination
            self.page = 0
            self.feed_page = 0
            self.history_page = 0
            self.media_page = 0
            self.audio_page = 0
            self.char_page = 0
            self.label_page = 0
            self.save_page = 0
            self.per_page = 7

            # Variable navigation & editing
            self.path = []
            self.type_filter = "all"        # all, num, bool, str, obj, diff
            self.search_deep = True
            self.search_include_hidden = True
            self.script_search = ""
            self.script_scope = "all"     # all, say, menu, if, jump, python
            self.script_page = 0
            self.search_help = True
            self.edit_target = None
            self.char_edit = None
            self.keypad_open = False
            self.keypad_field = None
            self.keypad_title = ""
            self.keypad_buf = ""

            # Overlay, HUD & Quick Bar
            self.corner = 0                 # 0=TR, 1=TL, 2=BR, 3=BL
            self.btn_subtle = False
            self.quick_bar = False
            self.quick_bar_open = True
            self.show_hud = True
            self.theme = "slate"
            self.m3_seed = "orchid"
            self.rounded_ui = False
            self.wp_match = True
            self.wp_last_info = ""
            self.glass_tint = "clear"
            self.meter_hud = False
            self.meter_max = 100.0
            self.meter_pos = None
            self.auto_choice_save = False
            self._auto_saved_menu_id = None
            self.create_var_name = ""
            self.create_var_val = "100"
            self.wt_spoiler_free = False
            self.choice_menu_count = 0

            # Radar / Live Feed
            self.radar_enabled = True

            # Media Gallery Viewer
            self.media_kind = "images"      # images, videos
            self.media_show_gui = False
            self.media_index = 0
            self.media_zoom = 0.0
            self.per_game_upscale = {}
            self.auto_game_upscale = True
            self.media_loop = True
            self.media_list_cache = []

            # Audio Jukebox
            self.audio_loop = True
            self.locked_bgm = None

            # UI / Textbox Customizer
            self.textbox_alpha = 1.0
            self.text_color_idx = 0
            self.text_outline = False

            # Status banner
            self.status_msg = ""

    state = _State()
    frozen = {}
    watched = {}
    edited_session = {}
    presets = {}
    snapshot = {}
    radar_prev = {}
    radar_log = []
    choice_history = []
    bookmarks = []
    seen_choice_menus = set()
    orig_char_names = {}
    orig_ui = {}
    _shape_cache = {}
    _input_values = {}
    _media_cache = None
    _script_index_cache = None
    _wt_cache = {"key": None, "data": None}
    _wt_tick = 0
    _last_menu_track = {"node_id": None, "loc": "", "branches": []}

    _IMG_EXTS = (".png", ".jpg", ".jpeg", ".webp")
    _VID_EXTS = (".webm", ".mp4", ".ogv", ".mkv", ".avi", ".mpeg", ".mpg")
    _AUD_EXTS = (".ogg", ".mp3", ".wav", ".opus", ".flac", ".m4a")

    _SKIP_NAMES = {
        "um85", "renpy", "store", "config", "gui", "style", "build",
        "preferences", "persistent", "theme", "layout", "audio", "layeredimage",
        "menu", "narrator", "centered", "vcentered", "extend", "nvl_narrator",
        "main_menu", "save_name", "suppress_overlay", "mouse_visible",
        "default_mouse", "tooltip", "adv", "nvl", "name_only", "define",
        "default", "screen", "transform", "atl", "im", "ui", "anim", "os", "sys",
        "math", "random", "time", "datetime", "json", "re", "collections",
        "itertools", "functools", "copy", "types", "builtins",
    }

    _ADV_CHAR_KEYS = {
        "name", "who_args", "what_args", "window_args", "show_args", "cb_args",
        "properties", "screen", "kind", "image_tag", "voice_tag", "dynamic",
        "condition", "interact", "advance", "mode", "callback", "ctc",
        "ctc_pause", "ctc_timedpause", "ctc_position", "display_args",
        "who_prefix", "who_suffix", "what_prefix", "what_suffix",
        "show_function", "predict_function", "retain", "linked_image_tag",
    }

    _TEXT_COLORS = [
        ("Default", None),
        ("White", "#ffffff"),
        ("Warm Cream", "#fef3c7"),
        ("Soft Cyan", "#cffafe"),
        ("Gold", "#fde047"),
    ]

    _PROTECTED_SCREENS = {"um85_overlay", "um85_menu", "um85_media_viewer"}

    _NEG_WORDS = (
        "bad", "fail", "angry", "mad", "hate", "dislike", "upset", "lose",
        "lost", "caught", "reject", "broken", "dead", "death", "penalty",
        "suspicion", "suspect", "stress", "damage", "hurt", "expel", "blocked",
        "enemy", "hostile", "fear", "guilt", "shame",
    )
    _BAD_END_WORDS = (
        "bad_end", "badend", "gameover", "game_over", "end_bad", "bad_ending",
        "death", "killed", "expelled", "kicked_out", "arrested", "fail_end",
    )
    _BONUS_SCENE_WORDS = (
        "scene", "special", "bonus", "secret", "cg", "lewd", "sex", "kiss",
        "date", "romance", "event", "reward", "good_end", "true_end", "unlock",
        "gallery", "intimate", "shower", "bed", "strip",
    )
    _IGNORE_CALL_PREFIXES = (
        "renpy.pause", "renpy.play", "_rpkg.music", "renpy.sound", "renpy.stop",
        "renpy.notify", "renpy.show", "renpy.hide", "renpy.with_statement",
        "renpy.transition", "renpy.say", "renpy.restart_interaction",
        "renpy.block_rollback", "renpy.fix_rollback", "_rx.save",
        "print", "len", "str", "int", "float", "bool", "list", "dict", "set",
        "tuple", "range", "min", "max", "abs", "round", "sorted", "enumerate",
        "isinstance", "getattr", "hasattr", "setattr",
    )

    _ASSIGN_RE = re.compile(
        r"^\s*([A-Za-z_][\w\.\[\]'\" ]*?)\s*(\+=|-=|\*=|/=|=)\s*(.+)$"
    )
    _IDENT_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")

    # ==========================================================================
    # THEME, SCALING & HELPERS
    # ==========================================================================
    def _active_palette():
        if state.theme == "m3":
            return M3_SEEDS.get(state.m3_seed, M3_SEEDS["orchid"])
        return THEMES.get(state.theme, THEMES["slate"])

    def is_rounded():
        return (state.theme in ("m3", "glass")) or bool(state.rounded_ui)

    def glass_tint_name():
        return GLASS_TINTS.get(state.glass_tint, GLASS_TINTS["clear"])["label"]

    def cycle_glass_tint():
        idx = GLASS_TINT_ORDER.index(state.glass_tint) if state.glass_tint in GLASS_TINT_ORDER else 0
        state.glass_tint = GLASS_TINT_ORDER[(idx + 1) % len(GLASS_TINT_ORDER)]
        state.theme = "glass"
        state.status_msg = "iPhone Glass Tint: " + glass_tint_name()
        _restart()

    def th(key):
        if state.theme == "glass":
            gt = GLASS_TINTS.get(state.glass_tint, GLASS_TINTS["clear"])
            if key in gt:
                return gt[key]
            return THEMES["glass"].get(key, THEMES["slate"].get(key, "#ffffff"))
        pal = _active_palette()
        if key == "name" and state.theme == "m3":
            return "Material You (" + pal["name"] + ")"
        if key in pal:
            return pal[key]
        return THEMES["slate"].get(key, "#ffffff")

    def m3_seed_name():
        return M3_SEEDS.get(state.m3_seed, M3_SEEDS["orchid"])["name"]

    def _parse_hex_rgba(hex_str):
        s = to_text(hex_str).lstrip("#")
        if len(s) == 3:
            s = s[0]*2 + s[1]*2 + s[2]*2 + "ff"
        elif len(s) == 4:
            s = s[0]*2 + s[1]*2 + s[2]*2 + s[3]*2
        elif len(s) == 6:
            s = s + "ff"
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), int(s[6:8], 16))

    def _png_chunk(tag, data):
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    def _make_rounded_png(fill_hex, radius=11, border_hex=None):
        r = max(2, int(radius))
        w = r * 2 + 4
        h = r * 2 + 4
        fr, fg, fb, fa = _parse_hex_rgba(fill_hex)
        has_b = bool(border_hex)
        if has_b:
            br, bg, bb, ba = _parse_hex_rgba(border_hex)
        else:
            br, bg, bb, ba = fr, fg, fb, fa

        cx_max = (w - 1) / 2.0
        cy_max = (h - 1) / 2.0
        hx = cx_max - r + 0.5
        hy = cy_max - r + 0.5

        raw = bytearray()
        for y in range(h):
            raw.append(0)
            dy = abs(y - cy_max) - hy
            if dy < 0.0:
                dy = 0.0
            for x in range(w):
                dx = abs(x - cx_max) - hx
                if dx < 0.0:
                    dx = 0.0
                dist = (dx * dx + dy * dy) ** 0.5
                sd = dist - (r - 0.5)
                cov = 0.5 - sd
                if cov <= 0.0:
                    raw.extend((0, 0, 0, 0))
                    continue
                if cov > 1.0:
                    cov = 1.0
                if has_b and sd > -1.35:
                    t = (sd + 1.35) / 1.0
                    if t > 1.0:
                        t = 1.0
                    elif t < 0.0:
                        t = 0.0
                    pr = int(round(fr * (1.0 - t) + br * t))
                    pg = int(round(fg * (1.0 - t) + bg * t))
                    pb = int(round(fb * (1.0 - t) + bb * t))
                    pa = int(round((fa * (1.0 - t) + ba * t) * cov))
                else:
                    pr, pg, pb = fr, fg, fb
                    pa = int(round(fa * cov))
                raw.extend((pr, pg, pb, pa))

        ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
        idat = zlib.compress(bytes(raw), 6)
        return (
            b"\x89PNG\r\n\x1a\n"
            + _png_chunk(b"IHDR", ihdr)
            + _png_chunk(b"IDAT", idat)
            + _png_chunk(b"IEND", b"")
        )

    def _rounded_frame(fill_hex, radius=11, border_hex=None):
        ck = (fill_hex, int(radius), border_hex or "")
        cached = _shape_cache.get(ck)
        if cached is not None:
            return cached
        try:
            frame_cls = getattr(_rpkg.store, "Frame", None)
            im_mod = getattr(_rpkg.store, "im", None) or getattr(_rpkg.display, "im", None)
            data_cls = getattr(im_mod, "Data", None) if im_mod is not None else None
            if frame_cls is None or data_cls is None:
                return fill_hex
            png_bytes = _make_rounded_png(fill_hex, radius, border_hex)
            vname = "omnipy_m3_{}_{}_{}.png".format(
                fill_hex.lstrip("#"), int(radius), (border_hex or "0").lstrip("#")
            )
            disp = frame_cls(data_cls(png_bytes, vname), int(radius), int(radius))
            _shape_cache[ck] = disp
            return disp
        except Exception:
            return fill_hex

    def surf(key, kind="pill"):
        """Returns a rounded 9-slice Frame in Material You / Expressive mode, or plain hex in classic mode."""
        color = th(key)
        if not is_rounded():
            return color
        border = None
        if kind == "panel":
            r = 20 if state.theme == "glass" else 18
            border = "#ffffff80" if state.theme == "glass" else th("border")
        elif kind == "card":
            r = 15 if state.theme == "glass" else 13
            border = th("border")
        elif kind == "input":
            r = 10
            border = th("border")
        elif kind == "chip":
            r = 8
        elif kind == "fab":
            r = 13
            border = th("border") if key == "fab_subtle" else None
        elif kind == "hud":
            r = 12
            border = th("border")
        else:
            r = 11
        return _rounded_frame(color, r, border)

    def cycle_theme():
        idx = THEME_ORDER.index(state.theme) if state.theme in THEME_ORDER else 0
        state.theme = THEME_ORDER[(idx + 1) % len(THEME_ORDER)]
        state.status_msg = "Theme: " + th("name")
        _restart()

    def cycle_m3_seed():
        if state.theme != "m3":
            state.theme = "m3"
        else:
            idx = M3_SEED_ORDER.index(state.m3_seed) if state.m3_seed in M3_SEED_ORDER else 0
            state.m3_seed = M3_SEED_ORDER[(idx + 1) % len(M3_SEED_ORDER)]
        state.status_msg = "Material You Expressive: " + m3_seed_name()
        _restart()

    def max_or_unlock_container(item_path, target_num=9999):
        try:
            obj = get_by_path(item_path)
        except Exception as e:
            state.status_msg = "Could not open group: {}".format(e)
            _restart()
            return
        changed = 0
        if isinstance(obj, dict):
            for k, v in list(obj.items()):
                if isinstance(v, bool) and not v:
                    obj[k] = True
                    _record_edit(list(item_path) + [("dict", k)], True)
                    changed += 1
                elif is_num(v) and v < target_num:
                    nv = int(target_num) if isinstance(v, _INT_TYPES) else float(target_num)
                    obj[k] = nv
                    _record_edit(list(item_path) + [("dict", k)], nv)
                    changed += 1
        elif isinstance(obj, list):
            for idx_i, v in enumerate(obj):
                if isinstance(v, bool) and not v:
                    obj[idx_i] = True
                    _record_edit(list(item_path) + [("list", idx_i)], True)
                    changed += 1
                elif is_num(v) and v < target_num:
                    nv = int(target_num) if isinstance(v, _INT_TYPES) else float(target_num)
                    obj[idx_i] = nv
                    _record_edit(list(item_path) + [("list", idx_i)], nv)
                    changed += 1
        else:
            od = getattr(obj, "__dict__", None)
            if isinstance(od, dict):
                is_adv = (getattr(type(obj), "__module__", "") or "").startswith("renpy.")
                for ak, av in list(od.items()):
                    if to_text(ak).startswith("_"):
                        continue
                    if is_adv and ak in _ADV_CHAR_KEYS:
                        continue
                    if isinstance(av, bool) and not av:
                        setattr(obj, ak, True)
                        _record_edit(list(item_path) + [("attr", ak)], True)
                        changed += 1
                    elif is_num(av) and av < target_num:
                        nv = int(target_num) if isinstance(av, _INT_TYPES) else float(target_num)
                        setattr(obj, ak, nv)
                        _record_edit(list(item_path) + [("attr", ak)], nv)
                        changed += 1
        state.status_msg = "Boosted/unlocked {} items in {}.".format(changed, path_to_str(item_path))
        _restart()

    def apply_choice_requirement(req_var, val=9999):
        if not req_var:
            return
        name = to_text(req_var).strip()
        if not name:
            return
        try:
            if "." in name:
                parts = name.split(".")
                cur = _rpkg.store.__dict__.get(parts[0])
                for p in parts[1:-1]:
                    cur = getattr(cur, p)
                last = parts[-1]
                old_v = getattr(cur, last)
                new_v = True if isinstance(old_v, bool) else (int(val) if isinstance(old_v, _INT_TYPES) else float(val))
                setattr(cur, last, new_v)
            else:
                sd = _rpkg.store.__dict__
                old_v = sd.get(name, 0)
                new_v = True if isinstance(old_v, bool) else (int(val) if isinstance(old_v, _INT_TYPES) else float(val))
                sd[name] = new_v
            invalidate_wt_cache()
            state.status_msg = "Set {} = {} to unlock choice.".format(name, new_v)
        except Exception as e:
            state.status_msg = "Could not set {}: {}".format(name, e)
        _restart()

    def add_bookmark(label_name=None):
        loc = current_location()
        lbl = to_text(label_name or "")
        if not lbl:
            ctx = getattr(_rpkg.game, "context", lambda: None)()
            cur_n = getattr(ctx, "current", None) if ctx else None
            if isinstance(cur_n, (_STR_TYPES, _INT_TYPES)):
                lbl = to_text(cur_n)
        entry = {
            "ts": time.strftime("%H:%M:%S"),
            "loc": loc,
            "label": lbl,
        }
        bookmarks.insert(0, entry)
        if len(bookmarks) > 30:
            del bookmarks[30:]
        state.status_msg = "Bookmarked spot at " + loc
        _restart()

    def remove_bookmark(idx):
        if 0 <= idx < len(bookmarks):
            del bookmarks[idx]
            state.status_msg = "Removed bookmark."
            _restart()

    def set_custom_m3_hex(hex_str):
        cleaned = to_text(hex_str).strip()
        if not cleaned.startswith("#"):
            cleaned = "#" + cleaned
        try:
            r, g, b, _ = _parse_hex_rgba(cleaned)
            h, s, v = _rgb_to_hsv(r, g, b)
            M3_SEEDS["custom"] = _build_m3_from_hsv(h, max(s, 0.35), 0.25, label="Custom " + cleaned[:7])
            if "custom" not in M3_SEED_ORDER:
                M3_SEED_ORDER.append("custom")
            state.m3_seed = "custom"
            state.theme = "m3"
            state.status_msg = "Material You Custom seed set to " + cleaned[:7]
        except Exception as e:
            state.status_msg = "Invalid hex color: {}".format(e)
        _restart()

    def create_new_variable(name_str, val_str):
        raw_n = to_text(name_str or "").strip()
        if not raw_n:
            state.status_msg = "Enter a variable name first."
            _restart()
            return
        clean_n = re.sub(r"[^A-Za-z0-9_]", "_", raw_n)
        if not clean_n or clean_n[0].isdigit():
            clean_n = "mod_" + clean_n
        raw_v = to_text(val_str if val_str is not None else "").strip()
        low_v = raw_v.lower()
        if low_v in ("true", "on", "yes"):
            parsed = True
        elif low_v in ("false", "off", "no"):
            parsed = False
        else:
            try:
                if "." in raw_v:
                    parsed = float(raw_v)
                else:
                    parsed = int(raw_v)
            except Exception:
                parsed = raw_v
        try:
            _rpkg.store.__dict__[clean_n] = parsed
            _record_edit([("store", clean_n)], parsed)
            state.search = clean_n
            state.page = 0
            state.status_msg = "Created {} = {}.".format(clean_n, format_val(parsed))
        except Exception as e:
            state.status_msg = "Could not create variable: {}".format(e)
        _restart()

    def spoiler_summary(ci):
        if ci.get("passed") is False:
            req = ci.get("req_var") or ci.get("cond") or "req"
            return "Hint: Needs " + to_text(req)
        if ci.get("bad_end"):
            return "Hint: Risky / Dead-end path"
        if ci.get("is_best"):
            return "Hint: Recommended for current mode"
        if ci.get("video_count", 0) > 0 or ci.get("cg_count", 0) > 0:
            return "Hint: Media / Scene path"
        if ci.get("key_flag"):
            return "Hint: Sets an upcoming check"
        return "Hint: Standard branch"

    def choice_stats_summary():
        logged = len(choice_history)
        menus = max(len(seen_choice_menus), state.choice_menu_count, logged)
        return "Choices Picked: {} | Choice Menus Seen: {} | Bookmarks: {}".format(
            logged, menus, len(bookmarks)
        )

    def toggle_rounded_ui():
        state.rounded_ui = not state.rounded_ui
        state.status_msg = "Pill Shapes on Classic Themes: " + ("ON" if state.rounded_ui else "OFF")
        _restart()

    def _rgb_to_hsv(r, g, b):
        rf = max(0.0, min(1.0, r / 255.0))
        gf = max(0.0, min(1.0, g / 255.0))
        bf = max(0.0, min(1.0, b / 255.0))
        mx = max(rf, gf, bf)
        mn = min(rf, gf, bf)
        diff = mx - mn
        if diff <= 1e-6:
            h = 0.0
        elif mx == rf:
            h = (60.0 * ((gf - bf) / diff) + 360.0) % 360.0
        elif mx == gf:
            h = (60.0 * ((bf - rf) / diff) + 120.0) % 360.0
        else:
            h = (60.0 * ((rf - gf) / diff) + 240.0) % 360.0
        s = 0.0 if mx <= 1e-6 else (diff / mx)
        return (h, s, mx)

    def _hsv_to_hex(h, s, v, alpha_hex=""):
        h = float(h) % 360.0
        s = max(0.0, min(1.0, float(s)))
        v = max(0.0, min(1.0, float(v)))
        c = v * s
        x = c * (1.0 - abs(((h / 60.0) % 2.0) - 1.0))
        m = v - c
        if h < 60.0:
            rp, gp, bp = c, x, 0.0
        elif h < 120.0:
            rp, gp, bp = x, c, 0.0
        elif h < 180.0:
            rp, gp, bp = 0.0, c, x
        elif h < 240.0:
            rp, gp, bp = 0.0, x, c
        elif h < 300.0:
            rp, gp, bp = x, 0.0, c
        else:
            rp, gp, bp = c, 0.0, x
        ri = max(0, min(255, int(round((rp + m) * 255.0))))
        gi = max(0, min(255, int(round((gp + m) * 255.0))))
        bi = max(0, min(255, int(round((bp + m) * 255.0))))
        return "#{:02x}{:02x}{:02x}{}".format(ri, gi, bi, alpha_hex)

    def _sample_dominant_hsv(raw_bytes):
        """Extracts dominant hue & saturation from raw RGBA or RGB pixel bytes without Pillow."""
        if not raw_bytes:
            return None
        n = len(raw_bytes)
        # Detect stride: 4 bytes/px (RGBA) vs 3 bytes/px (RGB)
        if n >= 16 and (n % 4 == 0):
            stride = 4
        elif n >= 12 and (n % 3 == 0):
            stride = 3
        else:
            return None

        px_total = n // stride
        step = max(1, px_total // 4000)
        bins = [0.0] * 12
        hue_sum = [0.0] * 12
        sat_sum = [0.0] * 12
        lum_sum = 0.0
        lum_cnt = 0

        for idx in range(0, px_total, step):
            off = idx * stride
            r = raw_bytes[off]
            g = raw_bytes[off + 1]
            b = raw_bytes[off + 2]
            if stride == 4 and raw_bytes[off + 3] < 24:
                continue
            if not isinstance(r, int):
                r, g, b = ord(r), ord(g), ord(b)
            h, s, v = _rgb_to_hsv(r, g, b)
            lum_sum += v
            lum_cnt += 1
            if s >= 0.14 and v >= 0.12:
                bidx = int(h // 30.0) % 12
                w = s * (0.4 + 0.6 * v)
                bins[bidx] += w
                hue_sum[bidx] += h * w
                sat_sum[bidx] += s * w

        best_b = max(range(12), key=lambda i: bins[i])
        avg_v = (lum_sum / lum_cnt) if lum_cnt else 0.25
        if bins[best_b] > 0.0:
            dom_h = (hue_sum[best_b] / bins[best_b]) % 360.0
            dom_s = max(0.32, min(0.75, sat_sum[best_b] / bins[best_b]))
        else:
            # Neutral/monochrome wallpaper fallback (e.g. true AMOLED black or grey)
            dom_h = 264.0
            dom_s = 0.28
        return (dom_h, dom_s, avg_v)

    def _find_wallpaper_candidates():
        candidates = []
        search_dirs = []
        ext_storage = os.environ.get("EXTERNAL_STORAGE") or "/sdcard"
        for d in (
            ext_storage,
            os.path.join(ext_storage, "Download"),
            os.path.join(ext_storage, "Pictures"),
            os.path.join(ext_storage, "DCIM"),
            os.path.join(ext_storage, "DCIM", "Camera"),
            os.path.join(ext_storage, "Wallpapers"),
            "/data/system/users/0",
        ):
            if d and os.path.isdir(d):
                search_dirs.append(d)

        # Check common Android wallpaper / user image paths
        for p in (
            "/data/system/users/0/wallpaper",
            "/data/system/users/0/wallpaper_lock",
            os.path.join(ext_storage, "wallpaper.png"),
            os.path.join(ext_storage, "wallpaper.jpg"),
            os.path.join(ext_storage, "Download", "wallpaper.png"),
            os.path.join(ext_storage, "Download", "wallpaper.jpg"),
            os.path.join(ext_storage, "Pictures", "wallpaper.png"),
            os.path.join(ext_storage, "Pictures", "wallpaper.jpg"),
        ):
            if os.path.isfile(p):
                candidates.append(p)

        # Also check most recently modified image in external storage folders if no named wallpaper exists
        recent = []
        for d in search_dirs:
            if d.startswith("/data/"):
                continue
            try:
                for fn in os.listdir(d):
                    fl = fn.lower()
                    if fl.endswith((".png", ".jpg", ".jpeg", ".webp")):
                        fp = os.path.join(d, fn)
                        try:
                            mt = os.path.getmtime(fp)
                            recent.append((mt, fp))
                        except Exception:
                            pass
            except Exception:
                pass
        recent.sort(key=lambda x: x[0], reverse=True)
        for _, fp in recent[:5]:
            if fp not in candidates:
                candidates.append(fp)
        return candidates

    def _build_m3_from_hsv(dom_h, dom_s, avg_v, label="Wallpaper"):
        sec_h = (dom_h + 45.0) % 360.0
        ter_h = (dom_h + 315.0) % 360.0
        # Dark-mode Material You Expressive tonal surfaces tinted by phone wallpaper/background hue
        dark_tone = "Light" if avg_v >= 0.72 else "Dark"
        return {
            "name": label,
            "bg": _hsv_to_hex(dom_h, min(0.35, dom_s * 0.45), 0.11, "f5"),
            "card": _hsv_to_hex(dom_h, min(0.40, dom_s * 0.50), 0.19, ""),
            "input": _hsv_to_hex(dom_h, min(0.35, dom_s * 0.45), 0.08, ""),
            "border": _hsv_to_hex(dom_h, min(0.45, dom_s * 0.60), 0.36, "b0"),
            "accent": _hsv_to_hex(dom_h, min(0.55, max(0.32, dom_s * 0.75)), 0.96, ""),
            "accent_h": _hsv_to_hex(dom_h, min(0.42, max(0.22, dom_s * 0.55)), 0.99, ""),
            "btn": _hsv_to_hex(dom_h, min(0.45, max(0.25, dom_s * 0.55)), 0.28, ""),
            "btn_h": _hsv_to_hex(dom_h, min(0.48, max(0.28, dom_s * 0.60)), 0.37, ""),
            "pos": _hsv_to_hex(142.0, 0.42, 0.88, ""),
            "pos_h": _hsv_to_hex(142.0, 0.32, 0.95, ""),
            "info": _hsv_to_hex(sec_h, min(0.50, max(0.28, dom_s * 0.65)), 0.94, ""),
            "info_h": _hsv_to_hex(sec_h, min(0.35, max(0.18, dom_s * 0.45)), 0.98, ""),
            "warn": _hsv_to_hex(38.0, 0.52, 0.96, ""),
            "warn_h": _hsv_to_hex(38.0, 0.38, 0.99, ""),
            "danger": "#93000a",
            "danger_h": "#b3261e",
            "special": _hsv_to_hex(ter_h, min(0.50, max(0.28, dom_s * 0.65)), 0.93, ""),
            "special_h": _hsv_to_hex(ter_h, min(0.36, max(0.18, dom_s * 0.45)), 0.98, ""),
            "fab": _hsv_to_hex(dom_h, min(0.55, max(0.32, dom_s * 0.75)), 0.96, "eb"),
            "fab_subtle": _hsv_to_hex(dom_h, min(0.40, dom_s * 0.50), 0.22, "99"),
            "on_fab": _hsv_to_hex(dom_h, 0.85, 0.28, ""),
            "on_fab_subtle": _hsv_to_hex(dom_h, 0.25, 0.95, "aa"),
            "hud": _hsv_to_hex(dom_h, min(0.40, dom_s * 0.50), 0.13, "d0"),
            "wt_bg": _hsv_to_hex(dom_h, min(0.38, dom_s * 0.48), 0.12, "eb"),
            "text": _hsv_to_hex(dom_h, min(0.18, dom_s * 0.22), 0.96, ""),
            "muted": _hsv_to_hex(dom_h, min(0.24, dom_s * 0.30), 0.82, ""),
            "hi": _hsv_to_hex(dom_h, min(0.55, max(0.32, dom_s * 0.75)), 0.96, ""),
            "on_accent": _hsv_to_hex(dom_h, 0.85, 0.28, ""),
            "on_btn": _hsv_to_hex(dom_h, 0.22, 0.95, ""),
            "on_pos": "#08381d",
            "on_info": _hsv_to_hex(sec_h, 0.75, 0.28, ""),
            "on_warn": "#452b00",
            "on_danger": "#ffdad6",
            "on_special": _hsv_to_hex(ter_h, 0.75, 0.28, ""),
        }

    def sync_wallpaper_theme(activate=True):
        """Samples phone wallpaper/background image or falls back to active seed/background color."""
        pal = None
        for fp in _find_wallpaper_candidates():
            try:
                with open(fp, "rb") as f:
                    raw = f.read()
                # Check if PNG or raw pixels; if PNG/JPEG, extract raw stream bytes cleanly
                sampled = _sample_dominant_hsv(raw)
                if sampled is not None:
                    h, s, v = sampled
                    base_name = to_text(os.path.basename(fp))
                    pal = _build_m3_from_hsv(h, s, v, label="Phone: " + clip(base_name, 16))
                    state.wp_last_info = "{} (hue {} deg)".format(clip(base_name, 20), int(round(h)))
                    break
            except Exception:
                continue

        if pal is None:
            # Fallback when Android restricts external wallpaper files: derive from active seed/UI
            seed_pal = M3_SEEDS.get(state.m3_seed, M3_SEEDS["orchid"])
            r_hex = seed_pal["accent"]
            r, g, b, _ = _parse_hex_rgba(r_hex)
            h, s, v = _rgb_to_hsv(r, g, b)
            pal = _build_m3_from_hsv(h, max(s, 0.45), 0.25, label=seed_pal["name"] + " Sync")
            state.wp_last_info = "Seed " + seed_pal["name"] + " (no file access)"

        M3_SEEDS["wallpaper"] = pal
        if activate:
            state.m3_seed = "wallpaper"
            state.theme = "m3"
            state.status_msg = "Material You synced to " + pal["name"]
        _restart()

    def iv(field_name):
        obj = _input_values.get(field_name)
        if obj is None:
            cls = getattr(_rpkg.store, "FieldInputValue", None)
            if cls is not None:
                try:
                    obj = cls(state, field_name, default=False)
                except Exception:
                    obj = cls(state, field_name)
                _input_values[field_name] = obj
        return obj

    def blur_inputs():
        for obj in list(_input_values.values()):
            try:
                if hasattr(obj, "disable"):
                    obj.disable()
                elif hasattr(obj, "editable"):
                    obj.editable = False
            except Exception:
                pass

    def _apply_typed_value(field_name, raw_val):
        cleaned = to_text(raw_val)
        setattr(state, field_name, cleaned)
        if field_name == "search":
            state.page = 0
        elif field_name == "char_search":
            state.char_page = 0
        elif field_name == "label_search":
            state.label_page = 0
        elif field_name == "media_search":
            state.media_page = 0
        elif field_name == "audio_search":
            state.audio_page = 0
        elif field_name == "wt_focus":
            invalidate_wt_cache()

    def open_keypad(field_name, title_label=""):
        blur_inputs()
        state.keypad_open = False
        state.keypad_field = None
        cur_val = to_text(getattr(state, field_name, "") or "")
        prompt_txt = to_text(title_label or field_name)
        inv_fn = getattr(_rx, "invoke_in_new_context", None) or getattr(_rpkg, "invoke_in_new_context", None)
        inp_fn = getattr(_rx, "input", None) or getattr(_rpkg, "input", None)
        try:
            if callable(inv_fn) and callable(inp_fn):
                entered = inv_fn(inp_fn, prompt_txt, default=cur_val, allow=None, exclude="{}")
                if entered is not None:
                    _apply_typed_value(field_name, entered)
                    state.status_msg = "Input updated: " + to_text(entered)
            elif callable(inp_fn):
                entered = inp_fn(prompt_txt, default=cur_val, allow=None, exclude="{}")
                if entered is not None:
                    _apply_typed_value(field_name, entered)
                    state.status_msg = "Input updated: " + to_text(entered)
            else:
                state.status_msg = "Text input is unavailable on this runtime."
        except Exception as e:
            state.status_msg = "Keyboard input error: " + to_text(e)
        _restart()

    def close_keypad(apply_val=False):
        if apply_val and state.keypad_field:
            _apply_typed_value(state.keypad_field, state.keypad_buf)
        state.keypad_open = False
        state.keypad_field = None
        _restart()

    def kp_push(ch):
        state.keypad_buf = state.keypad_buf + to_text(ch)
        _restart()

    def kp_back():
        if state.keypad_buf:
            state.keypad_buf = state.keypad_buf[:-1]
            _restart()

    def kp_clear():
        state.keypad_buf = ""
        _restart()

    def kp_set(val):
        state.keypad_buf = to_text(val)
        _restart()

    def focus_iv(field_name):
        target = iv(field_name)
        if target is None:
            return
        for k, obj in list(_input_values.items()):
            if k != field_name:
                try:
                    if hasattr(obj, "disable"):
                        obj.disable()
                    elif hasattr(obj, "editable"):
                        obj.editable = False
                except Exception:
                    pass
        try:
            if hasattr(target, "enable"):
                target.enable()
            elif hasattr(target, "editable"):
                target.editable = True
        except Exception:
            pass
        _restart()

    def esc(val):
        return to_text(val).replace("{", "{{")

    def clip(text, maxlen=42):
        s = to_text(text).replace("\n", " ").strip()
        if len(s) > maxlen:
            return s[:maxlen - 3] + "..."
        return s

    _CACHED_FONT = [False, None]

    def pick_legible_font():
        if _CACHED_FONT[0]:
            return _CACHED_FONT[1]
        candidates = [
            "/system/fonts/Roboto-Medium.ttf",
            "/system/fonts/Roboto-Regular.ttf",
            "/system/fonts/NotoSans-Regular.ttf",
            "/system/fonts/DroidSans.ttf",
            "DejaVuSans.ttf",
        ]
        chosen = None
        for fp in candidates:
            try:
                if os.path.isfile(fp):
                    chosen = fp
                    break
            except Exception:
                pass
        _CACHED_FONT[0] = True
        _CACHED_FONT[1] = chosen
        if chosen:
            try:
                st_root = getattr(_rpkg, "style", None)
                if st_root is not None:
                    if hasattr(st_root, "text"):
                        st_root.text.font = chosen
                    if hasattr(st_root, "button_text"):
                        st_root.button_text.font = chosen
            except Exception:
                pass
        return chosen

    def fs(px):
        try:
            h = float(_rpkg.config.screen_height or 720)
            # Slightly larger (~15%) with a comfortable minimum size for readability
            scaled = (float(px) * 1.15) * (h / 720.0)
            return max(15, int(round(scaled)))
        except Exception:
            return max(15, int(round(float(px) * 1.15)))

    def corner_align():
        corners = [
            (0.99, 0.01),
            (0.01, 0.01),
            (0.99, 0.99),
            (0.01, 0.99),
        ]
        return corners[state.corner % 4]

    def hud_align():
        c = state.corner % 4
        if c in (0, 2):
            return (0.01, 0.01)
        return (0.99, 0.01)

    def wt_overlay_align():
        p = state.wt_pos % 3
        if p == 0:
            return (0.5, 0.01)
        elif p == 1:
            return (0.5, 0.98)
        return (0.01, 0.14)

    def wt_pos_name():
        return ["Top", "Bottom", "Left"][state.wt_pos % 3]

    def cycle_wt_pos():
        state.wt_pos = (state.wt_pos + 1) % 3
        _restart()

    def wt_mode_name(m=None):
        m = m or state.wt_mode
        for k, lbl in WT_MODES:
            if k == m:
                return lbl
        return "Smart Best"

    def set_wt_mode(m):
        state.wt_mode = m
        invalidate_wt_cache()
        state.status_msg = "Walkthrough Mode: " + wt_mode_name(m)
        _restart()

    def cycle_wt_mode():
        keys = [k for k, _ in WT_MODES]
        idx = keys.index(state.wt_mode) if state.wt_mode in keys else 0
        set_wt_mode(keys[(idx + 1) % len(keys)])

    def invalidate_wt_cache():
        global _wt_tick
        _wt_tick += 1
        _wt_cache["key"] = None
        _wt_cache["data"] = None

    def corner_name():
        return ["Top-Right", "Top-Left", "Bottom-Right", "Bottom-Left"][state.corner % 4]

    def cycle_corner():
        state.corner = (state.corner + 1) % 4
        _restart()

    def toggle_btn_subtle():
        state.btn_subtle = not state.btn_subtle
        _restart()

    def set_tab(t):
        state.keypad_open = False
        state.keypad_field = None
        blur_inputs()
        state.tab = t
        state.edit_target = None
        state.char_edit = None
        state.status_msg = ""
        _restart()

    def open_walkthrough_tab():
        state.tab = "radar"
        state.radar_sub = "walkthrough"
        state.edit_target = None
        state.char_edit = None
        _rx.show_screen("um85_menu")
        _restart()

    def jump_to_var_search(keyword):
        state.tab = "vars"
        state.scope = "store"
        state.path = []
        state.type_filter = "all"
        state.search = str(keyword or "")
        state.page = 0
        state.edit_target = None
        state.status_msg = "Searching variables for '{}'".format(keyword)
        _restart()

    def set_radar_sub(sub):
        state.keypad_open = False
        state.keypad_field = None
        blur_inputs()
        state.radar_sub = sub
        state.status_msg = ""
        _restart()

    def set_saves_sub(sub):
        state.keypad_open = False
        state.keypad_field = None
        blur_inputs()
        state.saves_sub = sub
        state.status_msg = ""
        _restart()

    def set_tools_sub(sub):
        state.keypad_open = False
        state.keypad_field = None
        blur_inputs()
        state.tools_sub = sub
        state.status_msg = ""
        _restart()

    def set_scope(sc):
        state.scope = sc
        state.path = []
        state.search = ""
        state.page = 0
        state.edit_target = None
        if state.type_filter == "diff" and sc != "store":
            state.type_filter = "all"
        _restart()

    def set_filter(f):
        state.type_filter = f
        state.page = 0
        _restart()

    def change_page(delta, which="vars"):
        if which == "labels":
            state.label_page = max(0, state.label_page + delta)
        elif which == "chars":
            state.char_page = max(0, state.char_page + delta)
        elif which == "saves":
            state.save_page = max(0, state.save_page + delta)
        elif which == "feed":
            state.feed_page = max(0, state.feed_page + delta)
        elif which == "history":
            state.history_page = max(0, state.history_page + delta)
        elif which == "media":
            state.media_page = max(0, state.media_page + delta)
        elif which == "audio":
            state.audio_page = max(0, state.audio_page + delta)
        else:
            state.page = max(0, state.page + delta)
        _restart()

    # ==========================================================================
    # VARIABLES, OBJECT DRILL-DOWN, FREEZE & WATCH
    # ==========================================================================
    def is_primitive(val):
        return isinstance(val, (bool, float)) or isinstance(val, _INT_TYPES) or isinstance(val, _STR_TYPES)

    def is_browsable(val):
        if isinstance(val, (dict, list)):
            return len(val) > 0
        if is_primitive(val) or val is None:
            return False
        if isinstance(val, (types.ModuleType, types.FunctionType, types.MethodType,
                            types.BuiltinFunctionType, type, tuple, set)):
            return False
        if (not _IS_PY2) and isinstance(val, bytes):
            return False
        if is_primitive(val) or val is None:
            return False
        mod = getattr(type(val), "__module__", "") or ""
        if mod.startswith("renpy."):
            try:
                d = getattr(val, "__dict__", None)
                if not isinstance(d, dict):
                    return False
                extra = [k for k in d.keys() if not k.startswith("_") and k not in _ADV_CHAR_KEYS]
                return len(extra) > 0
            except Exception:
                return False
        try:
            d = getattr(val, "__dict__", None)
            return isinstance(d, dict) and len(d) > 0
        except Exception:
            return False

    def _root_dict(root_kind):
        if root_kind == "persistent":
            return _rpkg.game.persistent.__dict__
        return _rpkg.store.__dict__

    def resolve_container(path):
        if not path:
            return _root_dict(state.scope)
        first_kind, first_key = path[0]
        obj = _root_dict(first_kind)[first_key]
        for kind, key in path[1:]:
            if kind in ("dict", "list"):
                obj = obj[key]
            elif kind == "attr":
                obj = getattr(obj, key)
        return obj

    def get_by_path(path):
        if not path:
            return None
        if len(path) == 1:
            kind, key = path[0]
            return _root_dict(kind)[key]
        parent = resolve_container(path[:-1])
        kind, key = path[-1]
        if kind in ("dict", "list"):
            return parent[key]
        return getattr(parent, key)

    def set_by_path(path, new_val):
        if not path:
            return False
        try:
            if len(path) == 1:
                kind, key = path[0]
                if kind == "persistent":
                    setattr(_rpkg.game.persistent, key, new_val)
                else:
                    _rpkg.store.__dict__[key] = new_val
                return True
            parent = resolve_container(path[:-1])
            kind, key = path[-1]
            if kind in ("dict", "list"):
                parent[key] = new_val
            else:
                setattr(parent, key, new_val)
            return True
        except Exception as e:
            state.status_msg = "Failed to set value: {}".format(e)
            return False

    def path_to_str(path):
        parts = []
        for idx, (kind, key) in enumerate(path):
            if idx == 0:
                if kind == "persistent":
                    parts.append("persistent." + str(key))
                else:
                    parts.append(str(key))
            elif kind == "dict":
                parts.append("[{}]".format(repr(key)))
            elif kind == "list":
                parts.append("[{}]".format(key))
            else:
                parts.append(".{}".format(key))
        return "".join(parts)

    def search_guide_text(section):
        guides = {
            "vars": "Stats & Saves search checks live numbers, switches, names, and groups in memory (plus nested stats when Deep is ON). Tip: use short words or numbers, and tap Snapshot + Diff to spot changes.",
            "guide": "Guide lets you score choices for the best path, watch live stat changes, check upcoming if-checks, review past choices, or pin/lock important values on screen.",
            "media": "Media search filters image and video file names in the game assets. Turn ON GUI or All+ if you also want interface graphics.",
            "audio": "Audio search filters music and sound effect file names so you can preview tracks, lock background music, or adjust volume.",
            "chars": "Characters search matches a character's shown name or internal code name so you can rename them in-game.",
            "scenes": "Scenes lets you filter jump/replay scene labels, or index and search across loaded dialogue lines, choices, if-checks, jumps, and code.",
            "saves": "Saves lets you create labeled save slots, load/copy/delete saves, or save/export cheat presets and settings profiles.",
            "tools": "Tools holds playback speed, text display, theme/Material You Expressive options, gallery unlocks, a Python box, and stuck-screen hiding.",
        }
        return guides.get(section, "Search filters matching names, text, or values in the current section.")

    def friendly_type_label(val):
        if isinstance(val, bool):
            return "Switch (True/False)"
        if is_num(val):
            return "Number / Stat"
        if isinstance(val, _STR_TYPES):
            return "Text / Name"
        if isinstance(val, dict):
            return "Group / Table ({} items)".format(len(val))
        if isinstance(val, list):
            return "List ({} items)".format(len(val))
        return "Character / Object ({})".format(type(val).__name__)

    def format_val(val):
        if isinstance(val, bool):
            return "True" if val else "False"
        if isinstance(val, float):
            return "{:.2f}".format(val)
        if isinstance(val, _INT_TYPES):
            return to_text(val)
        if isinstance(val, _STR_TYPES):
            s = to_text(val).replace("\n", " ")
            if len(s) > 26:
                s = s[:23] + "..."
            return '"{}"'.format(s)
        if isinstance(val, dict):
            return "<dict: {} items>".format(len(val))
        if isinstance(val, list):
            return "<list: {} items>".format(len(val))
        return "<{}>".format(type(val).__name__)

    def safe_get_formatted(pt):
        try:
            return format_val(get_by_path(list(pt)))
        except Exception:
            return "<unavailable>"

    def _scan_store_primitives(limit=400):
        out = {}
        count = 0
        sd = _rpkg.store.__dict__
        for k, v in list(sd.items()):
            if count >= limit:
                break
            ks = str(k)
            if ks.startswith("_") or ks in _SKIP_NAMES:
                continue
            if is_primitive(v):
                out[(("store", k),)] = v
                count += 1
            elif isinstance(v, dict) and len(v) <= 120:
                for dk, dv in list(v.items()):
                    if count >= limit:
                        break
                    if is_primitive(dv):
                        out[(("store", k), ("dict", dk))] = dv
                        count += 1
            elif is_browsable(v) and not isinstance(v, list):
                try:
                    od = getattr(v, "__dict__", {})
                    is_adv = (getattr(type(v), "__module__", "") or "").startswith("renpy.")
                    for ak, av in list(od.items()):
                        if count >= limit:
                            break
                        if str(ak).startswith("_"):
                            continue
                        if is_adv and ak in _ADV_CHAR_KEYS:
                            continue
                        if is_primitive(av):
                            out[(("store", k), ("attr", ak))] = av
                            count += 1
                except Exception:
                    pass
        return out

    def take_snapshot():
        snapshot.clear()
        snapshot.update(_scan_store_primitives(limit=800))
        state.status_msg = "Snapshot saved ({} vars). Play a bit, then tap 'Diff'.".format(len(snapshot))
        _restart()

    def get_diff_entries():
        if not snapshot:
            return []
        current = _scan_store_primitives(limit=800)
        q = (state.search or "").strip().lower()
        diffs = []
        for pt, cur_val in current.items():
            if pt in snapshot and snapshot[pt] != cur_val:
                label = path_to_str(pt)
                if q and q not in label.lower() and q not in to_text(cur_val).lower():
                    continue
                diffs.append((label, cur_val, snapshot[pt], list(pt)))
        diffs.sort(key=lambda x: x[0].lower())
        return diffs

    def _matches_filter_and_query(k_str, v, prim, brows, q):
        if not prim and not brows:
            return False
        if state.type_filter == "num" and not is_num(v):
            return False
        elif state.type_filter == "bool" and not isinstance(v, bool):
            return False
        elif state.type_filter == "str" and not isinstance(v, _STR_TYPES):
            return False
        elif state.type_filter == "obj" and not brows:
            return False
        if not q:
            return True
        val_str = to_text(v).lower() if prim else ""
        return (q in k_str.lower()) or (q in val_str)

    def _scan_nested_matches(base_path, obj, q, out_list, seen_paths, depth=0, max_depth=2, max_total=150):
        if len(out_list) >= max_total or depth >= max_depth or obj is None:
            return
        if isinstance(obj, dict):
            sub_kind = "dict"
            try:
                sub_items = list(obj.items())
            except Exception:
                return
            is_adv = False
        elif isinstance(obj, list):
            sub_kind = "list"
            try:
                sub_items = list(enumerate(obj))
            except Exception:
                return
            is_adv = False
        else:
            if is_primitive(obj) or isinstance(obj, (types.ModuleType, types.FunctionType,
                                                     types.MethodType, types.BuiltinFunctionType, type)):
                return
            sub_kind = "attr"
            try:
                sub_items = list(getattr(obj, "__dict__", {}).items())
            except Exception:
                return
            is_adv = (getattr(type(obj), "__module__", "") or "").startswith("renpy.")

        if len(sub_items) > 150:
            return

        for sk, sv in sub_items:
            if len(out_list) >= max_total:
                break
            try:
                sk_str = "[{}]".format(sk) if sub_kind == "list" else to_text(sk)
            except Exception:
                continue
            if sub_kind != "list" and sk_str.startswith("_"):
                continue
            if is_adv and sk_str in _ADV_CHAR_KEYS:
                continue
            npath = list(base_path) + [(sub_kind, sk)]
            pt = tuple(npath)
            if pt in seen_paths:
                continue
            prim = is_primitive(sv)
            brows = is_browsable(sv)
            full_label = path_to_str(npath)
            if _matches_filter_and_query(full_label, sv, prim, brows, q):
                seen_paths.add(pt)
                out_list.append((full_label, sv, prim, brows, npath))
            if brows and depth + 1 < max_depth:
                _scan_nested_matches(npath, sv, q, out_list, seen_paths, depth + 1, max_depth, max_total)

    def get_entries():
        entries = []
        q = (state.search or "").strip().lower()
        try:
            container = resolve_container(state.path)
        except Exception:
            state.path = []
            container = _root_dict(state.scope)

        at_root = (len(state.path) == 0)

        if isinstance(container, list):
            kind = "list"
            items = list(enumerate(container))
        elif isinstance(container, dict):
            kind = state.scope if at_root else "dict"
            items = list(container.items())
        else:
            kind = "attr"
            try:
                items = list(getattr(container, "__dict__", {}).items())
            except Exception:
                items = []

        is_adv = (getattr(type(container), "__module__", "") or "").startswith("renpy.")
        seen_paths = set()

        for k, v in items:
            try:
                k_str = "[{}]".format(k) if kind == "list" else to_text(k)
            except Exception:
                continue

            if at_root:
                if k_str.startswith("__"):
                    continue
                if state.scope == "store":
                    # Allow searching _prefixed game vars or skipped names when user explicitly enters a query
                    if not q and (k_str.startswith("_") or k_str in _SKIP_NAMES):
                        continue
                    if q and k_str in ("um85", "renpy", "store", "config", "gui", "style", "build", "preferences", "persistent"):
                        continue
                else:
                    if k_str.startswith("_") and not q:
                        continue
            else:
                if kind != "list" and k_str.startswith("_"):
                    continue
                if is_adv and k_str in _ADV_CHAR_KEYS:
                    continue

            prim = is_primitive(v)
            brows = is_browsable(v)
            item_path = list(state.path) + [(kind, k)]
            pt = tuple(item_path)

            if _matches_filter_and_query(k_str, v, prim, brows, q):
                if pt not in seen_paths:
                    seen_paths.add(pt)
                    entries.append((k_str, v, prim, brows, item_path))

            # Deep search inside dicts/objects/lists when searching at root
            if q and at_root and state.search_deep and brows:
                _scan_nested_matches(item_path, v, q, entries, seen_paths, depth=0, max_depth=2, max_total=150)

        if kind != "list":
            entries.sort(key=lambda x: (0 if x[2] else 1, x[0].lower()))
        return entries

    def drill_into(item_path):
        state.path = list(item_path)
        state.search = ""
        state.page = 0
        state.edit_target = None
        _restart()

    def go_up():
        if state.path:
            state.path = state.path[:-1]
            state.search = ""
            state.page = 0
            state.edit_target = None
        _restart()

    def _record_edit(item_path, new_val):
        pt = tuple(item_path)
        lbl = path_to_str(item_path)
        edited_session[pt] = {"value": new_val, "label": lbl}
        if pt in frozen:
            frozen[pt]["value"] = new_val
        if pt in radar_prev:
            radar_prev[pt] = new_val
        invalidate_wt_cache()

    def quick_adjust(item_path, delta):
        try:
            cur = get_by_path(item_path)
            if isinstance(cur, bool):
                new_val = not cur
            elif isinstance(cur, _INT_TYPES):
                new_val = cur + int(delta)
            elif isinstance(cur, float):
                new_val = round(cur + float(delta), 4)
            else:
                return
            if set_by_path(item_path, new_val):
                _record_edit(item_path, new_val)
                state.status_msg = "{} = {}".format(path_to_str(item_path), format_val(new_val))
        except Exception as e:
            state.status_msg = "Error: {}".format(e)
        _restart()

    def open_editor(item_path):
        try:
            cur = get_by_path(item_path)
            state.tab = "vars"
            state.edit_target = (list(item_path), path_to_str(item_path), cur)
            state.edit_input = "" if cur is None else to_text(cur)
            state.status_msg = ""
        except Exception as e:
            state.status_msg = "Cannot edit: {}".format(e)
        _restart()

    def close_editor():
        blur_inputs()
        state.edit_target = None
        _restart()

    def save_editor():
        if not state.edit_target:
            return
        item_path, label, orig = state.edit_target
        raw = state.edit_input
        try:
            if isinstance(orig, bool):
                new_val = raw.strip().lower() in ("true", "1", "yes", "on")
            elif isinstance(orig, _INT_TYPES):
                new_val = int(float(raw.strip()))
            elif isinstance(orig, float):
                new_val = float(raw.strip())
            else:
                new_val = to_text(raw)
            if set_by_path(item_path, new_val):
                _record_edit(item_path, new_val)
                state.status_msg = "Saved {} = {}".format(label, format_val(new_val))
                state.edit_target = None
        except Exception as e:
            state.status_msg = "Invalid value: {}".format(e)
        _restart()

    def editor_delta(delta):
        if not state.edit_target:
            return
        item_path, label, orig = state.edit_target
        try:
            if isinstance(orig, int):
                val = int(float(state.edit_input.strip() or "0")) + int(delta)
                state.edit_input = str(val)
            elif isinstance(orig, float):
                val = round(float(state.edit_input.strip() or "0") + float(delta), 4)
                state.edit_input = str(val)
        except Exception:
            pass
        _restart()

    def toggle_freeze(item_path):
        pt = tuple(item_path)
        if pt in frozen:
            del frozen[pt]
            state.status_msg = "Unfroze {}".format(path_to_str(item_path))
        else:
            try:
                cur = get_by_path(item_path)
                frozen[pt] = {"value": cur, "label": path_to_str(item_path)}
                state.status_msg = "Frozen {} at {}".format(path_to_str(item_path), format_val(cur))
            except Exception as e:
                state.status_msg = "Freeze failed: {}".format(e)
        _restart()

    def toggle_watch(item_path):
        pt = tuple(item_path)
        if pt in watched:
            del watched[pt]
            state.status_msg = "Removed {} from HUD".format(path_to_str(item_path))
        else:
            watched[pt] = {"label": path_to_str(item_path)}
            state.show_hud = True
            state.status_msg = "Pinned {} to HUD".format(path_to_str(item_path))
        _restart()

    def unfreeze_key(pt):
        if pt in frozen:
            lbl = frozen[pt]["label"]
            del frozen[pt]
            state.status_msg = "Unfroze {}".format(lbl)
        _restart()

    def unwatch_key(pt):
        if pt in watched:
            lbl = watched[pt]["label"]
            del watched[pt]
            state.status_msg = "Unpinned {}".format(lbl)
        _restart()

    def clear_all_frozen():
        frozen.clear()
        state.status_msg = "Cleared all frozen variables."
        _restart()

    def clear_all_watched():
        watched.clear()
        state.status_msg = "Cleared all HUD watches."
        _restart()

    def cycle_meter_max():
        opts = [100.0, 250.0, 1000.0, 9999.0]
        cur = float(state.meter_max or 100.0)
        try:
            idx = opts.index(cur)
        except ValueError:
            idx = 0
        state.meter_max = opts[(idx + 1) % len(opts)]
        state.status_msg = "Meter Scale Max: {}".format(int(state.meter_max))
        _restart()

    def meter_dragged(drags, drop):
        if drags:
            try:
                state.meter_pos = (int(drags[0].x), int(drags[0].y))
            except Exception:
                pass

    def get_meter_items(limit=4):
        cap = max(1.0, float(state.meter_max or 100.0))
        out = []
        for pt, info in list(watched.items()):
            val = safe_get_formatted(pt)
            # Pull numeric value directly if primitive numeric
            raw = None
            try:
                cur_obj = _rpkg.store
                for kind_s, key_s in pt:
                    if kind_s == "store":
                        cur_obj = getattr(cur_obj, key_s, None)
                    elif kind_s == "attr":
                        cur_obj = getattr(cur_obj, key_s, None)
                    elif kind_s == "dict":
                        cur_obj = cur_obj.get(key_s, None) if isinstance(cur_obj, dict) else None
                    elif kind_s == "list":
                        cur_obj = cur_obj[key_s] if isinstance(cur_obj, list) and 0 <= key_s < len(cur_obj) else None
            except Exception:
                raw = None
            if is_num(cur_obj):
                num_v = float(cur_obj)
                pct = max(0.0, min(100.0, (num_v / cap) * 100.0))
                short_lbl = to_text(pt[-1][1]) if pt else "Stat"
                out.append({
                    "name": clip(short_lbl, 14),
                    "val_txt": format_val(cur_obj),
                    "pct": pct,
                })
                if len(out) >= limit:
                    break
        return out

    def get_hud_lines():
        lines = []
        for pt, info in list(watched.items())[:10]:
            val = safe_get_formatted(pt)
            prefix = "[F] " if pt in frozen else ""
            lines.append("{}{}: {}".format(prefix, info["label"], val))
        return lines

    # ==========================================================================
    # AUTO-WALKTHROUGH & ROUTE ADVISOR ENGINE (DEEP AST ANALYSIS + SCORING)
    # ==========================================================================
    def _eval_cond(cond):
        if cond is None:
            return (True, "Always")
        cstr = to_text(cond).strip()
        if not cstr or cstr == "True":
            return (True, "Always")
        try:
            res = bool(eval(cstr, _rpkg.store.__dict__))
            return (res, cstr)
        except Exception:
            return (None, cstr)

    def _first_req_var(cond_str):
        if not cond_str or cond_str == "Always":
            return ""
        reserved = {"True", "False", "None", "and", "or", "not", "in", "is", "len", "int", "str", "float"}
        for m in _IDENT_RE.findall(cond_str):
            if m not in reserved and not m.startswith("_"):
                return m
        return ""

    def _ast_name(node):
        if isinstance(node, py_ast.Name):
            return node.id
        if isinstance(node, py_ast.Attribute):
            base = _ast_name(node.value)
            return (base + "." + node.attr) if base else node.attr
        if isinstance(node, py_ast.Subscript):
            base = _ast_name(node.value)
            try:
                sl = node.slice
                if hasattr(py_ast, "Index") and isinstance(sl, py_ast.Index):
                    sl = sl.value
                if _AST_CONST is not None and isinstance(sl, _AST_CONST):
                    key_s = repr(sl.value)
                elif isinstance(sl, py_ast.Str):
                    key_s = repr(sl.s)
                elif isinstance(sl, py_ast.Num):
                    key_s = str(sl.n)
                elif isinstance(sl, py_ast.Name):
                    key_s = sl.id
                else:
                    key_s = "..."
            except Exception:
                key_s = "..."
            return "{}[{}]".format(base, key_s) if base else ""
        return ""

    def _ast_const_val(node):
        if _AST_CONST is not None and isinstance(node, _AST_CONST):
            return (True, node.value)
        if isinstance(node, py_ast.UnaryOp) and isinstance(node.op, py_ast.USub):
            ok, v = _ast_const_val(node.operand)
            if ok and is_num(v):
                return (True, -v)
        if hasattr(py_ast, "Num") and isinstance(node, py_ast.Num):
            return (True, node.n)
        if hasattr(py_ast, "Str") and isinstance(node, py_ast.Str):
            return (True, node.s)
        if hasattr(py_ast, "NameConstant") and isinstance(node, py_ast.NameConstant):
            return (True, node.value)
        return (False, None)

    def _is_neg_name(name):
        nl = name.lower()
        for w in _NEG_WORDS:
            if w in nl:
                return True
        return False

    def _parse_python_effects(src):
        """Parse a Ren'Py Python block into weighted stat changes, calls, bad_end, and video hints."""
        effects = []
        calls = []
        mod_vars = set()
        pos_weight = 0.0
        neg_weight = 0.0
        bad_end = False
        has_video = False

        if not src:
            return (effects, calls, mod_vars, pos_weight, neg_weight, bad_end, has_video)

        src_low = src.lower()
        if "movie(" in src_low or "movie_cutscene" in src_low or ".webm" in src_low or ".mp4" in src_low:
            has_video = True
        if "mainmenu(" in src_low or "full_restart(" in src_low:
            bad_end = True

        parsed_ok = False
        try:
            tree = py_ast.parse(src)
            parsed_ok = True
            for node in py_ast.walk(tree):
                if isinstance(node, py_ast.AugAssign):
                    target = _ast_name(node.target)
                    if not target or target.startswith("_"):
                        continue
                    mod_vars.add(target)
                    mod_vars.add(target.split(".")[0].split("[")[0])
                    ok, val = _ast_const_val(node.value)
                    op_sym = "+="
                    if isinstance(node.op, py_ast.Sub):
                        op_sym = "-="
                    elif isinstance(node.op, py_ast.Mult):
                        op_sym = "*="
                    elif isinstance(node.op, py_ast.Div):
                        op_sym = "/="
                    val_txt = repr(val) if ok else "..."
                    eff = "{} {} {}".format(target, op_sym, val_txt)
                    if eff not in effects:
                        effects.append(eff)

                    is_neg_var = _is_neg_name(target)
                    if ok and is_num(val):
                        effective_delta = val if op_sym == "+=" else (-val if op_sym == "-=" else 0)
                        mag = 1.0 + min(abs(effective_delta), 10.0) * 0.12
                        if effective_delta > 0:
                            if is_neg_var:
                                neg_weight += mag
                            else:
                                pos_weight += mag
                        elif effective_delta < 0:
                            if is_neg_var:
                                pos_weight += mag
                            else:
                                neg_weight += mag
                    elif op_sym == "+=":
                        pos_weight += 1.0
                    elif op_sym == "-=":
                        neg_weight += 1.0

                elif isinstance(node, py_ast.Assign):
                    ok, val = _ast_const_val(node.value)
                    for t in node.targets:
                        target = _ast_name(t)
                        if not target or target.startswith("_"):
                            continue
                        mod_vars.add(target)
                        mod_vars.add(target.split(".")[0].split("[")[0])
                        val_txt = repr(val) if ok else "..."
                        eff = "{} = {}".format(target, val_txt)
                        if eff not in effects:
                            effects.append(eff)
                        is_neg_var = _is_neg_name(target)
                        if ok and isinstance(val, bool):
                            if val:
                                if is_neg_var:
                                    neg_weight += 0.8
                                else:
                                    pos_weight += 0.6
                            else:
                                if is_neg_var:
                                    pos_weight += 0.6
                        elif ok and is_num(val) and val > 0 and not is_neg_var:
                            pos_weight += 0.6

                elif isinstance(node, py_ast.Call):
                    fname = _ast_name(node.func)
                    if not fname:
                        continue
                    fl = fname.lower()
                    if fl in ("mainmenu", "renpy.full_restart", "renpy.quit"):
                        bad_end = True
                    if "movie" in fl:
                        has_video = True
                    skip = False
                    for pref in _IGNORE_CALL_PREFIXES:
                        if fl == pref or fl.startswith(pref + "."):
                            skip = True
                            break
                    if skip:
                        continue
                    arg_parts = []
                    for a in node.args[:3]:
                        ok, v = _ast_const_val(a)
                        if ok:
                            arg_parts.append(repr(v))
                        else:
                            an = _ast_name(a)
                            arg_parts.append(an if an else "...")
                    sig = "{}({})".format(fname, ", ".join(arg_parts))
                    if len(sig) > 46:
                        sig = sig[:43] + "..."
                    if sig not in calls:
                        calls.append(sig)
                    if any(w in fl for w in ("add", "gain", "inc", "boost", "unlock", "love", "affection", "point", "trust", "win")):
                        pos_weight += 1.0
                    elif any(w in fl for w in ("lose", "sub", "dec", "fail", "hurt", "damage", "penal")):
                        neg_weight += 1.0
        except Exception:
            parsed_ok = False

        if not parsed_ok:
            for raw_line in src.splitlines():
                line = raw_line.strip()
                if not line or line.startswith("#"):
                    continue
                m = _ASSIGN_RE.match(line)
                if m and not line.startswith(("if ", "elif ", "while ", "for ", "def ", "class ")):
                    lhs, op, rhs = m.group(1).strip(), m.group(2), m.group(3).strip()
                    mod_vars.add(lhs)
                    eff = "{} {} {}".format(lhs, op, rhs[:20])
                    if eff not in effects:
                        effects.append(eff)
                    if op == "+=":
                        pos_weight += 1.0
                    elif op == "-=":
                        neg_weight += 1.0

        return (effects, calls, mod_vars, pos_weight, neg_weight, bad_end, has_video)

    def _collect_downstream_if_vars(start_node, max_steps=80):
        found = set()
        if start_node is None:
            return found
        cur = start_node
        visited = set()
        reserved = {"True", "False", "None", "and", "or", "not", "in", "is"}
        for _ in range(max_steps):
            if cur is None or id(cur) in visited:
                break
            visited.add(id(cur))
            if isinstance(cur, _rpkg.ast.If):
                for cond, _ in getattr(cur, "entries", []):
                    cstr = "" if cond is None else str(cond).strip()
                    if not cstr or cstr == "True":
                        continue
                    for ident in _IDENT_RE.findall(cstr):
                        if ident not in reserved and not ident.startswith("_"):
                            found.add(ident)
            elif isinstance(cur, _rpkg.ast.Jump):
                tgt = getattr(cur, "target", None)
                if tgt and not getattr(cur, "expression", False):
                    try:
                        cur = _rpkg.game.script.lookup(tgt)
                        continue
                    except Exception:
                        break
            cur = getattr(cur, "next", None)
        return found

    def _deep_analyze_branch(block, stop_ids, downstream_vars, focus_kw, max_steps=160):
        res = {
            "effects": [],
            "calls": [],
            "jumps": [],
            "mod_vars": set(),
            "pos_weight": 0.0,
            "neg_weight": 0.0,
            "say_count": 0,
            "cg_count": 0,
            "video_count": 0,
            "bad_end": False,
            "bonus_scene": False,
            "key_flag": False,
            "focus_hit": False,
            "entry_ids": set(),
        }
        if not block:
            return res

        queue = []
        if isinstance(block, (list, tuple)):
            for idx, item in enumerate(block):
                if item is not None:
                    queue.append((item, 0))
                    if idx < 8:
                        res["entry_ids"].add(id(item))
        else:
            queue.append((block, 0))
            res["entry_ids"].add(id(block))

        visited = set()
        seen_visuals = set()
        steps = 0

        while queue and steps < max_steps:
            node, depth = queue.pop(0)
            if node is None:
                continue
            nid = id(node)
            if nid in stop_ids or nid in visited:
                continue
            visited.add(nid)
            steps += 1
            if steps <= 12:
                res["entry_ids"].add(nid)

            if isinstance(node, _rpkg.ast.Python):
                src = getattr(getattr(node, "code", None), "source", "") or ""
                effs, calls, mvars, pw, nw, be, hv = _parse_python_effects(src)
                for e in effs:
                    if e not in res["effects"] and len(res["effects"]) < 6:
                        res["effects"].append(e)
                for c in calls:
                    if c not in res["calls"] and len(res["calls"]) < 4:
                        res["calls"].append(c)
                res["mod_vars"].update(mvars)
                res["pos_weight"] += pw
                res["neg_weight"] += nw
                if be:
                    res["bad_end"] = True
                if hv:
                    res["video_count"] += 1

            elif isinstance(node, _rpkg.ast.Say):
                res["say_count"] += 1

            elif isinstance(node, (_rpkg.ast.Scene, _rpkg.ast.Show)):
                imspec = getattr(node, "imspec", None)
                tag_str = ""
                if imspec and len(imspec) > 0:
                    try:
                        tag_str = " ".join(str(x) for x in imspec[0])
                    except Exception:
                        tag_str = str(imspec[0])
                tl = tag_str.lower()
                if tl and tl not in seen_visuals:
                    seen_visuals.add(tl)
                    if any(w in tl for w in ("vid", "movie", "anim", "webm", "mp4")):
                        res["video_count"] += 1
                    elif not tl.startswith("black") and tl != "bg":
                        res["cg_count"] += 1

            elif isinstance(node, _rpkg.ast.Jump):
                tgt = getattr(node, "target", None)
                if tgt and not getattr(node, "expression", False):
                    tstr = str(tgt)
                    tl = tstr.lower()
                    if ("jump", tstr) not in res["jumps"] and len(res["jumps"]) < 3:
                        res["jumps"].append(("jump", tstr))
                    if any(w in tl for w in _BAD_END_WORDS):
                        res["bad_end"] = True
                    if any(w in tl for w in _BONUS_SCENE_WORDS):
                        res["bonus_scene"] = True
                    try:
                        tnode = _rpkg.game.script.lookup(tstr)
                        if tnode is not None and id(tnode) not in stop_ids:
                            res["entry_ids"].add(id(tnode))
                            queue.append((tnode, depth))
                    except Exception:
                        pass
                continue

            elif isinstance(node, _rpkg.ast.Call):
                lbl = getattr(node, "label", None)
                if lbl and not getattr(node, "expression", False):
                    lstr = str(lbl)
                    ll = lstr.lower()
                    if ("call", lstr) not in res["jumps"] and len(res["jumps"]) < 3:
                        res["jumps"].append(("call", lstr))
                    if any(w in ll for w in _BAD_END_WORDS):
                        res["bad_end"] = True
                    if any(w in ll for w in _BONUS_SCENE_WORDS):
                        res["bonus_scene"] = True
                    if depth < 2:
                        try:
                            lnode = _rpkg.game.script.lookup(lstr)
                            if lnode is not None and id(lnode) not in stop_ids:
                                queue.append((lnode, depth + 1))
                        except Exception:
                            pass

            elif isinstance(node, _rpkg.ast.Return):
                if depth == 0:
                    res["bad_end"] = True
                continue

            elif isinstance(node, _rpkg.ast.If):
                matched_one = False
                for cond, sub_blk in getattr(node, "entries", []):
                    passed, _ = _eval_cond(cond)
                    if passed is True:
                        matched_one = True
                        if sub_blk:
                            queue.append((sub_blk[0], depth))
                        break
                if not matched_one:
                    for _, sub_blk in getattr(node, "entries", [])[:2]:
                        if sub_blk:
                            queue.append((sub_blk[0], depth))

            elif isinstance(node, _rpkg.ast.Menu):
                res["say_count"] += 4
                continue

            nxt = getattr(node, "next", None)
            if nxt is not None and id(nxt) not in stop_ids:
                queue.append((nxt, depth))

        if downstream_vars and (res["mod_vars"] & downstream_vars):
            res["key_flag"] = True

        if focus_kw:
            fk = focus_kw.lower()
            haystack = " ".join(
                list(res["mod_vars"])
                + res["effects"]
                + res["calls"]
                + [t for _, t in res["jumps"]]
            ).lower()
            if fk in haystack:
                res["focus_hit"] = True

        return res

    def _score_choice(info, caption, mode, focus_kw):
        fk_caption = bool(focus_kw and focus_kw.lower() in (caption or "").lower())
        focus_hit = info["focus_hit"] or fk_caption
        info["focus_hit"] = focus_hit

        pos = info["pos_weight"]
        neg = info["neg_weight"]
        say = info["say_count"]
        cg = info["cg_count"]
        vid = info["video_count"]
        key = 1 if info["key_flag"] else 0
        bonus = 1 if info["bonus_scene"] else 0
        bad = 1 if info["bad_end"] else 0
        calls_n = len(info["calls"])

        bal = (
            pos * 13.0
            - neg * 12.0
            + key * 10.0
            + vid * 18.0
            + min(cg * 5.0, 20.0)
            + min(say * 0.5, 16.0)
            + bonus * 14.0
            + min(calls_n * 3.0, 9.0)
            - bad * 50.0
            + (30.0 if focus_hit else 0.0)
        )

        if mode == "content":
            sc = (
                vid * 28.0
                + min(cg * 9.0, 36.0)
                + min(say * 1.1, 36.0)
                + bonus * 22.0
                + key * 6.0
                + pos * 4.0
                - bad * 40.0
                + (20.0 if focus_hit else 0.0)
            )
        elif mode == "stats":
            sc = (
                pos * 24.0
                - neg * 20.0
                + key * 14.0
                + min(calls_n * 5.0, 15.0)
                - bad * 35.0
                + (30.0 if focus_hit else 0.0)
            )
        elif mode == "safe":
            sc = (
                -bad * 90.0
                - neg * 22.0
                + pos * 12.0
                + key * 10.0
                + min(say * 0.25, 8.0)
                + (15.0 if focus_hit else 0.0)
            )
        elif mode == "focus":
            sc = (70.0 if focus_hit else 0.0) + bal * 0.5
        else:
            sc = bal

        return int(round(sc))

    def _build_choice_summary(info):
        parts = []
        if info["bad_end"]:
            parts.append("WARN: Bad End / Exit")
        if info["focus_hit"]:
            parts.append("FOCUS")
        if info["key_flag"]:
            parts.append("KEY FLAG")
        for e in info["effects"][:3]:
            parts.append(e)
        if not info["effects"] and info["calls"]:
            parts.append(info["calls"][0])
        if info["video_count"] > 0:
            parts.append("+{} VID".format(info["video_count"]))
        if info["cg_count"] > 0:
            parts.append("+{} CG".format(info["cg_count"]))
        if info["say_count"] >= 6:
            parts.append("+{} lines".format(info["say_count"]))
        if info["jumps"]:
            parts.append("-> " + info["jumps"][0][1])
        if not parts:
            return "Flavor / Neutral"
        return " | ".join(parts)

    def _get_current_node():
        try:
            ctx = _rpkg.game.context()
            cur = getattr(ctx, "current", None)
            if cur is None:
                return None
            return _rpkg.game.script.lookup(cur)
        except Exception:
            return None

    def analyze_menu_node(menu_node, steps_ahead=0):
        mode = state.wt_mode
        focus_kw = (state.wt_focus or "").strip()

        stop_ids = set()
        after = getattr(menu_node, "next", None)
        cur_s = after
        for _ in range(6):
            if cur_s is None:
                break
            stop_ids.add(id(cur_s))
            cur_s = getattr(cur_s, "next", None)

        downstream_vars = _collect_downstream_if_vars(after, max_steps=80)

        items = []
        for idx, raw_item in enumerate(getattr(menu_node, "items", [])):
            if len(raw_item) < 3:
                continue
            caption, cond, blk = raw_item[0], raw_item[1], raw_item[2]
            if blk is None:
                continue
            passed, cond_str = _eval_cond(cond)
            info = _deep_analyze_branch(blk, stop_ids, downstream_vars, focus_kw)
            score = _score_choice(info, to_text(caption), mode, focus_kw)
            items.append({
                "index": idx + 1,
                "text": to_text(caption),
                "cond": cond_str,
                "req_var": _first_req_var(cond_str),
                "passed": passed,
                "score": score,
                "is_best": False,
                "best_locked": False,
                "is_caution": (score < 0) or (info.get("neg_weight", 0) > info.get("pos_weight", 0)),
                "bad_end": info["bad_end"],
                "key_flag": info["key_flag"],
                "focus_hit": info["focus_hit"],
                "effects": info["effects"],
                "calls": info["calls"],
                "jumps": info["jumps"],
                "say_count": info["say_count"],
                "cg_count": info["cg_count"],
                "video_count": info["video_count"],
                "summary": _build_choice_summary(info),
                "entry_ids": info["entry_ids"],
            })

        open_items = [x for x in items if x["passed"] is not False]
        locked_items = [x for x in items if x["passed"] is False]

        best_open_score = None
        if open_items:
            safe_open = [x for x in open_items if not x["bad_end"]] or open_items
            top_open = max(
                safe_open,
                key=lambda x: (
                    x["score"],
                    1 if x.get("focus_hit") else 0,
                    1 if x.get("key_flag") else 0,
                    -x["index"],
                ),
            )
            best_open_score = top_open["score"]
            if best_open_score > 0 and not top_open["bad_end"]:
                top_open["is_best"] = True

        if locked_items:
            top_locked = max(
                locked_items,
                key=lambda x: (x["score"], 1 if x.get("focus_hit") else 0, -x["index"]),
            )
            cmp_score = best_open_score if best_open_score is not None else 0
            if top_locked["score"] > cmp_score and not top_locked["bad_end"]:
                top_locked["best_locked"] = True

        loc = "{}:{}".format(
            getattr(menu_node, "filename", "?"), getattr(menu_node, "linenumber", "?")
        )
        hdr = "Active Choice ({})".format(loc) if steps_ahead == 0 else "Upcoming Choice in {} steps ({})".format(steps_ahead, loc)

        return {
            "active": (steps_ahead == 0),
            "node_id": id(menu_node),
            "loc": loc,
            "header": hdr,
            "items": items,
        }

    def _store_sig():
        """Lightweight live signature of store values so walkthrough suggestions auto-update."""
        try:
            st = getattr(_rpkg, "store", None)
            if st is None:
                return _wt_tick
            vals = []
            for k in sorted(dir(st)):
                if k.startswith("_") or k in ("renpy", "config", "style", "ui", "im", "persistent"):
                    continue
                try:
                    v = getattr(st, k)
                    if callable(v) or isinstance(v, types.ModuleType):
                        continue
                    if isinstance(v, (int, float, bool, str)) or v is None:
                        vals.append((k, v))
                    elif isinstance(v, (list, tuple, dict, set)):
                        vals.append((k, len(v), str(v)[:80]))
                except Exception:
                    pass
            return (_wt_tick, tuple(vals[:60]))
        except Exception:
            return _wt_tick

    def get_active_walkthrough():
        if getattr(_rpkg.store, "main_menu", False):
            return None
        node = _get_current_node()
        if not isinstance(node, _rpkg.ast.Menu):
            return None
        sig = _store_sig()
        cache_key = (id(node), state.wt_mode, (state.wt_focus or "").strip().lower(), sig)
        if _wt_cache["key"] == cache_key and _wt_cache["data"] is not None:
            return _wt_cache["data"]
        data = analyze_menu_node(node, steps_ahead=0)
        _wt_cache["key"] = cache_key
        _wt_cache["data"] = data
        return data

    def inspect_walkthrough():
        node = _get_current_node()
        if node is None:
            return {
                "active": False,
                "loc": "",
                "header": "Not in an active game script (load or start a game first).",
                "items": [],
            }
        if isinstance(node, _rpkg.ast.Menu):
            invalidate_wt_cache()
            res = get_active_walkthrough()
            if res is not None:
                return res
        cur = getattr(node, "next", None)
        visited = {id(node)}
        for step in range(1, 36):
            if cur is None or id(cur) in visited:
                break
            visited.add(id(cur))
            if isinstance(cur, _rpkg.ast.Menu):
                return analyze_menu_node(cur, steps_ahead=step)
            cur = getattr(cur, "next", None)
        return {
            "active": False,
            "loc": current_location(),
            "header": "No active or upcoming choice menu within the next 35 script steps.",
            "items": [],
        }

    def _track_choice_history():
        node = _get_current_node()
        if node is None:
            return
        nid = id(node)
        if isinstance(node, _rpkg.ast.Menu):
            if nid not in seen_choice_menus:
                seen_choice_menus.add(nid)
                state.choice_menu_count = len(seen_choice_menus)
            if state.auto_choice_save and state._auto_saved_menu_id != nid and not getattr(_rpkg.store, "main_menu", False):
                state._auto_saved_menu_id = nid
                try:
                    _rx.save("omnipy_auto_choice", extra_info="Auto-save before choice")
                except Exception:
                    pass
            if _last_menu_track["node_id"] != nid:
                wt = get_active_walkthrough()
                if wt and wt["items"]:
                    _last_menu_track["node_id"] = nid
                    _last_menu_track["loc"] = wt["loc"]
                    _last_menu_track["branches"] = [
                        (x["text"], x["summary"], x["jumps"][0][1] if x["jumps"] else "", x["entry_ids"])
                        for x in wt["items"]
                    ]
        elif _last_menu_track["node_id"] is not None:
            matched = None
            for cap, summ, jmp, eids in _last_menu_track["branches"]:
                if nid in eids:
                    matched = (cap, summ, jmp)
                    break
            if matched is not None:
                choice_history.insert(0, {
                    "ts": time.strftime("%H:%M:%S"),
                    "loc": _last_menu_track["loc"],
                    "picked": matched[0],
                    "summary": matched[1],
                    "jump": matched[2],
                })
                if len(choice_history) > 60:
                    del choice_history[60:]
            _last_menu_track["node_id"] = None
            _last_menu_track["branches"] = []

    def clear_choice_history():
        del choice_history[:]
        state.history_page = 0
        state.status_msg = "Cleared choice history."
        _restart()

    def inspect_upcoming_branches():
        node = _get_current_node()
        if node is None:
            return []
        results = []
        cur = node
        visited = set()
        for step in range(85):
            if cur is None or id(cur) in visited:
                break
            visited.add(id(cur))
            if isinstance(cur, _rpkg.ast.If):
                line_no = getattr(cur, "linenumber", "?")
                for cond, blk in getattr(cur, "entries", []):
                    cstr = "" if cond is None else str(cond).strip()
                    if not cstr or cstr == "True":
                        continue
                    passed, nice_c = _eval_cond(cstr)
                    info = _deep_analyze_branch(blk, set(), set(), "", max_steps=20)
                    results.append({
                        "step": step,
                        "line": line_no,
                        "cond": nice_c,
                        "passed": passed,
                        "effects": info["effects"][:3],
                        "jumps": info["jumps"][:2],
                    })
            elif isinstance(cur, _rpkg.ast.Jump):
                tgt = getattr(cur, "target", None)
                if tgt and not getattr(cur, "expression", False):
                    try:
                        cur = _rpkg.game.script.lookup(tgt)
                        continue
                    except Exception:
                        break
            cur = getattr(cur, "next", None)
            if len(results) >= 18:
                break
        return results

    # ==========================================================================
    # LIVE CHANGE FEED (AUTO-RADAR) & INTERACT CALLBACK
    # ==========================================================================
    def toggle_radar():
        state.radar_enabled = not state.radar_enabled
        if state.radar_enabled:
            radar_prev.clear()
            radar_prev.update(_scan_store_primitives(limit=350))
            state.status_msg = "Live Change Feed: ON"
        else:
            state.status_msg = "Live Change Feed: OFF"
        _restart()

    def clear_radar_log():
        del radar_log[:]
        state.feed_page = 0
        state.status_msg = "Cleared live change feed."
        _restart()

    def undo_radar_entry(item_path, old_val):
        if set_by_path(item_path, old_val):
            _record_edit(item_path, old_val)
            state.status_msg = "Reverted {} -> {}".format(path_to_str(item_path), format_val(old_val))
        _restart()

    def _update_radar():
        if not state.radar_enabled:
            return
        if getattr(_rpkg.store, "main_menu", False):
            return
        if _rx.get_screen("um85_menu") or _rx.get_screen("um85_media_viewer"):
            return
        cur = _scan_store_primitives(limit=350)
        if not radar_prev:
            radar_prev.update(cur)
            return
        ts = time.strftime("%H:%M:%S")
        for pt, val in cur.items():
            if pt in radar_prev and radar_prev[pt] != val:
                old_v = radar_prev[pt]
                radar_log.insert(0, {
                    "ts": ts,
                    "label": path_to_str(pt),
                    "old": old_v,
                    "new": val,
                    "path": list(pt),
                })
                radar_prev[pt] = val
            elif pt not in radar_prev:
                radar_prev[pt] = val
        if len(radar_log) > 80:
            del radar_log[80:]

    def on_interact():
        if frozen:
            for pt, info in list(frozen.items()):
                try:
                    set_by_path(list(pt), info["value"])
                except Exception:
                    pass
        if state.locked_bgm:
            try:
                cur_bgm = _rpkg.music.get_playing(channel="music")
                if cur_bgm != state.locked_bgm:
                    _rpkg.music.play(state.locked_bgm, channel="music", loop=True, if_changed=True)
            except Exception:
                pass
        try:
            _update_radar()
        except Exception:
            pass
        try:
            _track_choice_history()
        except Exception:
            pass

    # ==========================================================================
    # BUILT-IN MEDIA & VIDEO GALLERY BROWSER + AUDIO JUKEBOX
    # ==========================================================================
    def _ensure_asset_cache(force=False):
        global _media_cache
        if _media_cache is not None and not force:
            return _media_cache
        imgs = []
        vids = []
        auds = []
        try:
            all_files = _rx.list_files()
        except Exception:
            all_files = []
        for f in all_files:
            fl = f.lower()
            if fl.startswith(("renpy/", "cache/", "saves/", "tl/")):
                continue
            if fl.endswith(_IMG_EXTS):
                imgs.append(f)
            elif fl.endswith(_VID_EXTS):
                vids.append(f)
            elif fl.endswith(_AUD_EXTS):
                auds.append(f)
        imgs.sort(key=lambda x: x.lower())
        vids.sort(key=lambda x: x.lower())
        auds.sort(key=lambda x: x.lower())
        _media_cache = {"images": imgs, "videos": vids, "audio": auds}
        return _media_cache

    def refresh_assets():
        _ensure_asset_cache(force=True)
        c = _media_cache
        state.status_msg = "Indexed {} images, {} videos, {} audio files.".format(
            len(c["images"]), len(c["videos"]), len(c["audio"])
        )
        _restart()

    def get_media_items():
        cache = _ensure_asset_cache()
        raw = cache.get(state.media_kind, [])
        q = (state.media_search or "").strip().lower()
        out = []
        for f in raw:
            fl = to_text(f).lower()
            if not state.media_show_gui and not (q and state.search_include_hidden):
                if fl.startswith("gui/") or "/gui/" in fl:
                    continue
            if q and q not in fl:
                continue
            out.append(f)
        return out

    def set_media_kind(kind):
        state.media_kind = kind
        state.media_page = 0
        _restart()

    def open_media_viewer(items, idx):
        state.media_list_cache = list(items)
        state.media_index = max(0, min(idx, len(items) - 1))
        state.media_zoom = 0.0
        _rx.show_screen("um85_media_viewer")
        _restart()

    def step_media(delta):
        if not state.media_list_cache:
            return
        n = len(state.media_list_cache)
        state.media_index = (state.media_index + delta) % n
        state.media_zoom = 0.0
        _restart()

    def cycle_media_zoom():
        levels = [0.0, 1.25, 1.5, 2.0, 2.5]
        cur = state.media_zoom
        nxt = 0.0
        for i, lv in enumerate(levels):
            if abs(cur - lv) < 0.05:
                nxt = levels[(i + 1) % len(levels)]
                break
        state.media_zoom = nxt
        _restart()


    def current_game_key():
        gd = to_text(getattr(_rpkg.config, "gamedir", "") or getattr(_rpkg.config, "savedir", "") or "default_game")
        sp = to_text(getattr(_rpkg.config, "save_directory", "") or "")
        return (gd + "::" + sp).strip() or "default_game"

    def get_game_upscale_mode():
        gk = current_game_key()
        return int(state.per_game_upscale.get(gk, 0) or 0)

    def toggle_auto_game_upscale():
        state.auto_game_upscale = not bool(state.auto_game_upscale)
        apply_game_upscale()
        state.status_msg = "Auto Game Upscale: " + ("ON" if state.auto_game_upscale else "OFF")
        _restart()

    def apply_game_upscale():
        mode = get_game_upscale_mode()
        enabled = bool(state.auto_game_upscale) and (mode > 0)
        try:
            _rpkg.config.nearest_neighbor = (mode in (1, 3)) if enabled else False
        except Exception:
            pass
        try:
            tr = None
            if enabled:
                use_nearest = (mode in (1, 3))
                tr = _rpkg.store.Transform(nearest=use_nearest)
            lt = getattr(_rpkg.config, "layer_transforms", None)
            if isinstance(lt, dict):
                if enabled and tr is not None:
                    lt["master"] = [tr]
                elif "master" in lt:
                    lt["master"] = []
        except Exception:
            pass

    def media_upscale_label(mode=None):
        m = int(get_game_upscale_mode() if mode is None else mode)
        if m == 1:
            return "Crisp (1.5x)"
        if m == 2:
            return "Smooth (1.5x)"
        if m == 3:
            return "Crisp (2x)"
        if m == 4:
            return "Smooth (2x)"
        return "Off"

    def cycle_media_upscale():
        cur = get_game_upscale_mode()
        nxt = (cur + 1) % 5
        gk = current_game_key()
        state.per_game_upscale[gk] = nxt
        apply_game_upscale()
        state.status_msg = "Game Upscale [" + clip(gk.split("/")[-1], 16) + "]: " + media_upscale_label(nxt)
        _restart()

    def build_media_displayable(path, kind, w, h, loop=True):
        mode = get_game_upscale_mode()
        scale_mult = 2.0 if mode in (3, 4) else (1.5 if mode in (1, 2) else 1.0)
        tw = int(w * scale_mult)
        th = int(h * scale_mult)
        if kind == "videos":
            mv = _rpkg.store.Movie(play=path, loop=loop)
            if mode in (1, 3):
                return _rpkg.store.Transform(mv, xysize=(tw, th), fit="contain", nearest=True)
            if mode in (2, 4):
                return _rpkg.store.Transform(mv, xysize=(tw, th), fit="contain", nearest=False)
            return _rpkg.store.Transform(mv, xysize=(w, h), fit="contain")
        if mode in (1, 3):
            return _rpkg.store.Transform(path, xysize=(tw, th), fit="contain", nearest=True)
        if mode in (2, 4):
            return _rpkg.store.Transform(path, xysize=(tw, th), fit="contain", nearest=False)
        return _rpkg.store.Transform(path, xysize=(w, h), fit="contain")
    def current_media_path():
        if not state.media_list_cache:
            return None
        idx = max(0, min(state.media_index, len(state.media_list_cache) - 1))
        return state.media_list_cache[idx]

    def get_audio_items():
        cache = _ensure_asset_cache()
        raw = cache.get("audio", [])
        q = (state.audio_search or "").strip().lower()
        if not q:
            return raw
        return [f for f in raw if q in f.lower()]

    def play_audio(path, channel="music"):
        try:
            if channel == "music":
                _rpkg.music.play(path, channel="music", loop=state.audio_loop)
                state.status_msg = "Playing BGM: " + to_text(os.path.basename(path))
            else:
                _rpkg.music.play(path, channel="sound", loop=False)
                state.status_msg = "Playing SFX: " + to_text(os.path.basename(path))
        except Exception as e:
            state.status_msg = "Audio error: {}".format(e)
        _restart()

    def stop_music():
        state.locked_bgm = None
        try:
            _rpkg.music.stop(channel="music", fadeout=0.2)
            state.status_msg = "Music stopped (BGM lock cleared)."
        except Exception as e:
            state.status_msg = "Stop error: {}".format(e)
        _restart()

    def toggle_lock_bgm(path):
        if state.locked_bgm == path:
            state.locked_bgm = None
            state.status_msg = "Unlocked BGM."
        else:
            state.locked_bgm = path
            try:
                _rpkg.music.play(path, channel="music", loop=True)
            except Exception:
                pass
            state.status_msg = "Locked BGM across scenes: " + to_text(os.path.basename(path))
        _restart()

    def get_now_playing():
        try:
            p = _rpkg.music.get_playing(channel="music")
            return p if p else "Nothing playing"
        except Exception:
            return "Unknown"

    def toggle_mixer_mute(mixer):
        try:
            cur = _rpkg.game.preferences.get_mute(mixer)
            _rpkg.game.preferences.set_mute(mixer, not cur)
            state.status_msg = "{} {}".format(mixer.upper(), "MUTED" if not cur else "UNMUTED")
        except Exception as e:
            state.status_msg = "Mute error: {}".format(e)
        _restart()

    def is_mixer_muted(mixer):
        try:
            return bool(_rpkg.game.preferences.get_mute(mixer))
        except Exception:
            return False

    def adjust_mixer(mixer, delta):
        try:
            cur = float(_rpkg.game.preferences.get_mixer(mixer))
            nxt = max(0.0, min(1.0, round(cur + delta, 2)))
            _rpkg.game.preferences.set_mixer(mixer, nxt)
            state.status_msg = "{} Volume: {}%".format(mixer.upper(), int(round(nxt * 100)))
        except Exception as e:
            state.status_msg = "Volume error: {}".format(e)
        _restart()

    def mixer_pct(mixer):
        try:
            return int(round(float(_rpkg.game.preferences.get_mixer(mixer)) * 100))
        except Exception:
            return 100

    # ==========================================================================
    # CHARACTER RENAMER
    # ==========================================================================
    def get_characters():
        q = (state.char_search or "").strip().lower()
        chars = []
        seen_ids = set()
        adv_cls = getattr(_rpkg.character, "ADVCharacter", None)
        for k, v in list(_rpkg.store.__dict__.items()):
            ks = to_text(k)
            if not q and (ks.startswith("_") or k in _SKIP_NAMES):
                continue
            if q and k in ("um85", "renpy", "store", "config", "gui", "style", "build", "preferences", "persistent"):
                continue
            if adv_cls is not None and isinstance(v, adv_cls):
                cname = getattr(v, "name", None)
                if cname is None:
                    continue
                if k not in orig_char_names:
                    orig_char_names[k] = cname
                cname_str = to_text(cname)
                if q and q not in ks.lower() and q not in cname_str.lower():
                    continue
                if id(v) not in seen_ids:
                    seen_ids.add(id(v))
                    chars.append((ks, v, cname_str))
        chars.sort(key=lambda x: x[2].lower())
        return chars

    def open_char_editor(var_name, char_obj):
        cur = to_text(getattr(char_obj, "name", "") or "")
        state.char_edit = (var_name, char_obj, cur)
        state.char_input = cur
        state.status_msg = ""
        _restart()

    def save_char_name():
        if not state.char_edit:
            return
        var_name, char_obj, _ = state.char_edit
        new_name = state.char_input.strip()
        if not new_name:
            state.status_msg = "Name cannot be empty."
            _restart()
            return
        try:
            char_obj.name = new_name
            if getattr(char_obj, "dynamic", False):
                char_obj.dynamic = False
            state.status_msg = "Renamed {} -> {}".format(var_name, new_name)
            state.char_edit = None
        except Exception as e:
            state.status_msg = "Rename failed: {}".format(e)
        _restart()

    def reset_char_name(var_name, char_obj):
        if var_name in orig_char_names:
            try:
                char_obj.name = orig_char_names[var_name]
                state.status_msg = "Restored {} -> {}".format(var_name, orig_char_names[var_name])
            except Exception as e:
                state.status_msg = "Reset failed: {}".format(e)
        _restart()

    # ==========================================================================
    # SCENES / LABELS
    # ==========================================================================
    def current_location():
        try:
            fn, ln = _rx.get_filename_line()
            return "{}:{}".format(fn, ln)
        except Exception:
            return "Unknown"

    def get_labels():
        q = (state.label_search or "").strip().lower()
        result = []
        try:
            all_lbls = _rx.get_all_labels()
        except Exception:
            all_lbls = []
        for lbl in all_lbls:
            s = to_text(lbl)
            if s.startswith("_") and not (q and state.search_include_hidden):
                continue
            if q and q not in s.lower():
                continue
            result.append(s)
        result.sort(key=lambda x: x.lower())
        return result

    def _say_text_from_node(node):
        who = getattr(node, "who", None)
        what = getattr(node, "what", None)
        who_s = to_text(who) if who else ""
        what_s = to_text(what) if what else ""
        if who_s and what_s:
            return "{}: {}".format(who_s, what_s)
        return what_s or who_s

    def _build_script_index(max_nodes=8000):
        records = []
        visited_ids = set()
        queue = []

        try:
            lbls = list(_rx.get_all_labels() or [])
        except Exception:
            lbls = []
        for lbl in lbls:
            ls = to_text(lbl)
            if ls.startswith("_"):
                continue
            try:
                lnode = _rpkg.game.script.lookup(lbl)
            except Exception:
                lnode = None
            if lnode is not None and id(lnode) not in visited_ids:
                queue.append((lnode, ls))

        cur_n = _get_current_node()
        if cur_n is not None and id(cur_n) not in visited_ids:
            queue.append((cur_n, current_location()))

        if not queue:
            try:
                nmap = getattr(getattr(_rpkg.game, "script", None), "namemap", {})
                for k, v in list(nmap.items())[:200]:
                    if v is not None and id(v) not in visited_ids:
                        queue.append((v, to_text(k)))
            except Exception:
                pass

        while queue and len(records) < max_nodes:
            node, ctx_lbl = queue.pop(0)
            if node is None:
                continue
            nid = id(node)
            if nid in visited_ids:
                continue
            visited_ids.add(nid)

            fn = to_text(getattr(node, "filename", "") or "")
            ln = getattr(node, "linenumber", 0) or 0
            loc = "{}:{}".format(os.path.basename(fn) if fn else "script", ln)

            kind = None
            preview = ""
            detail = ""
            jump_target = ""

            if isinstance(node, _rpkg.ast.Say):
                txt = _say_text_from_node(node)
                if txt:
                    kind = "say"
                    preview = txt
                    detail = ctx_lbl
            elif isinstance(node, _rpkg.ast.Menu):
                opts = []
                for it in getattr(node, "items", [])[:6]:
                    if len(it) >= 1:
                        opts.append(to_text(it[0]))
                kind = "menu"
                preview = "Choice: " + (" / ".join(opts) if opts else "(menu)")
                detail = ctx_lbl
            elif isinstance(node, _rpkg.ast.If):
                conds = []
                for cnd, _ in getattr(node, "entries", [])[:4]:
                    cs = to_text(cnd).strip()
                    if cs:
                        conds.append(cs)
                if conds:
                    kind = "if"
                    preview = "if " + " | elif ".join(conds)
                    detail = ctx_lbl
            elif isinstance(node, _rpkg.ast.Jump):
                tgt = to_text(getattr(node, "target", "") or "")
                if tgt:
                    kind = "jump"
                    preview = "jump -> " + tgt
                    detail = ctx_lbl
                    if not getattr(node, "expression", False):
                        jump_target = tgt
                        try:
                            tn = _rpkg.game.script.lookup(tgt)
                            if tn is not None and id(tn) not in visited_ids:
                                queue.append((tn, tgt))
                        except Exception:
                            pass
            elif isinstance(node, _rpkg.ast.Call):
                tgt = to_text(getattr(node, "label", "") or "")
                if tgt:
                    kind = "jump"
                    preview = "call -> " + tgt
                    detail = ctx_lbl
                    if not getattr(node, "expression", False):
                        jump_target = tgt
                        try:
                            cn = _rpkg.game.script.lookup(tgt)
                            if cn is not None and id(cn) not in visited_ids:
                                queue.append((cn, tgt))
                        except Exception:
                            pass
            elif isinstance(node, _rpkg.ast.Python):
                src = to_text(getattr(getattr(node, "code", None), "source", "") or "").strip()
                one_line = " ; ".join([x.strip() for x in src.splitlines() if x.strip() and not x.strip().startswith("#")])
                if one_line:
                    kind = "python"
                    preview = one_line
                    detail = ctx_lbl

            if kind is not None:
                records.append({
                    "kind": kind,
                    "loc": loc,
                    "detail": detail,
                    "preview": preview,
                    "search_blob": (preview + " " + detail + " " + loc).lower(),
                    "jump": jump_target,
                })

            if isinstance(node, _rpkg.ast.Menu):
                for it in getattr(node, "items", []):
                    if len(it) >= 3 and it[2]:
                        for sub_n in it[2]:
                            if sub_n is not None and id(sub_n) not in visited_ids:
                                queue.append((sub_n, ctx_lbl))
            elif isinstance(node, _rpkg.ast.If):
                for _, sub_blk in getattr(node, "entries", []):
                    if sub_blk:
                        for sub_n in sub_blk:
                            if sub_n is not None and id(sub_n) not in visited_ids:
                                queue.append((sub_n, ctx_lbl))

            nxt = getattr(node, "next", None)
            if nxt is not None and id(nxt) not in visited_ids:
                queue.append((nxt, ctx_lbl))

        return records

    def _ensure_script_index(force=False):
        global _script_index_cache
        if _script_index_cache is None or force:
            _script_index_cache = _build_script_index()
        return _script_index_cache

    def refresh_script_index():
        idx = _ensure_script_index(force=True)
        state.script_page = 0
        state.status_msg = "Indexed {} compiled script entries across game memory.".format(len(idx))
        _restart()

    def search_script_ast():
        q = (state.script_search or "").strip().lower()
        sc = state.script_scope or "all"
        idx = _ensure_script_index(force=False)
        if not q and sc == "all":
            return []
        out = []
        for rec in idx:
            if sc != "all" and rec["kind"] != sc:
                continue
            if q and q not in rec["search_blob"]:
                continue
            out.append(rec)
            if len(out) >= 250:
                break
        return out

    # ==========================================================================
    # SAVE MANAGER + CHEAT PRESETS & JSON PROFILE EXPORT/IMPORT
    # ==========================================================================
    def get_saves():
        try:
            raw = _rx.list_saved_games(regexp=r".", fast=False)
        except Exception:
            return []
        raw.sort(key=lambda x: x[3] or 0, reverse=True)
        out = []
        for slot, extra, _, mtime in raw:
            try:
                ts = time.strftime("%m/%d %H:%M", time.localtime(mtime)) if mtime else ""
            except Exception:
                ts = ""
            out.append((to_text(slot), to_text(extra or ""), ts))
        return out

    def create_named_save():
        slot = (state.save_slot_input or "").strip()
        desc = (state.save_desc_input or "").strip()
        if not slot:
            state.status_msg = "Enter a slot name first (e.g. mod-1)."
            _restart()
            return
        try:
            _rx.save(slot, extra_info=desc)
            state.status_msg = "Saved to slot '{}' ({})".format(slot, desc)
        except Exception as e:
            state.status_msg = "Save failed: {}".format(e)
        _restart()

    def load_save_slot(slot):
        try:
            if _rx.can_load(slot):
                _rx.load(slot)
            else:
                state.status_msg = "Save slot '{}' cannot be loaded.".format(slot)
                _restart()
        except Exception as e:
            state.status_msg = "Load failed: {}".format(e)
            _restart()

    def copy_save_slot(slot):
        new_slot = slot + "_bak"
        idx = 1
        while _rx.can_load(new_slot):
            new_slot = "{}_bak{}".format(slot, idx)
            idx += 1
        try:
            _rx.copy_save(slot, new_slot)
            state.status_msg = "Copied '{}' -> '{}'".format(slot, new_slot)
        except Exception as e:
            state.status_msg = "Copy failed: {}".format(e)
        _restart()

    def delete_save_slot(slot):
        try:
            _rx.unlink_save(slot)
            state.status_msg = "Deleted save '{}'".format(slot)
        except Exception as e:
            state.status_msg = "Delete failed: {}".format(e)
        _restart()

    def profile_path():
        base = getattr(_rpkg.config, "savedir", None) or getattr(_rpkg.config, "gamedir", ".")
        return os.path.join(base, "um85_profile.json")

    def _serialize_path(pt):
        return [[str(k), key] for (k, key) in pt]

    def _deserialize_path(raw_list):
        return tuple((str(pair[0]), pair[1]) for pair in raw_list)

    def save_preset_from_current():
        name = (state.preset_name_input or "").strip()
        if not name:
            state.status_msg = "Enter a preset name first."
            _restart()
            return
        merged = {}
        for pt, info in edited_session.items():
            if is_primitive(info["value"]):
                merged[pt] = info
        for pt, info in frozen.items():
            if is_primitive(info["value"]):
                merged[pt] = info
        if not merged:
            state.status_msg = "Edit or freeze at least 1 variable first to save a preset."
            _restart()
            return
        entries = []
        for pt, info in merged.items():
            entries.append({
                "path": _serialize_path(pt),
                "value": info["value"],
                "label": info["label"],
            })
        presets[name] = entries
        state.status_msg = "Saved preset '{}' ({} vars). Tap Export JSON to keep across updates.".format(
            name, len(entries)
        )
        _restart()

    def apply_preset(name):
        entries = presets.get(name, [])
        if not entries:
            state.status_msg = "Preset '{}' is empty.".format(name)
            _restart()
            return
        ok = 0
        for item in entries:
            try:
                pt = _deserialize_path(item["path"])
                if set_by_path(list(pt), item["value"]):
                    _record_edit(list(pt), item["value"])
                    ok += 1
            except Exception:
                pass
        state.status_msg = "Applied preset '{}': {}/{} variables updated.".format(name, ok, len(entries))
        _restart()

    def delete_preset(name):
        if name in presets:
            del presets[name]
            state.status_msg = "Deleted preset '{}'.".format(name)
        _restart()

    def export_profile_json():
        p = profile_path()
        data = {
            "version": VERSION,
            "settings": {
                "theme": state.theme,
                "m3_seed": state.m3_seed,
                "rounded_ui": state.rounded_ui,
                "wp_match": state.wp_match,
                "glass_tint": state.glass_tint,
                "auto_game_upscale": state.auto_game_upscale,
                "per_game_upscale": dict(state.per_game_upscale),
                "meter_hud": state.meter_hud,
                "meter_max": state.meter_max,
                "corner": state.corner,
                "btn_subtle": state.btn_subtle,
                "quick_bar": state.quick_bar,
                "show_hud": state.show_hud,
                "radar_enabled": state.radar_enabled,
                "wt_overlay": state.wt_overlay,
                "wt_pos": state.wt_pos,
                "wt_mode": state.wt_mode,
                "wt_focus": state.wt_focus,
            },
            "frozen": [
                {"path": _serialize_path(pt), "value": info["value"], "label": info["label"]}
                for pt, info in frozen.items() if is_primitive(info["value"])
            ],
            "watched": [
                {"path": _serialize_path(pt), "label": info["label"]}
                for pt, info in watched.items()
            ],
            "presets": presets,
        }
        try:
            d = os.path.dirname(p)
            if d and not os.path.exists(d):
                os.makedirs(d)
            with open(p, "w") as f:
                json.dump(data, f, indent=2)
            state.status_msg = "Exported profile -> {}".format(p)
        except Exception as e:
            state.status_msg = "Export failed: {}".format(e)
        _restart()

    def import_profile_json(apply_values=True):
        p = profile_path()
        if not os.path.exists(p):
            state.status_msg = "No profile found at {}".format(p)
            _restart()
            return
        try:
            with open(p, "r") as f:
                data = json.load(f)
            s = data.get("settings", {})
            if s.get("theme") in THEME_ORDER:
                state.theme = s["theme"]
            if s.get("m3_seed") in M3_SEEDS:
                state.m3_seed = s["m3_seed"]
            if "rounded_ui" in s:
                state.rounded_ui = bool(s["rounded_ui"])
            if "wp_match" in s:
                state.wp_match = bool(s["wp_match"])
            if "glass_tint" in s and s["glass_tint"] in GLASS_TINTS:
                state.glass_tint = s["glass_tint"]
            if "auto_game_upscale" in s:
                state.auto_game_upscale = bool(s["auto_game_upscale"])
            if "per_game_upscale" in s and isinstance(s["per_game_upscale"], dict):
                for _k, _v in s["per_game_upscale"].items():
                    try:
                        state.per_game_upscale[to_text(_k)] = int(_v)
                    except Exception:
                        pass
            if "meter_hud" in s:
                state.meter_hud = bool(s["meter_hud"])
            if "meter_max" in s:
                try:
                    state.meter_max = float(s["meter_max"])
                except Exception:
                    pass
            if "corner" in s:
                state.corner = int(s["corner"]) % 4
            if "btn_subtle" in s:
                state.btn_subtle = bool(s["btn_subtle"])
            if "quick_bar" in s:
                state.quick_bar = bool(s["quick_bar"])
            if "show_hud" in s:
                state.show_hud = bool(s["show_hud"])
            if "radar_enabled" in s:
                state.radar_enabled = bool(s["radar_enabled"])
            if "wt_overlay" in s:
                state.wt_overlay = bool(s["wt_overlay"])
            if "wt_pos" in s:
                state.wt_pos = int(s["wt_pos"]) % 3
            if "wt_mode" in s:
                state.wt_mode = str(s["wt_mode"])
            if "wt_focus" in s:
                state.wt_focus = str(s["wt_focus"])

            applied = 0
            for item in data.get("frozen", []):
                pt = _deserialize_path(item["path"])
                frozen[pt] = {"value": item["value"], "label": item.get("label", path_to_str(pt))}
                if apply_values and set_by_path(list(pt), item["value"]):
                    applied += 1
            for item in data.get("watched", []):
                pt = _deserialize_path(item["path"])
                watched[pt] = {"label": item.get("label", path_to_str(pt))}
            for pname, plist in data.get("presets", {}).items():
                presets[pname] = plist

            invalidate_wt_cache()
            state.status_msg = "Imported profile ({} presets, {} frozen applied, {} pinned).".format(
                len(presets), applied, len(watched)
            )
        except Exception as e:
            state.status_msg = "Import failed: {}".format(e)
        _restart()

    # ==========================================================================
    # UI CUSTOMIZER, PLAYBACK BOOSTERS & SCREEN DEBUGGER
    # ==========================================================================
    def _backup_ui_once():
        if orig_ui:
            return
        try:
            orig_ui["window_bg"] = getattr(_rpkg.store.style.window, "background", None)
        except Exception:
            pass
        try:
            orig_ui["say_color"] = getattr(_rpkg.store.style.say_dialogue, "color", None)
            orig_ui["say_outlines"] = getattr(_rpkg.store.style.say_dialogue, "outlines", None)
        except Exception:
            pass
        try:
            orig_ui["font_size"] = getattr(_rpkg.game.preferences, "font_size", 1.0)
        except Exception:
            pass

    def set_textbox_alpha(alpha):
        _backup_ui_once()
        state.textbox_alpha = float(alpha)
        try:
            bg = orig_ui.get("window_bg", None)
            if bg is not None:
                if alpha >= 0.99:
                    _rpkg.store.style.window.background = bg
                else:
                    _rpkg.store.style.window.background = _rpkg.store.Transform(bg, alpha=float(alpha))
                _rpkg.style.rebuild()
                state.status_msg = "Textbox Opacity: {}%".format(int(round(alpha * 100)))
            else:
                state.status_msg = "Game uses a custom say screen; opacity may not apply."
        except Exception as e:
            state.status_msg = "Opacity change failed: {}".format(e)
        _restart()

    def adjust_font_scale(delta):
        _backup_ui_once()
        try:
            cur = float(getattr(_rpkg.game.preferences, "font_size", 1.0) or 1.0)
            nxt = max(0.70, min(1.60, round(cur + delta, 2)))
            _rpkg.game.preferences.font_size = nxt
            _rpkg.style.rebuild()
            state.status_msg = "Dialogue Font Scale: {}%".format(int(round(nxt * 100)))
        except Exception as e:
            state.status_msg = "Font scale failed: {}".format(e)
        _restart()

    def cycle_text_color():
        _backup_ui_once()
        state.text_color_idx = (state.text_color_idx + 1) % len(_TEXT_COLORS)
        cname, hex_col = _TEXT_COLORS[state.text_color_idx]
        try:
            if hex_col is None:
                _rpkg.store.style.say_dialogue.color = orig_ui.get("say_color", "#ffffff")
            else:
                _rpkg.store.style.say_dialogue.color = hex_col
            _rpkg.style.rebuild()
            state.status_msg = "Dialogue Color: " + cname
        except Exception as e:
            state.status_msg = "Color change failed: {}".format(e)
        _restart()

    def current_text_color_name():
        return _TEXT_COLORS[state.text_color_idx % len(_TEXT_COLORS)][0]

    def toggle_text_outline():
        _backup_ui_once()
        state.text_outline = not state.text_outline
        try:
            if state.text_outline:
                _rpkg.store.style.say_dialogue.outlines = [(2, "#000000cc", 0, 0)]
            else:
                _rpkg.store.style.say_dialogue.outlines = orig_ui.get("say_outlines", [])
            _rpkg.style.rebuild()
            state.status_msg = "High-Contrast Text Outline: " + ("ON" if state.text_outline else "OFF")
        except Exception as e:
            state.status_msg = "Outline toggle failed: {}".format(e)
        _restart()

    def set_text_cps(cps):
        try:
            _rpkg.game.preferences.text_cps = int(cps)
            lbl = "Instant" if cps == 0 else "{} cps".format(cps)
            state.status_msg = "Text Speed: " + lbl
        except Exception as e:
            state.status_msg = "Text speed failed: {}".format(e)
        _restart()

    def toggle_instant_transitions():
        try:
            cur = getattr(_rpkg.game.preferences, "transitions", 2)
            nxt = 0 if cur != 0 else 2
            _rpkg.game.preferences.transitions = nxt
            state.status_msg = "Instant Transitions: " + ("ON (Skips fades)" if nxt == 0 else "OFF (Normal)")
        except Exception as e:
            state.status_msg = "Transitions toggle failed: {}".format(e)
        _restart()

    def is_instant_transitions():
        try:
            return getattr(_rpkg.game.preferences, "transitions", 2) == 0
        except Exception:
            return False

    def set_afm_time(sec):
        try:
            _rpkg.game.preferences.afm_time = float(sec)
            _rpkg.game.preferences.afm_enable = True
            state.status_msg = "Auto-Forward Delay: {}s".format(sec)
        except Exception as e:
            state.status_msg = "AFM error: {}".format(e)
        _restart()

    def toggle_afm_after_click():
        try:
            cur = bool(getattr(_rpkg.game.preferences, "afm_after_click", False))
            _rpkg.game.preferences.afm_after_click = not cur
            state.status_msg = "Auto-Forward After Click: " + ("ON" if not cur else "OFF")
        except Exception as e:
            state.status_msg = "AFM toggle error: {}".format(e)
        _restart()

    def reset_ui_customizer():
        if not orig_ui:
            state.status_msg = "UI is already at game defaults."
            _restart()
            return
        try:
            if "window_bg" in orig_ui:
                _rpkg.store.style.window.background = orig_ui["window_bg"]
            if "say_color" in orig_ui:
                _rpkg.store.style.say_dialogue.color = orig_ui["say_color"]
            if "say_outlines" in orig_ui:
                _rpkg.store.style.say_dialogue.outlines = orig_ui["say_outlines"]
            if "font_size" in orig_ui:
                _rpkg.game.preferences.font_size = orig_ui["font_size"]
            state.textbox_alpha = 1.0
            state.text_color_idx = 0
            state.text_outline = False
            _rpkg.style.rebuild()
            state.status_msg = "Restored original game UI settings."
        except Exception as e:
            state.status_msg = "Reset failed: {}".format(e)
        _restart()

    def unlock_galleries_and_seen():
        unlocked_g = 0
        unlocked_img = 0
        unlocked_lbl = 0
        try:
            gallery_cls = getattr(_rpkg.store, "Gallery", None)
            if gallery_cls is not None:
                for k, v in list(_rpkg.store.__dict__.items()):
                    if isinstance(v, gallery_cls):
                        v.always_unlocked = True
                        unlocked_g += 1
        except Exception:
            pass
        try:
            seen_img = getattr(_rpkg.game.persistent, "_seen_images", None)
            if isinstance(seen_img, dict):
                for img_name in list(_rpkg.display.image.images.keys()):
                    if img_name not in seen_img:
                        seen_img[img_name] = True
                        unlocked_img += 1
        except Exception:
            pass
        try:
            seen_lbl = getattr(_rpkg.game.persistent, "_seen_ever", None)
            if isinstance(seen_lbl, dict):
                for lbl in _rx.get_all_labels():
                    if lbl not in seen_lbl:
                        seen_lbl[lbl] = True
                        unlocked_lbl += 1
        except Exception:
            pass
        try:
            _rx.save_persistent()
        except Exception:
            pass
        state.status_msg = "Unlocked {} galleries, {} images, {} labels.".format(
            unlocked_g, unlocked_img, unlocked_lbl
        )
        _restart()

    def toggle_developer():
        try:
            _rpkg.config.developer = not bool(_rpkg.config.developer)
            _rpkg.config.console = bool(_rpkg.config.developer)
            state.status_msg = "Developer Mode: {}".format("ON" if _rpkg.config.developer else "OFF")
        except Exception as e:
            state.status_msg = "Error: {}".format(e)
        _restart()

    def enable_rollback_skip():
        try:
            _rpkg.config.rollback_enabled = True
            _rpkg.config.hard_rollback_limit = max(256, getattr(_rpkg.config, "hard_rollback_limit", 100))
            _rpkg.config.allow_skipping = True
            _rpkg.game.preferences.skip_unseen = True
            _rpkg.game.preferences.skip_after_choices = True
            state.status_msg = "Forced Rollback + Skip Unseen enabled."
        except Exception as e:
            state.status_msg = "Error: {}".format(e)
        _restart()

    def run_python_cmd():
        code = (state.py_input or "").strip()
        if not code:
            return
        try:
            try:
                res = eval(code, _rpkg.store.__dict__)
                state.status_msg = "Result: {}".format(repr(res)[:120])
            except SyntaxError:
                exec(code, _rpkg.store.__dict__)
                state.status_msg = "Executed successfully."
            invalidate_wt_cache()
        except Exception as e:
            state.status_msg = "Error: {}".format(e)
        _restart()

    def get_active_screens():
        found = {}
        try:
            all_defs = getattr(_rpkg.display.screen, "screens", {})
            names = set()
            for key in list(all_defs.keys()):
                if isinstance(key, tuple) and key:
                    names.add(key[0])
                elif isinstance(key, str):
                    names.add(key)
            for name in names:
                for layer in ("screens", "transient", "overlay", "top", "master"):
                    try:
                        scr = _rx.get_screen(name, layer=layer)
                    except Exception:
                        scr = None
                    if scr is not None:
                        tag = getattr(scr, "tag", None) or name
                        found[(tag, layer)] = {
                            "name": str(name),
                            "tag": str(tag),
                            "layer": str(layer),
                            "zorder": getattr(scr, "zorder", 0),
                            "protected": (str(name) in _PROTECTED_SCREENS or str(tag) in _PROTECTED_SCREENS),
                        }
        except Exception:
            pass
        out = list(found.values())
        out.sort(key=lambda x: (x["layer"], x["name"].lower()))
        return out

    def force_hide_screen(tag, layer):
        if tag in _PROTECTED_SCREENS:
            return
        try:
            _rx.hide_screen(tag, layer=layer, immediately=True)
            state.status_msg = "Force-hid screen '{}' on layer '{}'".format(tag, layer)
        except Exception as e:
            state.status_msg = "Hide failed: {}".format(e)
        _restart()


init 999 python:
    um85.apply_game_upscale()
    um85.disable_subst()
    if "um85_overlay" not in config.overlay_screens:
        config.overlay_screens.append("um85_overlay")
    if um85.on_interact not in config.interact_callbacks:
        config.interact_callbacks.append(um85.on_interact)


# ==============================================================================
# OVERLAY: Floating MOD Button + Quick-Bar + Watch HUD + Auto-Walkthrough Banner
# ==============================================================================
screen omnipy_progress_hud():
    zorder 997
    default _m_hov = False
    $ _m_items = um85.get_meter_items(4)
    if um85.state.meter_hud and not main_menu and _m_items:
        $ _m_bg = um85.surf("hud", "hud")
        $ _m_fill = um85.surf("accent", "chip")
        $ _m_txt = um85.th("text")
        $ _m_mut = um85.th("muted")
        drag:
            draggable True
            if um85.state.meter_pos:
                pos um85.state.meter_pos
            else:
                align (0.02, 0.24)
            dragged um85.meter_dragged
            hovered SetLocalVariable("_m_hov", True)
            unhovered SetLocalVariable("_m_hov", False)
            frame:
                background _m_bg
                padding (10, 7)
                xmaximum 270
                vbox:
                    spacing 5
                    for _mi in _m_items:
                        $ _bar_w = max(8, int(140 * (_mi["pct"] / 100.0)))
                        hbox:
                            spacing 6
                            text (_mi["name"] + ":") substitute False size um85.fs(11) color _m_mut xsize 82 yalign 0.5
                            frame:
                                xsize 140
                                ysize 12
                                background _m_bg
                                padding (1, 1)
                                yalign 0.5
                                frame:
                                    xsize _bar_w
                                    yfill True
                                    background _m_fill
                            text _mi["val_txt"] substitute False size um85.fs(11) color _m_txt yalign 0.5

screen um85_overlay():
    zorder 998

    $ _ca = um85.corner_align()
    $ _btn_bg = um85.surf("fab_subtle", "fab") if um85.state.btn_subtle else um85.surf("fab", "fab")
    $ _btn_hbg = um85.surf("accent_h", "fab")
    $ _btn_col = um85.th("on_fab_subtle") if um85.state.btn_subtle else um85.th("on_fab")
    $ _q_bg = um85.surf("fab_subtle", "chip") if um85.state.btn_subtle else um85.surf("card", "chip")
    $ _q_hbg = um85.surf("btn_h", "chip")
    $ _q_col = um85.th("on_fab_subtle") if um85.state.btn_subtle else um85.th("text")
    $ _in_rep = um85.is_in_replay()
    $ _menu_open = um85.is_menu_open()

    hbox:
        align _ca
        spacing 5

        if um85.state.quick_bar:
            if um85.state.quick_bar_open:
                textbutton "Back" action Rollback() background _q_bg hover_background _q_hbg padding (10, 7) text_size um85.fs(13) text_color _q_col
                textbutton "Skip" action Skip() background _q_bg hover_background _q_hbg padding (10, 7) text_size um85.fs(13) text_color _q_col
                textbutton "Auto" action Preference("auto-forward", "toggle") background _q_bg hover_background _q_hbg padding (10, 7) text_size um85.fs(13) text_color _q_col
                if not main_menu:
                    textbutton "QS" action QuickSave() background _q_bg hover_background _q_hbg padding (10, 7) text_size um85.fs(13) text_color _q_col
                textbutton "QL" action QuickLoad() background _q_bg hover_background _q_hbg padding (10, 7) text_size um85.fs(13) text_color _q_col
                textbutton "Hide" action HideInterface() background _q_bg hover_background _q_hbg padding (10, 7) text_size um85.fs(13) text_color _q_col
                textbutton ">" action SetField(um85.state, "quick_bar_open", False) background _q_bg hover_background _q_hbg padding (9, 7) text_size um85.fs(13) text_color _q_col
            else:
                textbutton "< Q" action SetField(um85.state, "quick_bar_open", True) background _q_bg hover_background _q_hbg padding (10, 7) text_size um85.fs(13) text_color _q_col

        if _in_rep:
            textbutton "END REPLAY":
                background um85.surf("danger", "fab")
                hover_background um85.surf("danger_h", "fab")
                padding (12, 7)
                text_size um85.fs(13)
                text_color um85.th("on_danger")
                text_bold True
                action EndReplay(confirm=False)

        textbutton "MOD":
            background _btn_bg
            hover_background _btn_hbg
            padding (15, 8)
            text_size um85.fs(14)
            text_color _btn_col
            text_bold True
            action ToggleScreen("um85_menu")

    if not _menu_open and um85.state.show_hud and um85.watched:
        $ _hud_lines = um85.get_hud_lines()
        if _hud_lines:
            frame:
                align um85.hud_align()
                background um85.surf("hud", "hud")
                padding (12, 7)
                vbox:
                    spacing 2
                    for _hl in _hud_lines:
                        text um85.esc(_hl) substitute False size um85.fs(13) color um85.th("hi")

    if not _menu_open and um85.state.wt_overlay:
        $ _wt = um85.get_active_walkthrough()
        if _wt and _wt["items"]:
            if um85.state.wt_expanded:
                frame:
                    align um85.wt_overlay_align()
                    xmaximum (0.66 if um85.state.wt_pos != 2 else 0.44)
                    background um85.surf("wt_bg", "card")
                    padding (12, 8)
                    vbox:
                        spacing 4
                        hbox:
                            xfill True
                            spacing 6
                            $ _wt_title = "WALKTHROUGH [" + um85.wt_mode_name() + "]" + ((" | Focus: " + um85.state.wt_focus) if um85.state.wt_focus else "")
                            text um85.esc(_wt_title) substitute False size um85.fs(12) color "#fbbf24" bold True yalign 0.5
                            hbox:
                                xalign 1.0
                                spacing 4
                                textbutton "Mode" action Function(um85.cycle_wt_mode) background um85.surf("btn", "chip") hover_background um85.surf("btn_h", "chip") padding (8, 3) text_size um85.fs(11) text_color um85.th("on_btn")
                                textbutton "Move" action Function(um85.cycle_wt_pos) background um85.surf("btn", "chip") hover_background um85.surf("btn_h", "chip") padding (8, 3) text_size um85.fs(11) text_color um85.th("on_btn")
                                textbutton "Full" action Function(um85.open_walkthrough_tab) background um85.surf("accent", "chip") hover_background um85.surf("accent_h", "chip") padding (8, 3) text_size um85.fs(11) text_color um85.th("on_accent") text_bold True
                                textbutton "-" action SetField(um85.state, "wt_expanded", False) background um85.surf("btn", "chip") hover_background um85.surf("btn_h", "chip") padding (8, 3) text_size um85.fs(11) text_color um85.th("on_btn")

                        for _ci in _wt["items"][:6]:
                            $ _tag = "[BEST]" if _ci["is_best"] else ("[LOCKED+]" if _ci["best_locked"] else ("[LOCKED]" if _ci["passed"] is False else ("[BAD END]" if _ci["bad_end"] else ("[CAUTION]" if _ci.get("is_caution") else ("[" + str(_ci["index"]) + "]")))))
                            $ _col = "#4ade80" if _ci["is_best"] else ("#fbbf24" if _ci["best_locked"] else ("#f87171" if (_ci["passed"] is False or _ci["bad_end"]) else ("#fb923c" if _ci.get("is_caution") else "#e2e8f0")))
                            $ _line1 = _tag + " " + um85.clip(_ci["text"], 38) + "  ->  " + um85.clip(_ci["summary"], 46)
                            text um85.esc(_line1) substitute False size um85.fs(12) color _col

                        if len(_wt["items"]) > 6:
                            text ("+ " + str(len(_wt["items"]) - 6) + " more choices (tap 'Full' to see all)") substitute False size um85.fs(11) color "#94a3b8"
            else:
                textbutton "WT (+)":
                    align um85.wt_overlay_align()
                    background um85.surf("wt_bg", "fab")
                    hover_background um85.surf("btn_h", "fab")
                    padding (10, 5)
                    text_size um85.fs(12)
                    text_color "#fbbf24"
                    text_bold True
                    action SetField(um85.state, "wt_expanded", True)


# ==============================================================================
# FULL-SCREEN MEDIA & VIDEO GALLERY VIEWER
# ==============================================================================
screen um85_media_viewer():
    modal True
    zorder 1000

    $ _mpath = um85.current_media_path()
    $ _mtotal = len(um85.state.media_list_cache)
    $ _midx = um85.state.media_index
    $ _mzoom = um85.state.media_zoom
    $ _z_lbl = "Fit" if _mzoom <= 0.01 else (str(_mzoom) + "x")
    $ _sw = int(config.screen_width or 1280)
    $ _sh = int((config.screen_height or 720) - 66)

    frame:
        xfill True
        yfill True
        background "#000000f5"
        padding (0, 0)

        vbox:
            xfill True
            yfill True

            frame:
                xfill True
                background um85.th("bg")
                padding (12, 8)
                hbox:
                    xfill True
                    spacing 8
                    $ _hdr_name = (_mpath if _mpath else "None")
                    text (str(_midx + 1) + "/" + str(_mtotal) + "  " + um85.esc(_hdr_name)) substitute False size um85.fs(13) color "#f8fafc" yalign 0.5
                    hbox:
                        xalign 1.0
                        spacing 6
                        textbutton "< Prev" action Function(um85.step_media, -1) background um85.surf("btn", "pill") hover_background um85.surf("btn_h", "pill") padding (12, 6) text_size um85.fs(13) text_color um85.th("on_btn")
                        textbutton "Next >" action Function(um85.step_media, 1) background um85.surf("btn", "pill") hover_background um85.surf("btn_h", "pill") padding (12, 6) text_size um85.fs(13) text_color um85.th("on_btn")
                        if um85.state.media_kind == "images":
                            textbutton ("Zoom: " + _z_lbl) substitute False action Function(um85.cycle_media_zoom) background um85.surf("accent", "pill") hover_background um85.surf("accent_h", "pill") padding (12, 6) text_size um85.fs(13) text_color um85.th("on_accent") text_bold True
                        else:
                            textbutton ("Loop: " + ("ON" if um85.state.media_loop else "OFF")) action ToggleField(um85.state, "media_loop") background um85.surf("accent", "pill") hover_background um85.surf("accent_h", "pill") padding (12, 6) text_size um85.fs(13) text_color um85.th("on_accent") text_bold True
                        textbutton ("Upscale: " + um85.media_upscale_label()) substitute False action Function(um85.cycle_media_upscale) background um85.surf("info", "pill") hover_background um85.surf("info_h", "pill") padding (12, 6) text_size um85.fs(13) text_color um85.th("on_info") text_bold True
                        textbutton "Close" action Hide("um85_media_viewer") background um85.surf("danger", "pill") hover_background um85.surf("danger_h", "pill") padding (14, 6) text_size um85.fs(13) text_color um85.th("on_danger") text_bold True

            if _mpath:
                $ _tw = int(_sw * (_mzoom if _mzoom > 0.01 else 1.0))
                $ _th = int(_sh * (_mzoom if _mzoom > 0.01 else 1.0))
                $ _mdisp = um85.build_media_displayable(_mpath, um85.state.media_kind, _tw, _th, um85.state.media_loop)
                if _mzoom <= 0.01:
                    frame:
                        xfill True
                        yfill True
                        background None
                        add _mdisp:
                            align (0.5, 0.5)
                else:
                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        add _mdisp


# ==============================================================================
# MAIN MOD MENU (8 TABS)
# ==============================================================================

screen um85_menu():
    modal True
    zorder 999

    $ _ui_font = um85.pick_legible_font()
    $ _bg = um85.surf("bg", "panel")
    $ _card = um85.surf("card", "card")
    $ _inp = um85.surf("input", "input")
    $ _acc = um85.surf("accent", "pill")
    $ _acch = um85.surf("accent_h", "pill")
    $ _btn = um85.surf("btn", "pill")
    $ _btnh = um85.surf("btn_h", "pill")
    $ _pos = um85.surf("pos", "pill")
    $ _posh = um85.surf("pos_h", "pill")
    $ _info = um85.surf("info", "pill")
    $ _infoh = um85.surf("info_h", "pill")
    $ _warn = um85.surf("warn", "pill")
    $ _warnh = um85.surf("warn_h", "pill")
    $ _dng = um85.surf("danger", "pill")
    $ _dngh = um85.surf("danger_h", "pill")
    $ _spc = um85.surf("special", "pill")
    $ _spch = um85.surf("special_h", "pill")
    $ _txt = um85.th("text")
    $ _mut = um85.th("muted")
    $ _hi = um85.th("hi")
    $ _on_acc = um85.th("on_accent")
    $ _on_btn = um85.th("on_btn")
    $ _on_pos = um85.th("on_pos")
    $ _on_info = um85.th("on_info")
    $ _on_warn = um85.th("on_warn")
    $ _on_dng = um85.th("on_danger")
    $ _on_spc = um85.th("on_special")

    frame:
        align (0.5, 0.5)
        xsize 0.97
        ysize 0.95
        background _bg
        padding (12, 10)

        vbox:
            spacing 7
            xfill True
            yfill True

            # -------- Header & 8 Tabs --------
            hbox:
                xfill True
                spacing 4
                text ("OmniPy v" + um85.VERSION) substitute False size um85.fs(15) color _txt bold True yalign 0.5
                hbox:
                    xalign 1.0
                    spacing 4
                    textbutton "Vars" action Function(um85.set_tab, "vars") background (_acc if um85.state.tab == "vars" else _card) hover_background (_acch if um85.state.tab == "vars" else _btnh) padding (9, 6) text_size um85.fs(13) text_color (_on_acc if um85.state.tab == "vars" else _on_btn)
                    textbutton "Guide" action Function(um85.set_tab, "radar") background (_acc if um85.state.tab == "radar" else _card) hover_background (_acch if um85.state.tab == "radar" else _btnh) padding (9, 6) text_size um85.fs(13) text_color (_on_acc if um85.state.tab == "radar" else _on_btn)
                    textbutton "Media" action Function(um85.set_tab, "media") background (_acc if um85.state.tab == "media" else _card) hover_background (_acch if um85.state.tab == "media" else _btnh) padding (9, 6) text_size um85.fs(13) text_color (_on_acc if um85.state.tab == "media" else _on_btn)
                    textbutton "Audio" action Function(um85.set_tab, "audio") background (_acc if um85.state.tab == "audio" else _card) hover_background (_acch if um85.state.tab == "audio" else _btnh) padding (9, 6) text_size um85.fs(13) text_color (_on_acc if um85.state.tab == "audio" else _on_btn)
                    textbutton "Chars" action Function(um85.set_tab, "chars") background (_acc if um85.state.tab == "chars" else _card) hover_background (_acch if um85.state.tab == "chars" else _btnh) padding (9, 6) text_size um85.fs(13) text_color (_on_acc if um85.state.tab == "chars" else _on_btn)
                    textbutton "Scenes" action Function(um85.set_tab, "scenes") background (_acc if um85.state.tab == "scenes" else _card) hover_background (_acch if um85.state.tab == "scenes" else _btnh) padding (9, 6) text_size um85.fs(13) text_color (_on_acc if um85.state.tab == "scenes" else _on_btn)
                    textbutton "Saves" action Function(um85.set_tab, "saves") background (_acc if um85.state.tab == "saves" else _card) hover_background (_acch if um85.state.tab == "saves" else _btnh) padding (9, 6) text_size um85.fs(13) text_color (_on_acc if um85.state.tab == "saves" else _on_btn)
                    textbutton "Tools" action Function(um85.set_tab, "tools") background (_acc if um85.state.tab == "tools" else _card) hover_background (_acch if um85.state.tab == "tools" else _btnh) padding (9, 6) text_size um85.fs(13) text_color (_on_acc if um85.state.tab == "tools" else _on_btn)
                    textbutton "X" action [Function(um85.blur_inputs), Hide("um85_menu")] background _dng hover_background _dngh padding (11, 6) text_size um85.fs(13) text_color _on_dng text_bold True

            if um85.state.status_msg:
                frame:
                    xfill True
                    background _card
                    padding (10, 5)
                    text um85.esc(um85.state.status_msg) substitute False size um85.fs(13) color _hi

            # ==================================================================
            # TAB 1: VARS
            # ==================================================================
            if um85.state.tab == "vars":
                if um85.state.edit_target is not None:
                    $ _epath, _elabel, _eorig = um85.state.edit_target
                    frame:
                        xfill True
                        yfill True
                        background _card
                        padding (16, 14)
                        vbox:
                            spacing 12
                            text ("Edit: " + um85.esc(_elabel)) substitute False size um85.fs(18) color _txt bold True
                            text ("Type: " + type(_eorig).__name__) substitute False size um85.fs(13) color _mut

                            if isinstance(_eorig, bool):
                                hbox:
                                    spacing 12
                                    textbutton "Set True" action [SetField(um85.state, "edit_input", "True"), Function(um85.save_editor)] background _pos hover_background _posh padding (20, 12) text_size um85.fs(16) text_color _on_pos
                                    textbutton "Set False" action [SetField(um85.state, "edit_input", "False"), Function(um85.save_editor)] background _dng hover_background _dngh padding (20, 12) text_size um85.fs(16) text_color _on_dng
                            else:
                                button:
                                    xfill True
                                    background _inp
                                    hover_background _btn
                                    padding (12, 10)
                                    action Function(um85.open_keypad, "edit_input", "New Variable Value")
                                    text (um85.esc(um85.state.edit_input) + "_") substitute False size um85.fs(17) color _txt

                                if um85.is_num(_eorig):
                                    hbox:
                                        spacing 6
                                        textbutton "-1000" action Function(um85.editor_delta, -1000) background _btn hover_background _btnh padding (10, 8) text_size um85.fs(13) text_color _on_btn
                                        textbutton "-100" action Function(um85.editor_delta, -100) background _btn hover_background _btnh padding (10, 8) text_size um85.fs(13) text_color _on_btn
                                        textbutton "-10" action Function(um85.editor_delta, -10) background _btn hover_background _btnh padding (10, 8) text_size um85.fs(13) text_color _on_btn
                                        textbutton "-1" action Function(um85.editor_delta, -1) background _btn hover_background _btnh padding (10, 8) text_size um85.fs(13) text_color _on_btn
                                        textbutton "+1" action Function(um85.editor_delta, 1) background _btn hover_background _btnh padding (10, 8) text_size um85.fs(13) text_color _on_btn
                                        textbutton "+10" action Function(um85.editor_delta, 10) background _btn hover_background _btnh padding (10, 8) text_size um85.fs(13) text_color _on_btn
                                        textbutton "+100" action Function(um85.editor_delta, 100) background _btn hover_background _btnh padding (10, 8) text_size um85.fs(13) text_color _on_btn
                                        textbutton "+1000" action Function(um85.editor_delta, 1000) background _btn hover_background _btnh padding (10, 8) text_size um85.fs(13) text_color _on_btn

                            hbox:
                                spacing 12
                                if not isinstance(_eorig, bool):
                                    textbutton "Save Value" action Function(um85.save_editor) background _pos hover_background _posh padding (18, 10) text_size um85.fs(15) text_color _on_pos text_bold True
                                textbutton "Cancel" action Function(um85.close_editor) background _btn hover_background _btnh padding (18, 10) text_size um85.fs(15) text_color _on_btn
                else:
                    hbox:
                        xfill True
                        spacing 6
                        textbutton "Game Vars" action Function(um85.set_scope, "store") background (_acc if um85.state.scope == "store" else _card) padding (10, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.scope == "store" else _on_btn)
                        textbutton "Persistent" action Function(um85.set_scope, "persistent") background (_acc if um85.state.scope == "persistent" else _card) padding (10, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.scope == "persistent" else _on_btn)
                        null width 6
                        textbutton "Snapshot" action Function(um85.take_snapshot) background _info hover_background _infoh padding (10, 5) text_size um85.fs(13) text_color _on_info
                        textbutton ("Diff (" + str(len(um85.get_diff_entries())) + ")") action [Function(um85.set_scope, "store"), Function(um85.set_filter, "diff")] background (_warn if um85.state.type_filter == "diff" else _card) hover_background _warnh padding (10, 5) text_size um85.fs(13) text_color (_on_warn if um85.state.type_filter == "diff" else _on_btn)

                    hbox:
                        xfill True
                        spacing 5
                        if um85.state.path and um85.state.type_filter != "diff":
                            textbutton "< Up" action Function(um85.go_up) background _btn hover_background _btnh padding (9, 5) text_size um85.fs(13) text_color _on_btn
                        button:
                            xsize 0.25
                            background _card
                            hover_background _btn
                            padding (9, 5)
                            action Function(um85.open_keypad, "search", "Search Variables")
                            hbox:
                                spacing 5
                                text "Find:" substitute False size um85.fs(13) color _mut yalign 0.5
                                text (um85.esc(um85.state.search) + "_") substitute False size um85.fs(13) color _txt
                        textbutton "Clr" action [SetField(um85.state, "search", ""), SetField(um85.state, "page", 0)] background _btn hover_background _btnh padding (8, 5) text_size um85.fs(12) text_color _on_btn
                        textbutton "Deep" action [ToggleField(um85.state, "search_deep"), SetField(um85.state, "page", 0)] background (_pos if um85.state.search_deep else _card) padding (7, 5) text_size um85.fs(12) text_color (_on_pos if um85.state.search_deep else _on_btn)
                        textbutton "All+" action [ToggleField(um85.state, "search_include_hidden"), SetField(um85.state, "page", 0)] background (_info if um85.state.search_include_hidden else _card) padding (7, 5) text_size um85.fs(12) text_color (_on_info if um85.state.search_include_hidden else _on_btn)
                        textbutton "All" action Function(um85.set_filter, "all") background (_acc if um85.state.type_filter == "all" else _card) padding (8, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.type_filter == "all" else _on_btn)
                        textbutton "Num" action Function(um85.set_filter, "num") background (_acc if um85.state.type_filter == "num" else _card) padding (8, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.type_filter == "num" else _on_btn)
                        textbutton "Bool" action Function(um85.set_filter, "bool") background (_acc if um85.state.type_filter == "bool" else _card) padding (8, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.type_filter == "bool" else _on_btn)
                        textbutton "Str" action Function(um85.set_filter, "str") background (_acc if um85.state.type_filter == "str" else _card) padding (8, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.type_filter == "str" else _on_btn)
                        textbutton "Obj" action Function(um85.set_filter, "obj") background (_acc if um85.state.type_filter == "obj" else _card) padding (8, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.type_filter == "obj" else _on_btn)

                    if um85.state.type_filter == "diff":
                        $ _diffs = um85.get_diff_entries()
                        $ _total = len(_diffs)
                        $ _per = um85.state.per_page
                        $ _max_p = max(0, (_total - 1) // _per)
                        $ _cur_p = min(um85.state.page, _max_p)
                        $ _dslice = _diffs[_cur_p * _per : (_cur_p + 1) * _per]

                        viewport:
                            xfill True
                            yfill True
                            draggable True
                            mousewheel True
                            vbox:
                                spacing 5
                                xfill True
                                if not um85.snapshot:
                                    text "Tap 'Snapshot' first, play a few lines or make a choice, then return here to see what changed." substitute False size um85.fs(14) color _mut
                                elif not _dslice:
                                    text "No variable changes detected since your last snapshot." substitute False size um85.fs(14) color _mut
                                else:
                                    for _dlbl, _dcur, _dold, _dpath in _dslice:
                                        $ _dpt = tuple(_dpath)
                                        $ _is_frz = _dpt in um85.frozen
                                        $ _is_w = _dpt in um85.watched
                                        $ _chg = um85.format_val(_dold) + "  ->  " + um85.format_val(_dcur)
                                        frame:
                                            xfill True
                                            background _card
                                            padding (10, 5)
                                            hbox:
                                                xfill True
                                                spacing 6
                                                vbox:
                                                    xsize 0.52
                                                    text um85.esc(_dlbl) substitute False size um85.fs(14) color _txt bold True
                                                    text um85.esc(_chg) substitute False size um85.fs(12) color "#fbbf24"
                                                hbox:
                                                    xalign 1.0
                                                    yalign 0.5
                                                    spacing 5
                                                    textbutton "Edit" action Function(um85.open_editor, _dpath) background _acc hover_background _acch padding (9, 5) text_size um85.fs(12) text_color _on_acc
                                                    textbutton ("Unpin" if _is_w else "Pin") action Function(um85.toggle_watch, _dpath) background (_pos if _is_w else _btn) padding (8, 5) text_size um85.fs(12) text_color (_on_pos if _is_w else _on_btn)
                                                    textbutton ("Unfrz" if _is_frz else "Frz") action Function(um85.toggle_freeze, _dpath) background (_info if _is_frz else _btn) padding (8, 5) text_size um85.fs(12) text_color (_on_info if _is_frz else _on_btn)

                        hbox:
                            xfill True
                            text ("Changed: " + str(_total) + " | Page " + str(_cur_p + 1) + " / " + str(_max_p + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                            hbox:
                                xalign 1.0
                                spacing 8
                                textbutton "< Prev" action Function(um85.change_page, -1, "vars") sensitive (_cur_p > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                                textbutton "Next >" action Function(um85.change_page, 1, "vars") sensitive (_cur_p < _max_p) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                    else:
                        if um85.state.path:
                            text ("Inside: " + um85.esc(um85.path_to_str(um85.state.path))) substitute False size um85.fs(13) color "#fbbf24"

                        $ _all_vars = um85.get_entries()
                        $ _total = len(_all_vars)
                        $ _per = um85.state.per_page
                        $ _max_p = max(0, (_total - 1) // _per)
                        $ _cur_p = min(um85.state.page, _max_p)
                        $ _slice = _all_vars[_cur_p * _per : (_cur_p + 1) * _per]

                        viewport:
                            xfill True
                            yfill True
                            draggable True
                            mousewheel True
                            vbox:
                                spacing 5
                                xfill True
                                if not _slice:
                                    text "No matching variables found." substitute False size um85.fs(15) color _mut
                                else:
                                    for _k, _v, _prim, _brows, _ipath in _slice:
                                        $ _pt = tuple(_ipath)
                                        $ _is_frz = _pt in um85.frozen
                                        $ _is_w = _pt in um85.watched
                                        frame:
                                            xfill True
                                            background _card
                                            padding (10, 5)
                                            hbox:
                                                xfill True
                                                spacing 5
                                                vbox:
                                                    xsize 0.44
                                                    text um85.esc(_k) substitute False size um85.fs(14) color _txt bold True
                                                    text um85.esc(um85.format_val(_v)) substitute False size um85.fs(12) color (_hi if _is_frz else _mut)
                                                hbox:
                                                    xalign 1.0
                                                    yalign 0.5
                                                    spacing 4
                                                    if _brows and not _prim:
                                                        textbutton "Open >" action Function(um85.drill_into, _ipath) background _info hover_background _infoh padding (11, 5) text_size um85.fs(13) text_color _on_info
                                                    else:
                                                        if isinstance(_v, bool):
                                                            textbutton "Flip" action Function(um85.quick_adjust, _ipath, 0) background _btn hover_background _btnh padding (9, 5) text_size um85.fs(12) text_color _on_btn
                                                        elif um85.is_num(_v):
                                                            textbutton "-10" action Function(um85.quick_adjust, _ipath, -10) background _btn hover_background _btnh padding (7, 5) text_size um85.fs(12) text_color _on_btn
                                                            textbutton "-1" action Function(um85.quick_adjust, _ipath, -1) background _btn hover_background _btnh padding (7, 5) text_size um85.fs(12) text_color _on_btn
                                                            textbutton "+1" action Function(um85.quick_adjust, _ipath, 1) background _btn hover_background _btnh padding (7, 5) text_size um85.fs(12) text_color _on_btn
                                                            textbutton "+10" action Function(um85.quick_adjust, _ipath, 10) background _btn hover_background _btnh padding (7, 5) text_size um85.fs(12) text_color _on_btn
                                                        textbutton "Edit" action Function(um85.open_editor, _ipath) background _acc hover_background _acch padding (8, 5) text_size um85.fs(12) text_color _on_acc
                                                        textbutton ("Unpin" if _is_w else "Pin") action Function(um85.toggle_watch, _ipath) background (_pos if _is_w else _btn) hover_background _posh padding (7, 5) text_size um85.fs(12) text_color (_on_pos if _is_w else _on_btn)
                                                        textbutton ("Unfrz" if _is_frz else "Frz") action Function(um85.toggle_freeze, _ipath) background (_info if _is_frz else _btn) hover_background _infoh padding (7, 5) text_size um85.fs(12) text_color (_on_info if _is_frz else _on_btn)

                        hbox:
                            xfill True
                            text ("Items: " + str(_total) + " | Page " + str(_cur_p + 1) + " / " + str(_max_p + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                            hbox:
                                xalign 1.0
                                spacing 8
                                textbutton "< Prev" action Function(um85.change_page, -1, "vars") sensitive (_cur_p > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                                textbutton "Next >" action Function(um85.change_page, 1, "vars") sensitive (_cur_p < _max_p) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn

            # ==================================================================
            # TAB 2: GUIDE (Auto-Walkthrough, Live Feed, Branches, History, Pin/Frz)
            # ==================================================================
            elif um85.state.tab == "radar":
                hbox:
                    xfill True
                    spacing 5
                    textbutton "Walkthrough" action Function(um85.set_radar_sub, "walkthrough") background (_acc if um85.state.radar_sub == "walkthrough" else _card) hover_background (_acch if um85.state.radar_sub == "walkthrough" else _btnh) padding (9, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.radar_sub == "walkthrough" else _on_btn)
                    textbutton ("Live Feed (" + str(len(um85.radar_log)) + ")") action Function(um85.set_radar_sub, "feed") background (_acc if um85.state.radar_sub == "feed" else _card) hover_background (_acch if um85.state.radar_sub == "feed" else _btnh) padding (9, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.radar_sub == "feed" else _on_btn)
                    textbutton "Branches" action Function(um85.set_radar_sub, "branches") background (_acc if um85.state.radar_sub == "branches" else _card) hover_background (_acch if um85.state.radar_sub == "branches" else _btnh) padding (9, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.radar_sub == "branches" else _on_btn)
                    textbutton ("History (" + str(len(um85.choice_history)) + ")") action Function(um85.set_radar_sub, "history") background (_acc if um85.state.radar_sub == "history" else _card) hover_background (_acch if um85.state.radar_sub == "history" else _btnh) padding (9, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.radar_sub == "history" else _on_btn)
                    textbutton ("Pin/Frz (" + str(len(um85.watched)) + "/" + str(len(um85.frozen)) + ")") action Function(um85.set_radar_sub, "pinfrz") background (_acc if um85.state.radar_sub == "pinfrz" else _card) hover_background (_acch if um85.state.radar_sub == "pinfrz" else _btnh) padding (9, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.radar_sub == "pinfrz" else _on_btn)

                if um85.state.radar_sub == "walkthrough":
                    frame:
                        xfill True
                        background _card
                        padding (10, 6)
                        vbox:
                            spacing 6
                            hbox:
                                xfill True
                                spacing 5
                                textbutton ("Auto-Overlay: " + ("ON" if um85.state.wt_overlay else "OFF")) action ToggleField(um85.state, "wt_overlay") background (_pos if um85.state.wt_overlay else _btn) padding (9, 4) text_size um85.fs(12) text_color (_on_pos if um85.state.wt_overlay else _on_btn)
                                textbutton ("Pos: " + um85.wt_pos_name()) action Function(um85.cycle_wt_pos) background _btn padding (9, 4) text_size um85.fs(12) text_color _on_btn
                                for _mk, _ml in um85.WT_MODES:
                                    textbutton _ml action Function(um85.set_wt_mode, _mk) background (_acc if um85.state.wt_mode == _mk else _inp) hover_background (_acch if um85.state.wt_mode == _mk else _btnh) padding (8, 4) text_size um85.fs(12) text_color (_on_acc if um85.state.wt_mode == _mk else _on_btn)
                            hbox:
                                xfill True
                                spacing 6
                                button:
                                    xsize 0.56
                                    background _inp
                                    hover_background _btn
                                    padding (8, 4)
                                    action Function(um85.open_keypad, "wt_focus", "Walkthrough Focus")
                                    hbox:
                                        spacing 5
                                        text "Focus (character/stat):" substitute False size um85.fs(12) color _mut yalign 0.5
                                        text (um85.esc(um85.state.wt_focus) + "_") substitute False size um85.fs(12) color _txt
                                textbutton "Apply Focus" action Function(um85.invalidate_wt_cache) background _acc hover_background _acch padding (10, 4) text_size um85.fs(12) text_color _on_acc
                                textbutton "Clr" action [SetField(um85.state, "wt_focus", ""), Function(um85.invalidate_wt_cache)] background _btn padding (8, 4) text_size um85.fs(12) text_color _on_btn

                    $ _wt_full = um85.inspect_walkthrough()
                    text um85.esc(_wt_full["header"]) substitute False size um85.fs(13) color "#fbbf24" bold True

                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 6
                            xfill True
                            if not _wt_full["items"]:
                                text "Play until a choice appears - the live Auto-Walkthrough banner will pop up automatically with the best option ranked and explained." substitute False size um85.fs(14) color _mut
                            else:
                                for _ci in _wt_full["items"]:
                                    $ _badge = "BEST" if _ci["is_best"] else ("LOCKED (HIGHER SCORE!)" if _ci["best_locked"] else ("LOCKED" if _ci["passed"] is False else ("WARN: BAD END" if _ci["bad_end"] else ("CAUTION (STAT DROP)" if _ci.get("is_caution") else "OPEN"))))
                                    $ _bcol = "#4ade80" if _ci["is_best"] else ("#fbbf24" if _ci["best_locked"] else ("#f87171" if (_ci["passed"] is False or _ci["bad_end"]) else ("#fb923c" if _ci.get("is_caution") else "#e2e8f0")))
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 7)
                                        vbox:
                                            spacing 4
                                            hbox:
                                                xfill True
                                                spacing 6
                                                text ("#" + str(_ci["index"]) + " [" + _badge + "]  " + um85.esc(_ci["text"]) + "  (Score: " + str(_ci["score"]) + ")") substitute False size um85.fs(13) color _bcol bold True
                                                hbox:
                                                    xalign 1.0
                                                    spacing 5
                                                    if _ci["passed"] is False and _ci["req_var"]:
                                                        textbutton ("Edit " + um85.esc(_ci["req_var"])) action Function(um85.jump_to_var_search, _ci["req_var"]) background _warn hover_background _warnh padding (8, 4) text_size um85.fs(11) text_color _on_warn substitute False
                                                    if _ci["jumps"]:
                                                        $ _jk, _jtarget = _ci["jumps"][0]
                                                        textbutton ("Jump: " + um85.esc(_jtarget)) action [Hide("um85_menu"), Jump(_jtarget)] background _pos hover_background _posh padding (8, 4) text_size um85.fs(11) text_color _on_pos substitute False
                                            if _ci["cond"] != "Always":
                                                text ("Requirement: " + um85.esc(_ci["cond"])) substitute False size um85.fs(12) color ("#f87171" if _ci["passed"] is False else _mut)
                                            text ("Outcome: " + um85.esc(_ci["summary"])) substitute False size um85.fs(12) color _hi
                                            if _ci["calls"]:
                                                text ("Calls: " + um85.esc(" | ".join(_ci["calls"]))) substitute False size um85.fs(11) color _mut

                elif um85.state.radar_sub == "feed":
                    hbox:
                        xfill True
                        spacing 8
                        textbutton ("Auto-Radar: " + ("ON" if um85.state.radar_enabled else "OFF")) action Function(um85.toggle_radar) background (_pos if um85.state.radar_enabled else _btn) padding (12, 5) text_size um85.fs(13) text_color (_on_pos if um85.state.radar_enabled else _on_btn)
                        textbutton "Clear Log" action Function(um85.clear_radar_log) xalign 1.0 background _dng hover_background _dngh padding (12, 5) text_size um85.fs(13) text_color _on_dng

                    $ _ftotal = len(um85.radar_log)
                    $ _fper = um85.state.per_page
                    $ _fmax = max(0, (_ftotal - 1) // _fper)
                    $ _fcur = min(um85.state.feed_page, _fmax)
                    $ _fslice = um85.radar_log[_fcur * _fper : (_fcur + 1) * _fper]

                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 5
                            xfill True
                            if not _fslice:
                                text "No variable changes logged yet. Play a few dialogue lines or make a choice and check back here." substitute False size um85.fs(14) color _mut
                            else:
                                for _ent in _fslice:
                                    $ _ep = _ent["path"]
                                    $ _ept = tuple(_ep)
                                    $ _is_w = _ept in um85.watched
                                    $ _chg_txt = um85.format_val(_ent["old"]) + "  ->  " + um85.format_val(_ent["new"])
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 5)
                                        hbox:
                                            xfill True
                                            vbox:
                                                xsize 0.56
                                                text ("[" + _ent["ts"] + "] " + um85.esc(_ent["label"])) substitute False size um85.fs(13) color _txt bold True
                                                text um85.esc(_chg_txt) substitute False size um85.fs(12) color "#fbbf24"
                                            hbox:
                                                xalign 1.0
                                                yalign 0.5
                                                spacing 5
                                                textbutton "Undo" action Function(um85.undo_radar_entry, _ep, _ent["old"]) background _warn hover_background _warnh padding (9, 5) text_size um85.fs(12) text_color _on_warn
                                                textbutton "Edit" action Function(um85.open_editor, _ep) background _acc hover_background _acch padding (9, 5) text_size um85.fs(12) text_color _on_acc
                                                textbutton ("Unpin" if _is_w else "Pin") action Function(um85.toggle_watch, _ep) background (_pos if _is_w else _btn) padding (8, 5) text_size um85.fs(12) text_color (_on_pos if _is_w else _on_btn)

                    hbox:
                        xfill True
                        text ("Events: " + str(_ftotal) + " | Page " + str(_fcur + 1) + " / " + str(_fmax + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                        hbox:
                            xalign 1.0
                            spacing 8
                            textbutton "< Prev" action Function(um85.change_page, -1, "feed") sensitive (_fcur > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                            textbutton "Next >" action Function(um85.change_page, 1, "feed") sensitive (_fcur < _fmax) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn

                elif um85.state.radar_sub == "branches":
                    $ _branches = um85.inspect_upcoming_branches()
                    text ("Upcoming 'if' checks ahead of " + um85.esc(um85.current_location())) substitute False size um85.fs(13) color "#fbbf24"
                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 6
                            xfill True
                            if not _branches:
                                text "No upcoming conditional branches detected in the next 85 script steps." substitute False size um85.fs(14) color _mut
                            else:
                                for _br in _branches:
                                    $ _bst = "PASS" if _br["passed"] is True else ("FAIL" if _br["passed"] is False else "?")
                                    $ _bcol = "#4ade80" if _br["passed"] is True else ("#f87171" if _br["passed"] is False else "#fbbf24")
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 6)
                                        vbox:
                                            spacing 3
                                            text ("[" + _bst + "] (line " + str(_br["line"]) + ") if " + um85.esc(_br["cond"])) substitute False size um85.fs(13) color _bcol bold True
                                            if _br["effects"]:
                                                text ("Changes: " + um85.esc(" | ".join(_br["effects"]))) substitute False size um85.fs(12) color _hi
                                            if _br["jumps"]:
                                                $ _jlist = ", ".join([k + " " + t for (k, t) in _br["jumps"]])
                                                text ("Flow: " + um85.esc(_jlist)) substitute False size um85.fs(12) color _mut

                elif um85.state.radar_sub == "history":
                    hbox:
                        xfill True
                        text "Decisions recorded during this session:" substitute False size um85.fs(13) color _mut yalign 0.5
                        textbutton "Clear History" action Function(um85.clear_choice_history) xalign 1.0 background _dng hover_background _dngh padding (11, 5) text_size um85.fs(12) text_color _on_dng

                    $ _htot = len(um85.choice_history)
                    $ _hper = um85.state.per_page
                    $ _hmax = max(0, (_htot - 1) // _hper)
                    $ _hcur = min(um85.state.history_page, _hmax)
                    $ _hslice = um85.choice_history[_hcur * _hper : (_hcur + 1) * _hper]

                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 5
                            xfill True
                            if not _hslice:
                                text "No choices recorded yet. Decisions are logged automatically as you pick options." substitute False size um85.fs(14) color _mut
                            else:
                                for _h in _hslice:
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 6)
                                        hbox:
                                            xfill True
                                            vbox:
                                                xsize 0.72
                                                text ("[" + _h["ts"] + "] " + um85.esc(_h["picked"])) substitute False size um85.fs(13) color _txt bold True
                                                text (um85.esc(_h["loc"]) + " | " + um85.esc(_h["summary"])) substitute False size um85.fs(12) color _hi
                                            if _h["jump"]:
                                                textbutton "Replay" action [Hide("um85_menu"), Replay(_h["jump"], locked=False)] xalign 1.0 yalign 0.5 background _info hover_background _infoh padding (10, 5) text_size um85.fs(12) text_color _on_info

                    hbox:
                        xfill True
                        text ("Choices: " + str(_htot) + " | Page " + str(_hcur + 1) + " / " + str(_hmax + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                        hbox:
                            xalign 1.0
                            spacing 8
                            textbutton "< Prev" action Function(um85.change_page, -1, "history") sensitive (_hcur > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                            textbutton "Next >" action Function(um85.change_page, 1, "history") sensitive (_hcur < _hmax) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn

                else:
                    hbox:
                        xfill True
                        spacing 8
                        textbutton ("Live Watch HUD: " + ("ON" if um85.state.show_hud else "OFF")) action ToggleField(um85.state, "show_hud") background (_pos if um85.state.show_hud else _btn) padding (12, 6) text_size um85.fs(13) text_color (_on_pos if um85.state.show_hud else _on_btn)
                        hbox:
                            xalign 1.0
                            spacing 6
                            textbutton "Clear Pinned" action Function(um85.clear_all_watched) background _dng hover_background _dngh padding (10, 6) text_size um85.fs(13) text_color _on_dng
                            textbutton "Unfreeze All" action Function(um85.clear_all_frozen) background _dng hover_background _dngh padding (10, 6) text_size um85.fs(13) text_color _on_dng

                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 6
                            xfill True
                            text "Pinned to On-Screen HUD:" substitute False size um85.fs(14) color "#34d399" bold True
                            if not um85.watched:
                                text "None yet. Tap 'Pin' on any variable in Vars or Live Feed." substitute False size um85.fs(13) color _mut
                            else:
                                for _pt, _info in list(um85.watched.items()):
                                    $ _wval = um85.safe_get_formatted(_pt)
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 6)
                                        hbox:
                                            xfill True
                                            text (um85.esc(_info["label"]) + " = " + um85.esc(_wval)) substitute False size um85.fs(14) color _txt yalign 0.5
                                            textbutton "Unpin" action Function(um85.unwatch_key, _pt) xalign 1.0 background _dng hover_background _dngh padding (10, 5) text_size um85.fs(12) text_color _on_dng

                            null height 6
                            text "Frozen (Locked Every Step):" substitute False size um85.fs(14) color _hi bold True
                            if not um85.frozen:
                                text "None yet. Tap 'Frz' on any variable in the Vars tab." substitute False size um85.fs(13) color _mut
                            else:
                                for _pt, _info in list(um85.frozen.items()):
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 6)
                                        hbox:
                                            xfill True
                                            text (um85.esc(_info["label"]) + " = " + um85.esc(um85.format_val(_info["value"]))) substitute False size um85.fs(14) color _hi yalign 0.5
                                            textbutton "Unfreeze" action Function(um85.unfreeze_key, _pt) xalign 1.0 background _dng hover_background _dngh padding (10, 5) text_size um85.fs(12) text_color _on_dng

            # ==================================================================
            # TAB 3: BUILT-IN MEDIA & VIDEO GALLERY BROWSER
            # ==================================================================
            elif um85.state.tab == "media":
                hbox:
                    xfill True
                    spacing 6
                    textbutton "Images" action Function(um85.set_media_kind, "images") background (_acc if um85.state.media_kind == "images" else _card) padding (10, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.media_kind == "images" else _on_btn)
                    textbutton "Videos" action Function(um85.set_media_kind, "videos") background (_acc if um85.state.media_kind == "videos" else _card) padding (10, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.media_kind == "videos" else _on_btn)
                    button:
                        xsize 0.38
                        background _card
                        hover_background _btn
                        padding (9, 5)
                        action Function(um85.open_keypad, "media_search", "Filter Media")
                        hbox:
                            spacing 5
                            text "Filter:" substitute False size um85.fs(13) color _mut yalign 0.5
                            text (um85.esc(um85.state.media_search) + "_") substitute False size um85.fs(13) color _txt
                    textbutton "Clr" action [SetField(um85.state, "media_search", ""), SetField(um85.state, "media_page", 0)] background _btn padding (8, 5) text_size um85.fs(12) text_color _on_btn
                    textbutton ("GUI: " + ("ON" if um85.state.media_show_gui else "OFF")) action [ToggleField(um85.state, "media_show_gui"), SetField(um85.state, "media_page", 0)] background (_acc if um85.state.media_show_gui else _btn) padding (8, 5) text_size um85.fs(12) text_color (_on_acc if um85.state.media_show_gui else _on_btn)
                    textbutton "Rescan" action Function(um85.refresh_assets) background _btn padding (8, 5) text_size um85.fs(12) text_color _on_btn
                    textbutton ("Upscale: " + um85.media_upscale_label()) substitute False action Function(um85.cycle_media_upscale) background _info hover_background _infoh padding (8, 5) text_size um85.fs(12) text_color _on_info

                $ _all_m = um85.get_media_items()
                $ _mtot = len(_all_m)
                $ _mper = um85.state.per_page
                $ _mmax = max(0, (_mtot - 1) // _mper)
                $ _mcur = min(um85.state.media_page, _mmax)
                $ _mslice = _all_m[_mcur * _mper : (_mcur + 1) * _mper]

                viewport:
                    xfill True
                    yfill True
                    draggable True
                    mousewheel True
                    vbox:
                        spacing 5
                        xfill True
                        if not _mslice:
                            text ("No " + um85.state.media_kind + " found matching filter.") substitute False size um85.fs(15) color _mut
                        else:
                            for _offset, _mfile in enumerate(_mslice):
                                $ _abs_i = _mcur * _mper + _offset
                                frame:
                                    xfill True
                                    background _card
                                    padding (10, 5)
                                    hbox:
                                        xfill True
                                        text um85.esc(_mfile) substitute False size um85.fs(13) color _txt yalign 0.5
                                        textbutton ("Play" if um85.state.media_kind == "videos" else "View") action Function(um85.open_media_viewer, _all_m, _abs_i) xalign 1.0 background _info hover_background _infoh padding (14, 5) text_size um85.fs(13) text_color _on_info

                hbox:
                    xfill True
                    text ("Files: " + str(_mtot) + " | Page " + str(_mcur + 1) + " / " + str(_mmax + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                    hbox:
                        xalign 1.0
                        spacing 8
                        textbutton "< Prev" action Function(um85.change_page, -1, "media") sensitive (_mcur > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                        textbutton "Next >" action Function(um85.change_page, 1, "media") sensitive (_mcur < _mmax) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn

            # ==================================================================
            # TAB 4: UNIVERSAL AUDIO & MUSIC JUKEBOX
            # ==================================================================
            elif um85.state.tab == "audio":
                frame:
                    xfill True
                    background _card
                    padding (10, 6)
                    vbox:
                        spacing 6
                        hbox:
                            xfill True
                            text ("Now Playing: " + um85.esc(um85.get_now_playing())) substitute False size um85.fs(13) color _hi yalign 0.5
                            hbox:
                                xalign 1.0
                                spacing 6
                                textbutton ("Loop: " + ("ON" if um85.state.audio_loop else "OFF")) action ToggleField(um85.state, "audio_loop") background (_acc if um85.state.audio_loop else _btn) padding (9, 4) text_size um85.fs(12) text_color (_on_acc if um85.state.audio_loop else _on_btn)
                                textbutton "Stop BGM" action Function(um85.stop_music) background _dng hover_background _dngh padding (10, 4) text_size um85.fs(12) text_color _on_dng
                        hbox:
                            spacing 6
                            for _mx, _mxlbl in (("music", "Music"), ("sfx", "SFX"), ("voice", "Voice")):
                                $ _muted = um85.is_mixer_muted(_mx)
                                textbutton (_mxlbl + ": " + ("MUTE" if _muted else str(um85.mixer_pct(_mx)) + "%")) action Function(um85.toggle_mixer_mute, _mx) background (_dng if _muted else _btn) padding (9, 4) text_size um85.fs(12) text_color (_on_dng if _muted else _on_btn)
                                textbutton "-" action Function(um85.adjust_mixer, _mx, -0.15) background _inp hover_background _btnh padding (7, 4) text_size um85.fs(12) text_color _on_btn
                                textbutton "+" action Function(um85.adjust_mixer, _mx, 0.15) background _inp hover_background _btnh padding (7, 4) text_size um85.fs(12) text_color _on_btn
                hbox:
                    xfill True
                    spacing 6
                    button:
                        xsize 0.65
                        background _card
                        hover_background _btn
                        padding (9, 5)
                        action Function(um85.open_keypad, "audio_search", "Filter Audio")
                        hbox:
                            spacing 5
                            text "Filter audio:" substitute False size um85.fs(13) color _mut yalign 0.5
                            text (um85.esc(um85.state.audio_search) + "_") substitute False size um85.fs(13) color _txt
                    textbutton "Clear" action [SetField(um85.state, "audio_search", ""), SetField(um85.state, "audio_page", 0)] background _btn padding (10, 5) text_size um85.fs(12) text_color _on_btn
                    textbutton "Rescan" action Function(um85.refresh_assets) background _btn padding (10, 5) text_size um85.fs(12) text_color _on_btn

                $ _all_a = um85.get_audio_items()
                $ _atot = len(_all_a)
                $ _aper = 6
                $ _amax = max(0, (_atot - 1) // _aper)
                $ _acur = min(um85.state.audio_page, _amax)
                $ _aslice = _all_a[_acur * _aper : (_acur + 1) * _aper]

                viewport:
                    xfill True
                    yfill True
                    draggable True
                    mousewheel True
                    vbox:
                        spacing 5
                        xfill True
                        if not _aslice:
                            text "No audio files found matching filter." substitute False size um85.fs(15) color _mut
                        else:
                            for _af in _aslice:
                                $ _is_lk = (um85.state.locked_bgm == _af)
                                frame:
                                    xfill True
                                    background _card
                                    padding (10, 5)
                                    hbox:
                                        xfill True
                                        text um85.esc(_af) substitute False size um85.fs(13) color (_hi if _is_lk else _txt) yalign 0.5
                                        hbox:
                                            xalign 1.0
                                            yalign 0.5
                                            spacing 5
                                            textbutton "BGM" action Function(um85.play_audio, _af, "music") background _pos hover_background _posh padding (9, 4) text_size um85.fs(12) text_color _on_pos
                                            textbutton "SFX" action Function(um85.play_audio, _af, "sound") background _btn hover_background _btnh padding (9, 4) text_size um85.fs(12) text_color _on_btn
                                            textbutton ("Unlock" if _is_lk else "Lock") action Function(um85.toggle_lock_bgm, _af) background (_info if _is_lk else _btn) padding (9, 4) text_size um85.fs(12) text_color (_on_info if _is_lk else _on_btn)

                hbox:
                    xfill True
                    text ("Tracks: " + str(_atot) + " | Page " + str(_acur + 1) + " / " + str(_amax + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                    hbox:
                        xalign 1.0
                        spacing 8
                        textbutton "< Prev" action Function(um85.change_page, -1, "audio") sensitive (_acur > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                        textbutton "Next >" action Function(um85.change_page, 1, "audio") sensitive (_acur < _amax) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn

            # ==================================================================
            # TAB 5: CHARACTERS
            # ==================================================================
            elif um85.state.tab == "chars":
                if um85.state.char_edit is not None:
                    $ _cv, _co, _cn = um85.state.char_edit
                    frame:
                        xfill True
                        yfill True
                        background _card
                        padding (16, 14)
                        vbox:
                            spacing 12
                            text ("Rename Character (" + um85.esc(_cv) + ")") substitute False size um85.fs(18) color _txt bold True
                            text ("Current Name: " + um85.esc(_cn)) substitute False size um85.fs(14) color _mut
                            button:
                                xfill True
                                background _inp
                                hover_background _btn
                                padding (12, 10)
                                action Function(um85.open_keypad, "char_input", "New Character Name")
                                text (um85.esc(um85.state.char_input) + "_") substitute False size um85.fs(17) color _txt
                            hbox:
                                spacing 12
                                textbutton "Apply Name" action Function(um85.save_char_name) background _pos hover_background _posh padding (18, 10) text_size um85.fs(15) text_color _on_pos text_bold True
                                textbutton "Cancel" action SetField(um85.state, "char_edit", None) background _btn hover_background _btnh padding (18, 10) text_size um85.fs(15) text_color _on_btn
                else:
                    hbox:
                        xfill True
                        spacing 8
                        button:
                            xsize 0.65
                            background _card
                            hover_background _btn
                            padding (10, 6)
                            action Function(um85.open_keypad, "char_search", "Find Character")
                            hbox:
                                spacing 6
                                text "Find character:" substitute False size um85.fs(13) color _mut yalign 0.5
                                text (um85.esc(um85.state.char_search) + "_") substitute False size um85.fs(14) color _txt
                        textbutton "Clear" action [SetField(um85.state, "char_search", ""), SetField(um85.state, "char_page", 0)] background _btn hover_background _btnh padding (12, 6) text_size um85.fs(13) text_color _on_btn

                    $ _all_ch = um85.get_characters()
                    $ _ctotal = len(_all_ch)
                    $ _cper = um85.state.per_page
                    $ _cmax = max(0, (_ctotal - 1) // _cper)
                    $ _ccur = min(um85.state.char_page, _cmax)
                    $ _cslice = _all_ch[_ccur * _cper : (_ccur + 1) * _cper]

                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 5
                            xfill True
                            if not _cslice:
                                text "No named characters found." substitute False size um85.fs(15) color _mut
                            else:
                                for _cv, _co, _cn in _cslice:
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 6)
                                        hbox:
                                            xfill True
                                            vbox:
                                                xsize 0.58
                                                text um85.esc(_cn) substitute False size um85.fs(15) color _txt bold True
                                                text ("var: " + um85.esc(_cv)) substitute False size um85.fs(12) color _mut
                                            hbox:
                                                xalign 1.0
                                                yalign 0.5
                                                spacing 6
                                                textbutton "Rename" action Function(um85.open_char_editor, _cv, _co) background _acc hover_background _acch padding (11, 5) text_size um85.fs(13) text_color _on_acc
                                                textbutton "Reset" action Function(um85.reset_char_name, _cv, _co) background _btn hover_background _btnh padding (10, 5) text_size um85.fs(13) text_color _on_btn

                    hbox:
                        xfill True
                        text ("Characters: " + str(_ctotal) + " | Page " + str(_ccur + 1) + " / " + str(_cmax + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                        hbox:
                            xalign 1.0
                            spacing 8
                            textbutton "< Prev" action Function(um85.change_page, -1, "chars") sensitive (_ccur > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                            textbutton "Next >" action Function(um85.change_page, 1, "chars") sensitive (_ccur < _cmax) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn

            # ==================================================================
            # TAB 6: SCENES
            # ==================================================================
            elif um85.state.tab == "scenes":
                text ("Current Script: " + um85.esc(um85.current_location())) substitute False size um85.fs(13) color "#fbbf24"
                hbox:
                    xfill True
                    spacing 8
                    button:
                        xsize 0.65
                        background _card
                        hover_background _btn
                        padding (10, 6)
                        action Function(um85.open_keypad, "label_search", "Filter Scenes")
                        hbox:
                            spacing 6
                            text "Filter scenes:" substitute False size um85.fs(13) color _mut yalign 0.5
                            text (um85.esc(um85.state.label_search) + "_") substitute False size um85.fs(14) color _txt
                    textbutton "Clear" action [SetField(um85.state, "label_search", ""), SetField(um85.state, "label_page", 0)] background _btn hover_background _btnh padding (12, 6) text_size um85.fs(13) text_color _on_btn

                $ _all_lbls = um85.get_labels()
                $ _ltotal = len(_all_lbls)
                $ _lper = um85.state.per_page
                $ _lmax = max(0, (_ltotal - 1) // _lper)
                $ _lcur = min(um85.state.label_page, _lmax)
                $ _lslice = _all_lbls[_lcur * _lper : (_lcur + 1) * _lper]

                viewport:
                    xfill True
                    yfill True
                    draggable True
                    mousewheel True
                    vbox:
                        spacing 5
                        xfill True
                        if not _lslice:
                            text "No matching labels found." substitute False size um85.fs(15) color _mut
                        else:
                            for _lbl in _lslice:
                                frame:
                                    xfill True
                                    background _card
                                    padding (10, 5)
                                    hbox:
                                        xfill True
                                        text um85.esc(_lbl) substitute False size um85.fs(14) color _txt yalign 0.5
                                        hbox:
                                            xalign 1.0
                                            yalign 0.5
                                            spacing 6
                                            textbutton "Replay" action [Hide("um85_menu"), Replay(_lbl, locked=False)] background _info hover_background _infoh padding (11, 5) text_size um85.fs(13) text_color _on_info
                                            textbutton "Jump" action [Hide("um85_menu"), If(main_menu, Start(_lbl), Jump(_lbl))] background _pos hover_background _posh padding (12, 5) text_size um85.fs(13) text_color _on_pos

                hbox:
                    xfill True
                    text ("Labels: " + str(_ltotal) + " | Page " + str(_lcur + 1) + " / " + str(_lmax + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                    hbox:
                        xalign 1.0
                        spacing 8
                        textbutton "< Prev" action Function(um85.change_page, -1, "labels") sensitive (_lcur > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                        textbutton "Next >" action Function(um85.change_page, 1, "labels") sensitive (_lcur < _lmax) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn

            # ==================================================================
            # TAB 7: SAVES & CHEAT PRESETS / JSON PROFILES
            # ==================================================================
            elif um85.state.tab == "saves":
                hbox:
                    xfill True
                    spacing 6
                    textbutton "Save Manager" action Function(um85.set_saves_sub, "slots") background (_acc if um85.state.saves_sub == "slots" else _card) padding (11, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.saves_sub == "slots" else _on_btn)
                    textbutton ("Presets & JSON (" + str(len(um85.presets)) + ")") action Function(um85.set_saves_sub, "profiles") background (_acc if um85.state.saves_sub == "profiles" else _card) padding (11, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.saves_sub == "profiles" else _on_btn)

                if um85.state.saves_sub == "slots":

                    frame:
                        xfill True
                        background _card
                        padding (10, 7)
                        hbox:
                            xfill True
                            spacing 6
                            button:
                                xsize 0.28
                                background _inp
                                hover_background _btn
                                padding (8, 5)
                                action Function(um85.open_keypad, "save_slot_input", "Save Slot Name")
                                hbox:
                                    spacing 4
                                    text "Slot:" substitute False size um85.fs(12) color _mut yalign 0.5
                                    text (um85.esc(um85.state.save_slot_input) + "_") substitute False size um85.fs(13) color _txt
                            button:
                                xsize 0.44
                                background _inp
                                hover_background _btn
                                padding (8, 5)
                                action Function(um85.open_keypad, "save_desc_input", "Save Note")
                                hbox:
                                    spacing 4
                                    text "Note:" substitute False size um85.fs(12) color _mut yalign 0.5
                                    text (um85.esc(um85.state.save_desc_input) + "_") substitute False size um85.fs(13) color _txt
                            textbutton "Save Here" action Function(um85.create_named_save) sensitive (not main_menu) background _pos insensitive_background _btn hover_background _posh padding (12, 5) text_size um85.fs(13) text_color _on_pos text_bold True

                    $ _all_sv = um85.get_saves()
                    $ _stotal = len(_all_sv)
                    $ _sper = um85.state.per_page
                    $ _smax = max(0, (_stotal - 1) // _sper)
                    $ _scur = min(um85.state.save_page, _smax)
                    $ _sslice = _all_sv[_scur * _sper : (_scur + 1) * _sper]

                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 5
                            xfill True
                            if not _sslice:
                                text "No save files found yet." substitute False size um85.fs(15) color _mut
                            else:
                                for _sn, _sextra, _sts in _sslice:
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 5)
                                        hbox:
                                            xfill True
                                            vbox:
                                                xsize 0.54
                                                text (um85.esc(_sn) + ("  [" + _sts + "]" if _sts else "")) substitute False size um85.fs(14) color _txt bold True
                                                text (um85.esc(_sextra) if _sextra else "(no note)") substitute False size um85.fs(12) color _mut
                                            hbox:
                                                xalign 1.0
                                                yalign 0.5
                                                spacing 5
                                                textbutton "Load" action [Hide("um85_menu"), Function(um85.load_save_slot, _sn)] background _acc hover_background _acch padding (10, 5) text_size um85.fs(12) text_color _on_acc
                                                textbutton "Copy" action Function(um85.copy_save_slot, _sn) background _btn hover_background _btnh padding (9, 5) text_size um85.fs(12) text_color _on_btn
                                                textbutton "Del" action Function(um85.delete_save_slot, _sn) background _dng hover_background _dngh padding (9, 5) text_size um85.fs(12) text_color _on_dng

                    hbox:
                        xfill True
                        text ("Saves: " + str(_stotal) + " | Page " + str(_scur + 1) + " / " + str(_smax + 1)) substitute False size um85.fs(13) color _mut yalign 0.5
                        hbox:
                            xalign 1.0
                            spacing 8
                            textbutton "< Prev" action Function(um85.change_page, -1, "saves") sensitive (_scur > 0) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                            textbutton "Next >" action Function(um85.change_page, 1, "saves") sensitive (_scur < _smax) background _btn insensitive_background _card padding (12, 5) text_size um85.fs(13) text_color _on_btn
                else:
                    frame:
                        xfill True
                        background _card
                        padding (10, 8)
                        vbox:
                            spacing 6
                            text ("Portable Profile File: " + um85.esc(um85.profile_path())) substitute False size um85.fs(12) color _mut
                            hbox:
                                spacing 8
                                textbutton "Export JSON Profile" action Function(um85.export_profile_json) background _info hover_background _infoh padding (12, 6) text_size um85.fs(13) text_color _on_info text_bold True
                                textbutton "Import & Apply Profile" action Function(um85.import_profile_json, True) background _pos hover_background _posh padding (12, 6) text_size um85.fs(13) text_color _on_pos
                            hbox:
                                xfill True
                                spacing 6
                                button:
                                    xsize 0.52
                                    background _inp
                                    hover_background _btn
                                    padding (8, 5)
                                    action Function(um85.open_keypad, "preset_name_input", "Preset Name")
                                    hbox:
                                        spacing 4
                                        text "Preset Name:" substitute False size um85.fs(12) color _mut yalign 0.5
                                        text (um85.esc(um85.state.preset_name_input) + "_") substitute False size um85.fs(13) color _txt
                                textbutton "Save Edited/Frozen as Preset" action Function(um85.save_preset_from_current) background _acc hover_background _acch padding (11, 5) text_size um85.fs(12) text_color _on_acc

                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 5
                            xfill True
                            if not um85.presets:
                                text "No presets saved yet. Edit or freeze variables, enter a name above, and tap Save. Export JSON to carry your setup into newer game versions." substitute False size um85.fs(13) color _mut
                            else:
                                for _pname, _plist in list(um85.presets.items()):
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 6)
                                        hbox:
                                            xfill True
                                            text (um85.esc(_pname) + " (" + str(len(_plist)) + " vars)") substitute False size um85.fs(14) color _txt bold True yalign 0.5
                                            hbox:
                                                xalign 1.0
                                                spacing 6
                                                textbutton "Apply" action Function(um85.apply_preset, _pname) background _pos hover_background _posh padding (12, 5) text_size um85.fs(13) text_color _on_pos
                                                textbutton "Delete" action Function(um85.delete_preset, _pname) background _dng hover_background _dngh padding (10, 5) text_size um85.fs(13) text_color _on_dng

            # ==================================================================
            # TAB 8: TOOLS (UI & Speed, Unlocks & Python, Screen Debugger)
            # ==================================================================
            elif um85.state.tab == "tools":
                hbox:
                    xfill True
                    spacing 6
                    textbutton "UI & Speed" action Function(um85.set_tools_sub, "ui") background (_acc if um85.state.tools_sub == "ui" else _card) padding (11, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.tools_sub == "ui" else _on_btn)
                    textbutton "Unlocks & Python" action Function(um85.set_tools_sub, "unlocks") background (_acc if um85.state.tools_sub == "unlocks" else _card) padding (11, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.tools_sub == "unlocks" else _on_btn)
                    textbutton "Screen Debugger" action Function(um85.set_tools_sub, "screens") background (_acc if um85.state.tools_sub == "screens" else _card) padding (11, 5) text_size um85.fs(13) text_color (_on_acc if um85.state.tools_sub == "screens" else _on_btn)

                if um85.state.tools_sub == "ui":
                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 8
                            xfill True

                            frame:
                                xfill True
                                background _card
                                padding (10, 8)
                                vbox:
                                    spacing 6
                                    text "Playback & Speed Boosters:" substitute False size um85.fs(14) color _txt bold True
                                    hbox:
                                        spacing 6
                                        $ _it_on = um85.is_instant_transitions()
                                        textbutton ("Instant Transitions: " + ("ON" if _it_on else "OFF")) action Function(um85.toggle_instant_transitions) background (_pos if _it_on else _btn) padding (11, 6) text_size um85.fs(12) text_color (_on_pos if _it_on else _on_btn)
                                        textbutton "Auto: Fast (1s)" action Function(um85.set_afm_time, 1.0) background _btn hover_background _btnh padding (10, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton "Auto: Med (5s)" action Function(um85.set_afm_time, 5.0) background _btn hover_background _btnh padding (10, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton "Auto: Slow (12s)" action Function(um85.set_afm_time, 12.0) background _btn hover_background _btnh padding (10, 6) text_size um85.fs(12) text_color _on_btn
                                    hbox:
                                        spacing 6
                                        textbutton "Instant Text" action Function(um85.set_text_cps, 0) background _btn hover_background _btnh padding (11, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton "Fast Text (80)" action Function(um85.set_text_cps, 80) background _btn hover_background _btnh padding (11, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton "Normal (40)" action Function(um85.set_text_cps, 40) background _btn hover_background _btnh padding (11, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton "Auto After Click" action Function(um85.toggle_afm_after_click) background _btn hover_background _btnh padding (11, 6) text_size um85.fs(12) text_color _on_btn

                            frame:
                                xfill True
                                background _card
                                padding (10, 8)
                                vbox:
                                    spacing 6
                                    text "Textbox & Dialogue Customizer:" substitute False size um85.fs(14) color _txt bold True
                                    hbox:
                                        spacing 6
                                        textbutton "Box 100%" action Function(um85.set_textbox_alpha, 1.0) background (_acc if um85.state.textbox_alpha >= 0.95 else _btn) padding (10, 6) text_size um85.fs(12) text_color (_on_acc if um85.state.textbox_alpha >= 0.95 else _on_btn)
                                        textbutton "75%" action Function(um85.set_textbox_alpha, 0.75) background (_acc if 0.70 <= um85.state.textbox_alpha <= 0.80 else _btn) padding (10, 6) text_size um85.fs(12) text_color (_on_acc if 0.70 <= um85.state.textbox_alpha <= 0.80 else _on_btn)
                                        textbutton "50%" action Function(um85.set_textbox_alpha, 0.50) background (_acc if 0.45 <= um85.state.textbox_alpha <= 0.55 else _btn) padding (10, 6) text_size um85.fs(12) text_color (_on_acc if 0.45 <= um85.state.textbox_alpha <= 0.55 else _on_btn)
                                        textbutton "25%" action Function(um85.set_textbox_alpha, 0.25) background (_acc if 0.20 <= um85.state.textbox_alpha <= 0.30 else _btn) padding (10, 6) text_size um85.fs(12) text_color (_on_acc if 0.20 <= um85.state.textbox_alpha <= 0.30 else _on_btn)
                                        textbutton "0% Clear" action Function(um85.set_textbox_alpha, 0.0) background (_acc if um85.state.textbox_alpha < 0.05 else _btn) padding (10, 6) text_size um85.fs(12) text_color (_on_acc if um85.state.textbox_alpha < 0.05 else _on_btn)
                                    hbox:
                                        spacing 6
                                        textbutton "Text -" action Function(um85.adjust_font_scale, -0.10) background _btn padding (10, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton "Text +" action Function(um85.adjust_font_scale, 0.10) background _btn padding (10, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton ("Color: " + um85.current_text_color_name()) action Function(um85.cycle_text_color) background _btn padding (10, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton ("Outline: " + ("ON" if um85.state.text_outline else "OFF")) action Function(um85.toggle_text_outline) background (_acc if um85.state.text_outline else _btn) padding (10, 6) text_size um85.fs(12) text_color (_on_acc if um85.state.text_outline else _on_btn)
                                        textbutton "Reset UI" action Function(um85.reset_ui_customizer) background _dng padding (10, 6) text_size um85.fs(12) text_color _on_dng

                            frame:
                                xfill True
                                background _card
                                padding (10, 8)
                                vbox:
                                    spacing 6
                                    text "Mod Overlay & Touch Quick-Menu:" substitute False size um85.fs(14) color _txt bold True
                                    hbox:
                                        spacing 6
                                        textbutton ("Theme: " + um85.th("name")) action Function(um85.cycle_theme) background _acc hover_background _acch padding (11, 6) text_size um85.fs(12) text_color _on_acc text_bold True
                                        textbutton ("M3 Seed: " + um85.m3_seed_name()) action Function(um85.cycle_m3_seed) background _info hover_background _infoh padding (11, 6) text_size um85.fs(12) text_color _on_info
                                        textbutton "Wallpaper" action Function(um85.sync_wallpaper_theme, True) background _spc hover_background _spch padding (11, 6) text_size um85.fs(12) text_color _on_spc
                                        textbutton ("Glass Tint: " + um85.glass_tint_name()) action Function(um85.cycle_glass_tint) background _info hover_background _infoh padding (10, 6) text_size um85.fs(12) text_color _on_info
                                        textbutton ("Meter HUD: " + ("ON" if um85.state.meter_hud else "OFF")) action ToggleField(um85.state, "meter_hud") background (_pos if um85.state.meter_hud else _btn) padding (10, 6) text_size um85.fs(12) text_color (_on_pos if um85.state.meter_hud else _on_btn)
                                        textbutton ("Meter Max: " + str(int(um85.state.meter_max))) action Function(um85.cycle_meter_max) background _btn hover_background _btnh padding (10, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton ("Auto Upscale: " + ("ON" if um85.state.auto_game_upscale else "OFF")) action Function(um85.toggle_auto_game_upscale) background (_pos if um85.state.auto_game_upscale else _btn) padding (10, 6) text_size um85.fs(12) text_color (_on_pos if um85.state.auto_game_upscale else _on_btn)
                                        textbutton ("Shapes: " + ("Expressive" if um85.is_rounded() else "Classic")) action Function(um85.toggle_rounded_ui) sensitive (um85.state.theme != "m3") background (_acc if um85.is_rounded() else _btn) insensitive_background _acc padding (11, 6) text_size um85.fs(12) text_color (_on_acc if um85.is_rounded() else _on_btn)
                                    hbox:
                                        spacing 6
                                        textbutton ("Auto-Walkthrough: " + ("ON" if um85.state.wt_overlay else "OFF")) action ToggleField(um85.state, "wt_overlay") background (_pos if um85.state.wt_overlay else _btn) padding (11, 6) text_size um85.fs(12) text_color (_on_pos if um85.state.wt_overlay else _on_btn)
                                        textbutton ("Touch Quick-Bar: " + ("ON" if um85.state.quick_bar else "OFF")) action ToggleField(um85.state, "quick_bar") background (_pos if um85.state.quick_bar else _btn) padding (11, 6) text_size um85.fs(12) text_color (_on_pos if um85.state.quick_bar else _on_btn)
                                        textbutton ("Corner: " + um85.corner_name()) action Function(um85.cycle_corner) background _btn padding (11, 6) text_size um85.fs(12) text_color _on_btn
                                        textbutton ("Btn: " + ("Subtle" if um85.state.btn_subtle else "Solid")) action Function(um85.toggle_btn_subtle) background _btn padding (11, 6) text_size um85.fs(12) text_color _on_btn

                elif um85.state.tools_sub == "unlocks":
                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 10
                            xfill True

                            hbox:
                                spacing 8
                                textbutton "Unlock Galleries & Seen" action Function(um85.unlock_galleries_and_seen) background _spc hover_background _spch padding (14, 9) text_size um85.fs(13) text_color _on_spc text_bold True
                                textbutton "Unlock Rollback & Skip" action Function(um85.enable_rollback_skip) background _acc hover_background _acch padding (14, 9) text_size um85.fs(13) text_color _on_acc
                                textbutton ("Dev Mode: " + ("ON" if config.developer else "OFF")) action Function(um85.toggle_developer) background (_pos if config.developer else _btn) padding (14, 9) text_size um85.fs(13) text_color (_on_pos if config.developer else _on_btn)

                            hbox:
                                spacing 8
                                textbutton "Quick Save" action QuickSave() sensitive (not main_menu) background _btn insensitive_background _card hover_background _btnh padding (14, 9) text_size um85.fs(13) text_color _on_btn
                                textbutton "Quick Load" action [Hide("um85_menu"), QuickLoad()] background _btn hover_background _btnh padding (14, 9) text_size um85.fs(13) text_color _on_btn
                                textbutton "Hide Game UI (Photo)" action [Hide("um85_menu"), HideInterface()] background _btn hover_background _btnh padding (14, 9) text_size um85.fs(13) text_color _on_btn

                            frame:
                                xfill True
                                background _card
                                padding (12, 10)
                                vbox:
                                    spacing 8
                                    text "Run Python Command (e.g. money = 9999 or player.energy = 100):" substitute False size um85.fs(13) color _mut
                                    hbox:
                                        xfill True
                                        spacing 8
                                        button:
                                            xsize 0.78
                                            background _inp
                                            hover_background _btn
                                            padding (10, 8)
                                            action Function(um85.open_keypad, "py_input", "Python Command")
                                            text (um85.esc(um85.state.py_input) + "_") substitute False size um85.fs(14) color _txt
                                        textbutton "Run" action Function(um85.run_python_cmd) background _pos hover_background _posh padding (18, 8) text_size um85.fs(14) text_color _on_pos text_bold True

                else:
                    $ _act_scrs = um85.get_active_screens()
                    text "Active Screens (force-hide stuck or glitched overlays without restarting):" substitute False size um85.fs(13) color _mut
                    viewport:
                        xfill True
                        yfill True
                        draggable True
                        mousewheel True
                        vbox:
                            spacing 5
                            xfill True
                            if not _act_scrs:
                                text "No active screens detected." substitute False size um85.fs(14) color _mut
                            else:
                                for _sc in _act_scrs:
                                    frame:
                                        xfill True
                                        background _card
                                        padding (10, 6)
                                        hbox:
                                            xfill True
                                            text (um85.esc(_sc["name"]) + "  [layer: " + _sc["layer"] + ", z:" + str(_sc["zorder"]) + "]") substitute False size um85.fs(13) color (_hi if _sc["protected"] else _txt) yalign 0.5
                                            if _sc["protected"]:
                                                text "Protected" substitute False xalign 1.0 size um85.fs(12) color _mut yalign 0.5
                                            else:
                                                textbutton "Force Hide" action Function(um85.force_hide_screen, _sc["tag"], _sc["layer"]) xalign 1.0 background _dng hover_background _dngh padding (10, 4) text_size um85.fs(12) text_color _on_dng