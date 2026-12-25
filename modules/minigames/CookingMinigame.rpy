default persistent._tc_last_cooked_date = None

image tc_marble_top = Solid("#f4f3ef", xsize=1280, ysize=185)
image tc_marble_trim = Solid("#c8c5bc", xsize=1280, ysize=8)

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_cooking_minigame",
        name="Cooking Minigame",
        author="Beey",
        version="1.0.0",
        description="Cook dishes step-by-step with Monika in an interactive minigame."
    )
    store.truecolors_api.register_minigame(
        mod_id="tc_cooking_minigame",
        title="Cook With Monika",
        target_label="tc_minigame_cooking_start"
    )

init 5 python:
    def tc_monika_wants_to_cook():
        if hasattr(store, "mas_affection") and hasattr(store.mas_affection, "_get_aff"):
            return store.mas_affection._get_aff() > -5
        return not mas_isMoniUpset() and not mas_isMoniBroken()


    if store.truecolors_api.is_enabled("tc_cooking_minigame"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_minigame_cooking_start",
                category=["games"],
                prompt="Cook with Monika",
                pool=True,
                unlocked=True
            )
        )

label tc_minigame_cooking_start:
    if mas_isMoniBroken():
        $ mas_loseAffection(1)
        m 2duc "..."
        return
    if mas_isMoniUpset():
        m 2dkc "...Cook? With you?"
        m 2ekc "I'm really not in the mood to do anything like that right now, [player]."
        return
    if not tc_monika_wants_to_cook():
        m 2rksdlc "Actually, [player]... I don't really feel up to cooking right now."
        m 2eksdla "Maybe another time, okay?"
        return

    $ _tc_cook_score = 0
    $ _tc_dish = ""

    show tc_marble_top at Position(xpos=0.5, ypos=1.0, yanchor=1.0) zorder 12
    show tc_marble_trim at Position(xpos=0.5, ypos=0.855, yanchor=0.0) zorder 12
    with dissolve

    m 1sub "Welcome to our little kitchen, [player]!"
    m 3eub "Pick a dish and follow the steps carefully so nothing burns. Ready?"

    menu:
        "Chocolate Chip Cookies":
            $ _tc_dish = "Chocolate Chip Cookies"
            call tc_cook_cookies
        "Fluffy Pancakes":
            $ _tc_dish = "Fluffy Pancakes"
            call tc_cook_pancakes
        "Monika":
            m 2tub "That's funny, [player]. You can't cook me!"
            call tc_cooking_cleanup
            return
        "Never mind":
            m 1eua "No worries, [player]! We can cook whenever you're hungry."
            call tc_cooking_cleanup
            return

    python:
        import datetime
        _tc_today = datetime.date.today().isoformat()
        _tc_can_gain_aff = (persistent._tc_last_cooked_date != _tc_today)
        if _tc_can_gain_aff and _tc_cook_score > 0:
            persistent._tc_last_cooked_date = _tc_today

    if _tc_cook_score == 3:
        if _tc_can_gain_aff:
            $ mas_gainAffection(3)
        m 5hubfb "Eleven out of ten, [player]! Our [_tc_dish] turned out perfect!"
        m 1ekbsa "We make a great team in the kitchen!"
    elif _tc_cook_score == 2:
        if _tc_can_gain_aff:
            $ mas_gainAffection(2)
        m 1hub "Eight out of ten, great job [player]! It's delicious."
    elif _tc_cook_score == 1:
        if _tc_can_gain_aff:
            $ mas_gainAffection(1)
        m 1eka "Well, it's a little rough around the edges [player], it's still a good dish!"
    else:
        m 1wud "Uh oh... I think we set off the smoke alarm, [player]!"
        m 1hub "Haha, don't worry—we'll nail it next time!"

    call tc_cooking_cleanup
    return

label tc_cooking_cleanup:
    hide tc_marble_top
    hide tc_marble_trim
    with dissolve
    return

label tc_cook_cookies:
    m 3eua "Step 1: What should we cream together first for the cookie dough?"
    menu:
        "Butter and brown/white sugar":
            $ _tc_cook_score += 1
            m 1hub "That works! Creaming the butter and sugar gives them that soft texture."
        "Flour and baking soda":
            m 1etd "Almost, [player]. Dry ingredients go in later! Let's keep going."
        "Straight chocolate chips":
            m 1hub "I like your excitement, [player]. We need a dough first!"

    m 3eub "Step 2: What oven temperature should we bake them at?"
    menu:
        "350°F (175°C)":
            $ _tc_cook_score += 1
            m 1eub "Perfect! Just right for golden edges and chewy centers."
        "500°F (260°C)":
            m 1wud "Whoa, that's way too hot—they'll burn on the outside before cooking inside!"
        "150°F (65°C)":
            m 1eka "That's barely warm enough to melt the chocolate chips, [player]!"

    m 1eua "Step 3: The edges just turned golden brown, while the centers still look slightly soft. What do we do?"
    menu:
        "Take them out now—they'll finish setting on the pan":
            $ _tc_cook_score += 1
            m 1sub "Yay! That will make it taste good."
        "Leave them in for 10 more minutes":
            m 1dkc "Oh no, they got super crunchy and overbaked!"
    return

label tc_cook_pancakes:
    m 3eua "Step 1: How should we mix the pancake batter?"
    menu:
        "Gently stir until just combined, leaving a few small lumps":
            $ _tc_cook_score += 1
            m 1hub "Yes! Overmixing develops gluten and makes pancakes tough."
        "Whisk aggressively until completely smooth":
            m 1eka "Careful—overmixing makes them a little flat, [player]!"

    m 3eub "Step 2: What heat setting should we use on the skillet?"
    menu:
        "Medium heat":
            $ _tc_cook_score += 1
            m 1eub "Nice and steady—golden brown without burning!"
        "Max high heat":
            m 1wud "Too hot! The outside will char before the middle cooks!"

    m 1eua "Step 3: How do you know it's time to flip the pancake?"
    menu:
        "Bubbles form on top and the edges look set":
            $ _tc_cook_score += 1
            m 1sub "It looks delicious, clean flip!"
        "Flip it immediately after pouring":
            m 1hub "Splash! The batter wasn't set yet, [player]!"
    return
