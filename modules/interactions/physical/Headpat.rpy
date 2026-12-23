default persistent._tc_last_headpat_time = 0.0
default persistent._tc_headpat_count = 0

transform tc_headpat_bounce:
    subpixel True
    easein 0.14 yoffset 14
    easeout 0.18 yoffset -3
    easein_out 0.12 yoffset 0

transform tc_headpat_flinch:
    subpixel True
    easein 0.08 xoffset -10 yoffset 4
    easeout 0.14 xoffset 0 yoffset 0