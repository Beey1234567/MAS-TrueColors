init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_nickname_filter",
        name="Expanded Awkward Nickname Filter",
        author="Beey",
        version="1.0.0",
        description="Blocks awkward, disrespectful, and leetspeak variations of nicknames for Monika and the player."
    )

init 20 python in truecolors_api:
    import io
    import os
    import re

    _LEET_DICT = {
        "0": "o", "1": "i", "!": "i", "|": "i",
        "3": "e", "4": "a", "@": "a", "5": "s",
        "$": "s", "7": "t", "+": "t", "8": "b", "9": "g",
    }

    # Base fallback lists in case blocked_nicknames.txt isn't present
    BLOCKED_NICKNAME_ROOTS = set([
        "idiot", "stupid", "dumb", "trash", "garbage", "bitch", "whore",
        "slut", "cunt", "bastard", "asshole", "dick", "cock", "pussy",
        "nigger", "nigga", "faggot", "retard", "suck", "kill", "die",
        "sayori", "yuri", "natsuki", "salvto", "salvatore", "dan"
    ])

    BLOCKED_EXACT_NORMALIZED = set([
        "ass", "cum", "fag", "hoe", "kys", "sex", "tit", "xxx"
    ])

    def normalize_nickname(raw_name):
        if not raw_name:
            return ""
        text = raw_name.strip().lower() if isinstance(raw_name, renpy.basestring) else str(raw_name).strip().lower()
        text = "".join(_LEET_DICT.get(ch, ch) for ch in text)
        text = re.sub(r"[^a-z]", "", text)
        text = re.sub(r"(.)\1{2,}", r"\1", text)
        return text

    def generate_variations(raw_name):
        if not raw_name:
            return set()
        s = raw_name.strip().lower() if isinstance(raw_name, renpy.basestring) else str(raw_name).strip().lower()
        variants = set()
        norm = normalize_nickname(s)
        if norm:
            variants.add(norm)
        # Also test without collapsing repeated letters (e.g. "asss")
        uncollapsed = re.sub(r"[^a-z]", "", "".join(_LEET_DICT.get(ch, ch) for ch in s))
        if uncollapsed:
            variants.add(uncollapsed)
        return variants

    def _load_extra_blocklist():
        extra = set()
        submod_dir = os.path.join(renpy.config.basedir, "game", "Submods", "TrueColors")
        list_path = os.path.join(submod_dir, "blocked_nicknames.txt")
        if os.path.isfile(list_path):
            try:
                with io.open(list_path, "r", encoding="utf-8") as f:
                    for line in f:
                        cleaned = line.strip()
                        if cleaned and not cleaned.startswith("#"):
                            extra.add(cleaned)
            except OSError:
                pass
        return extra

    def is_awkward_nickname(raw_name):
        if not is_enabled("tc_nickname_filter"):
            return False

        variants = generate_variations(raw_name)
        if not variants:
            return True

        all_roots = set(BLOCKED_NICKNAME_ROOTS) | _load_extra_blocklist()
        for attr in ("mas_bad_words", "mas_nickname_bad_words", "mas_bad_nicknames", "mas_awkward_nicknames"):
            builtin = getattr(store, attr, None)
            if isinstance(builtin, (list, set, tuple)):
                for item in builtin:
                    norm_item = normalize_nickname(item)
                    if norm_item:
                        all_roots.add(norm_item)

        for v in variants:
            if v in BLOCKED_EXACT_NORMALIZED:
                return True
            for root in all_roots:
                norm_root = normalize_nickname(root)
                if not norm_root:
                    continue
                if norm_root in BLOCKED_EXACT_NORMALIZED:
                    if v == norm_root:
                        return True
                elif len(norm_root) >= 4 and norm_root in v:
                    return True
                elif v == norm_root:
                    return True

        return False

init 999 python:
    if store.truecolors_api.is_enabled("tc_nickname_filter"):
        for _tc_list_name in ("mas_bad_words", "mas_nickname_bad_words"):
            _tc_target = getattr(store, _tc_list_name, None)
            if isinstance(_tc_target, (list, set)):
                for _tc_root in sorted(store.truecolors_api.BLOCKED_NICKNAME_ROOTS):
                    if isinstance(_tc_target, list) and _tc_root not in _tc_target:
                        _tc_target.append(_tc_root)
                    elif isinstance(_tc_target, set):
                        _tc_target.add(_tc_root)

label tc_reject_awkward_nickname:
    if mas_isMoniBroken():
        m 2duc "..."
    elif mas_isMoniUpset():
        m 2dkc "...Really, [player]?"
        m 2ekc "I'm not going along with a name like that."
    else:
        m 2etd "Um... [player]? That nickname feels a little awkward."
        m 1eka "Let's pick something a bit nicer that we'll both actually enjoy using, okay?"
    return
