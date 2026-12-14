# ---------------------------------------------------------------------------
# Clickable spots: a numbered pin on each, blinking; a new one stops skipping
# ---------------------------------------------------------------------------
#
# Point-and-click scenes hide what can be clicked: a car that only shows
# "EXAMINE" under the mouse, a note on the floor. Every clickable spot in the
# scene gets a small numbered dot that blinks for as long as it is on screen
# (DECISIONS.md, 2026-11-21: 1b, 2c), and a spot that appears while the
# player is skipping stops the skip, also in the middle of dialogue.
#
# Where the spots come from: the engine's own list of everything clickable,
# renpy.display.focus.focus_list, rebuilt with each spot's box on screen by
# take_focuses() after every frame is drawn - the list the mouse is matched
# against (FINDINGS.md, "Every clickable spot"). Whatever a game builds its
# spots from (imagebutton, button, imagemap hotspots) is in it; a button with
# no action, an insensitive one and a hover-only mousearea are not. A screen
# shown over the scene as modal empties the list below it, so URM's own
# windows hide the pins of the scene under them.
#
# Where a spot is: its box, except for a button clickable only where its
# picture is painted (focus_mask): the list gives the whole picture's box,
# often the full screen, so the spot is where the picture has ink
# (_urmpin_ink).
#
# Not every button is a spot (_urmpin_is_spot, _urmpin_ui_screen): a spot is
# one the player might miss, in the scene. Left out are
#   - menus: the main menu and the game menu
#   - the game's interface screens: dialogue, choices, the quick menu, the
#     standard screens by name, and every screen the game shows at all times
#     (config.overlay_screens: quick menus, stat bars, a phone icon)
#   - a screen on show as _URMPIN_LINES new lines of dialogue in a row
#     begin (two said in full, the third starting; a line gone back over
#     is not new): a row
#     of icons the game shows the ordinary way and keeps while the story
#     goes on (DECISIONS.md, 2026-11-21, 1c). Its pins show until then; once
#     known it stays known in the game's persistent data (_urmpin_line), so
#     it never blinks or stops a skip again, also after the game closes. A
#     hotspot scene waits for a click, so the story does not go on under it;
#     a room shown and talked through first is forgotten again once the
#     game waits on it with no line running (call screen, _urmpin_waited;
#     DECISIONS.md, 2026-11-21, 1b).
#   - phone screens (a phone the game shows is its own menu, not the scene)
#   - URM's and URM+'s screens (their names, URM's layer)
#   - a spot covering most of the screen (click anywhere to go on)
#   - a button that is only words: its words already say it is clickable
#     (an empty text button, an invisible spot some games use, stays)
#
# Skipping: the check runs right after take_focuses(), which every
# interaction runs on its first frame, before any event - so the skip is
# stopped before the line it is on would advance. It stops the way the
# engine's own say behaviour does (config.skipping = None plus
# restart_interaction). Only a spot that was not there one frame earlier
# stops it: a player who starts skipping with spots on screen keeps
# skipping. A spot is known by the line of the screen that makes it and the
# picture it shows (_urmpin_key), not by its box: one that moves stays the
# same spot, one that takes another's place is new. Transitions do not run
# while skipping, so a spot never blinks out and back in during a skip.
# A fast skip (to the next choice) draws no frame for the lines it passes:
# each one only calls config.fast_skipping_callbacks. There, a screen of the
# scene that is new since the last frame turns the fast skip into a normal
# one, so the next line is drawn: spots on it stop the skip there, and
# without spots the fast skip goes on (_urmpin_fast).
#
# The pins are drawn on the overlay layer (config.overlay_functions, in
# every engine 7.3.5 - 8.5 and hidden in menus), one frame behind the list:
# a change in the spots redraws them at once.

init 999 python:

    import sys as _urmpin_sys
    import pygame_sdl2 as _urmpin_pygame

    # The game's interface screens, by the names Ren'Py's own screens.rpy
    # gives them.
    _URMPIN_UI = frozenset((
        "say", "choice", "nvl", "nvl_choice", "input", "confirm", "yesno_prompt",
        "notify", "skip_indicator", "quick_menu", "ctc", "bubble",
        "main_menu", "game_menu", "navigation", "file_slots", "save", "load",
        "preferences", "history", "help", "about", "keyboard_help",
        "mouse_help", "gamepad_help"))

    # Part of the screen a spot may cover and still be a spot.
    _URMPIN_MOST = 0.75
    # Lines of dialogue a screen stays up through to count as interface.
    _URMPIN_LINES = 3
    # One blink, in seconds.
    _URMPIN_PULSE = 1.2

    # The pin's number: DejaVu Sans Bold, which every Ren'Py ships, drawn
    # unhinted with the FreeType shaper in every engine (8.x's HarfBuzz
    # shaper places glyphs differently; hinting snaps them by size). Then a
    # digit's box is 0.70 of the type size wide, and its ink stands in from
    # the box's left, right, top and bottom by these parts of the type size
    # (measured 7.3.5 - 8.5, the box 1.165 high). The number is placed by
    # its ink, not by its box.
    _URMPIN_STYLE = python_dict()
    for _urmpin_prop, _urmpin_value in (("shaper", "freetype"), ("hinting", "none")):
        if _urmpin_prop in getattr(renpy.style, "prefixed_all_properties", ()):
            _URMPIN_STYLE[_urmpin_prop] = _urmpin_value

    class _URMPinState(python_object):
        def __init__(self):
            self.spots = ()             # ((x, y, w, h), ...), in reading order
            self.keys = frozenset()     # _urmpin_key of each spot
            self.shown = frozenset()    # (layer, tag) of the screens shown
            self.slowed = False         # a fast skip made normal for a frame
            self.hidden = False         # only the pin overlay, for this launch
            self.inks = python_dict()   # picture -> where it has ink
            self.lines = python_dict()  # (layer, tag) -> lines it stayed up through
            self.targets = ()

    _urmpin_st = _URMPinState()
    # Rebind when an action is tried. The native store log saves and rolls
    # back that immutable value and cleans the slot for a new game or old save.
    _urmpin_tried = frozenset()
    _URMPIN_BUTTON_EVENT = vars(renpy.display.behavior.Button)["event"]
    _URMPIN_ACTION_ATOMS = (type(None), type(True), type(0), type(1 << 70), type(0.0), type(u""), type(b""))

    def _urmpin_known():
        """(layer, tag) of the screens known as interface for this game:
        kept in its persistent data, so they stay known after it closes."""

        return getattr(renpy.game.persistent, "_urmpin_ui", None) or frozenset()

    def _urmpin_ui_screen(screen, always, known):
        """True when the screen is not part of the scene."""

        if screen is None:
            return True
        if getattr(screen, "layer", None) == _urmi_layer:
            return True
        if (getattr(screen, "layer", None), getattr(screen, "tag", None)) in known:
            return True
        names = python_list(getattr(screen, "screen_name", None) or ())[:1]
        tag = getattr(screen, "tag", None)
        if tag:
            names.append(tag)
        for name in names:
            low = str(name).lower()
            if name in _URMPIN_UI or name in always:
                return True
            if low.startswith("urm") or "phone" in low:
                return True
        return False

    def _urmpin_mask_picture(widget):
        """The picture a focus_mask button is clickable on, or None."""

        style = widget.style
        mask = getattr(style, "focus_mask", None)
        if not mask:
            return None
        found = mask
        if mask is True:
            # what the button shows now: an imagebutton's picture for its
            # state (get_child), or a button's child
            shows = getattr(widget, "get_child", None)
            found = shows() if shows is not None else None
            found = found or getattr(style, "child", None) or getattr(widget, "child", None)
        for _depth in range(8):
            if found is None or isinstance(found, renpy.display.im.ImageBase):
                return found
            target = getattr(found, "target", None)
            if target is None and hasattr(found, "find_target"):
                found.find_target()
                target = getattr(found, "target", None)
            found = target if target is not None else getattr(found, "child", None)
        return None

    def _urmpin_ink(widget, box):
        """Where on screen the button can be clicked: its box, or for a
        focus_mask button the part of its picture that has ink. None when
        the picture has no ink at all."""

        try:
            picture = _urmpin_mask_picture(widget)
            if picture is None:
                return box
            inks = _urmpin_st.inks
            found = inks.get(picture)
            if found is None:
                # Decoded here once per picture (the renderer keeps only its
                # texture); then kept in inks.
                surf = picture.load()
                sw, sh = surf.get_size()
                r = surf.get_bounding_rect()
                found = (sw, sh, r.x, r.y, r.w, r.h)
                inks[picture] = found
            sw, sh, rx, ry, rw, rh = found
            if not rw or not rh:
                return None
            x, y, w, h = box
            fx, fy = w / float(sw), h / float(sh)
            return (x + rx * fx, y + ry * fy, rw * fx, rh * fy)
        except Exception:
            return box

    def _urmpin_look(widget):
        """What a button shows when idle, as a value that stays the same
        from frame to frame: an image's name, or a picture's identity."""

        states = getattr(widget, "state_children", None)
        d = states.get("idle_") if states else None
        if d is None:
            d = getattr(widget, "child", None)
        for _depth in range(8):
            if d is None:
                return None
            if isinstance(d, renpy.display.image.ImageReference) and getattr(d, "name", None):
                return ("image",) + tuple(d.name)
            if isinstance(d, renpy.display.im.ImageBase):
                return ("im", d.identity)
            d = getattr(d, "target", None) or getattr(d, "child", None)
        return None

    def _urmpin_key(screen, widget):
        """Which spot this is, the same while it moves: its screen, the line
        of the screen's code that makes it, and its picture."""

        return (getattr(screen, "layer", None), getattr(screen, "tag", None),
                getattr(widget, "_location", None), _urmpin_look(widget))

    def _urmpin_is_spot(focus):
        if focus.x is None or not focus.w or not focus.h:
            return False
        widget = focus.widget
        if not isinstance(widget, renpy.display.behavior.Button):
            return False
        child = getattr(widget, "child", None)
        if isinstance(child, renpy.text.text.Text):
            # Words on show say it is clickable; an empty text button is an
            # invisible spot.
            words = getattr(child, "text", None) or ()
            if u"".join(w for w in words if isinstance(w, basestring)).strip():
                return False
        return True

    def _urmpin_find(focuses):
        """Ordered boxes, skip identities, and the native target for each box."""

        store = renpy.store
        if getattr(store, "_menu", False) or getattr(store, "main_menu", False):
            return (), frozenset(), ()
        width, height = config.screen_width, config.screen_height
        most = _URMPIN_MOST * width * height
        always = frozenset(getattr(config, "overlay_screens", ()) or ())
        known = _urmpin_known()
        verdict = python_dict()
        boxes = python_dict()
        alike = python_dict()
        occurrences = python_dict()
        for focus in focuses:
            if not _urmpin_is_spot(focus):
                continue
            screen = focus.screen
            if id(screen) not in verdict:
                verdict[id(screen)] = _urmpin_ui_screen(screen, always, known)
            if verdict[id(screen)]:
                continue
            ink = _urmpin_ink(focus.widget, (focus.x, focus.y, focus.w, focus.h))
            if ink is None or ink[2] * ink[3] >= most:
                continue
            box = tuple(int(round(v)) for v in ink)
            widget = focus.widget
            key = _urmpin_key(screen, widget)
            alike.setdefault(key, python_set()).add(box)
            site = key[:3]
            occurrences[site] = occurrences.get(site, 0) + 1
            if box not in boxes:
                boxes[box] = (widget, screen, focus.arg, widget.clicked, site)
            elif boxes[box] is not None and boxes[box][0] is not widget:
                # One pin marking indistinguishable extents gives no exact target.
                boxes[box] = None
        keys = python_set()
        for key, held in alike.items():
            for n in range(len(held)):
                keys.add(key + (n,))
        row = height / 12.0
        spots = tuple(sorted(boxes, key=lambda b: (int((b[1] + b[3] / 2.0) / row), b[0] + b[2] / 2.0)))
        targets = tuple(boxes[b][:4] + (boxes[b][4] if occurrences[boxes[b][4]] == 1 else None,)
                        if boxes[b] is not None else None for b in spots)
        return spots, frozenset(keys), targets

    def _urmpin_same_target(a, b):
        return a is b or (a is not None and b is not None and a[0] is b[0]
                          and a[1] is b[1] and a[2] is b[2] and a[3] is b[3] and a[4] == b[4])

    def _urmpin_action_value(value, depth=0):
        """Copy only stable stock-action arguments, without calling game code."""
        kind = type(value)
        if kind is type(0.0):
            return ("float", value.hex()) if value == value else None
        if kind in _URMPIN_ACTION_ATOMS:
            return (kind.__name__, value)
        if kind is tuple and depth < 3 and len(value) <= 16:
            parts = tuple(_urmpin_action_value(v, depth + 1) for v in value)
            if None not in parts:
                return ("tuple", parts)
        return None

    def _urmpin_action_key(action, depth=0):
        kind = type(action)
        store = renpy.store
        if kind in (tuple, _urm_builtins.list, renpy.python.RevertableList) and depth < 2 and 0 < len(action) <= 16:
            children = tuple(_urmpin_action_key(child, depth + 1) for child in action)
            return ("actions", children) if None not in children else None
        name = kind.__name__
        if name not in ("Return", "Jump", "Call", "SetField", "SetVariable") or kind is not getattr(store, name, None):
            return None
        method = getattr(kind, "__call__", None)
        method = getattr(method, "__func__", method)
        code = getattr(method, "__code__", None)
        if code is None:
            return None
        source = code.co_filename.replace("\\", "/")
        if name in ("SetField", "SetVariable"):
            if (not source.endswith("renpy/common/00action_data.rpy") or action.object is not store
                    or action.kind not in ("variable", "global variable") or not isinstance(action.field, basestring)
                    or "." in action.field):
                return None
            name = "SetVariable"
            args = (action.field, action.value)
        elif source.endswith("renpy/common/00action_control.rpy"):
            if name == "Return":
                args = (action.value,)
            elif name == "Jump":
                args = (action.label,)
            else:
                if action.kwargs:
                    return None
                args = (action.label, action.args)
        else:
            return None
        parts = _urmpin_action_value(args)
        return (name, parts) if parts is not None else None

    def _urmpin_target_action(target):
        if target is None:
            return None
        widget, _screen, _arg, action, _site = target
        return _urmpin_action_key(action) if widget.clicked is action else None

    def _urmpin_receipt(target, action_key):
        if action_key is None:
            return None
        site = target[4]
        return (site, action_key) if site is not None and site[2] is not None else None

    def _urmpin_observe(original):
        # The two native Button.event implementations call behavior.run
        # from handle_click, after locking, sensitivity and input checks.
        # Witness that call, including actions that end the interaction.
        code = _URMPIN_BUTTON_EVENT.__code__
        click_code = next((c for c in code.co_consts if getattr(c, "co_name", None) == "handle_click"), None)

        def run(action, *args, **kwargs):
            st = renpy.store._urmpin_st
            if click_code is not None and st.targets:
                frame = _urmpin_sys._getframe(1)
                if frame.f_code is click_code and frame.f_back.f_code is code:
                    widget = frame.f_back.f_locals["self"]
                    for target in st.targets:
                        if target is not None and target[0] is widget and target[3] is action:
                            receipt = _urmpin_receipt(target, _urmpin_target_action(target))
                            if receipt is not None:
                                store = renpy.store
                                tried = getattr(store, "_urmpin_tried", frozenset())
                                if not store._in_replay and receipt not in tried:
                                    store._urmpin_tried = tried | frozenset((receipt,))
                                    renpy.redraw(_urmpin_view, 0)
                            break
            return original(action, *args, **kwargs)

        return run

    def _urmpin_displayed(frame, offset, spot, target, action_key, x, y):
        """Verify the numbered pin and button in the current native paint.

        A render assembled outside the current frame proves nothing about
        what was shown. A click-through picture can cover the target even
        when the native hit test can still find it.
        """
        render_type = renpy.Render
        widget = target[0]
        work = [(frame, x, y)]
        pin_seen = False
        remaining = 512
        while work and remaining:
            remaining -= 1
            paint, px, py = work.pop()
            w, h = paint.get_size()
            if not (0 <= px < w and 0 <= py < h):
                continue
            if not isinstance(paint, render_type):
                return False
            if paint.alpha <= 0:
                continue
            owners = paint.render_of or ()
            pins = next((owner for owner in owners if isinstance(owner, _URMPinPaint)), None)
            if pins is not None:
                if offset >= len(pins.snapshots):
                    return False
                painted_spot, painted_target, painted_action = pins.snapshots[offset]
                _pin, (left, top) = pins.pins[offset]
                if (painted_spot != spot or not _urmpin_same_target(target, painted_target)
                        or painted_action != action_key
                        or not (left <= px < left + pins.side and top <= py < top + pins.side)):
                    return False
                # The overlay paints the discs over one another. Intersecting
                # bounds can hide a number even when both buttons still take focus.
                if _urm_builtins.any(i != offset and abs(l - left) < pins.side and abs(t - top) < pins.side
                                     for i, (_other, (l, t)) in enumerate(pins.pins)):
                    return False
                pin_seen = True
                continue
            if _urm_builtins.any(owner is widget for owner in owners):
                return pin_seen
            for child, left, top, _focus, _main in paint.children:
                cx, cy = px - left, py - top
                if paint.forward:
                    cx, cy = paint.forward.transform(cx, cy)
                work.append((child, cx, cy))
        return False

    def _urmpin_native_target(ev, number):
        st = _urmpin_st
        if not _urmpin_visible() or number > len(st.targets):
            return None
        offset = number - 1
        target = st.targets[offset]
        action_key = _urmpin_target_action(target)
        if action_key is None:
            return None
        widget, screen, arg, _action, _site = target
        behavior = renpy.display.behavior
        focus = renpy.display.focus
        native = widget.event
        if (getattr(native, "__func__", native) is not _URMPIN_BUTTON_EVENT
                or widget.locked or not widget.focusable
                or focus.get_grab() is not None
                or _urm_builtins.any(key is not None and behavior.map_event(ev, key)
                                     for key in (widget.keysym, widget.alternate_keysym))):
            return None
        store = renpy.store
        frame = renpy.display.render.screen_render
        if (store._menu or store.main_menu or renpy.game.interface.restart_interaction
                or frame is None or frame.text_input or screen.screen.sensitive != "True"
                or (getattr(behavior, "input_values", ()) and behavior.input_value_active)
                or isinstance(focus.get_focused(), behavior.Input)
                or renpy.get_screen(screen.tag, layer=screen.layer) is not screen
                or _urm_builtins.any(behavior.map_event(ev, key) for key in config.keymap)):
            return None
        spot = st.spots[offset]
        x, y, w, h = spot
        x, y = int(x + w / 2.0), int(y + h / 2.0)
        try:
            hit = renpy.display.render.focus_at_point(x, y)
            if (hit is not None and hit.widget is widget and hit.arg is arg and hit.screen is screen
                    and _urmpin_displayed(frame, offset, spot, target, action_key, x, y)):
                return widget, screen
        except (renpy.display.layout.IgnoreLayers, AttributeError, TypeError, ValueError):
            pass
        return None

    def _urmpin_keys(original):
        # The engine calls this after the root has offered the event to the
        # game's keyboard bindings, text input and modal screens.
        pg = _urmpin_pygame
        modifiers = pg.KMOD_ALT | pg.KMOD_CTRL | pg.KMOD_SHIFT | pg.KMOD_META

        def key_handler(ev):
            result = original(ev)
            if (result is not None or ev.type != pg.KEYDOWN or not pg.K_1 <= ev.key <= pg.K_9
                    or ev.mod & modifiers or getattr(ev, "repeat", False)):
                return result
            number = ev.key - pg.K_0
            target = _urmpin_native_target(ev, number)
            if target is None:
                return result
            widget, screen = target
            # Bind the real event to this one stock button for its dispatch.
            # Button.event owns native sensitivity, sound, return and flow.
            old = widget.keysym
            screens = renpy.display.screen
            screens.push_current_screen(screen)
            widget.keysym = "K_%d" % number
            try:
                return widget.event(ev, -1, -1, 0)
            finally:
                widget.keysym = old
                screens.pop_current_screen()

        return key_handler

    def _urmpin_shown():
        """{(layer, tag): screen} of the screens shown in this context."""

        out = python_dict()
        try:
            for layer, entries in renpy.game.context().scene_lists.layers.items():
                for entry in entries:
                    d = getattr(entry, "displayable", None)
                    if isinstance(d, renpy.display.screen.ScreenDisplayable):
                        out[(layer, getattr(entry, "tag", None))] = d
        except Exception:
            pass
        return out

    def _urmpin_waited(shown):
        """A screen known as interface that the game now waits on, with no
        line running (call screen: shown for that one wait), is a room after
        all: forgotten, so its spots get pins again (DECISIONS.md,
        2026-11-21, 1b). A screen the game keeps up while it waits on
        another stays known."""

        known = _urmpin_known()
        back = frozenset(key for key, screen in shown.items()
                         if key in known and getattr(screen, "transient", False))
        if back:
            renpy.game.persistent._urmpin_ui = frozenset(known) - back

    def _urmpin_available():
        return bool(_urmpin_st.spots)

    def _urmpin_visible():
        return not _urmpin_st.hidden

    def _urmpin_toggle():
        if _urmpin_available():
            _urmpin_st.hidden = _urmpin_visible()
            renpy.redraw(_urmpin_view, 0)

    def _urmpin_tip():
        return "Hide clickable spot pins" if _urmpin_visible() else "Show clickable spot pins"

    def _urmpin_after_focus():
        st = _urmpin_st
        shown = _urmpin_shown()
        _urmpin_waited(shown)
        spots, keys, targets = _urmpin_find(renpy.display.focus.focus_list)
        stopped = False
        if config.skipping and (keys - st.keys):
            config.skipping = None
            renpy.restart_interaction()
            stopped = True
        if st.slowed:
            # The line a fast skip was slowed down for is drawn: no spot
            # stopped it, so the fast skip goes on.
            st.slowed = False
            if not stopped and config.skipping == "slow":
                config.skipping = "fast"
        st.keys = keys
        st.shown = frozenset(shown)
        targets_changed = len(targets) != len(st.targets) or not _urm_builtins.all(
            _urmpin_same_target(old, new) for old, new in zip(st.targets, targets))
        if spots != st.spots or targets_changed:
            availability_changed = bool(spots) != bool(st.spots)
            st.spots = spots
            st.targets = targets
            if _urmpin_visible():
                renpy.redraw(_urmpin_view, 0)
            if availability_changed and not stopped:
                _urm_quick_toggle_changed("spot_pins")

    def _urmpin_fast():
        """config.fast_skipping_callbacks: a line passed by a fast skip. A
        screen of the scene shown since the last frame may hold spots, and
        no frame is drawn to find them: skip the next line normally."""

        st = _urmpin_st
        if config.skipping != "fast":
            return
        always = frozenset(getattr(config, "overlay_screens", ()) or ())
        known = _urmpin_known()
        for key, screen in _urmpin_shown().items():
            if key not in st.shown and not _urmpin_ui_screen(screen, always, known):
                config.skipping = "slow"
                st.slowed = True
                return

    def _urmpin_line():
        """A line of dialogue begins, or a fast skip passes one: each screen
        of the scene that stayed up since the line before has stayed up
        through one more. One up through _URMPIN_LINES is the game's
        interface, kept in the game's persistent data."""

        st = _urmpin_st
        always = frozenset(getattr(config, "overlay_screens", ()) or ())
        known = _urmpin_known()
        lines = python_dict()
        new = python_list()
        for key, screen in _urmpin_shown().items():
            if _urmpin_ui_screen(screen, always, known):
                continue
            lines[key] = st.lines.get(key, 0) + 1
            if lines[key] >= _URMPIN_LINES:
                new.append(key)
        st.lines = lines
        if new:
            renpy.game.persistent._urmpin_ui = frozenset(known) | frozenset(new)

    def _urmpin_png(side, fill, ink, ring):
        """A round pin, `side` pixels square, as PNG bytes: `fill` inside a
        ring of `ink` `ring` pixels wide, its edges smoothed. Drawn here, so
        it is round and centred to the pixel in every engine (a font's dot
        sits where the font puts it: 6 px low at this size)."""

        import math
        import struct
        import zlib
        outer = side / 2.0 - 1.0
        inner = outer - ring
        rows = bytearray()
        for j in range(side):
            rows.append(0)
            dy = j + 0.5 - side / 2.0
            for i in range(side):
                dx = i + 0.5 - side / 2.0
                d = math.sqrt(dx * dx + dy * dy)
                a_out = min(1.0, max(0.0, outer - d + 0.5))
                a_in = min(1.0, max(0.0, inner - d + 0.5))
                if a_out <= 0.0:
                    rows.extend((0, 0, 0, 0))
                    continue
                k = a_in / a_out
                rows.extend([int(round(fill[c] * k + ink[c] * (1.0 - k))) for c in range(3)])
                rows.append(int(round(255 * a_out)))

        def chunk(kind, data):
            body = kind + data
            return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)

        return (bytes(bytearray((137, 80, 78, 71, 13, 10, 26, 10)))
                + chunk(b"IHDR", struct.pack(">IIBBBBB", side, side, 8, 6, 0, 0, 0))
                + chunk(b"IDAT", zlib.compress(bytes(rows))) + chunk(b"IEND", b""))

    class _URMPinPaint(renpy.Displayable):
        """A render owner for the pins and the action each one represented."""

        def __init__(self, pins, snapshots, side, alpha):
            renpy.Displayable.__init__(self)
            self.pins = pins
            self.snapshots = snapshots
            self.side = side
            self.alpha = alpha

        def render(self, width, height, st, at):
            rv = renpy.Render(width, height)
            for pin, pos in self.pins:
                rv.blit(renpy.render(pin, self.side, self.side, 0, 0), pos)
            rv.alpha = self.alpha
            return rv

    class _URMPinView(renpy.Displayable):
        """The pins: a numbered dot on the middle of each spot, blinking."""

        def __init__(self):
            renpy.Displayable.__init__(self)
            self.parts = python_dict()
            self.discs = python_dict()

        def side(self):
            """The dot's width on screen, from the game's height."""
            return max(28, int(config.screen_height / 20)) // 2 * 2

        def pin_of(self, n, side, tried=False):
            """One pin, `side` pixels square, as a displayable made once:
            the engine keeps its render from frame to frame."""

            fill = renpy.easy.color(urm_map_colour("warnBg"))
            ink = renpy.easy.color(urm_map_colour("warnText"))
            key = (n, side, tuple(fill), tuple(ink), tried)
            found = self.parts.get(key)
            if found is not None:
                return found
            # The dot, drawn at twice the size and shown at half: sharp on a
            # window up to twice the game's own size.
            disc_key = (side, tuple(fill), tuple(ink))
            disc = self.discs.get(disc_key)
            if disc is None:
                png = _urmpin_png(2 * side, fill, ink, max(2, side // 9))
                name = "urm_pin_%d_%s_%s.png" % (side, "".join("%02x" % c for c in fill),
                                                 "".join("%02x" % c for c in ink))
                disc = Transform(im.Data(png, name), zoom=0.5)
                self.discs[disc_key] = disc
            size = max(12, int(side * 0.55))
            text = Text(u"%d" % n, font=URMK_PIN_FONT, size=size, bold=False,
                        color=URMK_PIN_TRIED_INK if tried else urm_map_colour("warnText"), outlines=[], drop_shadow=None,
                        italic=False, underline=False, strikethrough=False,
                        kerning=0, layout="nobreak", text_align=0.5, **_URMPIN_STYLE)
            digits = [URMK_PIN_DIGIT_INSETS[d] for d in u"%d" % n]
            left = digits[0][0]
            right = len(digits) * URMK_PIN_DIGIT_ADVANCE - digits[-1][1]
            top = min(d[2] for d in digits)
            bottom = URMK_PIN_LINE_HEIGHT - max(d[3] for d in digits)
            # whole pixels: what every renderer draws alike
            at_x = int(round(side / 2.0 - (left + right) / 2.0 * size))
            at_y = int(round(side / 2.0 - (top + bottom) / 2.0 * size))
            found = renpy.display.layout.Fixed(xysize=(side, side))
            found.add(Transform(disc, xpos=0, ypos=0, xanchor=0, yanchor=0))
            found.add(Transform(text, xpos=at_x, ypos=at_y, xanchor=0, yanchor=0))
            self.parts[key] = found
            return found

        def pin(self, n, side, st, at, tried=False):
            return renpy.render(self.pin_of(n, side, tried), side, side, st, at)

        def render(self, width, height, st, at):
            current = _urmpin_st
            spots = current.spots
            if not spots or not _urmpin_visible():
                return renpy.Render(width, height)
            tried = () if renpy.store._in_replay else getattr(renpy.store, "_urmpin_tried", ())
            side = self.side()
            pins = python_list()
            snapshots = python_list()
            # A pin does not change with time (the blink is this render's
            # alpha): drawn at time 0, the engine draws each pin once.
            for number, spot in enumerate(spots, 1):
                x, y, w, h = spot
                target = current.targets[number - 1] if number <= len(current.targets) else None
                action_key = _urmpin_target_action(target) if number <= 9 or tried else None
                if number <= 9:
                    snapshots.append((spot, target, action_key))
                used = bool(tried and _urmpin_receipt(target, action_key) in tried)
                pos = (int(round(x + w / 2.0 - side / 2.0)), int(round(y + h / 2.0 - side / 2.0)))
                pins.append((self.pin_of(number, side, used), pos))
            # The blink: full, down to a third, and back, once a period.
            wave = 0.5 + 0.5 * __import__("math").cos(2 * 3.141592653589793 * (st % _URMPIN_PULSE) / _URMPIN_PULSE)
            paint = _URMPinPaint(tuple(pins), tuple(snapshots), side, 0.3 + 0.7 * wave)
            renpy.redraw(self, 1.0 / 30)
            return renpy.render(paint, width, height, 0, 0)

        def visit(self):
            return []

    _urmpin_view = _URMPinView()

    _urm_setting_add("urmcQuickPins", False)
    _urm_quick_toggle_add("spot_pins", "urmcQuickPins", URMK_QUICK_PIN_ICONS, _urmpin_available,
                          _urmpin_visible, _urmpin_toggle, _urmpin_tip)
    _urm_row_add("quick_pins", "quick", "Clickable spot pins",
                 "Adds a show or hide button when there are spots to highlight.",
                 (("Shown", True), ("Hidden", False)), setting="urmcQuickPins", order=70)

    def _urmpin_overlay():
        ui.add(_urmpin_view)

    def _urmpin_wrap(original):
        def take_focuses(*args, **kwargs):
            rv = original(*args, **kwargs)
            try:
                renpy.store._urmpin_after_focus()
            except Exception:
                pass
            return rv
        take_focuses._urmpin = True
        return take_focuses

    def _urmpin_fast_skipping():
        try:
            renpy.store._urmpin_line()
            renpy.store._urmpin_fast()
        except Exception:
            pass
    _urmpin_fast_skipping._urmpin = True

    def _urmpin_said(event, **kwargs):
        """config.all_character_callbacks: a line of dialogue begins. A line
        the player goes back or forward over again (rollback, roll-forward:
        the engine's own test, loadsave.py) is not a new one."""
        if event == "begin" and not (renpy.game.after_rollback or renpy.exports.in_rollback()):
            try:
                renpy.store._urmpin_line()
            except Exception:
                pass
    _urmpin_said._urmpin = True

    # A generator, not a list: a list's loop name lands in the game's
    # store on Python 2 (check_store_names.py).
    try:
        if not getattr(renpy.display.focus.take_focuses, "_urmpin", False):
            renpy.display.focus.take_focuses = _urmpin_wrap(renpy.display.focus.take_focuses)
            renpy.display.focus.key_handler = _urmpin_keys(renpy.display.focus.key_handler)
            renpy.display.behavior.run = _urmpin_observe(renpy.display.behavior.run)
        if _urmpin_overlay not in config.overlay_functions:
            config.overlay_functions.append(_urmpin_overlay)
            _urm_nonchoice_surfaces.append(_urmpin_overlay)
            _urm_nonchoice_surfaces.append(_urmpin_view)
        if not _urm_builtins.any(getattr(c, "_urmpin", False) for c in config.fast_skipping_callbacks):
            config.fast_skipping_callbacks.append(_urmpin_fast_skipping)
        if not _urm_builtins.any(getattr(c, "_urmpin", False) for c in config.all_character_callbacks):
            config.all_character_callbacks.append(_urmpin_said)
    except Exception as error:
        print("MRM: clickable spots are not pinned (%s)" % (error,))
