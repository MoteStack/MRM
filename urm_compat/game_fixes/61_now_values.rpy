# ---------------------------------------------------------------------------
# Now: values and flags, read without running the game's code
# ---------------------------------------------------------------------------
#
# The "now" layer's second piece (the first is 13_now): the read-only
# evaluator of the variable window (from 70) and the reading of flags a game
# keeps as words in a collection (from 83). Every display may ask them, and
# neither calls a function the game defined. Its own block after the script
# index (60): the operator tables are built from the index's ast names while
# the game loads. Moved unchanged (CODE_MAP.md, layers).

init 999 python:

    import operator as _urmp_op

    _URMP_UNK = python_object()

    _URMP_BIN = python_dict()
    for _urmp_k, _urmp_f in (("Add", _urmp_op.add), ("Sub", _urmp_op.sub),
                             ("Mult", _urmp_op.mul), ("Div", _urmp_op.truediv),
                             ("FloorDiv", _urmp_op.floordiv), ("Mod", _urmp_op.mod)):
        if hasattr(_urmi_ast, _urmp_k):
            _URMP_BIN[getattr(_urmi_ast, _urmp_k)] = _urmp_f

    _URMP_CMP = python_dict()
    for _urmp_k, _urmp_f in (("Eq", _urmp_op.eq), ("NotEq", _urmp_op.ne),
                             ("Lt", _urmp_op.lt), ("LtE", _urmp_op.le),
                             ("Gt", _urmp_op.gt), ("GtE", _urmp_op.ge),
                             ("Is", _urmp_op.is_), ("IsNot", _urmp_op.is_not),
                             ("In", lambda a, b: a in b),
                             ("NotIn", lambda a, b: a not in b)):
        if hasattr(_urmi_ast, _urmp_k):
            _URMP_CMP[getattr(_urmi_ast, _urmp_k)] = _urmp_f

    def _urmp_state():
        return _urm_kept("now_values", python_dict)

    def _urmp_bucket(key):
        st = _urmp_state()
        found = st.get(key)
        if found is None:
            found = python_dict()
            st[key] = found
        return found


    # ------------------------------------------------------------------
    # A read-only evaluator
    # ------------------------------------------------------------------

    def _urmp_parse(text):
        cache = _urmp_bucket("parse")
        try:
            return cache[text]
        except KeyError:
            pass
        try:
            tree = _urmi_ast.parse(text.strip(), mode="eval").body
        except Exception:
            tree = None
        cache[text] = tree
        return tree

    def _urmp_ev(node, target=None, cand=None, depth=0):
        """
        The value of an expression from the store as it is now - or, with
        `target`, as if that one name held `cand`. _URMP_UNK when it cannot
        tell. Only reads: the one call it makes is len().
        """

        if depth > 40 or node is None:
            return _URMP_UNK

        if isinstance(node, (_urmi_ast.Call, _urmi_ast.Compare)):
            flagname = _urmfl_name_of(node)
            if flagname is not None:
                if target is not None and flagname == target:
                    return cand
                value = urmfl_is_on(flagname)
                if value is None:
                    return _URMP_UNK
                rec = _urmp_state().get("deps")
                if rec is not None and len(rec) < 200:
                    rec[flagname] = value
                return value

        if isinstance(node, (_urmi_ast.Name, _urmi_ast.Attribute, _urmi_ast.Subscript)):
            if target is not None and _urmi_name(node) == target:
                return cand
            # While a panel is being worked out, remember every plain value it
            # read, so a cached panel is thrown away when one of them changes
            # (edit ainepoint, reopen aineroute: "you have 11" must not stay).
            rec = _urmp_state().get("deps")
            if rec is not None:
                value = _urmp_ev_inner(node, target, cand, depth)
                if len(rec) < 200 and isinstance(value, (bool, int, float, type(None)) + _urmi_text):
                    key = _urmi_name(node)
                    if key is not None:
                        rec[key] = value
                return value
        return _urmp_ev_inner(node, target, cand, depth)

    def _urmp_ev_inner(node, target, cand, depth):

        ok, value = _urmi_literal(node)
        if ok:
            return value

        try:
            if isinstance(node, _urmi_ast.Name):
                store = renpy.store.__dict__
                if node.id in store:
                    return store[node.id]
                return _URMP_UNK

            if isinstance(node, _urmi_ast.Attribute):
                base = _urmp_ev(node.value, target, cand, depth + 1)
                if base is _URMP_UNK:
                    return base
                return getattr(base, node.attr)

            if isinstance(node, _urmi_ast.Subscript):
                key = node.slice
                if hasattr(_urmi_ast, "Index") and isinstance(key, _urmi_ast.Index):
                    key = key.value
                if isinstance(key, _urmi_ast.Slice):
                    return _URMP_UNK
                base = _urmp_ev(node.value, target, cand, depth + 1)
                k = _urmp_ev(key, target, cand, depth + 1)
                if base is _URMP_UNK or k is _URMP_UNK:
                    return _URMP_UNK
                return base[k]

            if isinstance(node, _urmi_ast.BinOp):
                fn = _URMP_BIN.get(type(node.op))
                left = _urmp_ev(node.left, target, cand, depth + 1)
                right = _urmp_ev(node.right, target, cand, depth + 1)
                if fn is None or left is _URMP_UNK or right is _URMP_UNK:
                    return _URMP_UNK
                return fn(left, right)

            if isinstance(node, _urmi_ast.UnaryOp):
                inner = _urmp_ev(node.operand, target, cand, depth + 1)
                if inner is _URMP_UNK:
                    return inner
                if isinstance(node.op, _urmi_ast.Not):
                    return not inner
                if isinstance(node.op, _urmi_ast.USub):
                    return -inner
                if isinstance(node.op, _urmi_ast.UAdd):
                    return +inner
                return _URMP_UNK

            if isinstance(node, _urmi_ast.Compare):
                left = _urmp_ev(node.left, target, cand, depth + 1)
                if left is _URMP_UNK:
                    return left
                for op_node, comp in zip(node.ops, node.comparators):
                    fn = _URMP_CMP.get(type(op_node))
                    right = _urmp_ev(comp, target, cand, depth + 1)
                    if fn is None or right is _URMP_UNK:
                        return _URMP_UNK
                    if not fn(left, right):
                        return False
                    left = right
                return True

            if isinstance(node, _urmi_ast.BoolOp):
                unknown = False
                is_and = isinstance(node.op, _urmi_ast.And)
                result = is_and
                for part in node.values:
                    value = _urmp_ev(part, target, cand, depth + 1)
                    if value is _URMP_UNK:
                        unknown = True
                        continue
                    if is_and and not value:
                        return value
                    if not is_and and value:
                        return value
                    result = value
                if unknown:
                    return _URMP_UNK
                return result

            if isinstance(node, _urmi_ast.IfExp):
                test = _urmp_ev(node.test, target, cand, depth + 1)
                if test is _URMP_UNK:
                    return test
                return _urmp_ev(node.body if test else node.orelse, target, cand, depth + 1)

            if isinstance(node, _urmi_ast.Call):
                func = node.func
                if isinstance(func, _urmi_ast.Name) and func.id == "len" \
                        and len(node.args) == 1:
                    inner = _urmp_ev(node.args[0], target, cand, depth + 1)
                    if inner is _URMP_UNK:
                        return inner
                    return len(inner)
                return _URMP_UNK

        except Exception:
            return _URMP_UNK

        return _URMP_UNK

    def _urmp_len_call(node):
        return (isinstance(node.func, _urmi_ast.Name) and node.func.id == "len" and len(node.args) == 1
                and not (node.keywords or getattr(node, "starargs", None) or getattr(node, "kwargs", None)))

    def _urmp_condition_needs_safe_reads(text):
        """Whether a branch contains a call beyond the panel's legacy readers."""
        if not _urm_calls(text):
            return False
        tree = _urmp_parse(text)
        return tree is not None and _urm_builtins.any(
                isinstance(part, _urmi_ast.Call) and _urmfl_name_of(part) is None and not _urmp_len_call(part)
                for part in _urmi_ast.walk(tree))

    def _urmp_condition(tree, target, candidate, safe_reads):
        if safe_reads:
            result = _urm_test_value(tree, {target: candidate}, _urmp_state().get("deps"))
            return _URMP_UNK if result is _URM_TEST_UNKNOWN else result
        return _urmp_ev(tree, target, candidate)

    def _urmp_value(name):
        if _urmfl_record(name) is not None:
            value = urmfl_is_on(name)
            return _URMP_UNK if value is None else value
        return _urmp_ev(_urmp_parse(name))
    def _urmfl_index():
        index = _urmi_index()
        if index is None or index.state != "ready" or not getattr(index, "flags", None):
            return None
        return index

    def _urmfl_record(name):
        index = _urmfl_index()
        if index is None or not isinstance(name, _urmi_text):
            return None
        return index.flags.get(name)

    def _urmfl_getters(index):
        found = getattr(index, "_urmflGetters", None)
        if found is None:
            found = python_dict()
            for fname, (role, coll, _attr) in index.helpers.items():
                if role == "get" and coll not in found:
                    found[coll] = fname
            index._urmflGetters = found
        return found

    def _urmfl_name_of(node):
        """The flag a test is, for true("x") and "x" in coll - else None."""

        index = _urmfl_index()
        if index is None:
            return None
        if isinstance(node, _urmi_ast.Call):
            if not isinstance(node.func, _urmi_ast.Name) or not node.args:
                return None
            ok, word = _urmi_literal(node.args[0])
            if not ok or not isinstance(word, _urmi_text):
                return None
            name = u'%s("%s")' % (node.func.id, word)
            return name if name in index.flags else None
        if isinstance(node, _urmi_ast.Compare) and len(node.ops) == 1 and \
                isinstance(node.ops[0], (_urmi_ast.In, _urmi_ast.NotIn)):
            ok, word = _urmi_literal(node.left)
            coll = _urmi_name(node.comparators[0])
            if not ok or not isinstance(word, _urmi_text) or coll is None:
                return None
            getter = _urmfl_getters(index).get(coll)
            name = u'%s("%s")' % (getter, word) if getter else u'"%s" in %s' % (word, coll)
            return name if name in index.flags else None
        return None

    def _urmfl_collection(rec):
        try:
            value = _urmp_ev(_urmp_parse(rec.coll))
        except Exception:
            return None
        if value is _URMP_UNK:
            return None
        return value

    def _urmfl_matches(rec, member):
        if rec.attr:
            return getattr(member, rec.attr, None) == rec.word
        return member == rec.word

    def urmfl_is_on(name):
        """True / False, or None when the game has not made the collection yet."""

        rec = _urmfl_record(name)
        if rec is None:
            return None
        coll = _urmfl_collection(rec)
        if coll is None:
            return False
        try:
            if isinstance(coll, python_dict):
                return bool(coll.get(rec.word))
            for member in coll:
                if _urmfl_matches(rec, member):
                    return True
            return False
        except Exception:
            return None

    def _urm_call_truth(text):
        """Read a condition containing calls without running its helpers."""

        tree = _urmp_parse(text)
        if tree is None:
            return None
        for node in _urm_ast.walk(tree):
            if isinstance(node, _urm_ast.Call) and _urmfl_name_of(node) is None:
                return _urm_test_truth(tree, python_dict())
        value = _urmp_ev(tree)
        if value is _URMP_UNK:
            return _urm_test_truth(tree, python_dict())
        return bool(value)

# ---------------------------------------------------------------------------
# Take: an if-statement goes the way the player took
# ---------------------------------------------------------------------------
#
# The engine's side of Take on a way the game picks (13_now, the reader of
# what comes next, `_urm_take_way`): a list of [(if-statement, arm)], kept
# in our memory; when one of those if-statements runs, it goes down that
# arm (-1: none of its arms) instead of testing, once. Loading a save
# forgets it. Its own block: it changes the engine as the game loads, and
# the blocks a test loads for words and facts must not.

init 999 python:

    class _URMTakeState(python_object):
        def __init__(self):
            self.pending = python_list()   # [(if-statement, arm)], -1 = none matches
            self.owner = None
            self.scope = None
            self.checkpoint = None

    class _URMTakeScope(python_object):
        def __init__(self, context, log, node, kind):
            self.context, self.log, self.node, self.kind = context, log, node, kind
            self.replay = None
            self.checks = ()

    _URM_TAKE_RECEIPT = "mrm.take.1"

    def _urm_take_state():
        return _urm_kept("take", _URMTakeState)

    def _urm_take_scope(kind):
        scope = _urm_take_state().scope
        if (scope is not None and scope.kind == kind and scope.context is renpy.game.context()
                and scope.log is renpy.game.log and scope.node is _urmsg_here()):
            return scope
        return None

    def _urm_take_key(kind):
        scope = _urm_take_scope(kind)
        return id(scope) if scope is not None else None

    def _urm_take_history_choice():
        scope = _urm_take_scope("choices")
        if scope is not None and scope.replay and renpy.in_fixed_rollback():
            return scope.replay[3]
        return None

    def _urm_take_fixed_check():
        scope = _urm_take_scope("paths")
        return scope is not None and scope.replay is not None and renpy.in_fixed_rollback()

    def _urm_take_record(scope, receipt, result):
        _urm_take_state().checkpoint = (scope, receipt, result)

    def _urm_take_menu_result(index, action=None, caption=None, forced=False):
        scope = _urm_take_scope("choices")
        if scope is None:
            return None
        if renpy.in_fixed_rollback():
            return renpy.exports.roll_forward_core(scope.replay) if index == _urm_take_history_choice() else None
        if action is None:
            action = renpy.ui.ChoiceReturn(caption, index, scope.context.current)
            forced = True
        result = action()
        if forced:
            _urm_take_record(scope, (_URM_TAKE_RECEIPT, scope.node.name, scope.kind, index), result)
        return result

    def _urm_take_check_result(spec):
        scope = _urm_take_scope("paths")
        if scope is None or not spec or renpy.in_fixed_rollback():
            return None
        allow = config.say_allow_dismiss
        if (config.skipping or (allow is not None and not allow())
                or _urm_take_scope("paths") is not scope):
            return None
        state = _urm_take_state()
        state.pending = python_list(spec)
        state.owner = scope
        parts = tuple((node.name, arm) for node, arm in spec)
        _urm_take_record(scope, (_URM_TAKE_RECEIPT, scope.node.name, scope.kind, parts), True)
        return True

    def _urm_take_read(scope, receipt):
        if (type(receipt) is not tuple or len(receipt) != 4
                or receipt[:3] != (_URM_TAKE_RECEIPT, scope.node.name, scope.kind)):
            return None
        if scope.kind == "choices":
            index = receipt[3]
            supported = getattr(_urm_offers(), "take_menu", None)
            if (type(index) is not int or not 0 <= index < len(scope.node.items)
                    or not scope.node.items[index][2] or supported is None or not supported(scope.node)):
                return None
        else:
            parts = receipt[3]
            if type(parts) is not tuple or not parts:
                return None
            spec = python_list()
            for part in parts:
                if type(part) is not tuple or len(part) != 2:
                    return None
                key, arm = part
                node = renpy.game.script.namemap.get(key)
                if not isinstance(node, renpy.ast.If) or type(arm) is not int or not -1 <= arm < len(node.entries):
                    return None
                spec.append((node, arm))
            scope.checks = tuple(spec)
        return receipt

    def _urm_take_interaction(previous):
        def interact(*args, **kwargs):
            state = _urm_take_state()
            outer = state.scope
            node = _urmsg_here()
            mouse = kwargs.get("mouse")
            kind = "choices" if mouse == "menu" and isinstance(node, renpy.ast.Menu) else (
                "paths" if mouse == "say" and _urmsg_kind(node) == _URMSG_K_SAY else None)
            if kind is None:
                return previous(*args, **kwargs)
            scope = _URMTakeScope(renpy.game.context(), renpy.game.log, node, kind)
            pending = state.checkpoint
            if pending and (pending[0].context is not scope.context or pending[0].log is not scope.log
                            or pending[0].node is not node):
                state.checkpoint = None
            scope.replay = _urm_take_read(scope, renpy.exports.roll_forward_info())
            if scope.replay is not None:
                kwargs["roll_forward"] = scope.replay
            state.scope = scope
            try:
                result = previous(*args, **kwargs)
                rolled = scope.replay is not None and type(result) is tuple and result == scope.replay
                if scope.replay is not None and (rolled or (result is True and renpy.in_fixed_rollback())):
                    if kind == "choices":
                        result = scope.replay[3]
                        _urm_take_record(scope, scope.replay, result)
                    else:
                        state.pending = python_list(scope.checks)
                        state.owner = scope
                        _urm_take_record(scope, scope.replay, True)
                        # An ordinary fixed dismissal still advances one pause.
                        # The native roll-forward event completes the whole Say.
                        if rolled:
                            result = False
                return result
            except BaseException:
                pending = state.checkpoint
                if pending and pending[0].node is scope.node and pending[0].context is scope.context:
                    state.checkpoint = None
                    state.pending = python_list()
                    state.owner = None
                raise
            finally:
                state.scope = outer
        return interact

    def _urm_take_checkpoint(previous):
        def checkpoint(data=None, *args, **kwargs):
            state = _urm_take_state()
            pending = state.checkpoint
            if pending is not None:
                scope, receipt, result = pending
                if (scope.context is renpy.game.context() and scope.log is renpy.game.log
                        and scope.node is _urmsg_here()):
                    state.checkpoint = None
                    if type(data) is type(result) and data == result:
                        data = receipt
            return previous(data, *args, **kwargs)
        return checkpoint

    def _urm_take_due(node):
        """The arm for this if-statement now that it runs, used up."""

        state = _urm_take_state()
        owner = state.owner
        if owner is not None and (owner.context is not renpy.game.context() or owner.log is not renpy.game.log):
            return None
        pending = state.pending
        for i, (target, arm) in enumerate(pending):
            if target is node:
                del pending[i]
                return arm
        return None

    try:
        _urm_if_execute = renpy.ast.If.execute

        def _urm_if_taken(self):
            arm = _urm_take_due(self)
            if arm is None:
                return _urm_if_execute(self)
            entries = self.entries or ()
            if 0 <= arm < len(entries) and entries[arm][1]:
                target = entries[arm][1][0]
            else:
                target = self.next
            renpy.game.context().next_node = target

        if not getattr(renpy.ast.If.execute, "_urm_take", False):
            _urm_if_taken._urm_take = True
            renpy.ast.If.execute = _urm_if_taken
    except Exception as error:
        print("MRM: Take on a way the game picks stays off (%s)" % (error,))

    def _urm_take_forget():
        state = _urm_take_state()
        state.pending = python_list()
        state.owner = None

    def _urm_take_loaded():
        _urm_take_forget()
        _urm_take_state().checkpoint = None

    def _urm_take_cancel_check():
        scope = _urm_take_scope("paths")
        state = _urm_take_state()
        if (scope is not None and not renpy.in_fixed_rollback() and state.owner is not None
                and state.owner.node is scope.node and state.owner.context is scope.context
                and state.owner.log is scope.log):
            state.checkpoint = None
            _urm_take_forget()

    if _urm_take_loaded not in config.after_load_callbacks:
        config.after_load_callbacks.append(_urm_take_loaded)

    if getattr(getattr(renpy, "ui", None), "interact", None) is not None:
        renpy.ui.interact = _urm_take_interaction(renpy.ui.interact)
    if getattr(getattr(renpy, "exports", None), "checkpoint", None) is not None:
        renpy.exports.checkpoint = _urm_take_checkpoint(renpy.exports.checkpoint)
