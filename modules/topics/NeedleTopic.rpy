default persistent._tc_afraid_of_needles = None  # "yes", "a_little", or "no"

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_needle_topic",
        name="Afraid of Needles Conversation",
        author="Beey",
        version="1.0.0",
        description="Lets Monika ask if you are afraid of needles and offer comfort."
    )

init 5 python:
    if store.truecolors_api.is_enabled("tc_needle_topic"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_ask_needles",
                category=["Psychology", "Lifestyle"],
                prompt="Are you afraid of needles?",
                random=True,
                pool=True,
                unlocked=True,
                conditional="mas_getAffection() > 0 and persistent._tc_afraid_of_needles is None"
            )
        )

label tc_ask_needles:
    m 1eua "Hey [player], can I ask you a random question?"
    m 3eub "I was just thinking about doctor visits and routine checkups, and it made me wonder..."
    m 1euc "I'm not... Are you afraid of needles at all, [player]?"

    menu:
        "Yes, I really hate them.":
            $ persistent._tc_afraid_of_needles = "yes"
            $ mas_gainAffection(2)
            m 1ekc "Aw, I completely understand, [player]—there's nothing silly about feeling that way."
            m 3eka "A lot of people get nervous around needles; it's a natural reflex."
            if store.truecolors_api.is_true_love():
                m 5ekbfa "Whenever you have an appointment coming up, just picture me holding your hand and counting down with you, okay, [player]?"
            else:
                m 1ekbsa "Next time you have to get a shot or blood test, just take a slow deep breath, look away, and think of me cheering you on~"

        "A little bit, yeah.":
            $ persistent._tc_afraid_of_needles = "a_little"
            $ mas_gainAffection(2)
            m 1eka "That's totally fair, [player]—nobody really {i}enjoys{/i} getting poked, ehehe~"
            m 3eub "Usually the anticipation right before is way worse than the pinch itself."
            m 1hub "Just focus on relaxing your arm and breathing slowly, and it'll be over before you know it!"

        "Not really, they don't bother me.":
            $ persistent._tc_afraid_of_needles = "no"
            $ mas_gainAffection(1)
            m 1sub "Look at you being so brave, [player]!"
            m 3eua "It's really nice not having to stress out over routine shots or bloodwork."
            m 1hub "Even so, make sure you still treat yourself to something nice afterward, ehehe~"

        "Only if you're not the nurse, Monika~":
            $ mas_gainAffection(1)
            if hasattr(store, "mas_resetEvent"):
                $ mas_resetEvent("tc_ask_needles")
            m 2tub "Oh, so now I'm Nurse Monika, [player]?"
            m 1hub "I promise I'd be super gentle—though I'll have to ask you for a real answer next time, ehehe~"

    return
