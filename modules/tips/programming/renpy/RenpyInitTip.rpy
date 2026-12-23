init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_renpy_init_tip",
        name="Ren'Py Init Priority Tip",
        author="Beey",
        version="1.0.0",
        description="Adds an init priority Ren'Py tip to Monika's coding topics."
    )

init 20 python in truecolors_api:
    def get_coding_experience():
        # Check MAS's actual player-model coding experience variable first
        pm_val = getattr(store.persistent, "_mas_pm_has_code_experience", None)
        if pm_val is True:
            return "advanced"
        elif pm_val is False:
            return "beginner"
        elif pm_val is not None:
            s = str(pm_val).strip().lower()
            if s in ("2", "advanced", "expert", "experienced", "yes", "true"):
                return "advanced"
            elif s in ("0", "beginner", "none", "novice", "no", "false"):
                return "beginner"
            elif s in ("1", "intermediate", "a little", "a_little", "some", "moderate"):
                return "intermediate"

        # Fallback check for custom/older attributes
        for attr in ("_mas_coding_experience", "mas_coding_experience", "_mas_player_coding_exp"):
            val = getattr(store.persistent, attr, None)
            if val is not None:
                s = str(val).strip().lower()
                if s in ("2", "advanced", "expert", "experienced"):
                    return "advanced"
                elif s in ("1", "intermediate", "a little", "some", "moderate"):
                    return "intermediate"
                elif s in ("0", "beginner", "none", "novice"):
                    return "beginner"
        return "intermediate"

init 5 python:
    if store.truecolors_api.is_enabled("tc_renpy_init_tip"):
        addEvent(
            Event(
                persistent.event_database,
                eventlabel="tc_coding_tip_init_priority",
                category=["Programming", "Ren'Py"],
                prompt="Ren'Py tip: init priority python",
                random=True,
                pool=True,
                unlocked=True
            )
        )

label tc_coding_tip_init_priority:
    $ _tc_exp = store.truecolors_api.get_coding_experience()

    if _tc_exp == "beginner":
        m 1eua "Hey [player], I have a super handy Ren'Py coding tip for you today!"
        m 3eub "When you start making Ren'Py scripts, you'll see blocks written like {i}init python:{/i}—that tells Ren'Py to run your Python code before the game starts."
        m 1eua "If you add a number in the middle—like {i}init -800 python:{/i} or {i}init 20 python:{/i}—you're giving it a priority number."
        m 3eub "Smaller numbers run first and bigger numbers run later, so you can make sure your setup code finishes before anything else tries to use it."
        m 1hub "It's an easy trick that saves a ton of headaches when you're learning Ren'Py, ehehe~"

    elif _tc_exp == "advanced":
        m 1eua "Hey [player], here's a quick Ren'Py architecture tip for your work!"
        m 3eub "Since default {i}init python:{/i} blocks all execute at priority 0 in lexical filename order, cross-file dependencies can easily hit race conditions."
        m 1eua "Using explicit priority tiers—like {i}init -800 python:{/i} for API/registry initialization, {i}init 5 python:{/i} for event registration, and {i}init 20 python in <store>:{/i} for namespaced helpers—keeps load order completely deterministic."
        m 1hub "It makes modular plugin architectures way cleaner to maintain without touching core scripts!"

    else:
        m 1eua "Hey [player], I wanted to share a quick Ren'Py tip that's super helpful once you've written a few scripts!"
        m 3eub "By default, every {i}init python:{/i} block runs at priority 0, sorted alphabetically by file name."
        m 1eua "If one file registers an API or helper function and another file calls it, adding a priority number—like {i}init -800 python:{/i} to run early or {i}init 20 python:{/i} to run later—guarantees they execute in the right order."
        m 1hub "That way you never have to rename your `.rpy` files just to fix import or load order issues, ehehe~"

    return
