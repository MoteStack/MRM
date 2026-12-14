# ---------------------------------------------------------------------------
# Now: is a test true in the game right now
# ---------------------------------------------------------------------------
#
# The layer under every feature that asks the live store. Then, in the same
# block: facts (14_facts: what a choice holds, the gates ahead) and words
# and tones (15_words: text, colours, icons, a branch's rows). Moved here
# unchanged from 20_cards, so a feature no longer needs the cards feature
# to use them (CODE_MAP.md, layers).

init 999 python:

    # A behaviour fix, switched like the story graph's (every _URMSG_FIX_
    # name is True in a game; the comparisons with the frozen readers turn
    # them off): a test that calls a function is never run to see whether
    # it holds. A call can do anything - roll the game's dice, count a
    # visit. Read only what is proved without running it (the user's pick,
    # 2026-11-20).
    _URMSG_FIX_CALLS = True

    import ast as _urm_ast

    # The text of a test -> whether it calls something. Asked on every
    # redraw, so remembered; the script's tests are a fixed set.
    _URM_CALLS = python_dict()

    def _urm_engine_answer(call):
        """A call that only reads the engine's fixed answer for the device -
        renpy.variant("pc") - handed nothing but a literal: no dice, no
        visit count, no game code (Summer with Mia's name screens)."""

        func = call.func
        if not (isinstance(func, _urm_ast.Attribute) and func.attr == "variant"
                and isinstance(func.value, _urm_ast.Name) and func.value.id == "renpy"):
            return False
        if (getattr(call, "keywords", None) or getattr(call, "starargs", None)
                or getattr(call, "kwargs", None) or len(call.args) != 1):
            return False
        try:
            _urm_ast.literal_eval(call.args[0])
        except Exception:
            return False
        return True

    def _urm_calls(text):
        """True when the test calls a function, False when it does not,
        None when it cannot be read as an expression. Asking the engine
        which device it runs on (_urm_engine_answer) is not a call."""

        try:
            return _URM_CALLS[text]
        except KeyError:
            pass
        try:
            found = False
            for node in _urm_ast.walk(_urm_ast.parse(text.strip(), mode="eval")):
                if isinstance(node, _urm_ast.Call) and not _urm_engine_answer(node):
                    found = True
                    break
        except Exception:
            found = None
        _URM_CALLS[text] = found
        return found

    # The condition reader uses exact primitives in both live and projected state.
    # The snapshot's None key marks a point after an unknown state change.
    # Ren'Py 7 can expose future's compatibility module as "builtins". The
    # parser and the game's store values use the native Python 2 types.
    try:
        import __builtin__ as _urm_test_builtins
        _URM_TEST_NUMBERS = (_urm_test_builtins.int, _urm_test_builtins.long, _urm_test_builtins.float)
    except ImportError:
        import builtins as _urm_test_builtins
        _URM_TEST_NUMBERS = (_urm_test_builtins.int, _urm_test_builtins.float)
    _URM_TEST_PRIMITIVES = _URM_TEST_NUMBERS + _urmsg_texts + (_urm_test_builtins.bool, _urm_test_builtins.type(None))
    _URM_TEST_UNKNOWN = python_object()

    def _urm_test_primitive(value):
        kind = _urm_test_builtins.type(value)
        return value if _urm_test_builtins.any(kind is allowed for allowed in _URM_TEST_PRIMITIVES) else _URM_TEST_UNKNOWN

    def _urm_test_singleton_identity(left, right):
        # An AST literal can be a different object from one in compiled
        # game code. A singleton has the same identity in both.
        return _urm_test_builtins.any(left is item or right is item for item in (None, True, False))

    def _urm_test_name(node):
        if isinstance(node, _urm_ast.Name):
            return _urmsg_name(node)
        if isinstance(node, _urm_ast.Attribute) and isinstance(node.value, _urm_ast.Name):
            if node.value.id == "store":
                return node.attr
        return None

    def _urm_test_read(name, snapshot, deps=None):
        if name is None:
            return _URM_TEST_UNKNOWN
        if name in snapshot:
            return _urm_test_primitive(snapshot[name])
        if None in snapshot:
            return _URM_TEST_UNKNOWN
        value = _urm_test_primitive(_urm_test_builtins.vars(renpy.store).get(name, _URM_TEST_UNKNOWN))
        if deps is not None and value is not _URM_TEST_UNKNOWN and len(deps) < 200:
            deps[name] = value
        return value

    def _urm_test_truth(node, snapshot):
        # Short circuit even for unsupported expressions: an earlier operand
        # might change the store if played by the engine.
        value = _urm_test_value(node, snapshot)
        return None if value is _URM_TEST_UNKNOWN else _urm_test_builtins.bool(value)

    def _urm_test_inline(node):
        """A call of a verified one-line helper read as the test it returns
        (_urmsg_helper_test); any other node as it is."""
        if isinstance(node, _urm_ast.Call):
            inner = _urmsg_helper_test(node)
            if inner is not None:
                return inner
        return node

    def _urm_test_value(node, snapshot, deps=None):
        node = _urm_test_inline(node)
        known, value = _urmsg_literal(node)
        if known:
            return _urm_test_primitive(value)
        name = _urm_test_name(node)
        if name is not None:
            return _urm_test_read(name, snapshot, deps)
        try:
            if isinstance(node, _urm_ast.BoolOp):
                conjunction = isinstance(node.op, _urm_ast.And)
                for child in node.values:
                    value = _urm_test_value(child, snapshot, deps)
                    if value is _URM_TEST_UNKNOWN or _urm_test_builtins.bool(value) != conjunction:
                        return value
                return value
            if isinstance(node, _urm_ast.UnaryOp):
                value = _urm_test_value(node.operand, snapshot, deps)
                if value is _URM_TEST_UNKNOWN:
                    return value
                if isinstance(node.op, _urm_ast.Not):
                    return not value
                if _urm_test_builtins.type(value) in _URM_TEST_NUMBERS:
                    if isinstance(node.op, _urm_ast.USub):
                        return -value
                    if isinstance(node.op, _urm_ast.UAdd):
                        return value
            if isinstance(node, _urm_ast.Compare):
                current = _urm_test_value(node.left, snapshot, deps)
                if current is _URM_TEST_UNKNOWN:
                    return current
                for op, next_node in zip(node.ops, node.comparators):
                    compare = _URMP_CMP.get(_urm_test_builtins.type(op))
                    if compare is None:
                        return _URM_TEST_UNKNOWN
                    other = _urm_test_value(next_node, snapshot, deps)
                    if other is _URM_TEST_UNKNOWN:
                        return _URM_TEST_UNKNOWN
                    if isinstance(op, (_urm_ast.Is, _urm_ast.IsNot)) and not _urm_test_singleton_identity(current, other):
                        return _URM_TEST_UNKNOWN
                    if not compare(current, other):
                        return False
                    current = other
                return True
            if isinstance(node, _urm_ast.IfExp):
                cond = _urm_test_value(node.test, snapshot, deps)
                if cond is not _URM_TEST_UNKNOWN:
                    return _urm_test_value(node.body if cond else node.orelse, snapshot, deps)
            if isinstance(node, _urm_ast.BinOp):
                left = _urm_test_value(node.left, snapshot, deps)
                right = _urm_test_value(node.right, snapshot, deps)
                op = _urm_test_builtins.type(node.op)
                if _urm_test_builtins.type(left) in _URM_TEST_NUMBERS and _urm_test_builtins.type(right) in _URM_TEST_NUMBERS and op in (
                        _urm_ast.Add, _urm_ast.Sub, _urm_ast.Mult, _urm_ast.FloorDiv):
                    return _urm_test_primitive(_URMP_BIN[op](left, right))
        except (ArithmeticError, TypeError, ValueError):
            return _URM_TEST_UNKNOWN
        return _URM_TEST_UNKNOWN

    def _urm_truth(expression):
        """
        Whether a condition holds right now, or None if that cannot be said:
        the one answer every display gives (the user's pick, 2026-11-20).

        A test that calls a function is not run (_URMSG_FIX_CALLS): a flag
        test the flags reading knows is read from its collection instead
        (_urm_call_truth, 61_now_values). A verified one-line helper is read
        through its return expression. An opaque call leaves the answer
        unknown if Python would reach it. The existing no-call path uses
        Ren'Py's evaluator, including the engine's device tests.

        BaseException is caught, not Exception: this runs while the overlay is
        being built, and a game condition that calls sys.exit would otherwise
        surface as Ren'Py's exception screen rather than a quiet unknown.
        """

        try:
            text = u"%s" % (expression,)
            if _URMSG_FIX_CALLS:
                calls = _urm_calls(text)
                if calls is True:
                    return _urm_call_truth(text)
                if calls is None:
                    return None
            return bool(renpy.python.py_eval(text))
        except BaseException:
            return None

    def _urm_now(name):
        """
        (True, value) for what a store name holds right now - elena_love,
        persistent.seen_end, mc.trust - or (False, None) when it cannot be
        read (not set yet). The one reader of "what the player has now":
        the map, the cards and the alert's goal words all ask it.
        """

        try:
            obj = renpy.store
            parts = name.split(".")
            if parts[0] == "persistent":
                obj = persistent
                parts = parts[1:]
            for part in parts:
                obj = getattr(obj, part)
            return True, obj
        except BaseException:
            return False, None

    # ------------------------------------------------------------------
    # What comes next: the menu on screen, the check ahead, taking either
    # ------------------------------------------------------------------
    #
    # Read the menu or check ahead from the story graph. A menu is on screen
    # when the game is
    # on a Menu statement; a check is ahead when the line on screen waits
    # for the player and an if-statement follows before anything else
    # waits, within the look-ahead (the player's setting, 20 by default:
    # counted per statement, so `scene x with dissolve` is three). A jump
    # or a call on the way is followed to its label. What is announced is
    # decided by the notification after it reads the whole chain.

    _urm_setting_add("urmcLookAhead", 20)

    _URM_LOOKAHEAD_MIN = 5
    _URM_LOOKAHEAD_MAX = 500

    def _urm_lookahead():
        """How many statements ahead a check is looked for."""

        try:
            value = int(_urm_setting("urmcLookAhead"))
        except Exception:
            return 20
        return min(_URM_LOOKAHEAD_MAX, max(_URM_LOOKAHEAD_MIN, value))

    def _urm_menu_here():
        """The Menu statement the game is on, or None."""

        node = _urmsg_here()
        if node is not None and _urmsg_kind(node) == _URMSG_K_MENU:
            return node
        return None

    def _urm_file_can_save(page, number):
        """The engine's own permission to write a slot."""
        try:
            return bool(renpy.is_sensitive(FileSave(int(number), page=page, confirm=False)))
        except Exception:
            return False

    _urm_choice_slot_check = None

    def _urm_choice_slot_check_add(check):
        """Saves supplies the availability of a fresh slot."""
        global _urm_choice_slot_check
        _urm_choice_slot_check = check

    def _urm_choice_can_save():
        """A live menu the engine can keep in a new slot."""
        context = renpy.game.context()
        return (context.rollback and not store._in_replay
                and getattr(context.info, "_current_interact_type", None) == "menu"
                and _urm_menu_here() is not None and _urm_file_can_save("1", 1)
                and _urm_choice_slot_check is not None and _urm_choice_slot_check())

    def _urm_choice_here():
        """The choice the game is on, in any shape (_urmsg_choice: a menu, a
        called screen, buttons before ui.interact, a menu shown by a
        function), or None. A route the code picks is not on screen. The
        map rework opens on it; the readers above stay as they are."""

        node = _urmsg_here()
        if node is None:
            return None
        choice = _urmsg_choice(node)
        if choice is None or choice.shape == "code":
            return None
        return choice

    def _urm_choices_here():
        """The choices of the menu on screen, [(index, text, condition,
        block)], index into the menu's items; a caption (no block) is not
        a choice, and neither is one the menu's `set` already holds: the
        engine leaves those off the screen (renpy.exports.menu, every
        engine 7.3.5 - 8.5). Empty when no menu is on screen."""

        return _urm_choices_of(_urm_menu_here())

    def _urm_choices_of(menu):
        """_urm_choices_here for a given Menu statement (None: [])."""

        out = python_list()
        if menu is None:
            return out
        chosen = ()
        if getattr(menu, "set", None):
            try:
                chosen = renpy.python.py_eval(menu.set)
            except BaseException:
                chosen = ()
        for i, item in enumerate(getattr(menu, "items", None) or ()):
            if len(item) >= 3 and item[2]:
                try:
                    if item[0] in chosen:
                        continue
                except Exception:
                    pass
                out.append((i, item[0], item[1], item[2]))
        return out

    def _urm_gate_ahead():
        """The first if-statement ahead of the line on screen, or None."""

        try:
            node = _urmsg_here()
            if node is None or not _urmsg_blocks_urm(node):
                return None
            ahead = _urmsg_step_urm(node)
            for _n in range(_urm_lookahead()):
                if ahead is None or ahead is _URMSG_LOST:
                    return None
                if _urmsg_kind(ahead) == _URMSG_K_IF:
                    return ahead
                if _urmsg_blocks_urm(ahead):
                    return None
                ahead = _urmsg_step_urm(ahead)
        except Exception:
            pass
        return None

    # ---- a skip stopped at a check, held to resume
    #
    # A feature that stops a skip because a check comes into view (the
    # corner card's "Stop skipping at a check", 34_words) stops it here,
    # and the skip it stopped - slow, or fast to the next choice - is held
    # with the statement on screen. The dialogue click that resumes it
    # (81_rollback) asks _urm_skip_held, which gives
    # it only on that same statement and drops it anywhere else: a player
    # who read on with a key, or started a new game, never sees a skip
    # start out of nowhere. Kept in our memory, never in a save.

    class _URMSkipHold(python_object):
        def __init__(self):
            self.resume = None   # the skip stopped: "slow" or "fast"
            self.at = None       # the statement it stopped on

    def _urm_skip_hold():
        return _urm_kept("skip_hold", _URMSkipHold)

    def _urm_stop_skipping():
        """Stop the skip, held to resume on this statement."""

        if config.skipping:
            hold = _urm_skip_hold()
            hold.resume, hold.at = config.skipping, _urmsg_here()
        config.skipping = None

    def _urm_skip_held():
        """The skip held on the statement on screen, or None."""

        hold = _urm_skip_hold()
        if hold.resume and hold.at is not _urmsg_here():
            _urm_skip_forget()
        return hold.resume

    def _urm_skip_forget():
        hold = _urm_skip_hold()
        hold.resume = hold.at = None

    # ---- taking a choice or a way
    #
    # A choice is taken at once, hidden or not: the menu returns it as if
    # it had been clicked (fixed rollback allowed, as URM's Select did). A
    # way the game picks is taken when the game gets there: Take remembers
    # [(if-statement, arm)] - every earlier if-statement falls through
    # (arm -1), then the arm - and the if-statement goes that way when it
    # runs, however the game reached it, once (the engine's side is its own
    # block, at the end of 61_now_values). Loading a save forgets what was
    # not reached yet.

    def _urm_take_way(spec, words=None):
        """Take these ways when the game gets there: spec is
        [(if-statement, arm or -1)], in the order the game runs them."""

        state = _urm_take_state()
        state.owner = None
        state.pending = python_list(spec)
        renpy.notify(words or "MRM: that way will be taken when the game gets there")
        renpy.restart_interaction()

    def _urm_taken(node):
        """The arm a Take still waits to send this if-statement down, or None."""

        for target, arm in _urm_take_state().pending:
            if target is node:
                return arm
        return None
