default persistent._tc_last_cookie_time = 0.0

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_cookie_gift",
        name="Year-Round Cookie Gift",
        author="Beey",
        version="1.0.0",
        description="Lets you gift cookies to monika."
    )

init 20 python in truecolors_api:
    import os
    import time

    COOKIE_COOLDOWN_SEC = 86400

    def check_cookie_gift():
        if not is_enabled("tc_cookie_gift"):
            return False

        chars_dir = os.path.join(renpy.config.basedir, "characters")
        fpath = os.path.join(chars_dir, "cookies.gift")

        if os.path.exists(fpath):
            try:
                os.remove(fpath)
            except OSError:
                pass
            return True

        return False

    def is_cookie_on_cooldown():
        now = time.time()
        return (now - store.persistent._tc_last_cookie_time) < COOKIE_COOLDOWN_SEC

    def mark_cookie_gifted():
        store.persistent._tc_last_cookie_time = time.time()

    def is_low_affection():
        if hasattr(store, "mas_getAffection"):
            return store.mas_getAffection() < -29
        return False

    def is_broken():
        if hasattr(store, "mas_getAffection"):
            return store.mas_getAffection() <= -100
        return False

init 5 python:
    if store.truecolors_api.is_enabled("tc_cookie_gift"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_receive_cookies",
                category=["TrueColors"],
                prompt="Cookie Gift",
                conditional="store.truecolors_api.check_cookie_gift()",
                action=EV_ACT_PUSH
            )
        )

label tc_receive_cookies:
    if store.truecolors_api.is_cookie_on_cooldown():
        if store.truecolors_api.is_low_affection() and not store.truecolors_api.is_broken():
            $ mas_loseAffection(2)
            m 2dtc "...More Cookies, [player]?"
            m 2dkc "I already told you I'm not having anymore right now, it's like you almost hate me."
        elif store.truecolors_api.is_broken():
            $ mas_loseAffection(5)
            m 2duc "..."
        else:
            m 1wud "More cookies already, [player]? I don't think I can eat that many."
            m 1hub "I will save these in a jar for later, thank you for thinking of me [player]!"
    else:
        $ store.truecolors_api.mark_cookie_gifted()
        if store.truecolors_api.is_broken():
            $ mas_gainAffection(1)
            m 2duc "..."
        elif store.truecolors_api.is_low_affection():
            $ mas_gainAffection(2)
            m 2dkc "...Cookies?"
            m 2ekc "I... wasn't expecting anything from you right now, [player]."
            m 2ekd "Thank you, I guess."
        else:
            $ mas_gainAffection(3)
            m 1sub "Cookies?! For me, [player]."
            m 3hub "You don't even need a holiday to spoil me with treats, do you?"
            m 1ekbsa "Thank you, [player]. These are delicious!"
    return
