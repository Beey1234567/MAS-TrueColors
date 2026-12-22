screen truecolors_settings_pane():
    python:
        submods_screen = renpy.get_screen("submods", "screens")
        pane_width = submods_screen.scope.get("pane_width", 600) if submods_screen else 600
    vbox:
        xmaximum pane_width
        xfill True
        spacing 10

        text "Installed TrueColors Modules:" style "mas_settings_text"

        for mod_id, info in store.truecolors_api.modules.items():
            $ enabled = store.truecolors_api.is_enabled(mod_id);
            hbox:
                spacing 15
                textbutton ("[ON] " if enabled else "[OFF] ") + info["name"] + " v" + info["version"]:
                    action Function(store.truecolors_api.toggle_module, mod_id)
                text "by " + info["author"] style "mas_settings_text"