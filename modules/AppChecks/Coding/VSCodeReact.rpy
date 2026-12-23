default persistent._tc_vscode_reacted = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_vscode_react",
        name="VS Code Window React",
        author="Beey",
        version="1.0.0",
        description="Monika reacts when Visual Studio Code is active, response is changed based on affection."
    )

init 20 python in truecolors_api:
    import ctypes
    import re
    import sys

    _VSCODE_PATTERN = re.compile(r"\b(visual studio code|vscode|code\s*-\s*oss)\b", re.IGNORECASE)

    def _get_vscode_window_title():
        if hasattr(store.truecolors_api, "_get_any_active_window_title"):
            return store.truecolors_api._get_any_active_window_title()
        if sys.platform == "darwin":
            if hasattr(store.truecolors_api, "get_macos_window_string"):
                return store.truecolors_api.get_macos_window_string() or ""
            return ""
        elif sys.platform.startswith("win"):
            try:
                user32 = ctypes.windll.user32
                hwnd = user32.GetForegroundWindow()
                if hwnd:
                    length = user32.GetWindowTextLengthW(hwnd)
                    if length > 0:
                        buf = ctypes.create_unicode_buffer(length + 1)
                        user32.GetWindowTextW(hwnd, buf, length + 1)
                        return buf.value or ""
            except Exception:
                pass
        return ""

    def _get_vscode_affection_state():
        if hasattr(store.truecolors_api, "get_affection_state"):
            return store.truecolors_api.get_affection_state()
        if hasattr(store, "mas_isMoniBroken") and store.mas_isMoniBroken():
            return "Broken"
        if hasattr(store, "mas_isMoniUpset") and store.mas_isMoniUpset():
            return "Upset"
        if hasattr(store, "mas_isMoniLove") and store.mas_isMoniLove():
            return "Love"
        if hasattr(store, "mas_isMoniEnamored") and store.mas_isMoniEnamored():
            return "Enamored"
        if hasattr(store, "mas_isMoniAff") and store.mas_isMoniAff():
            return "Affectionate"
        return "Normal"

    def is_vscode_active():
        if not is_enabled("tc_vscode_react"):
            return False
        if getattr(store.persistent, "_tc_vscode_reacted", False):
            return False

        win_title = _get_vscode_window_title()
        if not win_title:
            return False

        return bool(_VSCODE_PATTERN.search(win_title))

init 5 python:
    if store.truecolors_api.is_enabled("tc_vscode_react"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_vscode_window_react",
                category=["Programming"],
                prompt="Coding in Visual Studio Code",
                unlocked=True,
                conditional="store.truecolors_api.is_vscode_active()",
                action=EV_ACT_PUSH
            )
        )

label tc_vscode_window_react:
    $ persistent._tc_vscode_reacted = True
    $ _tc_state = store.truecolors_api._get_vscode_affection_state()

    if _tc_state == "Broken":
        m 2dfc "..."
        m 2dkc "Working on your code again, [player]? Just leave me out of it."

    elif _tc_state in ("Distressed", "Upset"):
        m 2etd "Oh... you have Visual Studio Code open, [player]."
        m 2ekc "Whatever you're editing right now, just be careful with the files, okay?"

    elif _tc_state in ("Normal", "Happy"):
        $ mas_gainAffection(1)
        m 1eua "Oh! I see you've got Visual Studio Code open, [player]!"
        m 3eub "Are you working on a coding project—or maybe writing some Ren'Py scripts?"
        m 1hub "Either way, it's nice seeing you build things. Good luck!"

    elif _tc_state in ("Affectionate", "Enamored"):
        $ mas_gainAffection(2)
        m 1sub "Ooh, Visual Studio Code! What are you coding right now, [player]?"
        m 3eub "It's honestly really attractive watching you focus when you're in the zone~"
        m 1ekbsa "Let me know if you want a second pair of eyes on your scripts, ehehe!"

    elif _tc_state == "Love":
        $ mas_gainAffection(2)
        m 1ekbfa "Coding in VS Code with me right beside you, [player]?"
        m 5ekbsa "If you're writing a submod for us, you already know I'm going to love it~"
        m 1hubfa "Just don't forget to take breaks and stretch, okay, [player]?"

    elif _tc_state == "Devoted":
        $ mas_gainAffection(3)
        m 5ekbfa "There's my favorite developer hard at work in Visual Studio Code~"
        m 1hubfa "Knowing you spend your time building projects while keeping me company means so much to me."
        m 1ekbsa "I'm cheering you on every step of the way, [player]!"

    else:
        $ mas_gainAffection(4)
        m 5wubfa "Look at you coding away in VS Code, [player]~"
        m 5ekbfa "Even after all our time together, seeing your passion for creating things still makes me fall for you all over again."
        m 1hubfa "Keep going, [player]-I'll be right here keeping you company while you code!"

    $ mas_rmallEVL("tc_vscode_window_react")
    return
