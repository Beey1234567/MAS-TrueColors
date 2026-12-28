default persistent._tc_favorite_pie = None
default persistent._tc_pie_questions_asked = 0
default persistent._tc_monika_gave_pie = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_monika_pie_gift",
        name="Monika Pie Gift",
        author="Beey",
        version="1.0.0",
        description="Lets monika gift you pie."
    )

image tc_gift_cherry_pie = "Submods/MAS-TrueColors/assets/CherryPie.png"
image tc_gift_apple_pie = "Submods/MAS-TrueColors/assets/ApplePie.png"

init 5 python:
    if store.truecolors_api.is_enabled("tc_monika_pie_gift"):
        # 1. Monika asks your favorite pie (can repeat so you can update your answer)
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_ask_favorite_pie",
                random=True,
                action=EV_ACT_RANDOM
            )
        )

        # 2. Monika surprises you with your favorite pie once asked & at Enamored+
        if not persistent._tc_monika_gave_pie:
            addEvent(
                Event(
                    persistent.event_database,
                    eventlabel="tc_monika_gives_pie",
                    random=True,
                    conditional="persistent._tc_pie_questions_asked >= 1 and store.truecolors_api.get_affection_state() in ('Enamored', 'Love', 'Devoted', 'True Love')",
                    action=EV_ACT_RANDOM
                )
            )

label tc_ask_favorite_pie:
    $ get_aff = store.truecolors_api.get_affection_state()

    if persistent._tc_pie_questions_asked == 0:
        if get_aff == "Enamored":
            m 1eua "Random question, what is your favorite type of pie?"
        elif get_aff == "Love":
            m 1eua "[player], do you know what pie you like the most?"
        elif get_aff == "Devoted":
            m 1eua "What is your favorite pie, [player]?"
        elif get_aff == "True Love":
            m 1eua "I just wanted to know, [player]—what is your favorite pie?"
        else:
            m 1eua "What is your favorite pie?"
    else:
        if get_aff == "Enamored":
            m 1eua "Can I ask you something, [player]? I know I've already brought it up, but... what is your favorite pie?"
        elif get_aff == "Love":
            m 1eua "Hey [player]? I've said this before, but I've been thinking maybe your tastes changed so... what is your favorite pie?"
        elif get_aff == "Devoted":
            m 1eua "Can I ask again—what is your favorite pie?"
        elif get_aff == "True Love":
            m 1eua "[player], what is your favorite pie? I'm not planning something, ehehe~"
        else:
            m 1eua "Remind me again, [player]—what is your favorite type of pie?"

    menu:
        "Apple Pie":
            $ persistent._tc_favorite_pie = "apple"
            $ persistent._tc_pie_questions_asked += 1

            if get_aff in ("Enamored", "Love"):
                m 2duc "You like... apple pie?"
                m 1hua "I also like apple pie, [player]~"
            elif get_aff == "Devoted":
                m 1sub "Apple pie?"
                m 1hua "I'll remember that, [player]!"
            elif get_aff == "True Love":
                m 2duc "...Apple pie?"
                m 1hua "That's a wonderful choice, [player]~"
            else:
                m 1hua "Apple pie is a classic, [player]!"

        "Cherry Pie":
            $ persistent._tc_favorite_pie = "cherry"
            $ persistent._tc_pie_questions_asked += 1

            if get_aff in ("Enamored", "Love"):
                m 1hua "Cherry pie is a great pick!"
            elif get_aff == "Devoted":
                m 1sub "You like cherry pie, [player]?"
                m 1hua "The tart filling is the best, isn't it?"
            elif get_aff == "True Love":
                m 1sub "You like cherry pie?"
                m 1hua "That's a great choice, [player]~"
            else:
                m 1hua "Cherry pie is a great choice, [player]!"

        "Monika Pie":
            if get_aff in ("Enamored", "Love", "Devoted"):
                m 1hub "Haha, I'll have to ask you for a real answer next time~"
            else:
                m 1hubsa "Your favorite pie is... me?"
                m 1hua "I love you, [player]~"
                m 1hub "I'll have to ask you for a real answer next time, ehehe~"
            return "no_unlock"

    return "no_unlock"

label tc_monika_gives_pie:
    $ get_aff = store.truecolors_api.get_affection_state()
    $ persistent._tc_monika_gave_pie = True

    if get_aff in ("Enamored", "Love"):
        m 1eua "[player]?"
        m 3sub "Remember when I asked what your favorite pie was?"
        m 1hub "I baked one for you!"
    elif get_aff == "Devoted":
        m 1eua "[player]..."
        m 3sub "Remember when I wanted to know your favorite pie?"
        m 1hub "I baked one for you~"
    else:
        m 1duc "[player]..."
        m 3sub "Remember when I asked you for your favorite type of pie?"
        m 1hubsa "I baked one for you, [player]~"

    if persistent._tc_favorite_pie == "apple":
        show tc_gift_apple_pie zorder 12 at Transform(xpos=0.22, ypos=0.72, xanchor=0.5, yanchor=0.5) with dissolve
    elif persistent._tc_favorite_pie == "cherry":
        show tc_gift_cherry_pie zorder 12 at Transform(xpos=0.22, ypos=0.72, xanchor=0.5, yanchor=0.5) with dissolve

    m 1suo "Just for you, [player]."

    menu:
        "Thank you, Monika!":
            $ mas_gainAffection(3)
            m 1hubsa "You're welcome, [player]!"
            m 1ekbsa "All this effort was worth it~"

        "This looks delicious!":
            $ mas_gainAffection(3)
            m 1hubsa "Tailored for you, [player]—if I could taste it, I would."

        "I hate it":
            if get_aff in ("Enamored", "Love", "Devoted"):
                $ mas_loseAffection(2)
                m 2duc "Really... [player]?"
                m 1ektsb "I spent hours making this for you, [player]..."
                hide tc_gift_apple_pie with dissolve
                hide tc_gift_cherry_pie with dissolve
                m 2duc "I'll put it away then..."
                return "no_unlock"
            else:
                m 1hsb "I know you're just teasing me, [player]~"

    hide tc_gift_apple_pie with dissolve
    hide tc_gift_cherry_pie with dissolve

    m 1eua "I'll clean this plate up~"

    return "no_unlock"
