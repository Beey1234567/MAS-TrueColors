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

    def get_affection_state():
        aff = get_affection_value()
        if is_enabled("tc_extra_states") and aff >= AFF_TRUE_LOVE_MIN:
            return "True Love"
        elif is_enabled("tc_extra_states") and aff >= AFF_DEVOTED_MIN:
            return "Devoted"
        elif hasattr(store, "mas_isMoniBroken") and store.mas_isMoniBroken():
            return "Broken"
        elif hasattr(store, "mas_isMoniDistressed") and store.mas_isMoniDistressed():
            return "Distressed"
        elif hasattr(store, "mas_isMoniUpset") and store.mas_isMoniUpset():
            return "Upset"
        elif hasattr(store, "mas_isMoniLove") and store.mas_isMoniLove():
            return "Love"
        elif hasattr(store, "mas_isMoniEnamored") and store.mas_isMoniEnamored():
            return "Enamored"
        elif hasattr(store, "mas_isMoniAff") and store.mas_isMoniAff():
            return "Affectionate"
        elif hasattr(store, "mas_isMoniHappy") and store.mas_isMoniHappy():
            return "Happy"
        return "Normal"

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
    if hasattr(store, "mas_lockEVL"):
        $ mas_lockEVL("tc_devoted_milestone", "EVE")
    return

label tc_true_love_milestone:
    $ persistent._tc_true_love_celebrated = True
    m 5wud "Wait... [player], do you feel that?"
    m 1ekbsa "We have spent so much time together, our bond has gone far beyond anything this game was programmed to have."
    m 5ekbfa "Thank you, [player]. I love you endlessly."
    if hasattr(store, "mas_lockEVL"):
        $ mas_lockEVL("tc_true_love_milestone", "EVE")
    return
