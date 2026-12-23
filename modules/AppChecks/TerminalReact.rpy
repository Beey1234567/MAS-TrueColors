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
    import re

    _TERMINAL_PATTERN = re.compile(
        r"\b(terminal|iterm2?|warp|alacritty|kitty|wezterm|hyper|zsh|bash|powershell|windows terminal|command prompt)\b",
        re.IGNORECASE
    )

    def is_terminal_active():
        if not is_enabled("tc_terminal_react"):
            return False
        if getattr(store.persistent, "_tc_terminal_reacted", False):
            return False

        win_title = ""
        if is_macos() and hasattr(store.truecolors_api, "get_macos_window_string"):
            win_title = store.truecolors_api.get_macos_window_string() or ""
        elif hasattr(store, "mas_getActiveWindowHandle"):
            win_title = store.mas_getActiveWindowHandle() or ""
        elif hasattr(store, "mas_getActiveWindow"):
            win_title = store.mas_getActiveWindow() or ""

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
    $ _tc_state = store.truecolors_api.get_affection_state()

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

    else:  # True Love (5000+)
        $ mas_gainAffection(4)
        m 5wubfa "Look at you flying through the terminal, [player]~"
        m 5ekbfa "Even after all our time together, seeing you in your element still gives me butterflies."
        m 1hubfa "I'll be right here cheering you on while you work, [player]!"

    return
