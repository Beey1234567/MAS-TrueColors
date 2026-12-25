screen truecolors_settings_pane():
    python:
        submods_screen = renpy.get_screen("submods", "screens")
        submods_scope = getattr(submods_screen, "scope", None) or {}
        pane_width = submods_scope.get("pane_width", 600)

    vbox:
        xmaximum pane_width
        xfill True
        spacing 10

        text "Installed TrueColors Modules (restart MAS to apply event changes):" style "mas_settings_text"

        viewport:
            xmaximum pane_width
            ymaximum 360
            scrollbars "vertical"
            mousewheel True
            draggable True

            vbox:
                spacing 8
                for mod_id, info in sorted(store.truecolors_api.modules.items(), key=lambda x: x[1].get("name", x[0])):
                    $ enabled = store.truecolors_api.is_enabled(mod_id)
                    hbox:
                        spacing 15
                        textbutton ("[[ON]] " if enabled else "[[OFF]] ") + info["name"] + " v" + info["version"]:
                            style "mas_settings_button"
                            action Function(store.truecolors_api.toggle_module, mod_id)
                        text "by " + info["author"] style "mas_settings_text"
