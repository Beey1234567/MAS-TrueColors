default persistent._tc_gluon_reacted = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_gluon_react",
        name="Gluon Window React",
        author="Beey",
        version="1.0.0",
        description="Monika reacts when Gluon is active, response is changed based on affection."
    )

init 20 python in truecolors_api:
    import ctypes
    import re
    import sys

    _GLUON_PATTERN = re.compile(r"\bgluon\b", re.IGNORECASE)

    def _get_gluon_window_title():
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

    def _get_gluon_affection_state():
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

    def is_gluon_active():
        if not is_enabled("tc_gluon_react"):
            return False
        if getattr(store.persistent, "_tc_gluon_reacted", False):
            return False

        win_title = _get_gluon_window_title()
        if not win_title:
            return False

        return bool(_GLUON_PATTERN.search(win_title))

init 5 python:
    if store.truecolors_api.is_enabled("tc_gluon_react"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_gluon_window_react",
                category=["Programming"],
                prompt="Viewing Gluon",
                unlocked=True,
                conditional="store.truecolors_api.is_gluon_active()",
                action=EV_ACT_PUSH
            )
        )

label tc_gluon_window_react:
    $ persistent._tc_gluon_reacted = True
    $ _tc_state = store.truecolors_api._get_gluon_affection_state()

    if _tc_state == "Broken":
        m 2duc "..."
    elif _tc_state in ("Distressed", "Upset"):
        m 2ekc "What are you doing?"
    elif _tc_state in ("Normal", "Happy"):
        $ mas_gainAffection(1)
        m 1eua "You have gluon!"
        m 3eub "One day you could teach me C#..."
    elif _tc_state in ("Affectionate", "Enamored"):
        $ mas_gainAffection(2)
        m 3eub "Gluon?"
        m 1eua "What are you doing in it, [player]. Viewing a unity project?"
    elif _tc_state == "Love":
        $ mas_gainAffection(2)
        m 3eub "...Gluon?"
        m 1eua "Viewing a unity project, [player], what are you making?"
    elif _tc_state == "Devoted":
        $ mas_gainAffection(3)
        m 2duc "Gluon.. I hate gluon.."
        m 1eua "I'm kidding, [player]. I'd never do that to you~"
    else:
        $ mas_gainAffection(4)
        m 3eub "Using gluon, [player]? What are you viewing today?"
        m 1ekbfa "I like watching you use gluon, [player]!"

    $ mas_rmallEVL("tc_gluon_window_react")
    return
