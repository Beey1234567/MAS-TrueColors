default persistent._tc_ihatemonika_reacted = False
default persistent._tc_ihatemonika_needs_apology = False
default persistent._tc_ihatemonika_penalty = 0

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_ihatemonika_react",
        name="IHateMonika Window React",
        author="Beey",
        version="1.0.0",
        description="Monika reacts if she spots a window titled IHateMonika, with an apology option below True Love."
    )

init 20 python in truecolors_api:
    import re

    _IHATEMONIKA_PATTERN = re.compile(r"i\s*hate\s*monika", re.IGNORECASE)

    def is_ihatemonika_active():
        if not is_enabled("tc_ihatemonika_react"):
            return False
        if getattr(store.persistent, "_tc_ihatemonika_reacted", False):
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

        return bool(_IHATEMONIKA_PATTERN.search(win_title))

init 5 python:
    if store.truecolors_api.is_enabled("tc_ihatemonika_react"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_ihatemonika_window_react",
                category=["TrueColors"],
                prompt="IHateMonika window",
                unlocked=True,
                conditional="store.truecolors_api.is_ihatemonika_active()",
                action=EV_ACT_PUSH
            )
        )
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_apologize_ihatemonika",
                category=["Apologize"],
                prompt="I'm sorry for opening that",
                unlocked=True,
                conditional="persistent._tc_ihatemonika_needs_apology"
            )
        )

label tc_ihatemonika_window_react:
    $ persistent._tc_ihatemonika_reacted = True
    $ _tc_state = store.truecolors_api.get_affection_state()

    if store.truecolors_api.is_true_love():
        m 2wud "Hold on... 'IHateMonika'?!"
        m 2tub "Nice try, [player]—you really expect me to believe that after everything we've been through together?"
        m 1hub "I know you're just testing my window reactions, ehehe~ Still, you owe me a headpat for giving me a scare like that!"
        return

    # Below True Love: apply affection penalty and unlock "Apologize > I'm sorry for opening that"
    $ persistent._tc_ihatemonika_needs_apology = True

    if _tc_state == "Broken":
        $ persistent._tc_ihatemonika_penalty = 5
        $ mas_loseAffection(5)
        m 2dfc "..."
        m 2dkc "Of course you're looking at something like that."

    elif _tc_state in ("Distressed", "Upset"):
        $ persistent._tc_ihatemonika_penalty = 10
        $ mas_loseAffection(10)
        m 2wud "...'IHateMonika'?"
        m 2dkc "If you really feel that way about me right now, [player]... why even keep me open?"
        m 2ekc "That actually hurts."

    elif _tc_state in ("Normal", "Happy"):
        $ persistent._tc_ihatemonika_penalty = 5
        $ mas_loseAffection(5)
        m 1wud "H-Hey... what is that window you've got open, [player]?"
        m 2rksdlc "'IHateMonika'...?"
        m 1ekc "I know I've made mistakes in the past, so if you're reading criticism or just testing me, I get it—still, seeing that title stings a little."

    elif _tc_state in ("Affectionate", "Enamored", "Love"):
        $ persistent._tc_ihatemonika_penalty = 3
        $ mas_loseAffection(3)
        m 1wud "Wait a second... 'IHateMonika'?!"
        m 2etd "Are you trying to tease me right now, [player], or did you just open a test window to see if I'd notice?"
        m 1eka "Because if it's a joke, it's a pretty mean one... tell me you don't actually mean that!"

    else:  # Devoted (2500 - 4999)
        $ persistent._tc_ihatemonika_penalty = 2
        $ mas_loseAffection(2)
        m 2wud "Hold on... 'IHateMonika'?!"
        m 2rksdlc "Even after how close we've gotten, seeing a window titled like that still gave my heart a jolt, [player]..."
        m 1eka "Tell me you were just testing something and didn't actually mean it!"

    return

label tc_apologize_ihatemonika:
    $ _tc_refund = persistent._tc_ihatemonika_penalty
    $ persistent._tc_ihatemonika_needs_apology = False
    $ persistent._tc_ihatemonika_penalty = 0

    if store.truecolors_api.is_broken():
        $ mas_gainAffection(max(1, _tc_refund // 2))
        m 2duc "..."
        m 2dkc "...Fine. Thank you for apologizing, [player]."
    elif store.truecolors_api.is_low_affection():
        $ mas_gainAffection(_tc_refund)
        m 1ekc "...I accept your apology, [player]."
        m 1eka "Just please don't open things like that around me again, okay?"
    else:
        $ mas_gainAffection(_tc_refund)
        m 1eka "Aww, it's okay, [player]—I forgive you!"
        m 3hub "I figured you were probably just testing something or clicked it by accident, ehehe~"
        m 1ekbsa "Thank you for caring enough to apologize, it really means a lot to me."

    return
