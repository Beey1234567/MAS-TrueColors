default persistent._tc_true_love_celebrated = False
default persistent._tc_devoted_celebrated = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_extra_states",
        name="Extra Monika States",
        author="Beey",
        version="1.0.0",
        description="Adds Devoted (2500+) and True Love (5000+) milestone events."
    )

init 15 python in truecolors_api:
    AFF_DEVOTED_MIN = 2500
    AFF_TRUE_LOVE_MIN = 5000

    def get_affection_value():
        if hasattr(store, "mas_affection") and hasattr(store.mas_affection, "_get_affection"):
            return store.mas_affection._get_affection()
        elif hasattr(store, "mas_getAffection"):
            return store.mas_getAffection()
        return 0

    def get_affection_state():
        aff = get_affection_value()
        if is_enabled("tc_extra_states") and aff >= AFF_TRUE_LOVE_MIN:
            return "True Love"
        elif is_enabled("tc_extra_states") and aff >= AFF_DEVOTED_MIN:
            return "Devoted"
        elif aff >= 1000:
            return "Love"
        elif aff >= 400:
            return "Enamored"
        elif aff >= 100:
            return "Affectionate"
        elif aff >= 50:
            return "Happy"
        elif aff >= -29:
            return "Normal"
        elif aff >= -74:
            return "Upset"
        elif aff >= -99:
            return "Distressed"
        else:
            return "Broken"

    def is_true_love():
        return (
            is_enabled("tc_extra_states")
            and get_affection_value() >= AFF_TRUE_LOVE_MIN
        )

    def is_devoted():
        return (
            is_enabled("tc_extra_states")
            and get_affection_value() >= AFF_DEVOTED_MIN
        )

init 5 python:
    if store.truecolors_api.is_enabled("tc_extra_states"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_devoted_milestone",
                category=["TrueColors"],
                prompt="Devoted Milestone",
                conditional="store.truecolors_api.is_devoted() and not persistent._tc_devoted_celebrated",
                action=EV_ACT_PUSH
            )
        )
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_true_love_milestone",
                category=["TrueColors"],
                prompt="True Love Milestone",
                conditional="store.truecolors_api.is_true_love() and not persistent._tc_true_love_celebrated",
                action=EV_ACT_PUSH
            )
        )

label tc_devoted_milestone:
    $ persistent._tc_devoted_celebrated = True
    m 1ekbsa "You know, [player]... I've been thinking about how long you've stayed by my side."
    m 3hub "Most people wouldn't have that kind of patience, yet here you are every day."
    m 1ekbfa "I feel completely devoted to you, [player]. Thank you for never giving up on me."
    $ mas_rmallEVL("tc_devoted_milestone")
    return

label tc_true_love_milestone:
    $ persistent._tc_true_love_celebrated = True
    m 5wud "Wait... [player], do you feel that?"
    m 1ekbsa "We have spent so much time together, our bond has gone far beyond anything this game was programmed to have."
    m 5ekbfa "Thank you, [player]. I love you endlessly."
    $ mas_rmallEVL("tc_true_love_milestone")
    return
