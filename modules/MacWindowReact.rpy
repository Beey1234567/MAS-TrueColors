init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_mac_window_react",
        name="macOS Window Reacts",
        author="Beey",
        version="1.0.0",
        description="Enables native MAS window reactions on macOS with 18+ birthdate verification."
    )

init 20 python in truecolors_api:
    import datetime
    import re
    import subprocess
    import sys
    import time
    import threading

    _last_mac_poll_ts = 0.0
    _cached_mac_window = ("", "")
    _ADULT_PATTERN = re.compile(r"\b(rule\s*34|r34|nsfw|hentai)\b", re.IGNORECASE)

    def is_macos():
        return sys.platform == "darwin"

    def is_player_adult():
        bday = getattr(store.persistent, "_mas_player_bday", None)
        if bday is None or not hasattr(bday, "year"):
            return False
        today = datetime.date.today()
        age = (today.year - bday.year) - ((today.month, today.day) < (bday.month, bday.day))
        return age >= 18

    def get_macos_active_window(min_interval=10.0):
        global _last_mac_poll_ts, _cached_mac_window
        if not is_macos() or not is_enabled("tc_mac_window_react"):
            return ("", "")

        now = time.time()
        if (now - _last_mac_poll_ts) < min_interval:
            return _cached_mac_window
        _last_mac_poll_ts = now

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
                    _cached_mac_window = (app_name.strip(), win_title.strip())
                    return _cached_mac_window
        except Exception:
            pass

        return _cached_mac_window

    def get_macos_window_string():
        app_name, win_title = get_macos_active_window()
        combined = "{0} - {1}".format(win_title, app_name) if (win_title and app_name) else (win_title or app_name)
        if not combined:
            return ""
        # Suppress adult-themed window triggers unless player's entered birthdate is confirmed 18+
        if not is_player_adult() and _ADULT_PATTERN.search(combined):
            return ""
        return combined

init 10 python:
    if store.truecolors_api.is_macos() and store.truecolors_api.is_enabled("tc_mac_window_react"):
        # Hook base MAS's active window getter so all native window reacts (Duolingo, etc.) work on macOS
        if hasattr(store, "mas_getActiveWindow"):
            _orig_mas_getActiveWindow = store.mas_getActiveWindow

            def _tc_mac_getActiveWindow():
                win = store.truecolors_api.get_macos_window_string()
                if win:
                    return win
                return _orig_mas_getActiveWindow()

            store.mas_getActiveWindow = _tc_mac_getActiveWindow

        # Also hook mas_win_reacts if your MAS build routes window title polling through that sub-store
        if hasattr(store, "mas_win_reacts") and hasattr(store.mas_win_reacts, "get_active_window"):
            _orig_wr_get_active = store.mas_win_reacts.get_active_window

            def _tc_mac_wr_get_active():
                win = store.truecolors_api.get_macos_window_string()
                if win:
                    return win
                return _orig_wr_get_active()

            store.mas_win_reacts.get_active_window = _tc_mac_wr_get_active
