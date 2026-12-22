default persistent._truecolors_disabled = set()

init -900 python in truecolors_api:
    modules = {}
    minigames = []
    dates = []

    def register_module(mod_id, name, author, version="1.0.0", description=""):
        modules[mod_id] = {
            "name": name,
            "author": author,
            "version": version,
            "description": description
        }
        return mod_id not in store.persistent._truecolors_disabled

    def is_enabled(mod_id):
        return mod_id not in store.persistent._truecolors_disabled

    def toggle_module(mod_id):
        if mod_id in store.persistent._truecolors_disabled:
            store.persistent._truecolors_disabled.remove(mod_id)
        else:
            store.persistent._truecolors_disabled.add(mod_id)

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

