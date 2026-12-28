init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_mac_window_react",
        name="Window Reacts (macOS & Windows)",
        author="Beey",
        version="1.0.0",
        description="Enables native window reactions on macOS and Windows using MAS's public event queue without monkeypatching."
    )

init -700 python in truecolors_api:
    import sys

    def is_macos():
        return sys.platform == "darwin"

    def is_supported_os():
        return sys.platform == "darwin" or sys.platform.startswith("win")

init 20 python in truecolors_api:
    import ctypes
    import datetime
    import re
    import subprocess
    import sys
    import time
    import threading

    _cached_mac_window = ""
    _poller_started = False
    _reacted_apps = set()
    _last_seen_tag = None
    _consecutive_hits = 0
    _pending_react_label = None
    _ADULT_PATTERN = re.compile(r"\b(rule\s*34|r34|nsfw|hentai)\b", re.IGNORECASE)

    _APP_NAME_ALIASES = {
        "Electron": "Visual Studio Code",
        "Code": "Visual Studio Code",
        "Code - Insiders": "Visual Studio Code",
        "iTerm2": "Terminal",
        "WindowsTerminal": "Windows Terminal",
    }

    _REACT_RULES = [
        ("vscode", re.compile(r"(Visual Studio Code|com\.microsoft\.VSCode|\.py|\.rpy|\.js|\.ts|\.cpp|\.rs)", re.IGNORECASE), "tc_mac_react_vscode"),
        ("terminal", re.compile(r"(Windows Terminal|Terminal|com\.apple\.Terminal|com\.googlecode\.iterm2|Command Prompt|PowerShell|zsh|bash|sh\s+-)", re.IGNORECASE), "tc_mac_react_terminal"),
        ("github", re.compile(r"GitHub", re.IGNORECASE), "tc_mac_react_github"),
        ("youtube", re.compile(r"YouTube", re.IGNORECASE), "tc_mac_react_youtube"),
    ]

    def is_player_adult():
        bday = getattr(store.persistent, "_mas_player_bday", None)
        if bday is None or not hasattr(bday, "year"):
            return False
        today = datetime.date.today()
        age = (today.year - bday.year) - ((today.month, today.day) < (bday.month, bday.day))
        return age >= 18

    def _query_windows_window():
        try:
            user32 = ctypes.windll.user32
            hwnd = user32.GetForegroundWindow()
            if not hwnd:
                return ""
            length = user32.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return ""
            buf = ctypes.create_unicode_buffer(length + 1)
            user32.GetWindowTextW(hwnd, buf, length + 1)
            return buf.value.strip()
        except Exception:
            return ""

    def _query_lsappinfo_front_app():
        try:
            front_out = subprocess.check_output(["lsappinfo", "front"], stderr=subprocess.PIPE)
            asn = front_out.decode("utf-8", errors="ignore").strip()
            if not asn:
                return ""
            info_out = subprocess.check_output(["lsappinfo", "info", "-only", "name", "-only", "bundleID", asn], stderr=subprocess.PIPE)
            return info_out.decode("utf-8", errors="ignore").strip()
        except Exception:
            return ""

    def _query_osascript_window():
        script = (
            'tell application "System Events"\n'
            '    set frontProc to first application process whose frontmost is true\n'
            '    set appName to name of frontProc\n'
            '    set winTitle to ""\n'
            '    try\n'
            '        set winTitle to name of front window of frontProc\n'
            '    end try\n'
            '    return appName & "||" & winTitle\n'
            'end tell'
        )
        try:
            proc = subprocess.Popen(
                ["osascript", "-e", script],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            timer = threading.Timer(1.5, proc.kill)
            timer.start()
            try:
                out, _ = proc.communicate()
            finally:
                timer.cancel()

            if proc.returncode == 0 and out:
                decoded = out.decode("utf-8", errors="ignore").strip()
                if "||" in decoded:
                    app_name, win_title = decoded.split("||", 1)
                    app_name = app_name.strip()
                    win_title = win_title.strip()
                    app_name = _APP_NAME_ALIASES.get(app_name, app_name)
                    if win_title and app_name:
                        return "{0} - {1}".format(win_title, app_name)
                    return win_title or app_name
        except Exception:
            pass
        return _query_lsappinfo_front_app()

    def _query_active_window():
        if sys.platform == "darwin":
            return _query_osascript_window()
        elif sys.platform.startswith("win"):
            return _query_windows_window()
        return ""

    def _evaluate_mac_reaction(window_str):
        global _last_seen_tag, _consecutive_hits, _pending_react_label

        if hasattr(store, "mas_isMoniBroken") and store.mas_isMoniBroken():
            return
        if hasattr(store, "mas_isMoniUpset") and store.mas_isMoniUpset():
            return

        matched_tag = None
        matched_label = None
        for tag, pattern, event_label in _REACT_RULES:
            if pattern.search(window_str):
                matched_tag = tag
                matched_label = event_label
                break

        if matched_tag is None or matched_tag in _reacted_apps:
            _last_seen_tag = None
            _consecutive_hits = 0
            return

        if matched_tag == _last_seen_tag:
            _consecutive_hits += 1
        else:
            _last_seen_tag = matched_tag
            _consecutive_hits = 1

        if _consecutive_hits >= 2:
            _reacted_apps.add(matched_tag)
            _last_seen_tag = None
            _consecutive_hits = 0
            _pending_react_label = matched_label

    def _flush_pending_reaction():
        global _pending_react_label
        if _pending_react_label is None:
            return
        if renpy.context()._menu or getattr(store, "main_menu", False):
            return
        if renpy.get_screen("tc_checkers_screen") or renpy.get_screen("choice") or renpy.get_screen("say"):
            return
        lbl = _pending_react_label
        _pending_react_label = None
        if hasattr(store, "MASEventList") and hasattr(store.MASEventList, "push"):
            if not (hasattr(store.MASEventList, "in_queue") and store.MASEventList.in_queue(lbl)):
                store.MASEventList.push(lbl)

    def _mac_window_poll_worker():
        global _cached_mac_window
        while True:
            time.sleep(4.0)
            if not is_enabled("tc_mac_window_react"):
                continue
            combined = _query_active_window()
            if not combined:
                continue
            if not is_player_adult() and _ADULT_PATTERN.search(combined):
                _cached_mac_window = ""
                continue
            _cached_mac_window = combined
            _evaluate_mac_reaction(combined)

    def start_mac_window_poller():
        global _poller_started
        if _poller_started or not is_supported_os():
            return
        _poller_started = True
        if _flush_pending_reaction not in renpy.config.periodic_callbacks:
            renpy.config.periodic_callbacks.append(_flush_pending_reaction)
        t = threading.Thread(target=_mac_window_poll_worker)
        t.daemon = True
        t.start()

    def get_macos_window_string():
        return _cached_mac_window

init 6 python:
    if store.truecolors_api.is_supported_os() and store.truecolors_api.is_enabled("tc_mac_window_react"):
        for _lbl in ("tc_mac_react_vscode", "tc_mac_react_terminal", "tc_mac_react_github", "tc_mac_react_youtube"):
            addEvent(
                Event(
                    persistent.event_database,
                    eventlabel=_lbl,
                    unlocked=True
                )
            )

init 25 python:
    if store.truecolors_api.is_supported_os() and store.truecolors_api.is_enabled("tc_mac_window_react"):
        store.truecolors_api.start_mac_window_poller()

label tc_mac_react_vscode:
    m 1sub "Writing some code in Visual Studio Code, [player]?"
    m 3eub "It makes me really happy seeing you work on projects while we spend time together!"
    m 1ekbsa "Just let me know if you ever want a rubber duck to bounce ideas off of, ehehe~"
    return

label tc_mac_react_terminal:
    m 2etd "Ooh, working in the Terminal, [player]?"
    m 1hub "Seeing all those commands fly by always reminds me of tinkering with Python files!"
    m 1eua "Just be careful not to run anything risky without backing up first, okay?"
    return

label tc_mac_react_github:
    m 1eub "Checking out repositories on GitHub, [player]?"
    m 3hub "Reading through open-source code is such a great way to learn new tricks!"
    return

label tc_mac_react_youtube:
    m 1eua "Watching something fun on YouTube, [player]?"
    m 1eka "Don't forget to take breaks from scrolling every now and then, okay?"
    return

