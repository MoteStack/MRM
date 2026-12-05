"""
The new map's story line drawn by each prop's own engine (37_newmap_view,
game_screens/37_newmap; the user's picks 1b(20) and 3a).

    python check_newmap_drawn.py <props folder> [--pictures <folder>]

Each prop's engine is started read-only with its `lint` command replaced,
on a base folder of its own (a temporary folder: nothing is written to the
prop): game/ holds URM's archive as URM ships it, the add-on as the one file a player can install
(make_rpy.build()), our fonts, a small story of our own words and the
probe. The probe asks the model from the story's lines as if the game
stood there (no call around it), builds the cards and lays out and renders
the screen with the engine: a short reply (the note), a way 20 lines
longer (a lane that comes back), a check of the game 20 lines apart (the
big diamond), versions of one value (the block, folded and opened), a way
that ends the game (red). What the engine drew is read back as words.

--pictures writes the screen as the engine drew it, 1:1, per engine.

An engine that reads only archives the installer re-encodes is skipped
here (check_saves.py has the installed way); at least two engines must be
checked.
"""
# run_tests: props
# prop_probe: standalone

from __future__ import print_function

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import prop_probes  # noqa  (shared 1-boot-per-prop runner)

def said(text, n, indent):
    return u"\n".join(u'%s"%s %d."' % (u" " * indent, text, i) for i in range(n))


# The drawings' own made-up stretch (research/newmap q1 panel b, q3 panel a),
# with their line counts: so the pictures can be laid beside the drawings.
STORY = u"""
define nmd_wait_speaker = Character("Dockkeeper", what_prefix="{w}", what_suffix="{w}")
label nmd_speaker_waits:
    nmd_wait_speaker "The bell rings."
    return

label nmd_start:
    "Start."
    menu:
        "Tell her the truth":
            $ carol_trust += 1
            $ nerve += 1
%s
        "Distract her":
%s
        "Open the door":
%s
            return
    "Supplies."
    menu:
        "I go":
%s
        "Ted goes":
%s
        "Let Carol choose" if carol_nerve >= 3:
%s
    jump nmd_search
label nmd_search:
    "Search."
    menu:
        "Search the hospital":
%s
        "Search the mall":
%s
    "Later."
    if branch == "Jill":
%s
    elif branch == "Isabella":
%s
    elif branch == "Sage":
%s
    else:
%s
    jump nmd_checks
label nmd_checks:
    "Night."
    if carol_trust >= 1:
%s
    else:
        "Carol is quiet."
    if carol_nerve >= 5:
%s
    elif nerve >= 3:
        "A short word."
    else:
        "Another short word."
    if nerve >= 1:
        jump nmd_hold
    "Not yet."
label nmd_back:
    if carol_trust > 5:
        "The end, together."
        return
    "Morning again."
    return
label nmd_hold:
    "You hold her hand."
    jump nmd_back
label nmd_tail_dot:
    if carol_trust > 5:
        "Leaves early."
        return
    "Loop back."
    jump nmd_tail_dot
label nmd_roam_entry:
    menu:
        "Explore":
            jump nmd_roam_hub
        "Finish":
            jump nmd_roam_done
label nmd_roam_hub:
    $ nmd_roam_room = "nmd_roam_hub"
    menu:
        "Dorm":
            jump nmd_roam_dorm
        "Walk East":
            jump nmd_roam_cafe
        "Phone":
            "Call to continue."
            jump nmd_roam_done
label nmd_roam_dorm:
    if carol_trust >= 2:
        jump nmd_roam_dorm_ev
    "Dorm empty."
    jump nmd_roam_go
label nmd_roam_dorm_ev:
    "Dorm evening."
    jump nmd_roam_go
label nmd_roam_cafe:
    $ nmd_roam_room = "nmd_roam_cafe"
    menu:
        "Coffee":
            "Coffee."
            jump nmd_roam_go
        "Walk West":
            jump nmd_roam_hub
label nmd_roam_go:
    $ renpy.jump(nmd_roam_room)
label nmd_roam_done:
    "Episode continues."
    return
label nmd_sandbox_hub:
    $ nmd_sb_room = "nmd_sandbox_hub"
    menu:
        "Library":
            jump nmd_sb_lib
        "Courtyard":
            jump nmd_sb_cafe
        "Gym":
            jump nmd_sb_gym
label nmd_sb_lib:
    if carol_nerve >= 3:
        jump nmd_sb_lib_ev
    jump nmd_sb_go
label nmd_sb_lib_ev:
    "Special study."
    jump nmd_sb_go
label nmd_sb_gym:
    if nerve >= 0:
        jump nmd_sb_gym_ev
    jump nmd_sb_go
label nmd_sb_gym_ev:
    "Training."
    jump nmd_sb_go
label nmd_sb_cafe:
    $ nmd_sb_room = "nmd_sb_cafe"
    menu:
        "Coffee break":
            "Coffee break."
            jump nmd_sb_go
        "Back inside":
            jump nmd_sandbox_hub
label nmd_sb_go:
    $ renpy.jump(nmd_sb_room)
""" % (said("Truth line", 37, 12), said("Distract line", 30, 12), said("Door line", 4, 12),
       said("I go line", 20, 12), said("Ted line", 15, 12), said("Carol line", 18, 12),
       said("Hospital line", 310, 12), said("Mall line", 180, 12),
       said("Jill line", 500, 8), said("Isabella line", 247, 8), said("Sage line", 221, 8),
       said("Other line", 40, 8), said("Trust line", 25, 8), said("Brave line", 30, 8))

PROBE_CODE = u'''
init 1999 python:
    _nmd_last = []
    _nmd_at = []     # (words, x, y) of every text drawn, where it sits on screen
    _nmd_bounds = []
    _nmd_cues = []

    def _nmd_words(opened, picture=None):
        """The screen laid out and rendered by the engine: the words drawn;
        with picture, also written into that PNG."""
        root = renpy.display.layout.Fixed()
        sd = renpy.display.screen.ScreenDisplayable(
            renpy.display.screen.get_screen_variant("urmnm_story"), "urmnm_story", "screens",
            scope={"_kwargs": {}, "_urmnmOpen": opened})
        sd.update()
        sd.visit_all(lambda d: d.per_interact())
        root.add(sd)
        _nmd_last[:] = [sd]
        rv = renpy.display.render.render_screen(root, config.screen_width, config.screen_height)
        out = []
        _nmd_at[:] = []
        _nmd_bounds[:] = []
        _nmd_cues[:] = []

        def walk(r, x, y):
            for d in getattr(r, "render_of", ()) or ():
                if isinstance(d, renpy.text.text.Text):
                    said = u"".join(t for t in d.text if isinstance(t, (type(u""), type(""))))
                    out.append(said)
                    if said.startswith(u"Near "):
                        _nmd_cues.append(u"".join(word for kind, word in d.tokenize(d.text)
                                                  if kind == renpy.text.text.TEXT))
                    _nmd_at.append((said, x, y))
                    _nmd_bounds.append((said, x, y, r.width, r.height))
            for c in r.children:
                if isinstance(c[0], renpy.display.render.Render):
                    walk(c[0], x + c[1], y + c[2])
        walk(rv, 0, 0)
        if picture:
            import pygame_sdl2 as pygame
            surf = pygame.Surface((config.screen_width, config.screen_height), pygame.SRCALPHA)
            surf.fill((0, 0, 0, 255))
            renpy.display.swdraw.draw(surf, None, rv, 0, 0, True)
            pygame.image.save(surf, picture)
        return out

    def _nmd_cards(label, steps):
        node = renpy.game.script.lookup(label)
        store._urmsg_here = lambda: node
        store._urmsg_live_stack = lambda: ()
        st = urmnm_view()
        urmnm_story_load(urmnm_model(None, steps))
        return st.cards

    def _nmd_probe(lines, check, pic):
        was_here = getattr(store, "_urmsg_here", None)
        was_stack = getattr(store, "_urmsg_live_stack", None)
        try:
            menu = next(n for n in renpy.game.script.lookup('nmd_start').block if isinstance(n, renpy.ast.Menu))
            first = next(i for i, item in enumerate(menu.items) if item[2])
            change = (("dockPass1", True, False, True),)
            arm = _URMNMStockArm(first, change, None, None, None, ())
            section = _URMNMStockSection(menu, ((), ()), ((first, 'offered'),), (arm,), first)
            layout = _urmsg_drain(_urmnm_canvas_section_steps(section, 800, 1))
            check("previous choice keeps the shared variable name and viewer link", _urm_builtins.any(
                words == urmi_sheet_title('dockPass1') and role == 'variable' and action == ('variable', 'dockPass1')
                for words, x, y, width, role, action in layout.labels))
            line = _urmnm_route_local(renpy.game.script.lookup('nmd_speaker_waits').next)
            if not isinstance(line, renpy.ast.Say):
                line = _urmnm_route_local(renpy.game.script.lookup('nmd_speaker_waits').block[0])
            engine = _urmnm_stock_engine.character
            actual_inputs = len(engine.DialogueTextTags(nmd_wait_speaker.what_prefix + line.what +
                                                      nmd_wait_speaker.what_suffix).pause_end)
            check("the forecast counts pauses added on both sides by a stock speaker",
                  _urmnm_stock_says(line, python_dict()) == actual_inputs)
            _nmd_route_world(check)
            _nmd_audio_routes(check, pic)
            _nmd_rounding(check)
            _nmd_rail_clipping(check)
            store.carol_trust, store.nerve, store.carol_nerve, store.branch = 0, 0, 1, "Jill"
            _urmsg_stretches()

            check("the story line is shown in the menu alongside Route map for side-by-side comparison",
                  "story_line" in _urm_offers().entries and _urm_offers().entries["story_line"].shown())
            short_cards = _nmd_cards("nmd_short_checks", 2)
            short_words = _nmd_words((), pic("short_check_diamonds"))
            check("only the next connector carries the 6 and 12 line checks, in order",
                  len(short_cards) == 2 and not short_cards[0].short_checks
                  and [(n, large) for n, large, _tip in short_cards[1].short_checks]
                  == [("+6", False), ("+12", True)]
                  and "+6" in short_words and "+12" in short_words and "+4" not in short_words
                  and "extra dialogue" in short_words,
                  repr(([c.short_checks for c in short_cards], short_words)))
            check("hover words name the conditions behind the extra lines",
                  [tip for _n, _size, tip in short_cards[1].short_checks]
                  == ["nerve is at least 3", "carol_trust is at least 2"],
                  repr(short_cards[1].short_checks))
            sd = _nmd_last[0]
            focus = renpy.display.focus
            was_mouse = renpy.get_mouse_pos
            size = urmnm_font_px(16, 13)
            gap = urmk_px_cut(16)
            first = next((x, y + urmk_px_cut(18)) for words, x, y in _nmd_at if words == "+6")
            try:
                for i, (mouse, expected) in enumerate([
                        (first, "nerve is at least 3"),
                        ((config.screen_width - 2, first[1]), "carol_trust is at least 2")]):
                    renpy.get_mouse_pos = lambda: mouse
                    focus.set_focused(sd.widgets[("short_check", 1, i)], None, sd)
                    hovered = _nmd_words((), pic("short_check_hover_%s" % i))
                    boxes = [(x, y) for words, x, y in _nmd_at if words == expected]
                    top = min(y for words, _x, y in _nmd_at if words.startswith("meet again after"))
                    check("hover draws the whole condition above the card captions and inside the screen",
                          len(boxes) == 1 and hovered.count(expected) == 1 and
                          gap <= boxes[0][0] <= config.screen_width - gap - urmnm_text_w(expected, size)
                          and boxes[0][1] + size + urmk_px_cut(6) < top,
                          repr((mouse, boxes, top, hovered)))
            finally:
                renpy.get_mouse_pos = was_mouse
                focus.set_focused(None, None, None)
            nested = _nmd_cards("nmd_nested_checks", 1)[0].short_checks
            check("nested extra dialogue includes its enclosing condition",
                  nested == (("+6", False, "nerve is at least 3 and carol_trust is at least 2"),
                             ("+12", True, "nerve is under 3 and carol_trust is at least 4")),
                  repr(nested))
            alternate = _nmd_cards("nmd_alternate_checks", 1)[0].short_checks
            check("each qualifying alternative keeps its own count and condition",
                  alternate == (("+6", False, "nerve is at least 3"),
                                ("+12", True, "nerve is under 3 and carol_trust is at least 2")),
                  repr(alternate))
            mixed = _nmd_cards("nmd_mixed_checks", 2)
            check("a short check in one arm does not hide the full card in its sibling",
                  mixed[0].title == "The game checks" and mixed[0].mark == "big"
                  and mixed[0].short_checks
                  == (("+6", False, "nerve is at least 3 and carol_trust is at least 2"),),
                  repr([(c.title, c.mark, c.short_checks) for c in mixed]))
            check("a check after the full card appears only on its outgoing connector",
                  len(mixed) == 2
                  and mixed[1].short_checks == (("+8", False, "carol_nerve is at least 5"),),
                  repr([(c.title, c.short_checks) for c in mixed]))
            wrapped = _nmd_cards("nmd_wrapped_mixed_checks", 2)
            check("the full-card boundary also holds inside a scene condition",
                  [(c.title, [n for n, _size, _tip in c.short_checks]) for c in wrapped]
                  == [("The game checks", ["+6"]), ("You choose", ["+8"])],
                  repr([(c.title, c.short_checks) for c in wrapped]))
            cards = _nmd_cards("nmd_start", 4)
            words = _nmd_words((), pic("1_story_line"))
            check("four cards: three choices, then the versions", [(c.title, c.versions is not None) for c in cards]
                  == [("You choose", False)] * 3 + [("The game checks", True)], repr([c.title for c in cards]))
            check("the options numbered; 37 and 30 lines of their own: both leave the line (the user's rule); the "
                  "door drops in red; the ways meet again at a box",
                  "YOU ARE HERE" in words and "1" in words and "Tell her the truth" in words
                  and u"3 \u00b7 the game ends" in words and "Ways meet again" in words
                  and [(l.words, l.cap) for l in cards[0].lanes] == [("Tell her the truth", None), ("Distract her", None), ("Open the door", "end")], repr(words))
            check("q1b: the second card's closed option says what it needs",
                  [r.have for r in cards[1].rows][2] == (u"carol_nerve 1/3", "loss"), repr(cards[1].rows[2].have))
            # The line is wider than a screen: the rest is drawn from the third split.
            cards = _nmd_cards("nmd_search", 2)
            words = _nmd_words((), pic("2_fork_versions"))
            check("q1b, the user's b: the hospital is 130 lines longer than the mall: both leave the line, each in its box, and meet again at a box",
                  [(l.words, l.cap) for l in cards[0].lanes] == [("Search the hospital", None), ("Search the mall", None)]
                  and u"1 \u00b7 ~310 lines" in words and u"2 \u00b7 ~180 lines" in words and "Ways meet again" in words
                  and u"\u201cLater.\u201d" in words,
                  repr(([(l.words, l.cap) for l in cards[0].lanes], cards[0].meet_line, words)))
            check("q3a: one dashed block, yours lit with its length, the others folded",
                  "Plays in 4 versions" in words and "you: true" in words and "branch is Jill" in words
                  and not [w for w in words if "Nmd" in w or "nmd" in w] and "3 other versions" in words
                  and "Isabella line 0." not in words, repr(words))
            words = _nmd_words((1,), pic("3_versions_open"))
            check("q3a opened in place: every version, the others 'you: false'",
                  words.count("you: false") == 3 and "Otherwise" in words and "fold" in words
                  and not [w for w in words if "other version" in w], repr(words))
            store.branch = None
            del store.branch
            cards = _nmd_cards("nmd_search", 2)
            words = _nmd_words((), pic("4_versions_undecided"))
            check("q3a: the route not decided yet: nothing lit", "not decided yet" in words
                  and "4 versions" in words and "you: true" not in words, repr(words))
            store.branch = "Jill"
            cards = _nmd_cards("nmd_checks", 4)
            words = _nmd_words((), pic("5_game_checks"))
            check("splits the game decides: one that splits has no card, its test on the diamond; one that "
                  "does not split stays a bordered card",
                  [c.title for c in cards][:3] == ["The game checks"] * 3 and cards[0].mark == "big"
                  and cards[2].mark == "small" and "carol_trust is at least 1" in words
                  and u"carol_trust is at least 1 \u00b7 ~25 lines" in words and "Otherwise" in words
                  and urmnm_check_split(cards[0]) and not urmnm_check_split(cards[2]),
                  repr([(c.title, c.mark, [(l.words, l.cap) for l in c.lanes]) for c in cards]))
            store.nerve = 3
            cards = _nmd_cards("nmd_checks", 4)
            words = _nmd_words((), pic("7_check_two_stay"))
            # Where each staying way is drawn: on its own row, never on top of the other.
            nerve = [(x, y) for said, x, y in _nmd_at if said == "nerve is at least 3"]
            other = [(x, y) for said, x, y in _nmd_at if said == "Otherwise"
                     and nerve and abs(x - nerve[0][0]) < 40]
            check("a check that splits with two ways staying: both named in one box on the line, each on its "
                  "own row (never on top of each other), the holding one bright",
                  nerve and other and abs(other[0][1] - nerve[0][1]) >= 10
                  and "nerve is at least 3" in words and "Otherwise" in words and words.count("as things stand") >= 1
                  and len(cards) > 1 and [l.words for l in cards[1].lanes] == ["carol_nerve is at least 5"],
                  repr(([(c.title, [l.words for l in c.lanes]) for c in cards], nerve, other)))
            store.nerve = 0
            cards = _nmd_cards("nmd_back", 2)
            words = _nmd_words((), pic("6_game_check_ends"))
            check("a game check whose way ends the game fans out to the right in neutral words, never game over",
                  cards and [l.cap for l in cards[0].lanes] == ["end", "end"]
                  and "carol_trust is over 5" in words and "Otherwise" in words and words.count("the game ends") == 2
                  and not [w for w in words if "game over" in w], repr(words))
            import pickle
            scope = dict((k, w) for k, w in _nmd_last[0].scope.items() if k.startswith("_urmnm"))
            try:
                pickle.dumps(scope, 2)
                kept = None
            except Exception as e:
                kept = repr(e)
            def _plain_scope(v):
                if v is None or isinstance(v, (bool, int, float) + (type(u""), type(""))):
                    return True
                if isinstance(v, (tuple, list)):
                    return all(_plain_scope(x) for x in v)
                return False
            bad_scope = dict((k, type(w).__name__) for k, w in scope.items() if not _plain_scope(w))
            check("a save with the version block drawn: the screen's scope holds plain builtins only and pickles",
                  kept is None and not bad_scope, "" if (kept is None and not bad_scope) else repr((kept, bad_scope)))
            dot_cards = _nmd_cards("nmd_tail_dot", 1)
            dot_words = _nmd_words((), pic("8_last_card_end_dot"))
            check("a last card whose lane ends renders its staying row and end dot cleanly",
                  dot_cards and [l.cap for l in dot_cards[0].lanes] == ["end"]
                  and bool(urmnm_staying_rows(dot_cards[0])) and "Otherwise" in dot_words
                  and "carol_trust is over 5" in dot_words and "the game ends" in dot_words,
                  repr(([(l.words, l.cap) for l in dot_cards[0].lanes] if dot_cards else [], dot_words)))
            store.entry_points_being_used = False
            store.thought_bubble_active = False
            ending_cards = _nmd_cards("nmd_long_ending_check", 1)
            ending_words = _nmd_words((), pic("story_check_long_ending"))
            condition = "entry_points_being_used is true"
            check("the ending lane renders the full condition, its separate current value and the ending",
                  ending_cards and ending_words.count(condition) == 2 and "the game ends" in ending_words
                  and ending_words.count("you: false") == 2,
                  repr([w for w in ending_words if "entry_points" in w or "ends" in w or "you:" in w]))
            checked = store._urmsg_checked
            try:
                store._urmsg_checked = lambda: {("g", "entry_points_being_used"), ("g", "thought_bubble_active")}
                crowded = _nmd_cards("nmd_crowded_check", 1)
            finally:
                store._urmsg_checked = checked
            words = _nmd_words((), pic("story_check_crowded"))
            check("the ending lane stays in view next to a crowded check",
                  words.count(condition) == 2 and "the game ends" in words and words.count("you: false") == 2,
                  repr([w for w in words if "entry_points" in w or "ends" in w or "you:" in w]))
            writes = [(s, x, y) for s, x, y in _nmd_at if s.startswith("thought_bubble_active: ")]
            check("an Otherwise card keeps repeated changes in bounded vertical rows",
                  len(writes) > 1 and len(set(y for _s, _x, y in writes)) > 1
                  and all(0 <= x < config.screen_width for _s, x, _y in writes),
                  repr((config.screen_width, len(writes), writes[:3], writes[-3:])))
            expected = [("thought_bubble_active: %s" % ("false" if i % 2 else "true"), False)
                        for i in range(34)]
            expected.insert(2, ("nmd_quiet_change: 2", True))
            expected.append(("nmd_quiet_change: 3", True))
            actual = [(chip[0], quiet) for chip, quiet in crowded[0].rows[1].effects]
            first_words = [word for word in words if word.startswith(("thought_bubble_active: ", "nmd_quiet_change: "))]
            check("rows keep the exact source order of repeated tracked and quiet writes",
                  actual == expected and first_words == [item[0] for item in expected[:len(first_words)]],
                  repr((len(actual), actual[:4], actual[-3:])))
            sd = _nmd_last[0]
            viewports = []
            sd.visit_all(lambda d: viewports.append(d) if isinstance(d, renpy.display.viewport.Viewport) else None)
            inner = next((d for d in viewports if d.yadjustment.range > 0 and d.mousewheel is True), None)
            outer = next((d for d in viewports if d.mousewheel == "horizontal"), None)
            if inner is None or outer is None:
                check("scrolling the changes reaches the tail without moving the story", False, repr(viewports))
            else:
                import pygame_sdl2 as pygame
                outer_x = outer.xadjustment.value
                context_now = renpy.game.context().current
                restarts = []
                restart = renpy.restart_interaction
                try:
                    renpy.restart_interaction = lambda: restarts.append(inner.yadjustment.value)
                    ev = pygame.event.Event(pygame.MOUSEBUTTONDOWN, {"button": 5, "pos": (4, 4), "mod": 0})
                    for _i in range(80):
                        try:
                            inner.event(ev, 4, 4, 0)
                        except renpy.IgnoreEvent:
                            pass
                        if inner.yadjustment.value == inner.yadjustment.range:
                            break
                    tail = _nmd_words((), pic("story_check_scrolled"))
                finally:
                    renpy.restart_interaction = restart
                check("scrolling the changes reaches the tail without moving the story",
                      inner.yadjustment.range > 0 and inner.yadjustment.value == inner.yadjustment.range
                      and outer.xadjustment.value == outer_x and bool(restarts) and "nmd_quiet_change: 3" in tail
                      and renpy.game.context().current == context_now and not store.thought_bubble_active,
                      repr((inner.yadjustment.value, inner.yadjustment.range, outer.xadjustment.value, len(restarts),
                            [w for w in tail if "nmd_quiet_change" in w])))
            viewport_size = (config.screen_width, config.screen_height)
            try:
                config.screen_width, config.screen_height = 800, 600
                crowded[0].rows[1].effect_adjustment.value = 0
                renpy.style.rebuild()
                renpy.display.screen.prepare_screens()
                narrow_words = _nmd_words((), pic("story_check_narrow"))
                narrow_writes = [(x, y) for s, x, y in _nmd_at if s.startswith("thought_bubble_active: ")]
                check("the narrow map shows the check, wrapped writes and readable ending",
                      narrow_words.count(condition) == 2 and "the game ends" in narrow_words
                      and len(set(y for x, y in narrow_writes)) > 1
                      and all(0 <= x < 800 and 0 <= y < 600 for x, y in narrow_writes),
                      repr(([w for w in narrow_words if "entry_points" in w or "ends" in w or "you:" in w],
                            narrow_writes[:4])))
                store.previous_story_chapter_finished = False
                store.next_story_chapter_unlocked = False
                _nmd_cards("nmd_compound_ending", 1)
                _nmd_words((), pic("story_compound_narrow"))
                full = "previous_story_chapter_finished is true and next_story_chapter_unlocked is true"
                expected_caption = (full, "previous_story_chapter_finished: false",
                                    "next_story_chapter_unlocked: false", "the game ends")
                caption = [(s, x, y, w, h) for s, x, y, w, h in _nmd_bounds if x >= 500 and s in expected_caption]
                check("both current values and the whole compound ending fit on the right at 800x600",
                      set(s for s, _x, _y, _w, _h in caption) == set(expected_caption)
                      and all(0 <= x <= 800 - w and 0 <= y <= 600 - h for _s, x, y, w, h in caption),
                      repr(caption))
            finally:
                config.screen_width, config.screen_height = viewport_size
                renpy.style.rebuild()
                renpy.display.screen.prepare_screens()
            store.nmd_caption_score = 0
            store.nmd_caption_text = None
            store.nmd_caption_blank = u""
            store.nmd_caption_box = ("private.rpy", 42)
            index = _URMIndex()
            index.build(_urmi_all_stmts(), 0, None)
            _nmd_cards("nmd_caption_start", 1)
            st_parity = urmnm_view()
            st_parity.later = urmnm_later(urmnm_model(None, 1), index)
            goals = {row[3]: row[:3] for row in st_parity.later}
            check("the footer never prints a current collection's contents",
                  goals.get("nmd_caption_box", (None, None, None))[1:] == (u"a collection", "loss"), repr(goals))
            for goal, word in (("nmd_caption_text", u"cleared"), ("nmd_caption_blank", u"empty")):
                row = goals.get(goal, (u"", None, None))
                check("the footer distinguishes a state from the same word stored as text",
                      row[0].endswith(u"is \u201c%s\u201d" % word) and row[1:] == (word, "loss"), repr(row))
            parity_words = _nmd_words((), pic("9_parity_footer_overview"))
            st_parity.later = ()
            check("goals footer renders 'What these choices decide later' and chips cleanly alongside overview",
                  "What these choices decide later" in parity_words
                  and u"Near \u201cTake the {left} key.\u201d \u00b7 nmd_caption_score is at least 2" in _nmd_cues
                  and not any("nmd_caption_start" in word for word in parity_words)
                  and "0/2" in parity_words,
                  repr((_nmd_cues, parity_words)))
            _nmd_cards("nmd_goal_types", 1)
            goal_model = urmnm_model(None, 1)
            store.nmd_goal_file = u'File "game/private.rpy", line 42'
            for live, words, tone in (
                    (u"false", u"\u201cfalse\u201d", "loss"), (True, u"true", "gain"),
                    (False, u"false", "loss"), (None, u"cleared", "loss"),
                    (u"", u"empty", "loss"), (0, u"0", "loss"),
                    (2, u"2", "loss"), (-2, u"-2", "loss"),
                    ((u"private.rpy", 42), u"a collection", "loss")):
                store.nmd_goal_explicit = store.nmd_goal_implicit = live
                goals = {row[3]: row[:3] for row in urmnm_later(goal_model, index)}
                explicit = goals.get("nmd_goal_explicit", ())
                implicit = goals.get("nmd_goal_implicit", ())
                check("an explicit Boolean check shows the actual stored value",
                      explicit[1:] == (words, tone), repr((live, explicit)))
                check("an implicit check shows truthiness",
                      implicit[1:] == ((u"true", "gain") if live else (u"false", "loss")),
                      repr((live, implicit)))
            check("the footer hides a filename anywhere in a current value",
                  goals.get("nmd_goal_file", ())[1:] == (u"a script file", "loss"), repr(goals))
            # Wave 5.3 Free roam and Sandbox views drawn
            roam_cards = _nmd_cards("nmd_roam_hub", 4)
            roam_words = _nmd_words((), pic("10_free_roam"))
            check("q2b Free roam draws dashed frame, place rows, needs chip, and moves the story on",
                  roam_cards and getattr(roam_cards[0], "roam", False)
                  and "Free roam" in roam_words and "Dorm" in roam_words and "Phone" in roam_words
                  and "moves the story on" in roam_words,
                  repr((getattr(roam_cards[0], "roam", None) if roam_cards else None, roam_words)))
            sb_cards = _nmd_cards("nmd_sandbox_hub", 4)
            sb_words = _nmd_words((), pic("11_sandbox"))
            check("q4a Sandbox draws by-place cards with open and needs chips and pickle-safe scope",
                  sb_cards and urmnm_story_mode() == "sandbox"
                  and "Sandbox" in sb_words and "Library" in sb_words and "Gym" in sb_words
                  and "open" in sb_words,
                  repr((urmnm_story_mode(), sb_words)))
        finally:
            if was_here is not None:
                store._urmsg_here = was_here
            if was_stack is not None:
                store._urmsg_live_stack = was_stack
            for name in ("carol_trust", "nerve", "carol_nerve", "branch", "entry_points_being_used",
                         "thought_bubble_active", "previous_story_chapter_finished", "next_story_chapter_unlocked",
                         "nmd_caption_score", "nmd_caption_text", "nmd_caption_blank", "nmd_caption_box"):
                if hasattr(store, name):
                    delattr(store, name)
'''

SHORT_CHECKS = u"""
label nmd_short_checks:
    menu:
        "Tell her the truth":
            "A moment passes."
        "Play it cool":
            "Another moment passes."
    "The room falls quiet."
    if nerve >= 3:
%s
    "A bell rings."
    if carol_trust >= 2:
%s
    "The door opens."
    if nerve >= 2:
%s
    "They wait."
    menu:
        "Sympathize with her":
            "That's difficult."
        "Be practical":
            "Let's go."
    return
label nmd_nested_checks:
    if nerve >= 3:
        if carol_trust >= 2:
%s
    else:
        if carol_trust >= 4:
%s
    "They wait."
    menu:
        "Speak":
            "Hello."
        "Leave":
            "Goodbye."
    return
label nmd_alternate_checks:
    if nerve >= 3:
%s
    elif carol_trust >= 2:
%s
    "They wait."
    menu:
        "Speak":
            "Hello."
        "Leave":
            "Goodbye."
    return
label nmd_mixed_checks:
    if nerve >= 3:
        if carol_trust >= 2:
%s
    else:
        if carol_trust >= 4:
%s
    "They wait."
    if carol_nerve >= 5:
%s
    "The room quiets."
    menu:
        "Speak":
            "Hello."
        "Leave":
            "Goodbye."
    return
""" % (said("Courage", 6, 8), said("Trust", 12, 8), said("Pause", 4, 8),
       said("Nested", 6, 12), said("Other nested branch", 12, 12),
       said("Courage", 6, 8), said("Trust", 12, 8),
       said("Short sibling", 6, 12), said("Long sibling", 25, 12), said("After rejoin", 8, 8))

WRAPPED = u'\nlabel nmd_wrapped_mixed_checks:\n    if branch == "Jill":\n'
WRAPPED_BODY, WRAPPED_CONTINUATION = SHORT_CHECKS.split("label nmd_mixed_checks:\n")[-1].split("\n    menu:", 1)
WRAPPED += u"\n".join(u"    " + line for line in WRAPPED_BODY.splitlines())
# Keep the alternate arm from reaching the later menu before the existing
# breadth-first search has found the large check in Jill's arm.
WRAPPED += u"\n    else:\n" + u"        pass\n" * 8
WRAPPED += u"\n    menu:" + WRAPPED_CONTINUATION
CROWDED_CHECK = u"""
label nmd_compound_ending:
    if previous_story_chapter_finished and next_story_chapter_unlocked:
        "The story stops here."
        return
    "The story continues."
    jump nmd_compound_ending

label nmd_long_ending_check:
    if entry_points_being_used:
        "The story stops here."
        return
    "The story continues."
    jump nmd_long_ending_check

label nmd_crowded_check:
    if entry_points_being_used:
        "The story stops here."
        return
    else:
%s
        "The story continues."
    if thought_bubble_active:
        "One more line."
    jump nmd_crowded_check
""" % (
    u"        $ thought_bubble_active = True\n"
    u"        $ thought_bubble_active = False\n"
    u"        $ nmd_quiet_change = 2\n"
    + u"".join(u"        $ thought_bubble_active = %s\n" % (i % 2 == 0) for i in range(2, 34))
    + u"        $ nmd_quiet_change = 3\n"
)

CAPTION_GOAL = u'''
label nmd_caption_start:
    "Take the {{left} key."
    menu:
        "Help":
            $ nmd_caption_score += 1
            $ nmd_caption_text = "cleared"
            $ nmd_caption_blank = "empty"
            $ nmd_caption_box = "ready"
        "Wait":
            pass
    if nmd_caption_score >= 2:
        "The conductor stops to help."
    if nmd_caption_text == "cleared" or nmd_caption_blank == "empty" or nmd_caption_box == "ready":
        "The second route opens."
    return

label nmd_goal_types:
    menu:
        "Try again":
            $ nmd_goal_explicit = True
            $ nmd_goal_implicit = True
            $ nmd_goal_file = "ready"
        "Wait":
            pass
    if nmd_goal_explicit == True or nmd_goal_implicit or nmd_goal_file == "ready":
        "The route opens."
    return
'''

ROUTE_WORLD = '''
label nmd_world_entry:
    menu:
        "Open the cabin":
            "The door opens."
        "Walk through the galley":
            "The cook waves."
    "First shared line."
    call nmd_world_call from nmd_world_resume
    "After return."
    jump nmd_world_forks

label nmd_world_call:
    "Call line."
    return

label nmd_world_forks:
    "Current shared line."
    "Shared final line."
    menu:
        "Take the port passage":
            menu:
                "Inspect the port lantern":
                    "The flame flickers."
                "Look through the porthole":
                    "A boat drifts past."
            jump nmd_world_deck
        "Take the starboard passage":
            menu:
                "Inspect the starboard lantern":
                    "The wick is dry."
                    jump nmd_world_deck
                "Follow the sound":
                    jump expression nmd_world_unknown()
    return

label nmd_world_deck:
    "The rain hits the deck."
    menu:
        "Turn at the mast":
            pass
        "Stand by the rail":
            pass
    return
'''
ROUTE_WORLD += "\n".join(
    '\nlabel nmd_world_long_%d:\n    "Another line."\n%s\n' %
    (i, "    jump nmd_world_long_%d" % (i + 1) if i < 26 else "    return")
    for i in range(27)
)
ROUTE_WORLD += '''
label nmd_world_budget:
    menu:
        "Take the shorter way":
            "One lantern line."
            jump nmd_world_deck
        "Take the longer way":
%s
            jump nmd_world_deck
''' % said("A long route", 500, 12)

PROBE_CODE += '''
    def _nmd_rounding(check):
        def card(w, h, x, y, scale):
            view = renpy.Render(w, h)
            _urmnm_canvas_rect(view, "#247657", 7, x, y, w - 4, h - 4, scale)
            return renpy.display.draw.render_to_texture(view, True)

        for scale in (1., 1.3):
            image = card(44, 32, 2, 2, scale)
            pixels = [image.get_at((x, y))[3] for x in range(2, 12) for y in range(2, 12)]
            check("Story line corners have fractional coverage at scale %.1f" % scale,
                  pixels.count(0) > 0 and pixels.count(255) > 0 and
                  sum(0 < alpha < 255 for alpha in pixels) >= 5,
                  "alpha values: %s" % sorted(set(pixels)))
            upright = card(44, 32, 0, 0, scale)
            clipped = card(44, 32, -3, -2, scale)
            check("Story line corners are clipped without reshaping at scale %.1f" % scale,
                  all(clipped.get_at((x, y)) == upright.get_at((x + 3, y + 2))
                      for x in range(41) for y in range(30)))

    def _nmd_rail_clipping(check):
        def rail(a, b, width):
            view = renpy.Render(44, 44)
            _urmnm_canvas_rail(view.canvas().get_surface(), "#486375", width, a, b)
            return renpy.display.draw.render_to_texture(view, True)

        for width in (1, 2, 3, 5):
            upright = rail((2, 10), (32, 10), width)
            clipped = rail((-8, 0), (22, 0), width)
            check("Story line rails clip cleanly at width %d" % width,
                  all(clipped.get_at((x, y)) == upright.get_at((x + 10, y + 10))
                      for x in range(30) for y in range(15)))

    def _nmd_route_world(check):
        lookup = renpy.game.script.lookup
        block = lookup("nmd_world_entry").block
        menu = block[0]
        call = next(node for node in block if type(node).__name__ == "Call")
        direct = block[-1]
        callee = lookup("nmd_world_call")
        line, returned = callee.block[0], callee.block[-1]
        landing = lookup("nmd_world_forks")
        here = landing.block[0]
        main = ((), ())
        frame = ((call.name,), (call.next.name,))
        receipts = (
            ("Menu", menu.name, menu.items[0][2][0].name, main, main),
            ("Call", call.name, callee.name, main, frame),
            ("Label", callee.name, line.name, frame, frame),
            ("Return", returned.name, call.next.name, frame, main),
            ("Jump", direct.name, landing.name, main, main),
            ("Label", landing.name, here.name, main, main),
        )
        for step in _urmnm_route_plan_steps(here, main, receipts, (), False):
            if isinstance(step, _URMSGDone):
                plan = step.result
        check("the Story line count crosses labels, a call and its return",
              (plan.stretch.advanced, plan.stretch.count) == (3, 5),
              repr((plan.stretch.advanced, plan.stretch.count)))
        check("the selected choice remains in Story line history",
              [item.choice for item in plan.past] == ["Open the cabin"])
        arms = {arm.caption: arm for region in plan.regions if region.fork
                for arm in region.fork.arms}
        check("independent future forks share the deck line once",
              "Inspect the port lantern" in arms and "Turn at the mast" in arms
              and "Inspect the starboard lantern" in arms
              and arms["Inspect the starboard lantern"].count == 1
              and sum(region.stretch.cue == "The rain hits the deck."
                      for region in plan.regions) == 1, repr(sorted(arms)))
        check("an opaque destination stays open without a finite count",
              "Follow the sound" in arms and arms["Follow the sound"].ending == "unknown"
              and arms["Follow the sound"].count is None)

        fork = next(node for node in landing.block if type(node).__name__ == "Menu")
        starboard = fork.items[1][2][0]
        lantern = starboard.items[0][2]
        jump = lantern[-1]
        deck = lookup("nmd_world_deck")
        first_line = deck.block[0]
        travelled = receipts + (
            ("Menu", fork.name, starboard.name, main, main),
            ("Menu", starboard.name, lantern[0].name, main, main),
            ("Jump", jump.name, deck.name, main, main),
            ("Label", deck.name, first_line.name, main, main),
        )
        for step in _urmnm_route_plan_steps(first_line, main, travelled, (), False):
            if isinstance(step, _URMSGDone):
                plan = step.result
        check("the live count starts again on the first shared line",
              (plan.stretch.advanced, plan.stretch.count) == (0, 1),
              repr((plan.stretch.advanced, plan.stretch.count)))

        long_route = []
        for i in range(27):
            location = lookup("nmd_world_long_%d" % i)
            current = location.block[0]
            long_route.append(("Label", location.name, current.name, main, main))
            if i < 26:
                jump = location.block[-1]
                long_route.append(("Jump", jump.name, "nmd_world_long_%d" % (i + 1), main, main))
        for step in _urmnm_route_plan_steps(current, main, tuple(long_route[-_URMNM_ROUTE_LIMIT:]), (), False):
            if isinstance(step, _URMSGDone):
                plan = step.result
        check("a truncated journal retains the known forward path without a fraction",
              plan.stretch.count is None and plan.stretch.advanced is None and not plan.stretch.open_end,
              repr(plan.stretch))

        fork = lookup("nmd_world_budget").block[0]
        short = fork.items[0][2]
        receipts = (("Menu", fork.name, short[0].name, main, main),
                    ("Jump", short[-1].name, deck.name, main, main),
                    ("Label", deck.name, first_line.name, main, main))
        for step in _urmnm_route_plan_steps(first_line, main, receipts, (), False):
            if isinstance(step, _URMSGDone):
                plan = step.result
        check("an unfinished alternate route cannot certify the interval start",
              plan.stretch.count is None and plan.stretch.advanced is None and not plan.stretch.open_end,
              repr(plan.stretch))
'''

AUDIO_ROUTES = '''
label nmd_audio_route:
    "Listen for the signal."
    play music "signal.ogg"
    queue music ["bell.ogg", "signal.ogg"]
    stop music fadeout 1.0
    "The signal is clear."
    menu:
        "Enter the depot":
            play sound "bell.ogg"
            $ nmd_audio_points += 1
            "The gate opens."
        "Wait by the tracks":
            "The signal repeats."
    "We are through."
    return

label nmd_audio_dynamic:
    "Wait for the music."
    play music nmd_audio_expression()
    "Its destination is uncertain."
    return
'''

PROBE_CODE += '''
    def nmd_audio_expression():
        store.nmd_audio_calls += 1
        return "signal.ogg"

    def _nmd_audio_routes(check, pic):
        # The installer's bare compiler has no native audio registrations.
        # Load these statements after the running engine registers them.
        renpy.load_string(_nmd_audio_fixture, filename="nmd_audio_fixture.rpy")
        lookup = renpy.game.script.lookup
        block = lookup("nmd_audio_route").block
        here = _urmnm_route_local(block[0])
        audio = next(node for node in block if type(node).__name__ == "UserStatement")
        store.nmd_audio_points = store.nmd_audio_calls = 0
        main = ((), ())
        plan = _urmsg_drain(_urmnm_route_plan_steps(here, main, (), (), False))
        active = store._urmnm_canvas_active
        view = _URMNMCanvas(plan, True, None)
        view.stamp = _urm_store_stamp()
        store._urmnm_canvas_active = lambda: view
        try:
            words = _nmd_words((), pic("story_audio"))
        finally:
            store._urmnm_canvas_active = active
        check("Story line draws both options beyond native audio cues",
              "Enter the depot" in words and "Wait by the tracks" in words,
              repr(words))
        arm = plan.fork.arms[0] if plan.fork else None
        check("an audio cue in a choice preserves its changes and dialogue count",
              arm is not None and arm.count == 1
              and any(cell[1] == "nmd_audio_points" for row in arm.rows for cell in row),
              repr(arm))

        dynamic_block = lookup("nmd_audio_dynamic").block
        dynamic = _urmnm_route_local(dynamic_block[0])
        dynamic_audio = next(node for node in dynamic_block if type(node).__name__ == "UserStatement")
        trace, status = _urmsg_drain(_urmnm_route_walk_steps((dynamic, main), [40]))
        check("an audio expression containing a call remains opaque and unexecuted",
              status == "unknown" and trace[-1][0] is dynamic_audio and not store.nmd_audio_calls)

        entry = renpy.statements.registry[("play", "music")]
        execute = entry["execute"]
        entry["execute"] = lambda *args: nmd_audio_expression()
        try:
            trace, status = _urmsg_drain(_urmnm_route_walk_steps((here, main), [40]))
        finally:
            entry["execute"] = execute
        check("a game replacement for native play stays opaque and unexecuted",
              status == "unknown" and trace[-1][0] is audio and not store.nmd_audio_calls)
'''
PROBE_CODE += "\n    _nmd_audio_fixture = %r\n" % AUDIO_ROUTES

PROBE_FILES = {"nmd_story.rpy": (STORY + SHORT_CHECKS + WRAPPED + CROWDED_CHECK + CAPTION_GOAL + ROUTE_WORLD).encode("utf-8")}
PROBE_ENTRY = "_nmd_probe"
PROBE_PIC_ENV = "URMNMD_PICTURES"
PROBE_TAG_ENV = "URMNMD_TAG"
PROBE_MIN_ENGINES = 2


if __name__ == "__main__":
    sys.exit(prop_probes.main_single(__file__, sys.argv))
