# Quick access (92_quick in game_fixes): a slim tray of icon buttons. The
# URM+ button draws it under itself, in its own drag (_urm_under, 17_hub),
# so it moves with the button. It holds nothing of its own: a save keeps
# the scope of the screen shown.
screen urmq_tray():
    $ _urmqB = urmq_buttons()
    $ _urmqH = urmq_height()
    $ _urmqE = max(1, urmk_px(1))
    $ _urmqCoverage = urmq_coverage_words(*urmq_coverage()) if urmq_coverage_on() else None
    $ _urmqLayout = urmq_coverage_layout(_urmqCoverage) if _urmqCoverage else None
    fixed:
        fit_first True
        xoffset urmq_pill_offset(len(_urmqB), _urmqLayout[0] if _urmqLayout else 0)
        # a hairline edge around the tray's glass surface
        frame:
            style 'urmk_frame'
            foreground urmk_ring(urmk_colour('glass-rim'), _urmqH // 2, _urmqE)
            ysize _urmqH
            padding (_urmqE, _urmqE)
            frame:
                style 'urmk_frame'
                background urmk_glass_pill(_urmqH // 2 - _urmqE)
                yfill True
                padding (urmq_px('pad') - _urmqE, urmq_px('pad') - _urmqE)
                hbox:
                    spacing urmq_px('space')
                    if _urmqCoverage:
                        use urmq_coverage_slot(_urmqCoverage, _urmqLayout, bool(_urmqB))
                    for _urmqRow index _urmqRow[0] in _urmqB:
                        $ _urmqN, _urmqI, _urmqL, _urmqA, _urmqR = _urmqRow
                        use urmq_one(_urmqN, _urmqI, _urmqL, _urmqA, _urmqR)
        # a middle click on a button of the tray is taken here (92_quick),
        # inside fixed: after frame: so hovering adds no vbox child or gap
        if urmq_pointed():
            key 'mouseup_2' action Function(urmq_middle)
        if _urm_builtins.any(button[0] == 'spot_pins' for button in _urmqB):
            add _URMQPinInput()
        $ _urmqT = urmq_tip()
        if _urmqT:
            $ _urmqTX, _urmqTXA, _urmqTXO, _urmqTY, _urmqTYA, _urmqTYO, _urmqTW = urmq_tip_place(_urmqT, len(_urmqB), _urmqLayout[0] if _urmqLayout else 0)
            frame:
                style 'urmk_frame'
                xpos _urmqTX
                xanchor _urmqTXA
                xoffset _urmqTXO
                ypos _urmqTY
                yanchor _urmqTYA
                yoffset _urmqTYO
                use urmk_window('bubble', xa=0.0, pad=(12, 4)):
                    add urmk_word(_urmqT, style='urmk_s', xmaximum=_urmqTW, language='unicode', layout='greedy')

screen urmq_coverage_slot(words, layout, divider):
    $ _urmqUpper, _urmqLower, _urmqPercent, _urmqSession = words
    $ _urmqW, _urmqFraction, _urmqPad, _urmqGap, _urmqSmall, _urmqLarge = layout
    $ _urmqRule = max(1, urmk_px(1))
    fixed:
        xysize (_urmqW, urmq_px('button'))
        if _urmqLower:
            fixed:
                xpos _urmqPad
                xysize (_urmqFraction, urmq_px('button'))
                add urmk_word(_urmqUpper, style='urmk_s', size=_urmqSmall, xalign=0.5, yalign=0.0)
                frame:
                    style 'urmk_frame'
                    background Solid(urmk_colour('divider'))
                    xysize (_urmqFraction, _urmqRule)
                    yalign 0.5
                add urmk_word(_urmqLower, style='urmk_s', size=_urmqSmall, xalign=0.5, yalign=1.0)
            if _urmqPercent or _urmqSession:
                fixed:
                    xpos _urmqPad + _urmqFraction + _urmqGap
                    xysize (_urmqW - 2 * _urmqPad - _urmqFraction - _urmqGap, urmq_px('button'))
                    if _urmqPercent:
                        add urmk_word(_urmqPercent, style='urmk_s_medium', size=_urmqLarge, yalign=0.0 if _urmqSession else 0.5)
                    if _urmqSession:
                        add urmk_word(_urmqSession, style='urmk_s', size=_urmqSmall, color=urmk_colour('ink-muted'), yalign=1.0 if _urmqPercent else 0.5)
        else:
            add urmk_word(_urmqUpper, style='urmk_s', size=_urmqSmall, align=(0.5, 0.5))
        if divider:
            frame:
                style 'urmk_frame'
                background Solid(urmk_colour('divider'))
                xysize (_urmqRule, urmk_px(22))
                align (1.0, 0.5)
        if urmq_coverage_busy():
            add urmk_worker_pump(urmq_coverage_busy)

# One button: a thin icon, muted; pointed at, a soft pill and brighter;
# lit (on), the icon in the accent with a short accent line under it. A
# right click runs `right` (it never opens the game's menu).
screen urmq_one(name, icon, lit, action, right):
    $ _urmqS = urmq_px('button')
    $ _urmqLW, _urmqLH = URMQ['lit']
    $ _urmqPinWords = _urm_quick_toggle(name).tip() if name == 'spot_pins' else None
    button:
        style 'urmk_button'
        xysize (_urmqS, _urmqS)
        hover_background urmk_pill(urmk_colour('hover'), _urmqS // 2)
        action action
        alternate right
        if name == 'story_line':
            tooltip urmk_tip_words(URMK_STORY_WORDS)
            alt URMK_STORY_WORDS
        if _urmqPinWords:
            tooltip urmk_tip_words(_urmqPinWords)
            alt _urmqPinWords
        hovered Function(urmq_redraw)
        unhovered Function(urmq_redraw)
        if name == 'spot_pins':
            $ _urmqPinBadge = urmk_px(URMK_QUICK_PIN_BADGE * urmk_look.text)
            fixed:
                xysize (_urmqS, _urmqS)
                frame:
                    style 'urmk_frame'
                    background urmk_pill(urmk_colour('quick-pins-shown' if lit else 'quick-pins-hidden'), _urmqPinBadge // 2)
                    xysize (_urmqPinBadge, _urmqPinBadge)
                    align (0.5, 0.5)
                add urmk_word(icon, style='urmk_icon', size=urmq_px('icon'), color=urmk_colour('quick-pins-ink'), align=(0.5, 0.5))
        else:
            add urmk_word(icon, style='urmk_icon', size=urmq_px('icon'), color=urmk_colour('accent-ink' if lit else 'ink-muted'), hover_color=urmk_colour('accent-ink' if lit else 'ink'), align=(0.5, 0.5))
            if lit:
                frame:
                    style 'urmk_frame'
                    background urmk_pill(urmk_colour('accent-ink'), max(1, urmk_px(_urmqLH)) // 2)
                    xysize (urmk_px(_urmqLW), max(1, urmk_px(_urmqLH)))
                    xalign 0.5
                    yalign 1.0
