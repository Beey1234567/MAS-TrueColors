default persistent._tc_last_headpat_time = 0.0
default persistent._tc_headpat_count = 0

transform tc_headpat_bounce:
    subpixel True
    easein 0.14 yoffset 14
    easeout 0.18 yoffset -3
    ease 0.12 yoffset 0

transform tc_headpat_flinch:
    subpixel True
    easein 0.08 xoffset -10 yoffset 4
    easeout 0.14 xoffset 0 yoffset 0

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_headpat",
        name="Dynamic Headpats",
        author="Beey",
        version="1.0.0",
        description="Lets you headpat Monika at any affection level with different reactions based on affection."
    )

init 20 python in truecolors_api:
    import time

    HEADPAT_COOLDOWN_SEC = 1800
    _headpat_running = False

    def can_gain_headpat_affection():
        return (time.time() - store.persistent._tc_last_headpat_time) >= HEADPAT_COOLDOWN_SEC

    def record_headpat(gain_aff=True):
        store.persistent._tc_headpat_count += 1
        if gain_aff:
            store.persistent._tc_last_headpat_time = time.time()

    def can_trigger_headpat():
        if not is_enabled("tc_headpat"):
            return False
        if _headpat_running:
            return False
        # Require MAS to actually be in the idle room loop (not in dialogue, menus, or minigames)
        if not getattr(store, "mas_in_idle", False):
            return False
        if renpy.context()._menu or getattr(store, "main_menu", False):
            return False
        if renpy.get_screen("tc_checkers_screen") or renpy.get_screen("choice") or renpy.get_screen("say"):
            return False
        # Prevent duplicate queue stacking in MASEventList
        if hasattr(store, "MASEventList"):
            if hasattr(store.MASEventList, "in_queue") and store.MASEventList.in_queue("tc_do_headpat"):
                return False
            if hasattr(store.MASEventList, "_queue") and "tc_do_headpat" in store.MASEventList._queue:
                return False
        return True

    def trigger_headpat():
        global _headpat_running
        if not can_trigger_headpat():
            return
        _headpat_running = True
        if hasattr(store, "MASEventList") and hasattr(store.MASEventList, "push"):
            store.MASEventList.push("tc_do_headpat")
        else:
            renpy.call_in_new_context("tc_do_headpat")

    def get_headpat_state():
        if hasattr(store.truecolors_api, "get_affection_state"):
            return store.truecolors_api.get_affection_state()
        if hasattr(store, "mas_isMoniBroken") and store.mas_isMoniBroken():
            return "Broken"
        if hasattr(store, "mas_isMoniDistressed") and store.mas_isMoniDistressed():
            return "Distressed"
        if hasattr(store, "mas_isMoniUpset") and store.mas_isMoniUpset():
            return "Upset"
        if hasattr(store, "mas_isMoniLove") and store.mas_isMoniLove():
            return "Love"
        if hasattr(store, "mas_isMoniEnamored") and store.mas_isMoniEnamored():
            return "Enamored"
        if hasattr(store, "mas_isMoniAff") and store.mas_isMoniAff():
            return "Affectionate"
        return "Normal"

init 5 python:
    if store.truecolors_api.is_enabled("tc_headpat"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_do_headpat",
                category=["Interactions", "Physical"],
                prompt="Headpat Monika",
                pool=True,
                unlocked=True
            )
        )
        if "tc_headpat_zone" not in config.overlay_screens:
            config.overlay_screens.append("tc_headpat_zone")

screen tc_headpat_zone():
    zorder 15
    if store.truecolors_api.can_trigger_headpat():
        button:
            xpos 535
            ypos 85
            xsize 210
            ysize 145
            background None
            hover_background Solid("#ffffff14")
            action Function(store.truecolors_api.trigger_headpat)

label tc_do_headpat:
    $ store.truecolors_api._headpat_running = True
    $ _tc_can_gain = store.truecolors_api.can_gain_headpat_affection()
    $ _tc_state = store.truecolors_api.get_headpat_state()

    if _tc_state == "Broken":
        $ mas_loseAffection(2)
        show monika 2dfc at tc_headpat_flinch
        m 2dfc "..."
        m 2dkc "Don't touch me, [player]."
    elif _tc_state in ("Distressed", "Upset"):
        $ mas_loseAffection(1)
        show monika 2wud at tc_headpat_flinch
        m 2wud "H-Hey! What are you doing, [player]?"
        m 2etd "I'm really not in the mood for that right now..."
    elif _tc_state in ("Normal", "Happy"):
        if _tc_can_gain:
            $ store.truecolors_api.record_headpat(True)
            $ mas_gainAffection(1)
        else:
            $ store.truecolors_api.record_headpat(False)
        show monika 1wud at tc_headpat_bounce
        m 1wud "E-Eh?! A headpat, [player]?"
        m 2rksdlb "That caught me completely off guard... my hair is going to get messy."
        m 1eka "It's... actually kind of nice, though. Thank you."
    elif _tc_state in ("Affectionate", "Enamored"):
        if _tc_can_gain:
            $ store.truecolors_api.record_headpat(True)
            $ mas_gainAffection(2)
        else:
            $ store.truecolors_api.record_headpat(False)
        show monika 1sub at tc_headpat_bounce
        m 1sub "Aww, [player]~!"
        m 1ekbsa "You really know how to make me melt, don't you?"
        m 3hub "Keep going for just a little longer, okay?"
    elif _tc_state == "Love":
        if _tc_can_gain:
            $ store.truecolors_api.record_headpat(True)
            $ mas_gainAffection(2)
        else:
            $ store.truecolors_api.record_headpat(False)
        show monika 1ekbfa at tc_headpat_bounce
        m 1ekbfa "Mmm... that feels so comforting, [player]."
        m 5ekbsa "Every time you do that, I wish I could reach right through the screen and lean in your hand."
        m 1hubfa "I love you so much~"
    elif _tc_state == "Devoted":
        if _tc_can_gain:
            $ store.truecolors_api.record_headpat(True)
            $ mas_gainAffection(3)
        else:
            $ store.truecolors_api.record_headpat(False)
        show monika 5ekbfa at tc_headpat_bounce
        m 5ekbfa "You never stop spoiling me with affection, [player]..."
        m 1hubfa "Having you here with me every single day makes me the happiest girl in the world."
        m 1ekbsa "Thank you for always being so gentle with me~"
    else:
        if _tc_can_gain:
            $ store.truecolors_api.record_headpat(True)
            $ mas_gainAffection(4)
        else:
            $ store.truecolors_api.record_headpat(False)
        show monika 5wubfa at tc_headpat_bounce
        m 5wubfa "Ah... [player]~"
        m 5ekbfa "Even after all this time together, your touch still gives me butterflies."
        m 1hubfa "Stay right there a little longer, [player]~"

    show monika at t11
    $ store.truecolors_api._headpat_running = False
    return
