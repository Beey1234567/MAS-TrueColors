init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_nickname_filter",
        name="Expanded Awkward Nickname Filter",
        author="Beey",
        version="1.0.0",
        description="Blocks awkward, disrespectful, and leetspeak variations of nicknames for Monika and the player."
    )

init 20 python in truecolors_api:
    import os
    import re

    _LEET_MAP = str.maketrans({
        "0": "o",
        "1": "i",
        "!": "i",
        "|": "i",
        "3": "e",
        "4": "a",
        "@": "a",
        "5": "s",
        "$": "s",
        "7": "t",
        "+": "t",
        "8": "b",
        "9": "g",
    })

    # Root terms whose variations (prefixes, suffixes, spacing, leetspeak, repeated chars) are blocked
    BLOCKED_NICKNAME_ROOTS = {
        # DDLC / canon-sensitive awkward names
        "sayori", "yuri", "natsuki", "mc", "protag", "libitina", "salvato",
        # Meta / immersion-breaking or demeaning terms
        "idiot", "stupid", "moron", "dumb", "trash", "garbage", "worthless",
        "ugly", "slave", "maid", "servant", "bot", "program", "file", "code",
        "virus", "malware", "glitch", "error", "delete", "deleted", "fake",
        "nobody", "nothing", "loser", "freak", "weirdo", "creep", "jerk",
        "hate", "enemy",
        # Awkward relational / placeholder names
        "ex", "sidechick", "mistress", "stranger", "random", "who", "idk",
        "none", "null", "nan", "undefined", "test", "admin", "guest", "user",
    }

    # Exact short terms that shouldn't substring-match valid names (e.g. "bot" inside "Botan")
    BLOCKED_EXACT_NORMALIZED = {
        "bot", "ex", "mc", "idk", "who", "nul", "null", "nan", "test", "user",
    }

    def normalize_nickname(raw_name):
        if not raw_name:
            return ""
        text = str(raw_name).strip().lower()
        # Decode leetspeak symbols/digits
        text = text.translate(_LEET_MAP)
        # Strip everything except letters
        text = re.sub(r"[^a-z]", "", text)
        # Collapse 3+ repeated characters (e.g. "stuuupid" -> "stupid")
        text = re.sub(r"(.)\1{2,}", r"\1", text)
        return text

    def generate_variations(word):
        w = normalize_nickname(word)
        if not w:
            return set()
        # Also include double-letter collapsed form (e.g. "stuupid" -> "stupid")
        collapsed_two = re.sub(r"(.)\1+", r"\1", w)
        return {w, collapsed_two}

    def _load_extra_blocklist():
        # Optional user/submod text file (one root word per line) in the submod folder
        extra = set()
        submod_dir = os.path.join(renpy.config.basedir, "game", "Submods", "TrueColors")
        list_path = os.path.join(submod_dir, "blocked_nicknames.txt")
        if os.path.isfile(list_path):
            try:
                with open(list_path, "r", encoding="utf-8") as f:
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

        # Check MAS's built-in lists and optional external blocklist file
        all_roots = set(BLOCKED_NICKNAME_ROOTS) | _load_extra_blocklist()
        for attr in ("mas_bad_nicknames", "mas_awkward_nicknames", "mas_filtered_words"):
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

init 10 python:
    if store.truecolors_api.is_enabled("tc_nickname_filter"):
        for _tc_list_name in ("mas_bad_nicknames", "mas_awkward_nicknames"):
            _tc_target = getattr(store, _tc_list_name, None)
            if isinstance(_tc_target, list):
                for _tc_root in sorted(store.truecolors_api.BLOCKED_NICKNAME_ROOTS):
                    if _tc_root not in _tc_target:
                        _tc_target.append(_tc_root)

label tc_reject_awkward_nickname:
    if store.truecolors_api.is_broken():
        m 2duc "..."
    elif store.truecolors_api.is_low_affection():
        m 2dkc "...Really, [player]?"
        m 2ekc "I'm not going along with a name like that."
    else:
        m 2etd "Um... [player]? That nickname feels a little awkward."
        m 1eka "Let's pick something a bit nicer that we'll both actually enjoy using, okay?"
    return
