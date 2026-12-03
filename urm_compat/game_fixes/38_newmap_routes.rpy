# Story line reads native statement links in the correct caller and the observed route.
# Static traversal never evaluates a jump expression or runs a game statement.
init 999 python:

    from collections import namedtuple as _urmnm_namedtuple

    _URMNM_ROUTE_ENDS = ("Menu", "Return", "Call", "While", "UserStatement")
    _URMNM_ROUTE_QUIET = ("Label", "Pass", "EndTranslate", "Scene", "Show", "Hide",
                          "With", "Voice", "Camera", "ShowLayer")
    _URMNM_ROUTE_AUDIO_HANDLERS = frozenset((
        "execute_play_music", "execute_play_sound", "execute_queue_music",
        "execute_queue_sound", "execute_stop_music", "execute_stop_sound",
    ))
    _URMNM_ROUTE_SCAN = 480
    _URMNM_ROUTE_REGIONS = 16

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

    def _urmnm_route_audio_operand(key, value):
        if value is None or type(value) is bool:
            return True
        if not isinstance(value, _urmsg_texts):
            return False
        tree = _urmp_parse(value)
        if key == "file" and isinstance(tree, (_urm_ast.List, _urm_ast.Tuple)):
            return all(_urmsg_literal(item)[0] for item in tree.elts)
        return _urmsg_literal(tree)[0]

    def _urmnm_route_audio(node):
        """Follow the link of a built-in audio cue with inert arguments."""
        # Reading the pre-parsed data avoids invoking a custom statement parser.
        parsed = node.parsed
        if not parsed or node.code_block or node.subparses:
            return False
        name, operands = parsed
        if not name or name[0] not in ("play", "queue", "stop"):
            return False
        entry = renpy.statements.registry.get(name)
        if not entry or entry.get("next") is not None or entry.get("post_execute") is not None:
            return False
        code = getattr(entry.get("execute"), "__code__", None)
        return (code is not None and code.co_name in _URMNM_ROUTE_AUDIO_HANDLERS
                and _urmsg_file(code.co_filename) == "renpy/common/000statements.rpy"
                and type(operands) is dict
                and all(_urmnm_route_audio_operand(key, value) for key, value in operands.items()))

    def _urmnm_route_next(node, kind):
        if kind in _URMNM_ROUTE_QUIET or isinstance(node, renpy.ast.Say):
            return node.next
        if kind == "Python" and _urmnm_route_python(node) is not None:
            return node.next
        if kind == "UserStatement" and _urmnm_route_audio(node):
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
        changed = python_set(("g", name) for name in snapshot if name is not None)
        projected = None in snapshot
        for at, (cond, target) in enumerate(_urmnm_route_if(node)):
            fallback = cond is None or _urmsg_is_else(cond)
            tree = None if fallback else _urmp_parse(cond)
            truth = True if fallback else _urmn_test(tree, snapshot)
            source = None
            if not fallback:
                # The map read values after other statements. The sheet
                # has the live store and can still identify this check.
                projected = projected or truth is None or bool(changed and _urmsg_test_keys(cond) & changed)
                source = _urm_value_source("check", node, at, cond, uncertain=projected)
            terms = () if fallback else _urmn_source_tokens(tuple(_urmn_rule(tree, snapshot) or ()), source)
            if clear and truth is True:
                winner = at
            clear = clear and truth is False
            rows.append((target, terms, None if fallback else truth, fallback))
        return tuple(rows), winner

    def _urmnm_route_position_at(node, caller):
        return (_urmnm_route_local(node), caller) if node is not None else None

    def _urmnm_route_nonsplit(node):
        """Every arm does only safe local work before its identical next line."""
        remaining = 28
        for _test, step in _urmnm_route_if(node):
            while step is not node.next:
                remaining -= 1
                if step is None or remaining < 0:
                    return False
                kind = type(step).__name__
                if kind == "Pass" or (kind == "Python" and _urmnm_route_python(step) is not None):
                    step = step.next
                else:
                    return False
        return True

    def _urmnm_route_step(node, caller, kind):
        """Resolve native flow without evaluating game code."""
        if kind == "Jump":
            return _urmnm_route_target(node), caller
        if kind == "Call":
            if not node.expression and node.next is not None and not node.arguments:
                target = _urmnm_route_named(node.label)
                if target is not None and not target.parameters:
                    return target, (caller[0] + (node.name,), caller[1] + (node.next.name,))
            return None, caller
        if kind == "Return" and node.expression is None and caller[1]:
            return _urmnm_route_node(caller[1][-1]), (caller[0][:-1], caller[1][:-1])
        return _urmnm_route_next(node, kind), caller

    def _urmnm_route_is_replay_end(node):
        if type(node).__name__ != "Python":
            return False
        source = getattr(node.code, "source", u"")
        return isinstance(source, _urmsg_texts) and source.strip() == "renpy.end_replay()"

    def _urmnm_route_walk_steps(start, budget, stop=None, arm=False, replay=False, joins=()):
        """One path including its terminal statement. Only open ends lack a total."""
        trace = python_list()
        seen = python_set()
        here, status = start, "unknown"
        while here is not None and budget[0] > 0:
            budget[0] -= 1
            if budget[0] % 4 == 0:
                yield None
            if here in seen:
                status = "cycle"
                break
            trace.append(here)
            if here == stop or here in joins:
                status = "reached"
                break
            seen.add(here)
            node, caller = here
            kind = type(node).__name__
            if kind == "If" and _urmnm_route_nonsplit(node):
                here = _urmnm_route_position_at(node.next, caller)
                continue
            if kind in ("Menu", "If"):
                status = "split"
                break
            if arm and kind == "Return" and node.expression is None and caller == start[1]:
                status = "return" if caller[1] else "end"
                break
            if replay and _urmnm_route_is_replay_end(node):
                status = "end"
                break
            following, frame = _urmnm_route_step(node, caller, kind)
            if following is None:
                if kind == "Return" and not caller[1] and node.expression is None:
                    status = "end"
                break
            here = _urmnm_route_position_at(following, frame)
        yield _URMSGDone((tuple(trace), status))

    def _urmnm_route_merge(paths):
        """The first statement reached by every arm with the same continuation."""
        if not paths or any(not trace for trace, _status in paths):
            return None
        first = paths[0][0]
        common = python_set(first)
        for trace, _status in paths[1:]:
            common.intersection_update(trace)
        for place in first:
            if place in common:
                return place
        return None

    def _urmnm_route_lines(path, end=None):
        trace, status = path
        if end is not None:
            trace = trace[:trace.index(end)]
        elif status in ("unknown", "cycle"):
            return None
        return tuple(place for place in trace if _urmnm_route_say(place[0]))

    def _urmnm_route_span(start, current):
        """Find the current dialogue ordinal on a bounded straight stretch."""
        caller = _urmnm_route_caller(renpy.game.context())
        now = _urmnm_route_position_at(current, caller)
        path = _urmsg_drain(_urmnm_route_walk_steps(_urmnm_route_position_at(start, caller),
                                                         [_URMNM_ROUTE_SCAN]))
        lines = _urmnm_route_lines(path)
        if lines and now in lines:
            return lines.index(now), len(lines), _urmnm_route_cue(now[0])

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
                                           "count cue advanced first last open_end")
    _URMNMRouteArm = _urmnm_namedtuple("_URMNMRouteArm",
                                       "caption rows count cue target ending forecast hidden next trace")
    _URMNMRouteFork = _urmnm_namedtuple("_URMNMRouteFork", "kind arms continuation")
    _URMNMRoutePlan = _urmnm_namedtuple("_URMNMRoutePlan",
                                        "stretch fork at_fork replay visit gap note regions past more after_return")

    _URMNMRouteRegion = _urmnm_namedtuple("_URMNMRouteRegion", "start stretch fork end next trace")
    _URMNMRoutePast = _urmnm_namedtuple("_URMNMRoutePast", "choice")

    def _urmnm_route_stretch(path, now=None, prefix=None, end=None):
        lines = _urmnm_route_lines(path, end)
        trace = path[0]
        first_say = (lines[0][0] if lines else None) if lines is not None else next(
            (node for node, _caller in trace if _urmnm_route_say(node)), None)
        cue = _urmnm_route_cue(now[0] if now and _urmnm_route_say(now[0]) else first_say)
        count = len(lines) if lines is not None else None
        advanced = None
        if now is not None and prefix is None:
            count = None
        elif prefix is not None and count is not None:
            count += prefix
            if now is not None and now in lines:
                advanced = prefix + lines.index(now)
        return _URMNMRouteStretch(count, cue, advanced, trace[0][0] if trace else None,
                                  trace[-1][0] if trace else None, end is None and path[1] == "unknown")

    def _urmnm_route_snapshot(trace, snapshot):
        """Truth ahead can use a known simple write, or remain uncertain."""
        for node, _caller in trace:
            kind = type(node).__name__
            if kind == "Python":
                statements = _urmnm_route_python(node)
                if statements is None or not all(_urmn_write(stmt, snapshot) for stmt in statements):
                    _urmn_forget_snapshot(snapshot)
            elif kind == "If" and _urmnm_route_nonsplit(node):
                _urmn_forget_snapshot(snapshot)
            elif kind in ("Call", "Jump", "Return", "Label") and (
                    config.label_callback or getattr(renpy.config, "label_callbacks", ())):
                _urmn_forget_snapshot(snapshot)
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
            elif kind == "UserStatement" and _urmnm_route_audio(node):
                continue
            elif kind in _URMNM_ROUTE_ENDS or kind == "Jump":
                break
        rows.extend(writes)
        return rows

    def _urmnm_route_fork_targets(node):
        if type(node).__name__ == "If":
            return tuple(target for _condition, target in _urmnm_route_if(node))
        return tuple(block[0] for words, _condition, block in node.items if words and block)

    def _urmnm_route_scan_arms(node, caller, replay=False):
        targets = _urmnm_route_fork_targets(node)
        paths = python_list()
        # A long or unknown branch never consumes the other branches' budgets.
        for target in targets:
            start = _urmnm_route_position_at(target, caller)
            for step in _urmnm_route_walk_steps(start, [_URMNM_ROUTE_SCAN // max(1, len(targets))],
                                                arm=True, replay=replay):
                if isinstance(step, _URMSGDone):
                    paths.append(step.result)
                else:
                    yield None
        yield _URMSGDone((tuple(paths), _urmnm_route_merge(paths)))

    def _urmnm_route_fork_steps(node, caller, hidden, snapshot, replay=False):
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
            yield _URMSGDone(None)
            return
        for step in _urmnm_route_scan_arms(node, caller, replay):
            if isinstance(step, _URMSGDone):
                all_paths, join = step.result
            else:
                yield None
        arms = python_list()
        ordinals = (u"First", u"Second", u"Third", u"Fourth", u"Fifth",
                    u"Sixth", u"Seventh", u"Eighth", u"Ninth", u"Tenth")
        for (at, title, _target, block, terms, truth, fallback), paths in zip(entries, all_paths):
            trace, status = paths
            lines = _urmnm_route_lines(paths, join)
            count = len(lines) if lines is not None else None
            cue = _urmnm_route_cue(lines[0][0]) if lines else None
            target = None
            ending = None
            forward = trace[-1] if status == "split" and join is None else None
            for place in trace:
                if place == join:
                    break
                step = place[0]
                if type(step).__name__ == "Jump" and target is None:
                    target = _urmnm_route_target(step)
                    if target is None:
                        ending = "unknown"
                        break
                    if join is not None and target is join[0]:
                        target = None
            if status == "cycle" and target is not None:
                ending = "loop"
            elif status == "unknown" and join is None:
                ending = "unknown"
            elif status == "return" and join is None:
                ending = "return"
                returned, frame = _urmnm_route_step(trace[-1][0], trace[-1][1], "Return")
                forward = _urmnm_route_position_at(returned, frame)
            if kind == "Menu" and target is not None and count is not None and count >= 20:
                cue = None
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
            traced = trace[:trace.index(join) + 1] if join is not None else trace
            arms.append(_URMNMRouteArm(title, rows, count, cue, target, ending,
                                      at == winner, at in hidden, forward, traced))
            yield None
        yield _URMSGDone(_URMNMRouteFork(kind, tuple(arms), join))

    def _urmnm_route_menu_guard(cond, snapshot):
        tree = _urmp_parse(cond)
        terms = tuple(_urmn_rule(tree, snapshot) or (("rule", u"Condition", None),))
        truth = _urmn_test(tree, snapshot)
        verdict = () if truth is None else (
            ("met" if truth else "unmet", u"Met" if truth else u"Unmet", None),)
        return (("operator", u"IF", None),) + terms + verdict

    def _urmnm_route_selected(menu, target):
        for words, _cond, block in menu.items:
            if words and block and _urmnm_route_local(block[0]) is target:
                return _urmnm_route_caption(words)

    def _urmnm_route_history_join_steps(route, forks):
        """A known alternative must enter the travelled interval on a different edge."""
        incoming = python_dict((place, (at, previous)) for at, (previous, place) in
                               enumerate(zip(route, route[1:]), 1))
        todo = python_list()
        for edge, chosen in forks:
            node, caller = edge
            for target in _urmnm_route_fork_targets(node):
                place = _urmnm_route_position_at(target, caller)
                if place is not None and place != chosen:
                    todo.append((edge, place))
            yield None
        checked = python_set()
        budget = [_URMNM_ROUTE_SCAN]
        latest = 1
        end = len(route) - 1
        for previous, start in todo:
            if latest == end or budget[0] <= 0:
                break
            # Check the incoming edge even when another alternative reached
            # the same node and its continuation was already explored.
            entry = incoming.get(start)
            if entry is not None and previous != entry[1]:
                latest = max(latest, entry[0])
            if start in checked or start in incoming:
                continue
            checked.add(start)
            for step in _urmnm_route_walk_steps(start, budget, joins=incoming):
                if isinstance(step, _URMSGDone):
                    trace, status = step.result
                else:
                    yield None
            for place in trace:
                entry = incoming.get(place)
                if entry is not None:
                    if previous != entry[1]:
                        latest = max(latest, entry[0])
                    break
                previous = place
            else:
                if status == "split":
                    node, caller = trace[-1]
                    todo.extend((trace[-1], _urmnm_route_position_at(target, caller))
                                for target in _urmnm_route_fork_targets(node) if target is not None)
            yield None
        # An unfinished alternative can enter later. Only a merge at Here
        # rules out a later start without finishing the comparison.
        yield _URMSGDone(latest if budget[0] > 0 or latest == end else None)

    def _urmnm_route_history_steps(now, receipts, replay=False):
        """Follow only continuous native receipts, including return frames."""
        budget = [_URMNM_ROUTE_SCAN]
        chunks = python_list()
        finish = now
        for receipt in reversed(receipts):
            kind, source, target, before, after = receipt
            start = _urmnm_route_position_at(_urmnm_route_node(target), after)
            edge = _urmnm_route_position_at(_urmnm_route_node(source), before)
            if start is None or edge is None:
                break
            for result in _urmnm_route_walk_steps(start, budget, finish):
                if isinstance(result, _URMSGDone):
                    trace, status = result.result
                else:
                    yield None
            if status != "reached":
                break
            chunks.append((kind, edge, start, trace[:-1]))
            finish = edge
        seen = python_list()
        past = python_list()
        forks = python_list()
        route = ()
        for kind, edge, start, trace in chunks:
            menu, caller = edge
            if kind == "Menu":
                choice = _urmnm_route_selected(menu, start[0])
                if choice:
                    past.append(_URMNMRoutePast(choice))
            if kind == "Menu" or (kind == "If" and not _urmnm_route_nonsplit(menu)):
                if not forks:
                    route = (edge,) + tuple(trace) + tuple(reversed(seen)) + (now,)
                forks.append((edge, start))
            seen.extend(reversed(trace))
            seen.append(edge)
            yield None
        boundary = None
        if route:
            for step in _urmnm_route_history_join_steps(route, forks):
                if isinstance(step, _URMSGDone):
                    if step.result is not None:
                        boundary = sum(_urmnm_route_say(place[0]) for place in route[step.result:-1])
                else:
                    yield None
        elif (chunks and len(chunks) == len(receipts) and chunks[-1][0] == "Label"
                and _urmnm_route_visit_known(receipts, replay)):
            boundary = sum(_urmnm_route_say(place[0]) for place in seen)
        history = tuple(reversed(past))
        yield _URMSGDone((boundary, history))

    def _urmnm_route_region_steps(start, hidden, snapshot, prefix=None, current=None, replay=False):
        for one in _urmnm_route_walk_steps(start, [_URMNM_ROUTE_SCAN],
                                            arm=bool(current and replay), replay=replay):
            if isinstance(one, _URMSGDone):
                path = one.result
            else:
                yield None
        trace, status = path
        stretch = _urmnm_route_stretch(path, current, prefix)
        end = trace[-1] if trace else None
        fork = None
        following = None
        if status == "split":
            snapshot = _urmnm_route_snapshot(trace, snapshot)
            for one in _urmnm_route_fork_steps(end[0], end[1], hidden if end == current else (),
                                              snapshot, replay):
                if isinstance(one, _URMSGDone):
                    fork = one.result
                else:
                    yield None
        elif status == "return":
            target, frame = _urmnm_route_step(end[0], end[1], "Return")
            following = _urmnm_route_position_at(target, frame)
        yield _URMSGDone(_URMNMRouteRegion(start, stretch, fork, end, following, trace))

    def _urmnm_route_continuations(fork):
        if fork is None:
            return ()
        shared = (fork.continuation,) if fork.continuation is not None else ()
        return shared + tuple(arm.next for arm in fork.arms if arm.next is not None)

    def _urmnm_route_cut(trace, shared, skip_first=False):
        return next((place for place in trace[1 if skip_first else 0:-1] if place in shared), None)

    def _urmnm_route_shorten_fork(fork, shared):
        if fork is None:
            return None
        arms = python_list()
        for arm in fork.arms:
            cut = _urmnm_route_cut(arm.trace, shared)
            if cut is not None:
                lines = _urmnm_route_lines((arm.trace, "reached"), cut)
                arm = arm._replace(count=len(lines), cue=_urmnm_route_cue(lines[0][0]) if lines else None,
                                   next=cut, ending=None)
            arms.append(arm)
        return fork._replace(arms=tuple(arms))

    def _urmnm_route_world_steps(plan, root, regions, more):
        """Split converging intervals at the same native position and caller."""
        incoming = python_dict()
        source = python_dict()
        for region in (root,) + tuple(regions):
            fork = region.fork
            paths = [(None, region.trace, region.end, region.stretch.count, region)]
            if fork is not None:
                paths.extend((region.end, arm.trace, (fork.continuation or arm.next), arm.count, None)
                             for arm in fork.arms)
            for previous, trace, finish, count, owner in paths:
                for at, place in enumerate(trace):
                    if previous is not None:
                        incoming.setdefault(place, python_set()).add(previous)
                    # A region's own remaining path outranks an arm's picture
                    # of that same interval. Both can provide exact start keys.
                    if at < len(trace) - 1 and (place not in source or (owner is not None and source[place][-1] is None)):
                        source[place] = (trace, at, finish, count, owner)
                    previous = place
                    if at % 8 == 0:
                        yield None
        shared = python_set(place for place, before in incoming.items() if len(before) > 1)
        # Never turn a loop back to the player's current interval into a cut there.
        shared.difference_update(root.trace)
        initial_fork = _urmnm_route_shorten_fork(root.fork, shared)
        ready = python_dict()
        for region in regions:
            cut = _urmnm_route_cut(region.trace, shared, True)
            if cut is None:
                updated = region._replace(fork=_urmnm_route_shorten_fork(region.fork, shared))
            else:
                span = _urmnm_route_stretch((region.trace, "reached"), end=cut)
                updated = region._replace(stretch=span, fork=None, end=cut, next=cut)
            ready[region.start] = updated
            yield None
        for entry in shared:
            if entry in ready or entry not in source:
                continue
            trace, at, finish, count, region = source[entry]
            tail = trace[at:]
            cut = _urmnm_route_cut(tail, shared, True)
            status = "unknown" if count is None else "end"
            end = cut if cut is not None else tail[-1]
            span = _urmnm_route_stretch((tail, status), end=cut)
            if cut is not None:
                fork, following = None, cut
            elif region is not None:
                fork, following = _urmnm_route_shorten_fork(region.fork, shared), region.next
            else:
                fork, following = None, finish
            ready[entry] = _URMNMRouteRegion(entry, span, fork, end, following, tail)
            yield None
        ordered = python_list()
        upcoming = python_list(_urmnm_route_continuations(initial_fork))
        if root.next is not None:
            upcoming.append(root.next)
        done = python_set()
        for entry in upcoming:
            if entry in done:
                continue
            done.add(entry)
            region = ready.get(entry)
            if region is not None:
                ordered.append(region)
                upcoming.extend(_urmnm_route_continuations(region.fork))
                if region.next is not None:
                    upcoming.append(region.next)
            yield None
        yield _URMSGDone(plan._replace(fork=initial_fork, regions=tuple(ordered), more=more))

    def _urmnm_route_plan_steps(current, caller, receipts, hidden, replay):
        note = _urmnm_route_context_note(current, caller)
        now = _urmnm_route_position_at(current, caller)
        for one in _urmnm_route_history_steps(now, receipts, replay):
            if isinstance(one, _URMSGDone):
                prefix, past = one.result
            else:
                yield None
        for one in _urmnm_route_region_steps(now, hidden, python_dict(), prefix, now, replay):
            if isinstance(one, _URMSGDone):
                root = one.result
            else:
                yield None
        visit = None
        if _urmnm_route_visit_known(receipts, replay):
            visit = 1 + sum(kind == "Menu" and source == current.name and before == caller
                            for kind, source, _target, before, _after in receipts)

        plan = _URMNMRoutePlan(root.stretch, root.fork, now == root.end and root.fork is not None,
                               replay, visit, not receipts, note, (), past, False, root.next)
        # Paint the active neighborhood while the rest of the bounded world fills in.
        yield _URMSGDone(plan)
        todo = python_list(_urmnm_route_continuations(root.fork))
        if root.next is not None:
            todo.append(root.next)
        visited = python_set((root.start, root.end))
        regions = python_list()
        for start in todo:
            if start in visited:
                continue
            visited.add(start)
            snapshot = python_dict()
            _urmn_forget_snapshot(snapshot)
            for one in _urmnm_route_region_steps(start, (), snapshot, replay=replay):
                if isinstance(one, _URMSGDone):
                    region = one.result
                else:
                    yield None
            if region.end is not None:
                regions.append(region)
                todo.extend(_urmnm_route_continuations(region.fork))
                if len(regions) % _URMNM_ROUTE_REGIONS == 0:
                    for result in _urmnm_route_world_steps(plan, root, regions, True):
                        yield result
        if regions:
            for result in _urmnm_route_world_steps(plan, root, regions, False):
                yield result
