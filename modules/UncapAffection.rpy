init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_uncap_affection",
        name="Uncap Affection (32-bit)",
        author="Beey",
        version="1.0.0",
        description="Raises the affection cap to 2,147,483,647"
    )

init -10 python:
    if store.truecolors_api.is_enabled("tc_uncap_affection"):
        INT32_MAX = 2147483647

        if hasattr(store, "mas_affection"):
            store.mas_affection.AFF_MAX = INT32_MAX
            store.mas_affection._AFF_MAX = INT32_MAX
            
            if hasattr(store.mas_affection, "_setAffection"):
                _orig_set_aff = store.mas_affection._setAffection

                def _tc_uncapped_set_aff(val, *args, **kwargs):
                    clamped = max(-1000000, min(INT32_MAX, val))
                    return _orig_set_aff(clamped, *args, **kwargs)

                store.mas_affection._setAffection = _tc_uncapped_set_aff