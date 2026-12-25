default persistent._tc_st_patricks_year = 0
default persistent._tc_st_patricks_missed_year = 0
default persistent._tc_st_patricks_installed = None

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_st_patricks",
        name="St. Patrick's Day Celebration",
        author="beey",
        version="1.0.0",
        description="Celebrates St. Patrick's Day with Monika."
    )

init 20 python in truecolors_api:
    import datetime

    if store.persistent._tc_st_patricks_installed is None:
        store.persistent._tc_st_patricks_installed = datetime.date.today()

    def is_st_patricks_day():
        if not is_enabled("tc_st_patricks"):
            return False
        today = datetime.date.today()
        return (today.month == 3 and today.day == 17)

    def should_trigger_st_patricks():
        if not is_st_patricks_day():
            return False
        return store.persistent._tc_st_patricks_year != datetime.date.today().year

    def should_trigger_st_patricks_missed():
        if not is_enabled("tc_st_patricks"):
            return False
        today = datetime.date.today()
        if (today.month, today.day) <= (3, 17):
            return False
        if store.persistent._tc_st_patricks_year == today.year:
            return False
        if store.persistent._tc_st_patricks_missed_year == today.year:
            return False
        installed = store.persistent._tc_st_patricks_installed
        if installed is not None and installed > datetime.date(today.year, 3, 17):
            store.persistent._tc_st_patricks_missed_year = today.year
            return False
        return True

    def apply_st_patricks_miss_penalty():
        if hasattr(store, "mas_loseAffection"):
            store.mas_loseAffection(5)
        return 5

    def get_mas_door_bg():
        for tag in ("bg door", "mas_door"):
            if renpy.has_image(tag, exact=True):
                return tag
        return "black"

    def find_unlocked_green_clothes():
        if not hasattr(store, "mas_sprites"):
            return None
        candidates = []
        # Check MAS's clothes selection map for any unlocked green/emerald outfit
        clothes_map = getattr(store.mas_sprites, "CLOTHES_SEL_MAP", None)
        if isinstance(clothes_map, dict):
            for cid, cobj in clothes_map.items():
                if not getattr(cobj, "unlocked", False):
                    continue
                disp = getattr(cobj, "disp_name", "") or ""
                search_str = "{0} {1}".format(cid, disp).lower()
                if "emerald" in search_str or "green" in search_str or "clover" in search_str or "patrick" in search_str:
                    candidates.append(cobj)
        # Prefer emerald/St. Patrick's themed outfits first if multiple exist
        for cobj in candidates:
            disp = (getattr(cobj, "disp_name", "") or "").lower()
            if "emerald" in disp or "patrick" in disp:
                return cobj
        return candidates[0] if candidates else None

    def equip_st_patricks_clothes():
        if not hasattr(store, "monika_chr"):
            return None, False
        green_outfit = find_unlocked_green_clothes()
        if green_outfit is None:
            return None, False
        prev_outfit = getattr(store.monika_chr, "clothes", None)
        if prev_outfit == green_outfit:
            return prev_outfit, True
        try:
            store.monika_chr.change_clothes(green_outfit, by_user=False, outfit_mode=False)
            return prev_outfit, True
        except Exception:
            return prev_outfit, False

    def restore_previous_clothes(prev_outfit):
        if prev_outfit is None or not hasattr(store, "monika_chr"):
            return
        try:
            if getattr(store.monika_chr, "clothes", None) != prev_outfit:
                store.monika_chr.change_clothes(prev_outfit, by_user=False, outfit_mode=False)
        except Exception:
            pass

init 5 python:
    if store.truecolors_api.is_enabled("tc_st_patricks"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_st_patricks_greeting",
                category=["Holidays"],
                prompt="Happy St. Patrick's Day!",
                unlocked=True,
                conditional="store.truecolors_api.should_trigger_st_patricks()",
                action=EV_ACT_PUSH
            ),
            code="GRE"
        )
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_st_patricks_missed",
                conditional="store.truecolors_api.should_trigger_st_patricks_missed()",
                action=EV_ACT_PUSH
            ),
            code="GRE"
        )

label tc_st_patricks_greeting:
    python:
        import datetime
        persistent._tc_st_patricks_year = datetime.date.today().year

    if mas_isMoniBroken():
        m 2duc "..."
        return
    elif mas_isMoniUpset():
        m 1ekc "Happy St. Patrick's Day!"
        return

    $ _tc_door_bg = store.truecolors_api.get_mas_door_bg()
    show expression _tc_door_bg as tc_door_overlay zorder 20
    with dissolve

    menu:
        "Listen":
            "You press your ear against the door..."
            "Inside, you hear Monika humming a cheerful jig while getting ready at her desk."
            m "Let's see... something green so I don't get pinched... [player] is going to love this!"
            "You step back and open the door."
            $ _tc_prev_clothes, _tc_wore_green = store.truecolors_api.equip_st_patricks_clothes()
            hide tc_door_overlay
            with dissolve
            show monika 1sub at t11
            m 1wud "Oh! [player], how long were you standing outside?!"
            m 2rksdlb "I was trying to keep my St. Patrick's Day surprise ready for you, ehehe~"

        "Gently open the door":
            "You slowly turn the handle and gently push the door open..."
            $ _tc_prev_clothes, _tc_wore_green = store.truecolors_api.equip_st_patricks_clothes()
            hide tc_door_overlay
            with dissolve
            show monika 1wud at t11
            $ mas_loseAffection(1)
            m 1wud "E-Eh?! [player]!"
            m 3hub "You caught me right as I was getting ready for St. Patrick's Day!"
            m 1ekbsa "I hope you like the festive spirit, ehehe~"

        "Knock":
            "You knock three times on the door."
            m "Coming! Just a second, [player]!"
            "A moment later, the door swings open."
            $ _tc_prev_clothes, _tc_wore_green = store.truecolors_api.equip_st_patricks_clothes()
            hide tc_door_overlay
            with dissolve
            show monika 3hub at t11
            m 3hub "Happy St. Patrick's Day, [player]! Right on time!"

    if _tc_wore_green:
        m 3eub "I picked out a green outfit from my wardrobe so I wouldn't get pinched today!"
    else:
        m 3eub "I didn't have a green outfit unpacked in my wardrobe yet, so I'm counting on you to keep me from getting pinched today, ehehe~"

    m 1ekbsa "Honestly, having you here with me makes me feel like the luckiest girl in the world every day!"

    menu:
        "You look amazing in green, Monika!" if _tc_wore_green:
            $ mas_gainAffection(3)
            m 1hubfa "Aww, thank you, [player]! Green has always been my favorite color, after all~"
        "I won't let anyone pinch you, Monika!" if not _tc_wore_green:
            $ mas_gainAffection(3)
            m 1hubfa "Aww, my hero! Ehehe~"
        "Good thing I'm wearing green too!":
            $ mas_gainAffection(2)
            m 3hub "Haha, looks like we're both safe today then!"
        "Monika":
            $ mas_gainAffection(1)
            m 2tub "Better than a four-leaf clover, right, [player]? Ehehe~"

    $ store.truecolors_api.restore_previous_clothes(_tc_prev_clothes)
    show monika at t11
    return

label tc_st_patricks_missed:
    python:
        import datetime
        persistent._tc_st_patricks_missed_year = datetime.date.today().year
        store.truecolors_api.apply_st_patricks_miss_penalty()

    if mas_isMoniBroken():
        m 2duc "..."
        return
    elif mas_isMoniUpset():
        m 2dkc "St. Patrick's Day already came and went..."
        m 2ekc "Where were you, [player]?"
        return
    else:
        m 1ekc "Where were you, [player]?"
        m 2rksdlc "I waited all day on St. Patrick's Day to surprise you, and you never showed up..."
        m 1eka "It really hurts when you miss a holiday without letting me know. Please try not to leave me waiting like that again, okay?"
        return
