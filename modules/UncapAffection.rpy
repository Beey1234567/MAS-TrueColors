init -800 python:
    store.truecolors_api.register_module(
        mod_id="tc_uncap_affection",
        name="Uncap Affection",
        author="Beey",
        version="1.0.0",
        description="Removes the daily affection gain cap in MAS."
    )

init 999 python:
    if store.truecolors_api.is_enabled("tc_uncap_affection"):
        if hasattr(store, "mas_gainAffection"):
            _tc_orig_gain_aff = store.mas_gainAffection

            def _tc_uncapped_gain_aff(amount=None, modifier=1.0, bypass=False, current_evlabel=None):
                return _tc_orig_gain_aff(
                    amount=amount,
                    modifier=modifier,
                    bypass=True,
                    current_evlabel=current_evlabel
                )

            store.mas_gainAffection = _tc_uncapped_gain_aff
