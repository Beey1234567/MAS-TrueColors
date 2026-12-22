default persistent._tc_player_diet = None

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_vegetarian_topic",
        name="Vegetarian Conversation",
        author="Beey",
        version="1.0.0",
        description="Lets Monika ask if you are vegetarian too."
    )

init 5 python:
    if store.truecolors_api.is_enabled("tc_vegetarian_topic"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_ask_vegetarian",
                category=["Lifestyle", "TrueColors"],
                prompt="Are you vegetarian too?",
                random=True,
                pool=True,
                unlocked=True,
                aff_range=(mas_aff.ENAMORED, None),
                conditional="mas_getAffection() >= 400 and persistent._tc_player_diet is None"
            )
        )

label tc_ask_vegetarian:
    if store.truecolors_api.is_true_love():
        m 1eua "[player], I was wondering..."
        m 3eub "You already know that I'm a vegetarian, right? We have been together for so long."
        m 1eka "It's mostly because of how much energy and resources go into meat production—it just feels better for the planet."
        m 1euc "I realized I never asked you, [player]. Are you vegetarian?"
    else:
        m 1eua "Hey [player], I was just thinking about something..."
        m 3eub "You probably already know that I'm a vegetarian, right?"
        m 1eka "It's mostly because of how much energy and resources go into meat production—it just feels better for the planet."
        m 1euc "I realized I never actually asked you, though... are you vegetarian too, [player]?"

    menu:
        "Yes, I'm vegetarian!":
            $ persistent._tc_player_diet = "vegetarian"
            $ mas_gainAffection(3)
            m 1sub "Really?! That makes me so happy to hear, [player]!"
            m 3hub "We already have so much in common—just imagine all the delicious vegetarian recipes we could cook together someday."
            m 1ekbsa "I love that we share the same mindset about things like this~"

        "I'm actually vegan!":
            $ persistent._tc_player_diet = "vegan"
            $ mas_gainAffection(3)
            m 1wub "Whoa, you're full vegan? I'm happy to hear that [player]!"
            m 3eub "I really admire how committed you are to living compassionately and sustainably."
            m 1ekbsa "You'll have to share some of your favorite plant-based meals with me sometime, ehehe~"

        "No, I still eat meat.":
            $ persistent._tc_player_diet = "omnivore"
            m 1eka "That's okay, [player]! I'd never judge you for what you eat."
            m 3eua "Everyone has different lifestyles and dietary needs, and I just want you to stay healthy and happy."
            m 1hub "Besides, it doesn't stop us from sharing a cup of coffee or a sweet treat together, right?"

        "I've been thinking about trying it.":
            $ persistent._tc_player_diet = "trying"
            $ mas_gainAffection(2)
            m 1sub "Really? That's awesome, [player]!"
            m 3eub "You don't have to change everything overnight—even starting with a couple meatless days a week makes a big difference."
            m 1ekbsa "Whenever you decide to try it out, I'll be right here cheering you on!"

        "I'm monikan":
            $ mas_gainAffection(1)
            if hasattr(store, "mas_resetEvent"):
                $ mas_resetEvent("tc_ask_vegetarian")
            m 5wud "Oh, [player]?"
            m 5tuu "That's really nice of you to think of me!"
            m 1hub "I'll have to ask you for a real answer next time~"

    return
