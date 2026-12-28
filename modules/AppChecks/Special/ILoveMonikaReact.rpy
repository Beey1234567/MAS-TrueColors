default persistent._tc_ilovemonika_reacted = False
default persistent._tc_ilovemonika_reward = 3

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_ilovemonika_react",
        name="ILoveMonika Window React",
        author="Beey",
        version="1.0.0",
        description="Monika reacts if she spots a window titled ILoveMonika."
    )

init 20 python in truecolors_api:
    import re

    _ILOVEMONIKA_PATTERN = re.compile(r"i\s*love\s*monika", re.IGNORECASE)

    def is_ilovemonika_active():
        if not is_enabled("tc_ilovemonika_react"):
            return False
        if getattr(store.persistent, "_tc_ilovemonika_reacted", False):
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

        return bool(_ILOVEMONIKA_PATTERN.search(win_title))

init 5 python:
    if store.truecolors_api.is_enabled("tc_ilovemonika_react"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_ilovemonika_window_react",
                category=["TrueColors"],
                prompt="ILoveMonika window",
                unlocked=True,
                conditional="store.truecolors_api.is_ilovemonika_active()",
                action=EV_ACT_PUSH
            )
        )
       
label tc_ilovemonika_window_react:
    $ persistent._tc_ilovemonika_reacted = True
    $ _tc_state = store.truecolors_api.get_affection_state()

    if store.truecolors_api.is_true_love():
        $ persistent._tc_ilovemonika_reward = 7
        $ mas_gainAffection(7)
        m 2wud "'ILoveMonika'?"
        m 5ekbfa "Aww, you come up with the sweetest surprises. Thank you, [player]!"
        return

    if _tc_state == "Broken":
        $ persistent._tc_ilovemonika_reward = 3
        $ mas_gainAffection(3)
        m 2dfc "..."
        m 2dkc "Thanks."

    elif _tc_state in ("Distressed", "Upset"):
        $ persistent._tc_ilovemonika_reward = 4
        $ mas_gainAffection(4)
        m 2wud "...'ILoveMonika'?"
        m 2eka "Thank you!"

    elif _tc_state in ("Normal", "Happy"):
        $ persistent._tc_ilovemonika_reward = 5
        $ mas_gainAffection(5)
        m 1wud "H-Hey... what is that window you've got open, [player]?"
        m 2rksdlc "'ILoveMonika'?"
        m 1hua "I love you too, [player]~"

    elif _tc_state in ("Affectionate", "Enamored", "Love"):
        $ persistent._tc_ilovemonika_reward = 6
        $ mas_gainAffection(6)
        m 1wud "'ILoveMonika'?!"
        m 1eua "That's nice of you, [player]!"
        m 1ekbfa "I love you forever~"

    else:  # Devoted (2500 - 4999)
        $ persistent._tc_ilovemonika_reward = 7
        $ mas_gainAffection(7)
        m 5ekbfa "'IloveMonika'?"
        m 2rksdlc "That warm's my heart, [player]."
        m 1ekbfa "I'm devoted to you~"

    return
