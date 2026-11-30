# The Round 4 corner card. The model keeps native and forecast actions
# distinct. Buttons here only consume input over the card.
screen urm_corner():
    zorder -1
    default _urmcAt = None
    $ pointed = GetTooltip("urm_corner")
    $ cards = urm_corner_view()
    $ edge = _urmn_px(12)
    $ top = _urmn_top()
    if cards:
        $ filter_frame = _urmn_filter_frame() if cards[0][0] == "choices" else None
        if filter_frame is not None:
            add filter_frame
        $ kinds = tuple(c[0] for c in cards)
        $ minimized = urm_corner_minimized()
        $ spot = urm_corner_spot(kinds)
        $ about = urm_corner_key(kinds)
        $ beside = urm_corner_beside(kinds, max(c[1] for c in cards))
        if spot and not minimized:
            fixed:
                xysize (spot[2], spot[3])
                xalign 1.0
                xoffset -edge
                ypos top
                fixed:
                    xysize (spot[2], 2)
                    add Tile(urm_corner_dash(True))
                fixed:
                    xysize (spot[2], 2)
                    yalign 1.0
                    add Tile(urm_corner_dash(True))
                fixed:
                    xysize (2, spot[3])
                    add Tile(urm_corner_dash(False))
                fixed:
                    xysize (2, spot[3])
                    xalign 1.0
                    add Tile(urm_corner_dash(False))
        for place index place in (urm_corner_place(about, spot, None),):
            drag:
                at urm_corner_keep_in(0 if spot else top)
                drag_name urm_corner_drag_name(kinds)
                draggable (about is not None and not minimized)
                droppable False
                focus_mask None
                drag_handle (0, 0, _urmn_px(65), _urmn_px(34))
                dragged urm_corner_dropped
                if spot:
                    xalign spot[0]
                    yalign spot[1]
                else:
                    xalign 1.0
                    xoffset -edge
                    ypos top
                vbox:
                    spacing _urmn_px(16)
                    for card index card[0] in cards:
                        if minimized:
                            # Preserve the stack's alignment and drag position
                            # while only the selected header control can take input.
                            fixed:
                                xysize (card[1], card[2])
                                xalign 1.0
                                if card[0] == (minimized if minimized in kinds else kinds[0]):
                                    use urm_corner_restore(card, pointed)
                        else:
                            use urm_corner_card(card, beside, _urmcAt, pointed)

screen urm_corner_restore(card, pointed):
    $ label = "Expand notifications"
    $ size = _urmn_px(20)
    $ mark = _urmn_px(8)
    $ x, y, w, h = next(part[1:5] for part in card[7] if part[0] == "word" and part[8] and part[8][0] == "minimize")
    $ bx, by = x + (w - size) // 2, y + (h - size) // 2
    $ glass, (left, top, right, bottom) = _urmn_shell(URMK_NOTICE_SHELL["restore-radius"])
    fixed:
        xpos (bx - left)
        ypos (by - top)
        xysize (size + left + right, size + top + bottom)
        add glass
    button:
        style "urmk_button"
        xpos bx
        ypos by
        xysize (size, size)
        padding (0, 0)
        alt label
        tooltip urmk_tip_words(label)
        action Function(_urmn_set_minimized)
        fixed:
            align (0.5, 0.5)
            xysize (mark, mark)
            add urmk_ring(urmk_colour("notice-link-hover" if pointed == label else "notice-restore-ink"), 0, max(1, _urmn_px(URMK_NOTICE_SHELL["restore-stroke"])))
    if pointed == label:
        $ tw, th, _baseline, tip = _urmn_text(label, "tool")
        $ pad = _urmn_px(4)
        fixed:
            xpos (bx + size - tw - pad * 2)
            ypos (by + size + pad)
            xysize (tw + pad * 2, th + pad * 2)
            add urmk_pill(urmk_colour("notice-restore-fill"), pad)
            add tip align (0.5, 0.5)

screen urm_corner_card(card, beside, marked, pointed):
    $ kind, width, height, header_h, body_h, viewport_h, full_h, header, body, footer = card
    $ note_key = _urmm_note_key(kind)
    $ glass, (left, top, right, bottom) = _urmn_shell()
    fixed:
        xysize (width, height)
        xalign 1.0
        fixed:
            xpos -left
            ypos -top
            xysize (width + left + right, height + top + bottom)
            add glass
        button:
            style "urmk_button"
            ypos header_h
            xysize (width, height - header_h)
            action NullAction()
        button:
            style "urmk_button"
            xpos _urmn_px(65)
            xysize (width - _urmn_px(65), header_h)
            action NullAction()
        fixed:
            xysize (width, header_h)
            use urm_corner_parts(header, kind, beside, note_key, marked, pointed)
        if viewport_h < body_h - header_h:
            viewport:
                xysize (width, viewport_h)
                ypos header_h
                draggable True
                mousewheel True
                fixed:
                    xysize (width, body_h - header_h)
                    use urm_corner_parts(body, kind, beside, note_key, marked, pointed, -header_h)
        else:
            fixed:
                xysize (width, body_h)
                use urm_corner_parts(body, kind, beside, note_key, marked, pointed)
        fixed:
            ypos (height - (full_h - body_h))
            xysize (width, full_h - body_h)
            use urm_corner_parts(footer, kind, beside, note_key, marked, pointed)

screen urm_corner_parts(parts, kind, beside, note_key, marked, pointed, offset=0):
    for keyed index keyed[0] in enumerate(parts):
        $ item = keyed[1]
        if item[0] == "box":
            $ _cmd, x, y, w, h, fill, radius = item
            fixed:
                xpos x
                ypos (y + offset)
                xysize (w, h)
                if radius:
                    add urmk_pill(fill, max(1, _urmn_px(radius)))
                else:
                    add Solid(fill)
        elif item[0] == "word":
            $ _cmd, x, y, w, h, role, dim, legend, task, label = item
            $ word = _urmn_text(label, role, dim, legend)[3]
            if task:
                $ heading = task[0] in ("row", "inspect")
                $ button_width = max(w, task[2] - x) if heading and len(task) == 3 else w
                $ mute_tip = "Mute this notification" if task[0] == "mute" else None
                $ tip = _urmn_row_tip(kind, task[1]) if heading else mute_tip
                if button_width > w:
                    # The pointer can cross the space to Take without
                    # enlarging the caption's keyboard focus rectangle.
                    button:
                        style "urmk_button"
                        xpos (x + w)
                        ypos (y + offset)
                        xysize (button_width - w, h)
                        keyboard_focus False
                        tooltip urmk_tip_words(tip)
                        action NullAction()
                button:
                    style "urmk_button"
                    xpos x
                    ypos (y + offset)
                    xysize (w, h)
                    alt ("Minimize notifications" if task[0] == "minimize" else label)
                    tooltip urmk_tip_words(tip)
                    padding (0, 0)
                    hover_background (None if heading else urmk_colour("notice-row-hover"))
                    action _urmn_action(task, beside, note_key)
                    add word
                if mute_tip and pointed == mute_tip:
                    $ tip_w, tip_h, _baseline, tip_word = _urmn_text(mute_tip, "tool")
                    fixed:
                        xpos max(0, x + w - tip_w)
                        ypos (y + h + _urmn_px(3))
                        xysize (tip_w, tip_h)
                        add tip_word
            else:
                add word xpos x ypos (y + offset)
        else:
            $ _cmd, _kind, at, accepted, x, y, queued, action_word = item
            $ tip = _urmn_row_tip(kind, at)
            $ showing = queued or marked == (kind, at) or pointed == tip
            $ w, h, baseline, word = _urmn_text(action_word, "tool")
            $ command = Function(_urmn_cancel_take, accepted, at) if queued else Function(urm_corner_take, kind, at, accepted)
            button:
                style "urmk_button"
                xpos (x - w)
                ypos (y - baseline + offset - _urmn_px(2))
                xysize (w, h)
                alt ("Cancel queued Take" if queued else "Take")
                tooltip urmk_tip_words(tip)
                padding (0, 0)
                hover_background urmk_colour("notice-row-hover")
                action (command if showing else NullAction())
                if showing:
                    add word


screen urm_corner_mute(notification, title, cue):
    modal True
    zorder 1050
    key 'K_ESCAPE' action Function(urm_corner_mute_close)
    key 'game_menu' action Function(urm_corner_mute_close)
    use urmk_backdrop(scrim=urmk_colour('scrim'))
    use urmk_window('window', xa=0.5, ya=0.5, width=460, pad=(24, 22)):
        vbox:
            xfill True
            spacing urmk_px(10)
            add urmk_word('Mute this notification?', style='urmk_l')
            add urmk_word('You can unmute it in Alerts & Mutes.', style='urmk_s', color=urmk_colour('ink-muted'))
            hbox:
                xalign 1.0
                spacing urmk_px(8)
                use urmk_button('No', Function(urm_corner_mute_close), 'plain', 'small')
                use urmk_button('Yes', Function(urm_corner_mute_close, notification, title, cue), 'main', 'small')
