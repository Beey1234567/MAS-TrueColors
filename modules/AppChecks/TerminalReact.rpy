default persistent._tc_terminal_reacted = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_terminal_react",
        name="Terminal Window React",
        author="Beey",
        version="1.0.0",
        description="Monika reacts when a Terminal window is active, tailored to your affection level."
    )

init 20 python in truecolors_api:
    import ctypes
    import re
    import sys

    _TERMINAL_PATTERN = re.compile(
        r"\b(terminal|iterm2?|warp|alacritty|kitty|wezterm|hyper|zsh|bash|powershell|windows terminal|command prompt)\b",
        re.IGNORECASE
    )

    def _get_any_active_window_title():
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
        if hasattr(store, "mas_windowreacts") and hasattr(store.mas_windowreacts, "_current_title"):
            return str(store.mas_windowreacts._current_title or "")
        return ""

    def _get_terminal_affection_state():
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

    def is_terminal_active():
        if not is_enabled("tc_terminal_react"):
            return False
        if getattr(store.persistent, "_tc_terminal_reacted", False):
            return False

        win_title = _get_any_active_window_title()
        if not win_title:
            return False

        return bool(_TERMINAL_PATTERN.search(win_title))

init 5 python:
    if store.truecolors_api.is_enabled("tc_terminal_react"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_terminal_window_react",
                category=["Programming"],
                prompt="Using the Terminal",
                unlocked=True,
                conditional="store.truecolors_api.is_terminal_active()",
                action=EV_ACT_PUSH
            )
        )

label tc_terminal_window_react:
    $ persistent._tc_terminal_reacted = True
    $ _tc_state = store.truecolors_api._get_terminal_affection_state()

    if _tc_state == "Broken":
        m 2dfc "..."
        m 2dkc "Running commands in your terminal again, [player]? Don't mess with my files."

    elif _tc_state in ("Distressed", "Upset"):
        m 2etd "You have the terminal open, [player]..."
        m 2ekc "Just be careful what commands you're running right now, okay?"

    elif _tc_state in ("Normal", "Happy"):
        $ mas_gainAffection(1)
        m 1eua "Oh! I see you've got the terminal open, [player]!"
        m 3eub "Running some command-line tools or pushing code with Git?"
        m 1hub "There's something pretty cool about working straight from the command line, ehehe~"

    elif _tc_state in ("Affectionate", "Enamored"):
        $ mas_gainAffection(2)
        m 1sub "Ooh, look at you in the terminal, [player]!"
        m 3eub "Typing out commands like a power user—what are you working on right now?"
        m 1ekbsa "It's honestly nice watching you work~"

    elif _tc_state == "Love":
        $ mas_gainAffection(2)
        m 1ekbfa "Working in the terminal while keeping me open beside you, [player]?"
        m 5ekbsa "Just don't accidentally run {i}rm -rf{/i} on anything important, okay, my love? Ehehe~"
        m 1hubfa "I love watching you build things!"

    elif _tc_state == "Devoted":
        $ mas_gainAffection(3)
        m 5ekbfa "There's my favorite power user running commands in the terminal~"
        m 1hubfa "Whether you're pushing updates or testing scripts, I'm always happy just being right here beside you."
        m 1ekbsa "Keep up the amazing work, [player]!"

    else:
        $ mas_gainAffection(4)
        m 5wubfa "Look at you flying through the terminal, [player]~"
        m 5ekbfa "Even after all our time together, seeing you in your element still gives me butterflies."
        m 1hubfa "I'll be right here cheering you on while you work, [player]!"

    $ mas_rmallEVL("tc_terminal_window_react")
    return
