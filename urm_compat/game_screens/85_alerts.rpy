# The alert banner, drawn with the kit (Glass edge: a window with an amber
# top edge, 32 px from the top). A click outside the banner still
# moves the dialogue on.

screen urmal_alert(report=None):
    zorder 1100
    default _urmalLeft = 15

    python:
        _urmalHead, _urmalRows, _urmalStopped, _urmalMarked = urmal_view(report)
        _urmalGroups = report[0] if report else ()
        _urmalNames = _urmalMarked
        _urmalOverflow = len(_urmalRows) + len(_urmalGroups) + len(_urmalNames) > 8

    use urmk_window('window', edge='warn', y=32, width=960, pad=(0, 0)):
        button:
            style 'urmk_button'
            key_events True
            keyboard_focus False
            xfill True
            action NullAction()
            if _urmalOverflow:
                viewport:
                    xfill True
                    ysize max(1, config.screen_height - urmk_px(80))
                    child_size (None, config.screen_height * (1 + len(_urmalRows) + len(_urmalNames)))
                    mousewheel True
                    draggable True
                    use urmal_body(_urmalHead, _urmalRows, _urmalGroups, _urmalNames, _urmalStopped, _urmalLeft)
            else:
                fixed:
                    fit_first True
                    use urmal_body(_urmalHead, _urmalRows, _urmalGroups, _urmalNames, _urmalStopped, _urmalLeft)
                    viewport:
                        mousewheel True
                        null
    timer 1.0 repeat True action If(_urmalLeft > 1, SetScreenVariable('_urmalLeft', _urmalLeft - 1), Function(urmal_close))

screen urmal_body(_urmalHead, _urmalRows, _urmalGroups, _urmalNames, _urmalStopped, _urmalLeft):
    frame:
        style 'urmk_frame'
        padding (urmk_px(32), urmk_px(24))
        vbox:
            xfill True
            fixed:
                ysize urmk_px(24)
                hbox:
                    yalign 0.5
                    spacing urmk_px(8)
                    text '' style 'urmk_icon' color urmk_tone_ink('warn') yalign 0.5
                    add urmk_word('MRM alert', style='urmk_s_medium', color=urmk_colour('ink-muted'), yalign=0.5)
                text ("Closes in %d s" % _urmalLeft) style 'urmk_s' color urmk_colour('ink-muted') xalign 1.0 yalign 0.5 substitute False
            null height urmk_px(8)
            text (_urmalHead.replace("{", "{{")) style 'urmk_l' substitute False
            if len(_urmalGroups) > 1:
                for _urmalGroup index _urmalGroup[0] in enumerate(_urmalGroups):
                    $ _urmalTitle, _urmalGroupRows, _urmalGroupNames = _urmalGroup[1]
                    null height urmk_px(12)
                    add urmk_word(_urmalTitle.replace("{", "{{"), style='urmk_s_medium')
                    use urmal_rows(_urmalGroupRows)
            else:
                use urmal_rows(_urmalRows)
            null height urmk_px(16)
            side 'c r':
                xfill True
                if _urmalStopped:
                    text "Skipping stopped." style 'urmk_m' color urmk_colour('ink-muted') yalign 0.5 substitute False
                else:
                    null
                # one row as drawn; each further name a row above it
                vbox:
                    spacing urmk_px(8)
                    for _urmalName index _urmalName in _urmalNames[:-1]:
                        hbox:
                            xalign 1.0
                            use urmk_button("Stop alerting for " + urmal_name_words(_urmalName), Function(urmal_stop, _urmalName), 'quiet')
                    hbox:
                        xalign 1.0
                        spacing urmk_px(8)
                        for _urmalName index _urmalName in _urmalNames[-1:]:
                            use urmk_button("Stop alerting for " + urmal_name_words(_urmalName), Function(urmal_stop, _urmalName), 'quiet')
                        use urmk_button("OK", Function(urmal_close), 'main')

screen urmal_rows(rows):
    for _urmalRow index _urmalRow[0] in enumerate(rows):
        $ _urmalWhat, _urmalVerdict, _urmalTone = _urmalRow[1]
        null height urmk_px(8)
        hbox:
            box_wrap True
            spacing urmk_px(12)
            add urmk_word(_urmalWhat.replace("{", "{{") + u" –", style='urmk_m', yalign=0.5)
            use urmk_chip(_urmalVerdict, _urmalTone)
