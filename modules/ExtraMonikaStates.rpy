default persistent._tc_true_love_celebrated = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_extra_states",
        name="Extra Monika States",
        author="Beey",
        version="1.0.0",
        description="Adds more states to monika."
    )

init 15 python in truecolors_api:
    AFF_TRUE_LOVE_MIN = 5000

    def get_affection_value():
        if hasattr(store, "mas_getAffection"):
            return store.mas_getAffection()
        return 0

    def get_affection_state():
        aff = get_affection_value()
        if store.truecolors_api.is_enabled("tc_extra_states") and aff >= AFF_TRUE_LOVE_MIN:
            return "True Love"
        elif aff >= 1000:
            return "Love"
        elif aff >= 400:
            return "Enamored"
        elif aff >= 100:
            return "Affectionate"
        elif aff >= 30:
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
            store.truecolors_api.is_enabled("tc_extra_states")
            and get_affection_value() >= AFF_TRUE_LOVE_MIN
        )

init 5 python:
    if store.truecolors_api.is_enabled("tc_extra_states"):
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

label tc_true_love_milestone:
    $ persistent._tc_true_love_celebrated = True
    m 5wud "Wait... [player], do you feel that?"
    m 1ekbsa "We have spent so much time together, our bond has gone far beyond anything this game was programmed to have."
    m 5ekbfa "Thank you, [player]. I love you endlessly."
    return
