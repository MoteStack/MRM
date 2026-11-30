# The local Story line reads native statement links and the observed route.
# Static traversal never evaluates a jump expression or runs a game statement.
init 999 python:

    from collections import namedtuple as _urmnm_namedtuple

    _URMNM_ROUTE_FORKS = ("Menu", "If")
    _URMNM_ROUTE_ENDS = ("Menu", "Return", "Call", "While", "UserStatement")
    _URMNM_ROUTE_QUIET = ("Label", "Pass", "EndTranslate", "Scene", "Show", "Hide",
                          "With", "Voice", "Camera", "ShowLayer")
    _URMNM_ROUTE_SCAN = 480

    def _urmnm_route_node(name):
        return renpy.game.script.namemap.get(name)

    def _urmnm_route_display_label(node):
        if isinstance(node, renpy.ast.Label) and type(node.name) in _urmsg_texts:
            return node
        return None

    def _urmnm_route_named(name):
        name = config.label_overrides.get(name, name)
        return _urmnm_route_display_label(_urmnm_route_node(name))

    def _urmnm_route_literal_template():
        return u""

    def _urmnm_route_literal_result(tree):
        # Check the actual closure-free bound function against a literal
        # return compiled by this engine. This also covers compiled-only
        # scripts and avoids a whole-script source scan at a local fork.
        fn = _urmn_bound_function(tree)
        if fn is None:
            return False, None
        code = fn.__code__
        template = _urmnm_route_literal_template.__code__
        if (code.co_code != template.co_code or code.co_names or code.co_varnames
                or code.co_cellvars or len(code.co_consts) != 2 or code.co_consts[0] is not None):
            return False, None
        return True, code.co_consts[1]

    def _urmnm_route_target(node, helper=True):
        """A literal jump target, or a verified zero-argument literal helper."""
        target = node.target
        if node.expression:
            tree = _urmp_parse(target)
            known, target = _urmsg_literal(tree)
            if not known and helper:
                known, target = _urmnm_route_literal_result(tree)
            if not known:
                return None
        if type(target) not in _urmsg_texts:
            return None
        return _urmnm_route_named(target)

    def _urmnm_route_say(node):
        return isinstance(node, renpy.ast.Say) and getattr(node, "interact", True)

    def _urmnm_route_cue(node):
        if not _urmnm_route_say(node) or not node.what:
            return None
        text = _urm_player_text(node.what)
        if not text or "[" in text:
            return None
        return _urmp_plain(text, escape_tags=False)

    def _urmnm_route_python(node):
        """Only native statements whose write shape cannot alter Ren'Py flow."""
        if node.hide or node.store != "store":
            return None
        tree = _urmsg_tree(getattr(node.code, "source", u""))
        if tree is None:
            return None
        for stmt in tree.body:
            if isinstance(stmt, _urm_ast.Assign) and len(stmt.targets) == 1:
                target = stmt.targets[0]
            elif isinstance(stmt, _urm_ast.AugAssign):
                target = stmt.target
            else:
                return None
            # Store primitives and simple expressions only; no functions,
            # descriptors, subscripts, attributes or custom Python operators.
            name = _urmn_name(target)
            if not isinstance(target, _urm_ast.Name) or name.startswith("_"):
                return None
            if (_urmn_read(name, {}) is _URMN_UNKNOWN
                    or _urmn_operand(stmt.value, {}) is _URMN_UNKNOWN):
                return None
        return tree.body

    def _urmnm_route_local(node):
        return _urmn_local_next(node) if type(node).__name__ in ("Translate", "TranslateSay") else node

    def _urmnm_route_next(node, kind):
        if kind in _URMNM_ROUTE_QUIET or isinstance(node, renpy.ast.Say):
            return node.next
        if kind == "Python" and _urmnm_route_python(node) is not None:
            return node.next
        return None

    def _urmnm_route_if(node):
        """All authored arms, including the implicit fall-through."""
        entries = tuple((cond, block[0] if block else node.next)
                        for cond, block in node.entries)
        if not entries or not _urmsg_is_else(entries[-1][0]):
            entries += ((None, node.next),)
        return entries

    def _urmnm_route_rules(node, snapshot=None):
        """Per-rule truth and the first match whose predecessors proved false."""
        snapshot = {} if snapshot is None else snapshot
        rows = python_list()
        winner = None
        clear = True
        for at, (cond, target) in enumerate(_urmnm_route_if(node)):
            fallback = cond is None or _urmsg_is_else(cond)
            tree = None if fallback else _urmp_parse(cond)
            truth = True if fallback else _urmn_test(tree, snapshot)
            terms = () if fallback else tuple(_urmn_rule(tree, snapshot) or ())
            if clear and truth is True:
                winner = at
            clear = clear and truth is False
            rows.append((target, terms, None if fallback else truth, fallback))
        return tuple(rows), winner

    def _urmnm_route_paths(start, origin, budget, branches=False):
        return _urmsg_drain(_urmnm_route_path_steps(start, origin, budget, branches))

    def _urmnm_route_path_steps(start, origin, budget, branches=False):
        """Terminal paths within this native neighborhood.

        The status is 'end', 'cycle', 'split' or 'unknown'. A bounded trace
        includes the terminal statement so shared tails can be identified.
        """
        paths = python_list()
        todo = [(start, (), frozenset())]
        while todo:
            node, prefix, prior = todo.pop()
            trace = python_list(prefix)
            seen = python_set(prior)
            status = "unknown"
            while node is not None and budget[0] > 0:
                # A translation dispatcher is not an additional Say. Only
                # the node selected by the engine belongs to the trace.
                node = _urmnm_route_local(node)
                if node is None:
                    break
                budget[0] -= 1
                if budget[0] % 8 == 0:
                    yield None
                if node is origin or node in seen:
                    status = "cycle"
                    break
                trace.append(node)
                seen.add(node)
                kind = type(node).__name__
                if kind == "If" and branches:
                    entries = _urmnm_route_if(node)
                    if len(todo) + len(paths) + len(entries) > 32:
                        break
                    next_prefix, next_seen = tuple(trace), frozenset(seen)
                    todo.extend((target, next_prefix, next_seen)
                                for _cond, target in reversed(entries))
                    trace = None
                    break
                if kind == "If" or kind in _URMNM_ROUTE_ENDS:
                    status = "split" if kind in _URMNM_ROUTE_FORKS else "end"
                    break
                if kind == "Jump":
                    if not branches:
                        status = "end"
                        break
                    node = _urmnm_route_target(node)
                else:
                    following = _urmnm_route_next(node, kind)
                    if following is None:
                        # This is the end of the known straight interval. An
                        # opaque statement begins another, unreadable interval.
                        status = "end"
                        break
                    node = following
            if trace is not None:
                paths.append((tuple(trace), status))
        yield _URMSGDone(tuple(paths))

    def _urmnm_route_merge(paths):
        """The first shared native statement reached by every arm."""
        if not paths or any(not trace for trace, _status in paths):
            return None
        first = paths[0][0]
        common = python_set(first)
        for trace, _status in paths[1:]:
            common.intersection_update(trace)
        return next((node for node in first if node in common), None)

    def _urmnm_route_lines(path, end=None):
        """The logical Say interactions before end, with unknown kept local."""
        trace, status = path
        if end is None:
            if status == "unknown":
                return None
        else:
            trace = trace[:trace.index(end)]
        return tuple(node for node in trace if _urmnm_route_say(node))

    def _urmnm_route_span(start, current):
        """Find the current dialogue ordinal on a bounded straight stretch."""
        current = _urmnm_route_local(current)
        paths = _urmnm_route_paths(start, None, [_URMNM_ROUTE_SCAN])
        if not paths:
            return None
        lines = _urmnm_route_lines(paths[0])
        if not lines or current not in lines:
            return None
        return lines.index(current), len(lines), _urmnm_route_cue(current)

    def _urmnm_route_live():
        context = renpy.game.context()
        node = _urmnm_route_node(context.current)
        caller = _urmnm_route_caller(context)
        return node, caller, _urmnm_route_receipts(context)

    def _urmnm_route_jump(receipts, node, caller):
        """Return the observed target of this exact edge within its visit."""
        for kind, source, target, before, after in reversed(receipts):
            if kind == "Jump" and source == node.name and before == caller and after == caller:
                return _urmnm_route_node(target)
            if kind in ("Call", "Return", "Menu") or before != caller:
                break
        return None

    _URMNMRouteStretch = _urmnm_namedtuple("_URMNMRouteStretch",
                                           "count cue advanced first last")
    _URMNMRouteArm = _urmnm_namedtuple("_URMNMRouteArm",
                                       "caption rows count cue target ending forecast hidden")
    _URMNMRouteFork = _urmnm_namedtuple("_URMNMRouteFork", "kind arms continuation")
    _URMNMRoutePlan = _urmnm_namedtuple("_URMNMRoutePlan",
                                        "stretch previous fork tail at_fork replay visit gap history note")

    def _urmnm_route_stretch(path, current=None, end=None):
        lines = _urmnm_route_lines(path, end)
        trace = path[0]
        current_is_say = _urmnm_route_say(current)
        first_say = next((node for node in trace if _urmnm_route_say(node)), None)
        cue = _urmnm_route_cue(current if current_is_say else first_say)
        count = len(lines) if lines is not None else None
        at = lines.index(current) if lines and current in lines else None
        return _URMNMRouteStretch(count, cue, at, trace[0] if trace else None,
                                  trace[-1] if trace else None)

    def _urmnm_route_snapshot(trace, current, snapshot=None):
        """Truth ahead can use a known simple write, or remain uncertain."""
        if snapshot is None:
            snapshot = python_dict()
        live = False
        for node in trace:
            if node is current:
                live = True
            if live and type(node).__name__ == "Python":
                statements = _urmnm_route_python(node)
                if statements is None:
                    _urmn_forget_snapshot(snapshot)
                    break
                for stmt in statements:
                    if not _urmn_write(stmt, snapshot):
                        _urmn_forget_snapshot(snapshot)
                        return snapshot
        return snapshot

    def _urmnm_route_caption(words):
        text = renpy.translation.translate_string(words)
        text = _urm_player_text(text)
        return _urmp_plain(text, limit=len(text), escape_tags=False)

    def _urmnm_route_arm_rows(block, snapshot, limit, depth=0):
        """Authored writes and the nested conditions or cues that own them."""
        rows = python_list()
        writes = python_list()
        if depth > 4:
            return rows
        for node in block:
            if limit[0] <= 0:
                break
            limit[0] -= 1
            kind = type(node).__name__
            if kind == "Python":
                statements = _urmnm_route_python(node)
                if statements is None:
                    _urmn_forget_snapshot(snapshot)
                    break
                for stmt in statements:
                    written = _urmn_write(stmt, snapshot)
                    if written:
                        writes.append(written[1])
                        if len(writes) == 2:
                            rows.append(writes[0] + writes[1])
                            del writes[:]
                continue
            if writes:
                rows.extend(writes)
                del writes[:]
            if kind == "If":
                rules, _winner = _urmnm_route_rules(node, snapshot)
                for at, ((_cond, sub), (_target, terms, truth, fallback)) in enumerate(zip(node.entries, rules)):
                    label = u"ELSE" if fallback else u"ELSE IF" if at else u"IF"
                    rule = [("ordinal" if fallback else "operator", label, None)]
                    rule.extend(terms or (() if fallback else (("rule", u"Condition", None),)))
                    if truth is not None:
                        rule.append(("met" if truth else "unmet", u"Met" if truth else u"Unmet", None))
                    nested = _urmnm_route_arm_rows(sub, python_dict(snapshot), limit, depth + 1)
                    if not nested:
                        cue_node = _urmw_first_say(sub[0], played=True) if sub else None
                        cue = _urmnm_route_cue(cue_node)
                        if cue:
                            rule.append(("lines", cue, None))
                    rows.append(tuple(rule))
                    rows.extend(nested)
                _urmn_forget_snapshot(snapshot)
            elif kind in _URMNM_ROUTE_ENDS or kind == "Jump":
                break
        rows.extend(writes)
        return rows

    def _urmnm_route_branch(paths, join):
        """Keep a count or cue only when every admissible path agrees."""
        lines = tuple(_urmnm_route_lines(path, join) for path in paths)
        if not lines or any(items is None for items in lines):
            return None, None
        count = len(lines[0])
        count = count if all(len(items) == count for items in lines) else None
        first = lines[0][0] if lines[0] else None
        cue = _urmnm_route_cue(first) if first is not None and all(line and line[0] is first for line in lines) else None
        return count, cue

    def _urmnm_route_exit(paths, join, caller):
        """One proved edge on the arm and its own ending, if represented."""
        if len(paths) != 1:
            return None, None
        trace, status = paths[0]
        target = None
        for node in trace:
            if node is join:
                return target, None
            if type(node).__name__ == "Jump" and target is None:
                target = _urmnm_route_target(node)
                if target is None:
                    return None, "unknown"
                if target is join:
                    return None, None
            elif type(node).__name__ == "Return" and node.expression is None:
                return target, ("return", _urmnm_route_node(caller[1][-1]) if caller[1] else None)
        return target, "loop" if status == "cycle" and target is not None else None

    def _urmnm_route_fork_steps(node, caller, hidden, snapshot):
        kind = type(node).__name__
        if kind == "If":
            rules, winner = _urmnm_route_rules(node, snapshot)
            entries = tuple((at, None, target, (), terms, truth, fallback)
                            for at, (target, terms, truth, fallback) in enumerate(rules))
        else:
            winner = None
            entries = python_list()
            for at, (words, cond, block) in enumerate(node.items):
                if not block or not words:
                    continue
                guard = () if _urmsg_no_test(cond) else _urmnm_route_menu_guard(cond, snapshot)
                entries.append((at, _urmnm_route_caption(words), block[0], block, guard, None, False))
                yield None
        if not entries:
            yield _URMSGDone((None, None))
            return
        all_paths = python_list()
        budget = [_URMNM_ROUTE_SCAN]
        for _at, _title, target, _block, _terms, _truth, _fallback in entries:
            for step in _urmnm_route_path_steps(target, node, budget, True):
                if isinstance(step, _URMSGDone):
                    all_paths.append(step.result)
                else:
                    yield None
        join = _urmnm_route_merge([path for paths in all_paths for path in paths])
        arms = python_list()
        ordinals = (u"First", u"Second", u"Third", u"Fourth", u"Fifth",
                    u"Sixth", u"Seventh", u"Eighth", u"Ninth", u"Tenth")
        for (at, title, _target, block, terms, truth, fallback), paths in zip(entries, all_paths):
            count, cue = _urmnm_route_branch(paths, join)
            target, ending = _urmnm_route_exit(paths, join, caller)
            if kind == "Menu" and target is not None and count is not None and count >= 20:
                # A long detour has its own named entry and progress view.
                # The fork keeps the entry and total in its compact card.
                cue = None
            if isinstance(ending, tuple) and ending[1] is not None:
                for one in _urmnm_route_path_steps(ending[1], None, [48]):
                    if isinstance(one, _URMSGDone):
                        ending = ("return", _urmnm_route_stretch(one.result[0]))
                    else:
                        yield None
            if kind == "If":
                label = ordinals[at] if at < len(ordinals) else u"%d" % (at + 1)
                lead = (("ordinal", label, None),) if len(entries) > 2 else ()
                verdict = () if truth is None else (("met" if truth else "unmet",
                                                       u"Met" if truth else u"Unmet", None),)
                if fallback:
                    row = (("title", u"Otherwise", None),)
                else:
                    row = lead + (terms or (("rule", u"Condition", None),)) + verdict
                rows = (row,)
            else:
                rows = tuple(_urmnm_route_arm_rows(block, python_dict(snapshot), [24]))
                if terms:
                    if not rows and cue:
                        rows = ((("lines", cue, None),),)
                    rows = (terms,) + rows
            arms.append(_URMNMRouteArm(title, rows, count, cue, target, ending,
                                      at == winner, at in hidden))
            yield None
        yield _URMSGDone((_URMNMRouteFork(kind, tuple(arms), join), join))

    def _urmnm_route_menu_guard(cond, snapshot):
        tree = _urmp_parse(cond)
        terms = tuple(_urmn_rule(tree, snapshot) or (("rule", u"Condition", None),))
        truth = _urmn_test(tree, snapshot)
        verdict = () if truth is None else (
            ("met" if truth else "unmet", u"Met" if truth else u"Unmet", None),)
        return (("operator", u"IF", None),) + terms + verdict

    def _urmnm_route_previous(current, caller, receipts):
        """The last native selected branch, limited to the matching visit."""
        if not receipts or receipts[-1][4] != caller:
            return None
        stairs = python_list()
        for kind, source, target, before, after in reversed(receipts):
            if kind in ("Call", "Return") or before != caller or after != caller:
                break
            if kind == "Jump":
                stairs.append(target)
            if kind != "Menu":
                continue
            menu = _urmnm_route_node(source)
            chosen = _urmnm_route_node(target)
            if menu is current:
                return None
            for words, _cond, block in menu.items:
                if words and block and block[0] is chosen:
                    label = _urmnm_route_display_label(_urmnm_route_node(stairs[-1])) if stairs else None
                    return _URMNMRouteArm(_urmnm_route_caption(words), (), None,
                                          None, label, None, False, False)
            break
        return None

    def _urmnm_route_history_steps(current, caller, receipts):
        """Count only completed straight intervals between native receipts."""
        budget = [240]
        count, cue = 0, None
        recent = receipts[-12:]
        for previous, following in reversed(tuple(zip(recent, recent[1:]))):
            if previous[4] != following[3]:
                break
            start, end = _urmnm_route_node(previous[2]), _urmnm_route_node(following[1])
            if start is None or end is None:
                break
            for one in _urmnm_route_path_steps(start, None, budget):
                if isinstance(one, _URMSGDone):
                    path = one.result[0]
                else:
                    yield None
            if end not in path[0]:
                break
            lines = _urmnm_route_lines(path, end)
            if lines:
                count += len(lines)
                if cue is None:
                    cue = _urmnm_route_cue(lines[-1])
            if following[0] == "Menu" and following[1] == current.name and following[3] == caller:
                break
        history = _URMNMRouteStretch(count, cue, None, None, None) if count else None
        yield _URMSGDone(history)

    def _urmnm_route_plan_steps(current, caller, receipts, hidden, replay):
        note = _urmnm_route_context_note(current, caller)
        current = _urmnm_route_local(current)
        before = next((source if kind == "Label" else target
                       for kind, source, target, _before, after in reversed(receipts)
                       if after == caller), None)
        start = _urmnm_route_node(before) or current
        for one in _urmnm_route_path_steps(start, None, [_URMNM_ROUTE_SCAN]):
            if isinstance(one, _URMSGDone):
                paths = one.result
            else:
                yield None
        path = paths[0]
        if current not in path[0]:
            for one in _urmnm_route_path_steps(current, None, [_URMNM_ROUTE_SCAN]):
                if isinstance(one, _URMSGDone):
                    path = one.result[0]
                else:
                    yield None
        stretch = _urmnm_route_stretch(path, current)
        fork_node = stretch.last
        active_caller = caller
        snapshot = _urmnm_route_snapshot(path[0], current)
        if type(fork_node).__name__ == "Call" and not fork_node.expression and fork_node.next is not None:
            target = _urmnm_route_named(fork_node.label)
            if target is not None:
                called = _urmnm_route_paths(target, None, [20])[0][0]
                if called and type(called[-1]).__name__ in _URMNM_ROUTE_FORKS:
                    active_caller = (caller[0] + (fork_node.name,), caller[1] + (fork_node.next.name,))
                    if (fork_node.arguments or renpy.config.label_callback
                            or getattr(renpy.config, "label_callbacks", ())
                            or any(type(node).__name__ == "Label" and node.parameters for node in called)):
                        _urmn_forget_snapshot(snapshot)
                    else:
                        _urmnm_route_snapshot(called, called[0], snapshot)
                    fork_node = called[-1]
        fork, continuation = None, None
        if type(fork_node).__name__ in _URMNM_ROUTE_FORKS:
            for one in _urmnm_route_fork_steps(fork_node, active_caller,
                                             hidden if fork_node is current else (), snapshot):
                if isinstance(one, _URMSGDone):
                    fork, continuation = one.result
                else:
                    yield None
        elif type(fork_node).__name__ == "Jump":
            continuation = _urmnm_route_target(fork_node)
        elif type(fork_node).__name__ == "Return" and fork_node.expression is None and caller[1]:
            continuation = _urmnm_route_node(caller[1][-1])

        tail = None
        if continuation is not None:
            for one in _urmnm_route_path_steps(continuation, None, [_URMNM_ROUTE_SCAN]):
                if isinstance(one, _URMSGDone):
                    tail = _urmnm_route_stretch(one.result[0])
                else:
                    yield None
        previous = _urmnm_route_previous(current, caller, receipts)
        # A full journal may have discarded earlier visits. A restored
        # game's new record cannot establish an ordinal before that load.
        visit = None
        if _urmnm_route_visit_known(receipts, replay):
            visit = 1 + sum(kind == "Menu" and source == current.name and before == caller
                            for kind, source, _target, before, _after in receipts)
        history = None
        if fork is not None:
            for one in _urmnm_route_history_steps(current, caller, receipts):
                if isinstance(one, _URMSGDone):
                    history = one.result
                else:
                    yield None
        yield _URMSGDone(_URMNMRoutePlan(stretch, previous, fork, tail, current is fork_node,
                                       replay, visit, not receipts, history, note))
