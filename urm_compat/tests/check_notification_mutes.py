"""Path notifications and Menu entry points in the props' Ren'Py engines."""
# run_tests: props
# prop_probe: standalone

import sys

import prop_probes


SCRIPT = """
label mute_probe_mixed:
    "Outside the school."
    if bravery_points >= 1 and mute_probe_day == 2:
        jump mute_probe_school
    "After."
    return

label mute_probe_mixed_again:
    "A different morning."
    if bravery_points >= 1 and mute_probe_day == 2:
        jump mute_probe_school
    "After."
    return

label mute_probe_school:
    "You go to school."
    return

label mute_probe_separate:
    "Before two checks."
    if bravery_points >= 1:
        "First."
    if mute_probe_day == 2:
        "Second."
    "After."

label mute_probe_elif:
    "Before the alternatives."
    if bravery_points >= 1:
        "First."
    elif mute_probe_day == 2:
        "Second."
    else:
        "Third."
    "After."

label mute_probe_words:
    "You arrive."
    if mute_probe_day == "bravery_points" or mute_probe_day == 2:
        "Ready."
    "After."

label mute_probe_opaque:
    "Before the opaque check."
    if bravery_points >= 1 and mute_probe_function():
        "Inside."
    "After."

label mute_probe_constant:
    "Before the constant check."
    if True:
        "Inside."
    "After."

label mute_probe_paths:
    "Before the dotted and indexed check."
    if store.mute_probe_stats.bravery >= 1 or mute_probe_stats["day"] == 2:
        "Inside."
    "After."

label mute_probe_dynamic:
    "Before the dynamic check."
    if mute_probe_stats[mute_probe_key] == 2:
        "Inside."
    "After."

label mute_probe_summary:
    "Before the two alternatives."
    if Bravery or store.Trust:
        "Inside."
    "After."
    return

label mute_probe_group_a:
    "Before a nested check."
    if Bravery and (Trust or Day):
        "Inside."
    "After."
    return

label mute_probe_group_b:
    "Before a different nested check."
    if (Bravery and Trust) or Day:
        "Inside."
    "After."
    return

label mute_probe_separate_other:
    "Before two different checks."
    if bravery_points >= 1:
        "First."
    if mute_probe_day == 3:
        "Second."
    "After."
    return

label mute_probe_summary_label:
    "Before a named destination."
    if route == "mute_probe_school":
        "Inside."
    "After."
    return

label mute_probe_summary_label_key:
    "Back in the reading room."
    if mute_probe_seen["mute_probe_school"]:
        "Inside."
    "After."
    return

label mute_probe_summary_file_key:
    "Before another check."
    if mute_probe_seen["intro.rpy"] or (Bravery and mute_probe_seen["end.rpyc"]):
        "Inside."
    "After."
    return

label mute_probe_summary_ordinary_key:
    "Before an ordinary flag."
    if mute_probe_seen["Gate_OPEN"] and Trust:
        "Inside."
    "After."
    return

label mute_probe_summary_opaque:
    "Before an opaque test."
    if unknown_hook({"value": "[Day]"}):
        "Inside."
    "After."
    return

label mute_probe_choices:
    menu:
        "Stay":
            "Stayed."
        "Go":
            "Went."
    return

label mute_probe_no_notice:
    "The street is quiet."
    return

init python:
    def mute_probe_ready():
        return bravery_points >= 1 and mute_probe_day == 2

    def mute_probe_shared_blocked():
        return not (bravery_points >= 2 and mute_probe_day == 2)

    def mute_probe_shared_opaque():
        store.mute_probe_shared_calls += 1
        return True

    def mute_probe_shared_args(*bravery_points):
        return bravery_points

    def mute_probe_shared_kwargs(**bravery_points):
        return bravery_points

    def mute_probe_shared_identity():
        return 1000 is 1000

    def mute_probe_shared_literal():
        return u"mute_probe_school"

label mute_probe_leaving:
    "Before a check whose way leaves."
    if bravery_points >= 1:
        jump mute_probe_school
    if mute_probe_day == 2:
        "Second."
    else:
        "Third."
    "After."

label mute_probe_helper_written:
    "Before the written helper check."
    $ mute_probe_day = 3
    if mute_probe_ready():
        "Ready."
    "After."

label mute_probe_round4:
    menu:
        "Cross the bridge after checking the rail and the walkway":
            if readability_ready:
                $ readability_points += 1
                if readability_extra:
                    $ readability_points = 10
            else:
                $ readability_route = "lake"
            "The bridge sways."
        "Wait here":
            pass
    "The rain stops."
    return

label readability_hidden_scene:
    return
"""
# A registered statement (play) does not parse offline (FINDINGS, "Offline,
# show screen x"), so this scene is loaded in the engine by the probe.
HELPER_SCRIPT = """
label mute_probe_helper:
    "Before the helper check."
    if mute_probe_ready():
        "Ready."
    if bravery_points >= 1:
        "One."
        play sound "door.ogg" fadein mute_probe_fade
        "Two."
    else:
        "Else."
    "After."
"""

SCRIPT += (
    '\nlabel mute_probe_capped:\n    "Before many checks."\n'
    + '    if bravery_points >= 1:\n        "Inside."\n' * 14
    + '    "After."\n'
)

PROBE_CODE = r'''
init 1999 python:
    def _mup_draw(name, picture=None, args=(), point=False, state=None, click=None):
        screens = renpy.display.screen
        screens.updated_screens.clear()
        root = renpy.display.layout.Fixed()
        root.add(renpy.display.imagelike.Solid("#515866"))
        sd = screens.ScreenDisplayable(
            screens.get_screen_variant(name), name, "screens", scope={"_kwargs": {}, "_args": args})
        if state is not None:
            sd.scope.update(state)
        focus = renpy.display.focus
        if point:
            focus.tooltip = "Mute this notification" if point is True else point
            if hasattr(focus, "screen_of_focused_names"):
                focus.screen_of_focused_names = (name,)
            else:
                focus.screen_of_focused = sd
        sd.update()
        sd.visit_all(lambda d: d.per_interact())
        if click is not None:
            say = renpy.display.behavior.SayBehavior()
            root.add(say)
        root.add(sd)
        rv = renpy.display.render.render_screen(root, config.screen_width, config.screen_height)
        words, buttons = [], []

        def walk(r, x, y):
            for displayable in getattr(r, "render_of", ()) or ():
                if isinstance(displayable, renpy.text.text.Text):
                    said = u"".join(t for t in displayable.text if isinstance(t, (type(u""), type(""))))
                    words.append((said, x, y, r.width, r.height))
                elif isinstance(displayable, renpy.display.behavior.Button):
                    buttons.append((displayable, x, y, r.width, r.height))
            for child in r.children:
                if isinstance(child[0], renpy.display.render.Render):
                    walk(child[0], x + child[1], y + child[2])

        walk(rv, 0, 0)
        if click is not None:
            import pygame_sdl2 as pygame
            focus.before_interact([root])
            focus.take_focuses()
            x, y = click
            for event_type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                ev = pygame.event.Event(event_type, button=1, pos=(x, y), mod=0)
                focus.mouse_handler(ev, x, y)
                try:
                    result = root.event(ev, x, y, 0)
                except renpy.display.core.IgnoreEvent:
                    result = "consumed"
            return result
        if picture:
            import pygame_sdl2 as pygame
            surf = pygame.Surface((config.screen_width, config.screen_height), pygame.SRCALPHA)
            surf.fill((0, 0, 0, 255))
            renpy.display.swdraw.draw(surf, None, rv, 0, 0, True)
            pygame.image.save(surf, picture)
        return words, buttons


    def _mup_round4(check, pic):
        old_here = store._urmsg_here
        old_pos = _urmm_st.moved
        old_size = config.screen_width, config.screen_height
        store.readability_points = 2
        store.readability_ready = False
        store.readability_extra = True
        store.readability_route = None
        try:
            _urmm_st.moved = None
            menu = renpy.game.script.lookup("mute_probe_round4").block[0]
            store._urmsg_here = lambda: menu
            cards = urm_corner_view()
            check("real source arms contain one count and the nested effects",
                  len(cards) == 1 and cards[0][0] == "choices")
            if not cards:
                return
            controls = [cmd for cmd in cards[0][8] if cmd[0] == "word"]
            check("an inactive ancestor dims nested names and keeps their actions",
                  any(cmd[-1] == "readability_extra" and cmd[6] and cmd[8] ==
                      ("variable", "readability_extra") for cmd in controls))
            check("ELSE stays separate, null stays distinct, and no dialogue is quoted",
                  "ELSE" in [cmd[-1] for cmd in controls] and "null" in [cmd[-1] for cmd in controls]
                  and not any("The bridge sways." in cmd[-1] for cmd in controls))
            words, buttons = _mup_draw("urm_corner", pic("round4_nested"))
            check("the dim variable renders with its own variable window action",
                  any(getattr(button.action, "callable", None) is urm_corner_open_value and
                      button.action.args[0] == "readability_extra"
                      for button, _x, _y, _w, _h in buttons))
            check("the conditional block has just one line count per menu arm",
                  [part for part, _x, _y, _w, _h in words].count("1 line") == 1 and
                  [part for part, _x, _y, _w, _h in words].count("No lines") == 1)
            config.screen_width, config.screen_height = 800, 600
            urmk_restyle()
            renpy.style.rebuild()
            renpy.display.screen.prepare_screens()
            words, _buttons = _mup_draw("urm_corner", pic("round4_narrow"))
            card = urm_corner_view()[0]
            _picture, (left, _top, right, _bottom) = _urmn_shell()
            check("Choices including its shell fits one quarter of the native viewport",
                  card[1] + left + right <= 200, repr((card[1], left, right)))
            title = [part[-1] for part in card[8] if part[0] == "word" and part[8]
                     and part[8][:2] == ("row", 0)]
            drawn_title = [(word, y) for word, _x, y, _w, _h in words if word in title]
            check("a long choice renders on more than one line",
                  " ".join(title) == "Cross the bridge after checking the rail and the walkway"
                  and len(set(y for _word, y in drawn_title)) > 1, repr(drawn_title))
            check("narrow corner keeps its visible words and the footer in view",
                  any(part == "Inactive" for part, _x, _y, _w, _h in words) and
                  all(0 <= x <= 800 - w and 0 <= y <= 600 - h for _part, x, y, w, h in words))
        finally:
            store._urmsg_here, _urmm_st.moved = old_here, old_pos
            config.screen_width, config.screen_height = old_size
            urmk_restyle()
            renpy.style.rebuild()
            renpy.display.screen.prepare_screens()
            del store.readability_points, store.readability_ready, store.readability_extra, store.readability_route

    def _mup_shared_truth(check):
        old = store.bravery_points, store.mute_probe_day
        store.bravery_points, store.mute_probe_day = 2, 2
        store.mute_probe_shared_calls = 0
        try:
            parse = lambda text: _urm_ast.parse(text, mode="eval").body
            def panel_truth(text, earlier=()):
                row = _URMPRow()
                row.cond, row.earlier = text, earlier
                return _urmp_check_state(row, "bravery_points", 2)

            condition = "bravery_points >= 2 and not mute_probe_shared_blocked()"
            check("Check ahead and shared truth read the same verified helper",
                  _urmn_test(parse(condition), {}) is True and _urm_truth(condition) is True)
            tokens = _urmn_rule(parse(condition), {})
            operators = [words for role, words, _ in (tokens or ()) if role == "operator"]
            check("double negation keeps the helper's logical group", operators == [u"AND (", u"AND", u")"],
                  repr(operators))
            store.bravery_points = 1
            check("the exact panel check reads the candidate inside the helper without writing it",
                  panel_truth(condition) is True and store.bravery_points == 1)
            opaque_first = "mute_probe_shared_opaque() or not mute_probe_shared_blocked()"
            helper_first = "not mute_probe_shared_blocked() or mute_probe_shared_opaque()"
            check("a known leading operand skips an opaque call across shared and panel truth",
                  _urm_truth("True or mute_probe_shared_opaque()") is True
                  and panel_truth(helper_first) is True)
            check("an earlier opaque call keeps the shared and panel verdicts unknown",
                  _urm_truth(opaque_first) is None
                  and panel_truth(opaque_first) is None)

            class ProbePanelValue(object):
                def __len__(self):
                    store.mute_probe_shared_calls += 1
                    return 1

                def __nonzero__(self):
                    store.mute_probe_shared_calls += 1
                    return False

                __bool__ = __nonzero__

                @property
                def ready(self):
                    store.mute_probe_shared_calls += 1
                    return False

                def __getitem__(self, key):
                    store.mute_probe_shared_calls += 1
                    return False

                def __eq__(self, other):
                    store.mute_probe_shared_calls += 1
                    return False

            store.mute_probe_shared_input = ProbePanelValue()
            try:
                earlier_values = ("len(mute_probe_shared_input) == 0", "mute_probe_shared_input",
                                  "mute_probe_shared_input.ready", "mute_probe_shared_input[0]",
                                  "mute_probe_shared_input == 0")
                for prior in earlier_values:
                    check("an earlier unverified value stays neutral in a helper chain: " + prior,
                          panel_truth(condition, (prior,)) is None and store.mute_probe_shared_calls == 0)
                check("a decided earlier clause skips a game hook and permits the selected helper",
                      panel_truth(condition, ("False and mute_probe_shared_input[0]",)) is True
                      and store.mute_probe_shared_calls == 0)
                row = _URMPRow()
                row.earlier = ()
                row.cond = "False and mute_probe_shared_input.ready and not mute_probe_shared_blocked()"
                check("describing a blocked helper branch cannot invoke an unread attribute",
                      _urmp_check_state(row, "bravery_points", 2) is False
                      and _urmp_blocking_value(row, "bravery_points", 2) is None
                      and store.mute_probe_shared_calls == 0)
            finally:
                del store.mute_probe_shared_input

            store.mute_probe_shared_left = store.mute_probe_shared_right = [1]
            try:
                identity_conditions = (
                    "mute_probe_shared_left is mute_probe_shared_right",
                    "store.mute_probe_shared_left is store.mute_probe_shared_right",
                    "store.mute_probe_shared_left is mute_probe_shared_right",
                    "mute_probe_shared_left is mute_probe_shared_right is store.mute_probe_shared_left",
                )
                for same in identity_conditions:
                    check("generic store identity recognizes a shared list: " + same, panel_truth(same) is True)
                check("a check without a helper still reads ordinary list length",
                      panel_truth("len(mute_probe_shared_left) == 1") is True)
                store.mute_probe_shared_right = [1]
                check("rebinding a store name updates its direct identity verdict",
                      _urm_builtins.all(panel_truth(same) is False for same in identity_conditions))
            finally:
                del store.mute_probe_shared_left, store.mute_probe_shared_right

            check("a selected elif cannot assume an opaque earlier branch leaves its values alone",
                  panel_truth("False", ("mute_probe_shared_opaque()",)) is None
                  and panel_truth("False", ("False",)) is False
                  and panel_truth("True", ("True",)) is False)
            for call in ("mute_probe_shared_args()", "mute_probe_shared_kwargs()"):
                check("a variadic parameter cannot stand for a store name in " + call,
                      _urm_truth(call) is None and panel_truth(call) is None
                      and _urmsg_bound_body(parse(call)) is None
                      and _urmnm_route_literal_result(parse(call)) == (False, None))
            literal_call = parse("mute_probe_shared_literal()")
            check("the same binding proof still reads ordinary literal helper effects and destinations",
                  _urmsg_bound_body(literal_call) is not None
                  and _urmnm_route_literal_result(literal_call) == (True, u"mute_probe_school"))
            check("compiled numeric identity stays unknown while singleton identity is known",
                  _urm_truth("mute_probe_shared_identity()") is None
                  and panel_truth("mute_probe_shared_identity()") is None
                  and panel_truth("1000 is 1000 and mute_probe_shared_literal()") is None
                  and panel_truth("None is None and True is not 1 and mute_probe_shared_literal()") is True
                  and _urmn_test(parse("None is None and True is not 1"), {}) is True)
            previous = store.mute_probe_shared_args
            try:
                store.mute_probe_shared_args = store.mute_probe_shared_opaque
                check("rebinding an earlier call keeps the panel check uncertain",
                      panel_truth("mute_probe_shared_args() or True") is None)
            finally:
                store.mute_probe_shared_args = previous

            class ProbeCustomValue(int):
                def __nonzero__(self):
                    store.mute_probe_shared_calls += 1
                    return True

                __bool__ = __nonzero__

            check("a snapshot's custom value stays unknown and no game truth hook runs",
                  _urmn_test(parse("bravery_points"), {"bravery_points": ProbeCustomValue(1)}) is None
                  and store.mute_probe_shared_calls == 0)

            def type_matches(cls, other):
                store.mute_probe_shared_calls += 1
                return False

            if renpy.version_tuple[0] < 8:
                type_name, value_name = b"ObservedType", b"ObservedValue"
            else:
                type_name, value_name = "ObservedType", "ObservedValue"
            meta = type(type_name, (type,), {"__eq__": type_matches, "__hash__": type.__hash__})
            store.bravery_points = 2
            store.mute_probe_day = meta(value_name, (object,), {})()
            check("unsupported game types stay unknown without invoking metaclass equality",
                  _urm_truth(condition) is None and panel_truth(condition) is None
                  and store.mute_probe_shared_calls == 0)
        finally:
            store.bravery_points, store.mute_probe_day = old
            del store.mute_probe_shared_calls

    def _mup_condition_meaning(check, pic):
        saved_random = getattr(store, "random", None)
        had_random = hasattr(store, "random")
        used_random = []
        class ProbeRandom(object):
            def randint(self, *args):
                used_random.append(args)
                return 1
        store.random = ProbeRandom()
        store.readability_route = "readability_hidden_scene"
        store.readability_ready = True
        store.readability_extra = False
        store.readability_points = -4
        store.readability_total = 14
        store.readability_power = 512
        try:
            def path_card(cond):
                return _urmm_corner_ways((("gate", cond, None),),
                                         ((u"", "muted", u"1", None, False, "Can't tell yet", ()),), None)

            def path_test(cond):
                return path_card(cond)[3][0][2]

            def choices_test(cond):
                return _urmm_corner_conditions(cond, _urm_truth(cond))

            device = '(renpy.variant("touch") or renpy.variant("mobile")) == False'
            expected = "Not on a touch screen and not on a phone or tablet"
            observed = path_test(device).replace(u"\u00a0", " ")
            check("Active Path names both excluded platform variants",
                  observed == expected, repr(observed))
            engine_variant = renpy.variant
            variant_calls = []
            renpy.variant = lambda *args, **kwargs: variant_calls.append(args)
            try:
                cases = (
                    ('renpy.variant("pc")', "On a PC"),
                    ('not renpy.variant("pc")', "Not on a PC"),
                    ('False == (renpy.variant("touch") or renpy.variant("mobile"))', expected),
                    ('(renpy.variant("touch") or renpy.variant("mobile")) != True', expected),
                    ('(renpy.variant("touch") or renpy.variant("mobile")) == True',
                     "On a touch screen or on a phone or tablet"),
                    ('not (renpy.variant("touch") and (renpy.variant("mobile") or renpy.variant("web")))',
                     "Not on a touch screen or (not on a phone or tablet and not on the web)"),
                    ('chapter_ready and (renpy.variant("mobile") or renpy.variant("web"))',
                     "chapter_ready is true and (on a phone or tablet or on the web)"),
                    ('chapter_ready and ((renpy.variant("mobile") or renpy.variant("web")) == True)',
                     "chapter_ready is true and (on a phone or tablet or on the web)"),
                    ('chapter_ready and not (renpy.variant("mobile") and renpy.variant("web"))',
                     "chapter_ready is true and (not on a phone or tablet or not on the web)"),
                    ('(renpy.variant("touch") or unsafe_probe()) == False', "A game check"),
                    ('renpy.variant("private-probe") == True', "A game check"),
                    ('renpy.variant("pc", *unsafe_probe()) == True', "A game check"),
                    ('renpy.variant("pc", **unsafe_probe()) == True', "A game check"),
                    ('renpy.variant("pc") == 0', "A game check"),
                )
                for text, wanted in cases:
                    got = _urmw_corner_fallback(text).replace(u"\u00a0", " ")
                    check("platform wording for " + text, got == wanted, repr(got))
                check("platform wording calls no variant hook", not variant_calls, repr(variant_calls))
            finally:
                renpy.variant = engine_variant

            cond = 'readability_route == "alpha or beta" or readability_ready'
            scene = choices_test(cond)
            store.readability_route = "intro_readability.rPyC"
            filename = choices_test(cond)
            check("current scene and script names are hidden while the other condition remains a named chip",
                  len(scene) == len(filename) == 3 and scene[0] == ("readability_route: a scene", "loss", "readability_route")
                  and filename[0] == ("readability_route: a script file", "loss", "readability_route")
                  and scene[2][:3] == ("readability_ready: true", "gain", "readability_ready"), repr((scene, filename)))

            literal = _urmw_corner_fallback('readability_route == u"readability_hidden_scene" or readability_route == r"intro_readability.rPyC"')
            assignments = _urmm_chips((((), 'readability_route = u"readability_hidden_scene"'),
                                        ((), 'readability_file = r"intro_readability.rPyC"')), named=True)
            check("quoted and prefixed source locations are hidden in comparisons and effects",
                  "a scene" in literal and "a script file" in literal and "intro_readability" not in literal
                  and [chip[0] for chip in assignments] == ["readability_route", "readability_file"],
                  repr((literal, assignments)))

            standalone = path_test("random.randint(1, 3) == 1")
            combined = path_test("readability_ready and (random.randint(1, 3) == 1 or readability_extra)")
            check("standalone and embedded chance keep their meaning without rolling the dice",
                  standalone == "By chance" and "by chance or" in combined
                  and combined.startswith("readability_ready is true and") and not used_random,
                  repr((standalone, combined, used_random)))
            quote = _urmw_corner_fallback('readability_route == "random.randint(1, 3)"')
            uncertain = path_test("random.randint(1, 3) + readability_opaque() > 1")
            check("words in a quote and a call with unsupported inputs are not treated as pure chance",
                  "random.randint(1, 3)" in quote and uncertain == "A game check" and not used_random,
                  repr((quote, uncertain)))

            grouped = path_test("readability_ready and (readability_total >= 3 or readability_extra)")
            check("a grouped check keeps the first variable's raw spelling",
                  grouped.startswith("readability_ready is true"), repr(grouped))
            cleared = _urmm_chips((((), "readability_route = None"),), named=True)[0]
            check("cleared is an emphasized assignment value",
                  len(cleared) == 4 and cleared[0][cleared[3][0]:cleared[3][1]] == "cleared", repr(cleared))
            signed = _urmm_chips((((), "readability_total = +3"),), named=True)[0]
            check("an explicitly positive assignment keeps its value span",
                  len(signed) == 4 and signed[0][signed[3][0]:signed[3][1]] == "+3", repr(signed))

            conditional = "readability_total == 100 if readability_extra else readability_ready"
            guarded = "readability_extra and " + conditional
            failing = "readability_ready or readability_total == 100 if readability_extra else readability_extra"
            for text, holds, tone in ((conditional, True, "gain"), (guarded, True, "gain"), (failing, False, "loss")):
                chips = choices_test(text)
                check("a conditional expression stays whole and uses the engine's result",
                      _urm_truth(text) is holds and chips == [(u"A game check", tone)], repr(chips))
            check("Active Path describes a conditional expression as a whole",
                  path_test(guarded) == u"A game check", repr(path_test(guarded)))

            cases = (("readability_points == -2 ** 2", True),
                     ("readability_points == (-2) ** 2", False),
                     ("readability_power == 2 ** 3 ** 2", True),
                     ("readability_total == 2 + 3 * 4", True),
                     ("readability_total == (2 + 3) * 4", False),
                     ("readability_points < 0 < readability_total", True),
                     ("not readability_total > 10 and readability_ready", False),
                     ("readability_extra or readability_ready and not readability_extra", True),
                     ("(readability_extra or readability_ready) and readability_extra", False))
            for cond, holds in cases:
                chips = choices_test(cond)
                tone = "gain" if holds else "loss"
                check("native precedence and compact tone for " + cond,
                      _urm_truth(cond) is holds and chips[0][1] == tone, repr(chips))

        finally:
            if had_random:
                store.random = saved_random
            else:
                del store.random
            del store.readability_route, store.readability_ready, store.readability_extra
            del store.readability_points, store.readability_total, store.readability_power

    def _mup_minimize(at, check, pic):
        def draw(name=None, point=False):
            return _mup_draw("urm_corner", pic(name) if name else None, point=point)

        def center(box):
            x, y, w, h = box
            return (x + w // 2, y + h // 2)

        def close_boxes(words):
            return [(x, y, w, h) for word, x, y, w, h in words if word == u"\u00d7"]

        def click(point):
            return _mup_draw("urm_corner", click=point)

        def controls(buttons):
            return [(x, y, w, h) for button, x, y, w, h in buttons
                    if button._get_tooltip() == "Expand notifications"]

        old_closed, old_moved = _urmm_st.closed, _urmm_st.moved
        old_size = config.screen_width, config.screen_height
        old_mode = getattr(_URMMemory, "corner_minimized", False)
        old_gate, old_skip = store._urm_gate_ahead, config.skipping
        preferences = renpy.game.preferences
        old_click = preferences.desktop_rollback_side, preferences.mobile_rollback_side, preferences.afm_enable
        try:
            config.screen_width, config.screen_height = 800, 600
            preferences.desktop_rollback_side = preferences.mobile_rollback_side = "disable"
            preferences.afm_enable = False
            config.skipping = None
            _urm_setting_set("showChoicesNotification", True)
            _urmm_st.closed, _urmm_st.moved = python_dict(), None
            at("choices")
            expanded_words, _buttons = draw("minimize_choices_open")
            choices_x = close_boxes(expanded_words)
            check("Choices draws an X before minimizing", len(choices_x) == 1)
            if len(choices_x) != 1:
                return
            old_x = choices_x[0]
            check("the native X click is consumed", click(center(old_x)) == "consumed")
            words, buttons = draw("minimize_choices")
            small = controls(buttons)
            check("Choices X leaves a single 20 by 20 restore control in place",
                  len(small) == len(buttons) == 1 and len(words) == 0 and
                  small[0][2:] == (20, 20) and center(small[0]) == center(old_x),
                  repr((old_x, small, [w[0] for w in words])))
            if small:
                x, y, w, h = small[0]
                outside = click((x - 1, y + h // 2))
                check("one pixel outside the restore button reaches native dialogue", outside is True, repr(outside))
                click(center(small[0]))
                words, _buttons = draw()
                check("restoring Choices preserves the visible rows and counts", words == expanded_words)
                click(center(old_x))
            at("mixed")
            words, buttons = draw()
            check("a muted check has no restore button", not words and not buttons)
            at("no_notice")
            words, buttons = draw("minimize_between")
            check("the minimized control disappears between notifications", not words and not buttons)
            at("elif")
            words, buttons = draw("minimize_check")
            small = controls(buttons)
            check("a later Check ahead is still minimized", len(small) == len(buttons) == 1 and not words,
                  repr([word for word, x, y, w, h in words]))
            config.skipping = "fast"
            _urmm_stop_at_check()
            check("minimizing leaves Check ahead eligible to hold Skip", config.skipping is None)
            config.skipping = old_skip
            if small:
                words, _buttons = draw("minimize_check_hover", point="Expand notifications")
                check("the hovered restore control explains its action",
                      any(row[0] == "Expand notifications" for row in words))
                check("the native restore click is consumed", click(center(small[0])) == "consumed")
                words, _buttons = draw("minimize_check_open")
                check("restore shows the current Check ahead in place",
                      any(row[0] == "Check ahead" for row in words) and
                      not any(row[0] == "Choices" for row in words) and
                      len(close_boxes(words)) == 1 and center(close_boxes(words)[0]) == center(small[0]))

                gate = _urm_gate_ahead()
                at("choices")
                store._urm_gate_ahead = lambda: gate
                key = urm_corner_key(("choices", "paths"))
                _urmm_st.moved = (key, 0.0, 0.8, 395, 490, 1)
                words, _buttons = draw("minimize_moved_stack_open")
                cards = urm_corner_view()
                _picture, (left, _top, right, _bottom) = _urmn_shell()
                check("Choices and Check ahead both respect the quarter-width shell",
                      len(cards) == 2 and all(card[1] + left + right <= 200 for card in cards))
                removed = ("Unmet", "Met", "Jump", "Variable", "Replay link")
                check("the notification key omits redundant action and result entries",
                      all(part[-1] not in removed for card in cards for part in card[9] if part[0] == "word")
                      and any(word in ("Met", "Unmet") for word, _x, _y, _w, _h in words),
                      repr([part[-1] for card in cards for part in card[9] if part[0] == "word"]))
                both = close_boxes(words)
                check("both notifications have an X in the moved stack", len(both) == 2 and both[1][1] > both[0][1])
                if len(both) == 2:
                    click(center(both[1]))
                    _, buttons = draw("minimize_moved_stack")
                    small = controls(buttons)
                    check("minimizing the lower moved card leaves one control at its X",
                          len(small) == len(buttons) == 1 and center(small[0]) == center(both[1]))
                    if small:
                        click(center(small[0]))
                        restored, _buttons = draw()
                        check("restoring the moved stack preserves both cards and positions", restored == words)
        finally:
            store._urm_gate_ahead = old_gate
            preferences.desktop_rollback_side, preferences.mobile_rollback_side, preferences.afm_enable = old_click
            _URMMemory.corner_minimized = old_mode
            _urmm_st.closed, _urmm_st.moved = old_closed, old_moved
            config.screen_width, config.screen_height = old_size
            config.skipping = None

    def _mup_probe(lines, check, pic):
        import pickle
        old_in_game, old_here = store._urm_in_game, store._urmsg_here
        saved, lists = persistent._urm_settings, persistent._urm_lists
        focus = renpy.display.focus
        focus_names = getattr(focus, "screen_of_focused_names", None)
        previous_focus = (focus.tooltip, focus.screen_of_focused)
        old_size = (config.screen_width, config.screen_height)
        names = ("Bravery", "Trust", "Day")
        old_values = {name: getattr(store, name) for name in names if hasattr(store, name)}
        old_skip = config.skipping
        old_closed = getattr(_urmm_st, "closed", None)
        old_moved = getattr(_urmm_st, "moved", None)
        old_tab = _urmcp_state().tab
        old_alert_tab = urmcp_alert_tab()
        ctx = renpy.game.context()
        old_init = ctx.init_phase
        try:
            ctx.init_phase = False
            sl = ctx.scene_lists
            for layer in config.layers:
                if layer not in sl.layers:
                    sl.layers[layer] = []
                    sl.at_list[layer] = {}
                    sl.layer_at_list[layer] = (None, [])
            store._urm_in_game = lambda: True
            store.bravery_points, store.mute_probe_day = 1, 2
            store.mute_probe_stats = {"day": 2}
            _urmm_st.closed = python_dict()
            _urmm_st.moved = None
            persistent._urm_lists = None
            _urm_setting_set("showPathsNotification", True)
            _urm_setting_set("stopSkippingOnPathDetection", True)
            _urm_setting_set("urmcPathMutes", None)

            def at(name):
                label = renpy.game.script.lookup("mute_probe_" + name)
                node = label.block[0]
                if isinstance(node, renpy.ast.Translate):
                    node = node.block[0]
                store._urmsg_here = lambda: node
                _urmm_st.path_notice = None
                _urmm_st.check_in_view = None
                return node

            def path_rows():
                if not any(card[0] == "paths" for card in urm_corner_view()):
                    return []
                return [_urmn_check_model(_urm_read_chain(_urm_gate_ahead()))]

            def stop():
                config.skipping = "fast"
                _urmm_stop_at_check()
                return config.skipping is None

            at("mixed")
            first = _urm_gate_ahead()
            check("the prop's real if-statement is read from the dialogue before it",
                  first is not None and _urmm_path_notice(first, (), ()),
                  repr((type(_urmsg_here()).__name__, first)))
            baseline_rows = path_rows()
            _urm_ignore("bravery_points", "path")
            check("one ignored read leaves every row of the mixed check present",
                  bool(baseline_rows) and path_rows() == baseline_rows and stop(),
                  repr((len(baseline_rows), _urm_in_game())))
            _urm_ignore("mute_probe_day", "path")
            at("mixed")
            check("all ignored reads hide the whole notification and do not stop a skip",
                  not path_rows() and not stop() and _urm_gate_ahead() is not None and urm_path_view() is not None)
            _urm_unignore("mute_probe_day", "path")
            at("separate")
            check("a later separate check can keep all earlier rows on the card",
                  path_rows() and len(path_rows()[0]) >= 2)
            at("elif")
            check("an unignored elif keeps the whole notification visible",
                  path_rows() and len(path_rows()[0]) == 3)
            _urm_ignore("mute_probe_day", "path")
            at("separate")
            check("ignoring both separate gates hides the entire card", not path_rows())
            at("elif")
            check("ignoring the if and elif hides the entire card, including otherwise", not path_rows())
            _urm_unignore("mute_probe_day", "path")
            at("words")
            check("a quoted ignored name does not count as a read", path_rows())
            at("opaque")
            check("a call makes the check opaque even though its known read is ignored", path_rows())
            at("constant")
            check("a check without a store read remains visible", path_rows())
            at("paths")
            _urm_ignore("mute_probe_stats.bravery", "path")
            _urm_ignore('mute_probe_stats["day"]', "path")
            check("literal subscripts and dotted store names are matched in Search's spelling", not path_rows())
            at("dynamic")
            _urm_ignore("mute_probe_stats", "path")
            _urm_ignore("mute_probe_key", "path")
            check("a dynamic subscript is opaque even when its container and key are ignored", path_rows())
            at("capped")
            check("a capped chain is still announced", path_rows() and urm_corner_mute_key() is None)
            # Blossom of Pleasure 0.424: a test that calls a one-line helper,
            # then a separate check whose way plays a sound.
            renpy.load_string(_mup_helper_fixture, filename="mute_probe_helper.rpy")
            at("helper")
            helper = _urmn_check_model(_urm_read_chain(_urm_gate_ahead()))
            said = [words for row in helper[:1] for _kind, tokens in row[4] for _role, words, _op in tokens]
            check("a one-line helper's test is read as its own words and holds now",
                  len(helper) == 3 and any("bravery_points" in w for w in said)
                  and not any("game check" in w for w in said) and helper[0][2] == "met",
                  repr((said, [row[:3] for row in helper])))
            check("a plain sound cue in a way keeps both ways' line counts",
                  [row[1] for row in helper[1:]] == [(2, 0), (1, 0)], repr([row[:3] for row in helper]))
            check("a separate check the story reaches either way is titled Then",
                  [row[0] for row in helper] == ["First", "Then", "Otherwise"], repr([row[0] for row in helper]))
            at("helper")
            drawn, _buttons = _mup_draw("urm_corner", pic("separate_then"))
            drawn = [w[0] for w in drawn]
            check("the drawn card says First, Then and Otherwise, the helper's test and three counts",
                  "Then" in drawn and "First" in drawn and "Otherwise" in drawn
                  and any("bravery_points" in w for w in drawn) and not any("game check" in w for w in drawn)
                  and drawn.count("1 line") + drawn.count("2 lines") == 3, repr(drawn))
            at("separate")
            titles = [row[0] for row in _urmn_check_model(_urm_read_chain(_urm_gate_ahead()))]
            check("two separate one-way checks read First, Then", titles == ["First", "Then"], repr(titles))
            at("leaving")
            titles = [row[0] for row in _urmn_check_model(_urm_read_chain(_urm_gate_ahead()))]
            check("a check reached only when the one before leaves reads on as Second",
                  titles == ["First", "Second", "Otherwise"], repr(titles))
            at("helper_written")
            written = _urmn_check_model(_urm_read_chain(_urm_gate_ahead()))
            check("a value the helper reads, written on the way, makes its answer not told",
                  len(written) == 1 and written[0][2] is None, repr([row[:3] for row in written]))
            persistent._urm_lists = None

            def summary(name, values):
                at(name)
                store.Bravery, store.Trust, store.Day = values
                key = _urmm_path_key(_urm_read_chain(_urm_gate_ahead()))
                urm_corner_mute_ask(key)
                recorded, title, cue = renpy.get_screen("urm_corner_mute", layer=_urmi_layer).scope["_args"]
                urm_corner_mute_close()
                return recorded, title, cue

            with_brave = summary("summary", (True, False, False))
            with_trust = summary("summary", (False, True, False))
            with_neither = summary("summary", (False, False, False))
            check("mute title keeps the full test and exact name case at every live value",
                  with_brave == with_trust == with_neither and
                  with_brave[1] == "Bravery is true or Trust is true",
                  repr((with_brave[1], with_trust[1], with_neither[1])))
            group_a = summary("group_a", (True, True, True))[1]
            group_b = summary("group_b", (True, True, True))[1]
            check("mute titles keep the grouping of mixed boolean checks",
                  "(Trust is true or Day is true)" in group_a and
                  "(Bravery is true and Trust is true)" in group_b, repr((group_a, group_b)))
            separate = summary("separate", (False, False, False))
            separate_other = summary("separate_other", (False, False, False))
            check("different later gates distinguish notifications with the same first gate",
                  "mute_probe_day is 2" in separate[1] and "mute_probe_day is 3" in separate_other[1],
                  repr((separate[1], separate_other[1])))
            later_arm = summary("elif", (False, False, False))[1]
            check("the condition of every elif appears in its saved wording",
                  "bravery_points is at least 1" in later_arm and "Otherwise if mute_probe_day is 2" in later_arm)
            neutral = "Check about a script location"
            direct = summary("summary_label", (False, False, False))[1]
            check("a direct quoted script label has a neutral caption", direct == neutral, repr(direct))
            check("a direct quoted filename has a neutral caption",
                  _urmm_mute_condition('route == "intro.rpyc"') == neutral)
            redacted = summary("summary_label_key", (False, False, False))
            check("a script label written as a dictionary key is also kept out of the caption",
                  redacted[1] == neutral, repr(redacted[1]))
            compound = summary("summary_file_key", (True, False, False))[1]
            check("script filenames in compound dictionary checks have a neutral caption",
                  compound == neutral, repr(compound))
            ordinary = summary("summary_ordinary_key", (False, True, False))[1]
            check("an ordinary dictionary key retains its full Search spelling and compound test",
                  ordinary == 'mute_probe_seen["Gate_OPEN"] is true and Trust is true', repr(ordinary))
            at("summary_label_key")
            check("the exact key retains the script check and the saved cue retains the spoken line",
                  redacted[0][0][2] == ('mute_probe_seen["mute_probe_school"]',)
                  and "Back in the reading room" in redacted[2])
            urm_corner_mute_close(*redacted)
            check("the captioned mute still hides its exact check", not path_rows())
            urmcp_mute_remove(redacted[0])
            check("Unmute still restores the exact check", path_rows() and not _urm_path_mutes())
            check("a malformed condition retains its literal fallback",
                  _urmm_mute_condition("broken[") == "broken[")
            opaque = summary("summary_opaque", (False, False, False))[1]
            check("an opaque condition keeps its literal meaning with UI-safe braces",
                  opaque == 'unknown_hook({{"value": "[Day]"})', repr(opaque))

            at("mixed")
            config.skipping = None

            def action(buttons, fn, argv=None):
                for button, x, y, w, h in buttons:
                    current = button.action
                    if getattr(current, "callable", None) is fn:
                        if argv is None or current.args == argv:
                            return current, (x, y, w, h)
                return None, None

            words, buttons = _mup_draw("urm_corner", pic("path"))
            ask, bell = action(buttons, urm_corner_mute_ask)
            _story, story = action(buttons, urm_corner_story)
            _minimize, minimize = action(buttons, _urmn_set_minimized, ("paths",))
            check("the corner header places the bell just before Story line and minimize",
                  bool(bell and story and minimize and bell[0] < story[0] < minimize[0]))
            if ask is None:
                return
            original_key = ask.args[0]
            def tooltip_at(edge, evidence):
                if edge is None:
                    _urmm_st.moved = None
                else:
                    _urmm_st.moved = (urm_corner_key(("paths",)), edge, 0.55,
                                     urmk_px(_URMM_CORNER[0]), urmk_px(160), 1)
                words, hit = _mup_draw("urm_corner", pic(evidence), point=True)
                _hover, hitbox = action(hit, urm_corner_mute_ask)
                tip = next(((x, y, w, h) for word, x, y, w, h in words if word == "Mute this notification"), None)
                if not tip or not hitbox:
                    return False, repr((tip, hitbox))
                x, y, w, h = tip
                bx, by, bw, bh = hitbox
                overlaps_words = any(other and other != "Mute this notification"
                                     and x < ox + ow and ox < x + w and y < oy + oh and oy < y + h
                                     for other, ox, oy, ow, oh in words)
                return (0 <= x <= config.screen_width - w and 0 <= y <= config.screen_height - h
                        and x <= bx + bw and x + w >= bx and by + bh <= y <= by + bh + urmk_px(24)
                        and not overlaps_words), repr((tip, hitbox, overlaps_words))

            for edge, picture in ((None, "path_hover"), (0.0, "path_left_hover")):
                okay, detail = tooltip_at(edge, picture)
                check("the tooltip is below the bell without covering words at " + picture, okay, detail)
            config.screen_width, config.screen_height = 1024, 768
            for edge, picture in ((1.0, "path_narrow_hover"), (0.0, "path_narrow_left_hover")):
                okay, detail = tooltip_at(edge, picture)
                check("the tooltip is below the bell and in view at " + picture, okay, detail)
            _urmm_st.moved = None
            config.screen_width, config.screen_height = old_size
            focus.tooltip, focus.screen_of_focused = previous_focus
            if focus_names is not None:
                focus.screen_of_focused_names = focus_names
            ask()
            dialog = renpy.get_screen("urm_corner_mute", layer=_urmi_layer)
            args = dialog.scope["_args"]
            words, buttons = _mup_draw("urm_corner_mute", pic("confirm"), args)
            no, _box = action(buttons, urm_corner_mute_close, ())
            yes, _box = action(buttons, urm_corner_mute_close, args)
            check("the real confirmation shows the question and has separate No and Yes actions",
                  bool(no and yes and any(w == "Mute this notification?" for w, x, y, width, height in words)))
            no()
            check("No leaves the original notification visible", path_rows() and not _urm_path_mutes())
            ask()
            dialog = renpy.get_screen("urm_corner_mute", layer=_urmi_layer)
            dialog.update()
            escape = []
            dialog.visit_all(lambda d: escape.append(d.keymap["K_ESCAPE"])
                             if isinstance(d, renpy.display.behavior.Keymap) and "K_ESCAPE" in d.keymap else None)
            check("Escape is bound to dismiss the confirmation", len(escape) == 1)
            escape[0]()
            check("Escape leaves the original notification visible", path_rows() and not _urm_path_mutes())
            ask()
            at("mixed_again")
            yes()
            check("Yes keeps the captured check mute even if the scene changed",
                  len(_urm_path_mutes()) == 1 and _urm_path_mutes()[0][0] == original_key)
            check("an identical condition at a different source location remains visible",
                  path_rows() and urm_corner_mute_key() != original_key)
            at("mixed")
            persistent._urm_settings = pickle.loads(pickle.dumps(persistent._urm_settings))
            _URMMemory.path_mute_keys = None
            check("persistent mute survives reconstructing settings and never stops an invisible skip",
                  not path_rows() and not stop() and _urm_gate_ahead() is not None and urm_path_view() is not None)
            check("Story line can still read the muted check",
                  any(s.node is _urm_gate_ahead() for s in urmnm_model(_urmsg_here(), 2)))
            at("choices")
            _words, buttons = _mup_draw("urm_corner")
            check("Choices has no mute action", action(buttons, urm_corner_mute_ask)[0] is None)
            _mup_minimize(at, check, pic)
            _mup_round4(check, pic)
            _mup_condition_meaning(check, pic)
            _mup_shared_truth(check)
            config.skipping = None

            _urm_setting_set("urmcAlerts", ("bravery_points",))
            entry_names = [e.name for e in _urm_entries()]
            settings_index = entry_names.index("settings")
            check("Search remains first, and the distinct Menu row is directly above Settings",
                  entry_names[:1] == ["search"]
                  and entry_names[settings_index - 1:settings_index + 1] == ["menu", "settings"])
            urmh_open()
            _mup_draw("urmh_button_in_game", pic("hub_menu"))
            urmh_close()
            _urm_open("search")
            check("Search still opens the quick sheet",
                  renpy.get_screen("urmcp_sheet") is not None and not _urmcp_state().full)
            _urm_open("menu")
            check("Menu opens the existing full page directly",
                  renpy.get_screen("urmcp_page") is not None and _urmcp_state().full)
            urmcp_tab("alerts")
            urmcp_select_alert_tab("alerts")
            words, buttons = _mup_draw("urmcp_page", pic("menu_alerts"))
            stop_alert, _box = action(buttons, urmcp_alert_stop)
            check("Alerts & Mutes opens with the existing Stop action for alerts",
                  stop_alert is not None and any(w == "Alerts & Mutes" for w, x, y, width, height in words))
            stop_alert()
            check("Stop clears the alert and leaves the mute", not urmcp_alert_rows() and len(urmcp_mute_rows()) == 1)
            urmcp_select_alert_tab("mutes")
            words, buttons = _mup_draw("urmcp_page", pic("menu_mutes"))
            unmute, _box = action(buttons, urmcp_mute_remove, (original_key,))
            check("the mute row uses a human-readable condition and spoken scene cue",
                  unmute is not None and any("Outside the school" in w for w, x, y, width, height in words)
                  and any("bravery" in w.lower() for w, x, y, width, height in words)
                  and not any("mute_probe.rpy" in w for w, x, y, width, height in words))
            unmute()
            at("mixed")
            check("Unmute restores that exact notification", not _urm_path_mutes() and path_rows())
            words, _buttons = _mup_draw("urmcp_page")
            check("the active empty Mutes tab explains its empty state",
                  any(w == "No muted notifications for this game." for w, x, y, width, height in words))
            urm_note_close("paths")
            check("close is temporary and never creates a mute", not path_rows() and not _urm_path_mutes())
            at("mixed_again")
            check("the next location shows the notification again", path_rows())
            urmcp_close()
            check("Menu Quick access starts hidden", "menu" not in [x[0] for x in urmq_buttons()])
            urmh_settings("quick")
            settings, _buttons = _mup_draw("urmh_settings", pic("quick_settings"))
            check("Quick access settings draws Menu with the other button settings",
                  any(w == "Menu" for w, x, y, width, height in settings) and
                  any(w == "Opens the full page." for w, x, y, width, height in settings))
            urmh_settings_close()
            _urm_setting_set("urmcQuick", True)
            _urm_setting_set("urmcQuickMenu", True)
            _words, buttons = _mup_draw("urmh_button_in_game", pic("quick_menu"))
            quick_menu, _box = action(buttons, urmq_open, ("menu",))
            check("enabling Menu adds the same action to the ordinary Quick access pill", quick_menu is not None)
            quick_menu()
            check("the Quick access Menu opens the same full page", renpy.get_screen("urmcp_page") is not None)
            _urm_setting_set("urmcQuickMenu", False)
            check("disabling Menu removes its Quick access button only", "menu" not in [x[0] for x in urmq_buttons()])
        finally:
            store._urm_in_game, store._urmsg_here = old_in_game, old_here
            persistent._urm_settings, persistent._urm_lists = saved, lists
            _urmm_st.closed, _urmm_st.moved = old_closed, old_moved
            _urmm_st.path_notice = None
            _urmm_st.check_in_view = None
            config.skipping = old_skip
            config.screen_width, config.screen_height = old_size
            focus.tooltip, focus.screen_of_focused = previous_focus
            if focus_names is not None:
                focus.screen_of_focused_names = focus_names
            for screen in ("urmcp_sheet", "urmcp_page"):
                renpy.hide_screen(screen, layer="screens")
            renpy.hide_screen("urm_corner_mute", layer=_urmi_layer)
            _urmcp_state().tab = old_tab
            urmcp_select_alert_tab(old_alert_tab)
            _urm_work_cancel("search open")
            _urm_work_cancel("search")
            ctx.init_phase = old_init
            for name in names:
                if name in old_values:
                    setattr(store, name, old_values[name])
                else:
                    delattr(store, name)
            del store.bravery_points, store.mute_probe_day, store.mute_probe_stats
'''

PROBE_CODE += "\n    _mup_helper_fixture = %r\n" % HELPER_SCRIPT
PROBE_FILES = {"mute_probe.rpy": SCRIPT.encode("utf-8")}
PROBE_ENTRY = "_mup_probe"
PROBE_PIC_ENV = "URMMUP_PICTURES"
PROBE_TAG_ENV = "URMMUP_TAG"
PROBE_MIN_ENGINES = 2

if __name__ == "__main__":
    sys.exit(prop_probes.main_single(__file__, sys.argv))
