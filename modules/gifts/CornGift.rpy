default persistent._tc_last_corn_time = 0.0

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_corn_gift",
        name="Corn Gift",
        author="Beey",
        version="1.0.0",
        description="Lets you gift corn to Monika via corn.gift in the characters folder."
    )

init 20 python in truecolors_api:
    import time

    CORN_COOLDOWN_SEC = 86400

    def is_corn_on_cooldown():
        now = time.time()
        return (now - store.persistent._tc_last_corn_time) < CORN_COOLDOWN_SEC

    def mark_corn_gifted():
        store.persistent._tc_last_corn_time = time.time()

init 15 python:
    if store.truecolors_api.is_enabled("tc_corn_gift"):
        if hasattr(store, "addReaction"):
            addReaction("tc_receive_corn", "corn", is_good=True, exclude_on=["d25g"])

label tc_receive_corn:
    $ store.mas_filereacts.delete_file("corn")
    if store.truecolors_api.is_corn_on_cooldown():
        if mas_isMoniUpset() and not mas_isMoniBroken():
            $ mas_loseAffection(2)
            m 2dtc "...More corn, [player]?"
            m 2dkc "I already told you I've had enough for now, it's like you aren't even listening."
        elif mas_isMoniBroken():
            $ mas_loseAffection(5)
            m 2duc "..."
        else:
            m 1wud "More corn already, [player]? Haha, are you starting a farm?"
            m 1hub "I'll save this for later—thank you for thinking of me, [player]!"
    else:
        $ store.truecolors_api.mark_corn_gifted()
        if mas_isMoniBroken():
            $ mas_gainAffection(1)
            m 2duc "..."
        elif mas_isMoniUpset():
            $ mas_gainAffection(2)
            m 2dkc "...Corn?"
            m 2ekc "That's... random, [player]. I wasn't expecting anything right now."
            m 2ekd "Thank you, I guess."
        else:
            $ mas_gainAffection(3)
            m 1sub "Corn?! For me, [player]?"
            m 3hub "You always come up with the sweetest surprises, ehehe~"
            m 1ekbsa "Thank you, [player]!"
    return
