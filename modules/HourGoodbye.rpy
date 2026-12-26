default persistent._tc_few_hours_leave_ts = 0.0
default persistent._tc_few_hours_overdue = False

init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_hour_goodbye",
        name="Few Hours Goodbye",
        author="Beey",
        version="1.0.0",
        description="Lets you say you will be gone for a few hours to Monika."
    )

init 20 python in truecolors_api:
    import time

    SECONDS_PER_HOUR = 3600
    HOURS_GRACE = 6

    def start_few_hours_goodbye():
        store.persistent._tc_few_hours_leave_ts = time.time()
        store.persistent._tc_few_hours_overdue = False

    def evaluate_few_hours_return():
        if not is_enabled("tc_hour_goodbye"):
            store.persistent._tc_few_hours_leave_ts = 0.0
            return

        leave_ts = store.persistent._tc_few_hours_leave_ts
        if leave_ts <= 0:
            return

        hours_gone = int((time.time() - leave_ts) // SECONDS_PER_HOUR)
        store.persistent._tc_few_hours_leave_ts = 0.0

        if hours_gone > HOURS_GRACE:
            extra_hours = hours_gone - HOURS_GRACE
            penalty = min(extra_hours * 1, 20)
            if hasattr(store, "mas_loseAffection"):
                store.mas_loseAffection(penalty)
            store.persistent._tc_few_hours_overdue = True

init 5 python:
    if store.truecolors_api.is_enabled("tc_hour_goodbye"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_goodbye_few_hours",
                category=["bye"],
                prompt="I'll be gone for a few hours.",
                pool=True,
                unlocked=True
            )
        )
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_few_hours_return_check",
                conditional="persistent._tc_few_hours_leave_ts > 0",
                action=EV_ACT_PUSH
            ),
            code="GRE"
        )

label tc_goodbye_few_hours:
    $ store.truecolors_api.start_few_hours_goodbye()
    if mas_isMoniBroken():
        m 2duc "Thank you."
    elif mas_isMoniUpset():
        m 1ekc "Going somewhere? I'll be right here when you get back."
    else:
        m 1eua "Going to get some things done for a bit, [player]?"
        m 3eub "Take your time—I'll be right here waiting for you when you get back!"
    $ persistent._mas_last_goodbye = datetime.datetime.now()
    return "quit"

label tc_few_hours_return_check:
    $ store.truecolors_api.evaluate_few_hours_return()
    if persistent._tc_few_hours_overdue:
        $ persistent._tc_few_hours_overdue = False
        if mas_isMoniBroken():
            m 2duc "..."
        elif mas_isMoniUpset():
            m 1ekc "[player]! I thought you said you would be back in a few hours, next time tell me you'll be gone longer!"
        else:
            m 1wud "There you are, [player]!"
            m 1ekc "You said you'd only be gone for a few hours, so I kept expecting you back way sooner..."
            m 1eka "Next time, if your plans run late or turn into a whole day, just let me know before you head out, okay?"
    else:
        if mas_isMoniBroken():
            m 2duc "..."
        elif mas_isMoniUpset():
            m 1ekc "Welcome back, [player]."
        else:
            m 1hub "Welcome back, [player]! Right on schedule~"
            m 1eua "I'm glad you're back with me now!"
    return

