init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_mac_window_react",
        name="macOS Window Reacts",
        author="Beey",
        version="1.0.0",
        description="Enables window title reactions on macOS using a non-blocking background check."
    )

init 20 python in truecolors_api:
    import datetime
    import re
    import subprocess
    import sys
    import time
    import threading

    _cached_mac_window = ""
    _poller_started = False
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
                    if win_title and app_name:
                        return "{0} - {1}".format(win_title, app_name)
                    return win_title or app_name
        except Exception:
            pass
        return ""

    def _mac_window_poll_worker():
        global _cached_mac_window
        while True:
            time.sleep(10.0)
            if not is_enabled("tc_mac_window_react"):
                continue
            combined = _query_osascript_window()
            if not combined:
                continue
            if not is_player_adult() and _ADULT_PATTERN.search(combined):
                _cached_mac_window = ""
                continue
            _cached_mac_window = combined

    def start_mac_window_poller():
        global _poller_started
        if _poller_started or not is_macos():
            return
        _poller_started = True
        t = threading.Thread(target=_mac_window_poll_worker, daemon=True)
        t.start()

    def get_macos_window_string():
        return _cached_mac_window

init 999 python:
    if store.truecolors_api.is_macos() and store.truecolors_api.is_enabled("tc_mac_window_react"):
        store.truecolors_api.start_mac_window_poller()
        if hasattr(store, "mas_windowreacts"):
            store.mas_windowreacts._get_active_window_title = store.truecolors_api.get_macos_window_string
