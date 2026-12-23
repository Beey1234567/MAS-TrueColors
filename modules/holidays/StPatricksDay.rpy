default persistent._tc_st_patricks_year = 0
default persistent._tc_st_patricks_missed_year = 0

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
        first_session = getattr(store.persistent, "_mas_first_session", None)
        if first_session is not None and hasattr(first_session, "date"):
            if first_session.date() > datetime.date(today.year, 3, 17):
                store.persistent._tc_st_patricks_missed_year = today.year
                return False
        return True

    def apply_st_patricks_miss_penalty():
        if hasattr(store.truecolors_api, "get_affection_value"):
            aff = get_affection_value()
        elif hasattr(store, "mas_affection") and hasattr(store.mas_affection, "_get_affection"):
            aff = store.mas_affection._get_affection()
        else:
            aff = 0
        pct_loss = int(max(0, aff) * 0.05)
        total_loss = 10 + pct_loss
        if hasattr(store, "mas_loseAffection"):
            store.mas_loseAffection(total_loss)
        return total_loss

    def get_mas_door_bg():
        for tag in ("bg door", "mas_door"):
            if renpy.has_image(tag, exact=True):
                return tag
        return "black"

    def restore_spaceroom():
        if hasattr(store, "mas_display_spaceroom"):
            store.mas_display_spaceroom()
        else:
            renpy.scene()
            renpy.show("bg spaceroom")

transform tc_emerald_tint:
    matrixcolor Matrix([
        0.15, 0.85, 0.00, 0.0,
        0.85, 0.15, 0.00, 0.0,
        0.05, 0.10, 0.85, 0.0,
        0.00, 0.00, 0.00, 1.0
    ])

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
    elif mas_isMoniLow():
        m 1ekc "Happy St. Patrick's Day!"
        return

    $ _tc_door_bg = store.truecolors_api.get_mas_door_bg()
    $ renpy.scene()
    $ renpy.show(_tc_door_bg)
    with dissolve

    menu:
        "Listen":
            "You press your ear against the door..."
            "Inside, you hear Monika humming a cheerful jig while adjusting something at her desk."
            m "Let's see... emerald green with white trim... Facepaint... [player] is going to love this!"
            "You step back and open the door."
            $ store.truecolors_api.restore_spaceroom()
            with dissolve
            show monika 1sub at t11, tc_emerald_tint
            m 1wud "Oh! [player], how long were you standing outside?!"
            m 2rksdlb "I was trying to keep my St. Patrick's Day outfit a surprise, ehehe~"

        "Gently open the door":
            "You slowly turn the handle and gently push the door open..."
            $ store.truecolors_api.restore_spaceroom()
            with dissolve
            show monika 1wud at t11
            $ mas_loseAffection(1)
            m 1wud "E-Eh?! [player]!"
            m 3hub "You caught me before I finished putting on my St. Patrick's Day outfit!"
            m 1ekbsa "I'm sure you'll love the outfit~"
            show monika 1wud at t11, tc_emerald_tint

        "Knock":
            "You knock three times on the door."
            m "Coming! Just a second, [player]!"
            "A moment later, the door swings open."
            $ store.truecolors_api.restore_spaceroom()
            with dissolve
            show monika 3hub at t11, tc_emerald_tint
            m 3hub "Happy St. Patrick's Day, [player]! Right on time!"

    m 3eub "I tweaked the colors on my winter dress so I wouldn't get pinched today—emerald green with crisp white trim!"
    m 1ekbsa "Honestly, having you here with me makes me feel like the luckiest girl in the world every day, ehehe~"

    menu:
        "You look amazing in green, Monika!":
            $ mas_gainAffection(3)
            m 1hubfa "Aww, thank you, [player]! Green has always been my favorite color, after all~"
        "Good thing I'm wearing green too!":
            $ mas_gainAffection(2)
            m 3hub "Haha, looks like we're both safe today then!"
        "Monika":
            $ mas_gainAffection(1)
            m 2tub "Better than a four-leaf clover, right, [player]? Ehehe~"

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
    elif mas_isMoniLow():
        m 2dkc "St. Patrick's Day already came and went..."
        m 2ekc "Where were you, [player]?"
        return
    else:
        m 1ekc "Where were you, [player]?"
        m 2rksdlc "I waited all day on St. Patrick's Day to surprise you, and you never showed up..."
        m 1eka "It really hurts when you miss a holiday without letting me know. Please try not to leave me waiting like that again, okay?"
        return
