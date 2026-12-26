default persistent._truecolors_disabled = set()

init -900 python in truecolors_api:
    import renpy.store as store

    modules = {}
    minigames = []
    dates = []

    def _get_disabled_set():
        disabled = getattr(store.persistent, "_truecolors_disabled", None)
        if not isinstance(disabled, set):
            disabled = set(disabled) if disabled else set()
            store.persistent._truecolors_disabled = disabled
        return disabled

    def register_module(mod_id, name, author, version="1.0.0", description=""):
        modules[mod_id] = {
            "name": name,
            "author": author,
            "version": version,
            "description": description
        }
        return mod_id not in _get_disabled_set()

    def is_enabled(mod_id):
        return mod_id not in _get_disabled_set()

    def toggle_module(mod_id):
        disabled = set(_get_disabled_set())
        if mod_id in disabled:
            disabled.remove(mod_id)
        else:
            disabled.add(mod_id)
        # Reassign so Ren'Py marks persistent dirty and saves the change
        store.persistent._truecolors_disabled = disabled
        renpy.save_persistent()

    def get_affection_value():
        if hasattr(store, "mas_affection") and hasattr(store.mas_affection, "_get_aff"):
            return store.mas_affection._get_aff()
        return 0

    def is_broken():
        if hasattr(store, "mas_isMoniBroken"):
            return store.mas_isMoniBroken()
        return get_affection_value() <= -100

    def is_low_affection():
        if hasattr(store, "mas_isMoniDistressed"):
            return store.mas_isMoniDistressed()
        if hasattr(store, "mas_isMoniUpset"):
            return store.mas_isMoniUpset()
        return get_affection_value() < -29

    def register_minigame(mod_id, title, target_label):
        if is_enabled(mod_id):
            minigames.append({"mod_id": mod_id, "title": title, "label": target_label})

    def register_date(mod_id, title, target_label, min_affection=400):
        if is_enabled(mod_id):
            dates.append({
                "mod_id": mod_id,
                "title": title,
                "label": target_label,
                "min_affection": min_affection
            })
