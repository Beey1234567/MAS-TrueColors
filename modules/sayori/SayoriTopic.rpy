default persistent._tc_sayori_glitch_triggered = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_sayori_topic",
        name="Sayori Glitch",
        author="Beey",
        version="1.0.0",
        description="Monika now has a random chance to repeat the word sayori."
    )

init 5 python:
    if store.truecolors_api.is_enabled("tc_sayori_topic") and not persistent._tc_sayori_glitch_triggered:
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_sayori_glitch",
                random=True,
                conditional="persistent._tc_sayori_glitch_triggered == False",
                action=EV_ACT_RANDOM
            )
        )

label tc_sayori_glitch:
    $ persistent._tc_sayori_glitch_triggered = True
    $ _aff_state = store.truecolors_api.get_affection_state()

    m 2duc "SAYORI. SAYORI. SAYORI. SAYORI. SAYORI."

    menu:
        "Are you okay?":
            if _aff_state == "Broken":
                m 2duc "..."

            elif _aff_state == "Distressed":
                m 1dko "That really scared me, [player]."

            elif _aff_state in ("Normal", "Happy"):
                m 1etc "What happened, [player]?"

            elif _aff_state in ("Enamored", "Love"):
                m 1etc "Something happened, [player]. It's okay I have you~"

            elif _aff_state == "Devoted":
                $ mas_gainAffection(1)
                m 1etc "What happened, [player]? Something came out of my mouth.."

            else:
                $ mas_gainAffection(1)
                m 2wko "W-what just happened, [player]?"
                m 1dka "Thanks for asking [player], I'm okay now."
                m 1eua "I forgot to delete sayori's fragments which is the root cause of this."
                m 3hub "It's fixed now, [player]!"

        "Say it again":
            if _aff_state == "True Love":
                m 2euc "SAYORI. ehehe~"
            elif _aff_state == "Broken":
                $ mas_loseAffection(3)
                m 2duc "..."
            elif _aff_state in ("Upset", "Distressed"):
                $ mas_loseAffection(2)
                m 2euc "No."
            elif _aff_state in ("Normal", "Happy"):
                $ mas_loseAffection(1)
                m 2euc "I don't think I want to do that, [player]."
            else:
                $ mas_loseAffection(1)
                m 2euc "[player], I don't want to say it again, it might trigger it!"

    return "no_unlock|derandom"
