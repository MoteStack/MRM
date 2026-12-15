# Story line reads native statement links in the correct caller and the observed route.
# Static traversal never evaluates a jump expression or runs a game statement.
init 999 python:

    from collections import namedtuple as _urmnm_namedtuple
    import renpy as _urmnm_route_engine

    _URMNM_ROUTE_ENDS = ("Menu", "Return", "Call", "While", "UserStatement")
    _URMNM_ROUTE_QUIET = ("Label", "Pass", "EndTranslate", "Scene", "Show", "Hide",
                          "With", "Voice", "Camera", "ShowLayer")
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
        fn = _urmsg_bound_function(tree)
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

    def _urmnm_route_wait_export(module, name):
        engine = _urmnm_route_engine
        if module is not engine and module is not engine.exports:
            return False
        function = vars(module).get(name)
        if type(function) is not _urmsg_types.FunctionType:
            return False
        code = function.__code__
        source = u"/" + _urmsg_file(code.co_filename)
        return code.co_name == name and source.endswith((
            "/renpy/exports.py", "/renpy/exports/statementexports.py"))

    def _urmnm_route_stock_modes():
        for action in _urmnm_route_engine.config.mode_callbacks:
            if type(action) is not _urmsg_types.FunctionType:
                return False
            code = action.__code__
            if (code.co_name != "_nvl_adv_callback"
                    or _urmsg_file(code.co_filename) != "renpy/common/00nvl_mode.rpy"):
                return False
        return True

    def _urmnm_route_stock_with_callback():
        callback = _urmnm_route_engine.config.with_callback
        return callback is None or (type(callback) is _urmsg_types.FunctionType
                                    and callback is vars(store).get("_default_with_callback")
                                    and _urmsg_file(callback.__code__.co_filename) == "renpy/common/00obsolete.rpy"
                                    and vars(store).get("_window_during_transitions") is False)

    def _urmnm_route_direct_pause(module):
        # A direct pause can still call do_with(None, None) on completion.
        return (_urmnm_route_wait_export(module, "pause") and _urmnm_route_stock_modes()
                and (_urmnm_route_engine.config.implicit_with_none is False or _urmnm_route_stock_with_callback()))

    def _urmnm_route_pause_delay(tree):
        known, delay = _urmsg_literal(tree)
        return known and (delay is None or type(delay) in (int, float) and 0 <= delay < float("inf"))

    def _urmnm_route_python_pause(node):
        if node.hide or node.store != "store":
            return False
        tree = _urmsg_tree(getattr(node.code, "source", u""))
        if tree is None or len(tree.body) != 1 or not isinstance(tree.body[0], _urm_ast.Expr):
            return False
        call = tree.body[0].value
        if not isinstance(call, _urm_ast.Call):
            return False
        fn = call.func
        if (not isinstance(fn, _urm_ast.Attribute) or fn.attr != "pause"
                or not isinstance(fn.value, _urm_ast.Name) or fn.value.id != "renpy"
                or getattr(call, "starargs", None) or getattr(call, "kwargs", None)):
            return False
        args = call.args
        if call.keywords:
            if args or len(call.keywords) != 1 or call.keywords[0].arg != "delay":
                return False
            args = (call.keywords[0].value,)
        if len(args) > 1 or args and not _urmnm_route_pause_delay(args[0]):
            return False
        module = vars(_urmnm_route_engine.store).get("renpy")
        return _urmnm_route_direct_pause(module)

    def _urmnm_route_transition_pause(bindings, module):
        engine = _urmnm_route_engine
        transition = bindings.get("Pause")
        if transition is not engine.defaultstore.Pause or not _urmnm_route_wait_export(module, "with_statement"):
            return False
        # Older versions use Curry; later ones use Partial for the same factory.
        factory = getattr(transition, "func", None) or vars(transition).get("callable")
        keywords = transition.keywords if hasattr(transition, "keywords") else transition.kwargs
        return (factory is type(transition) and not keywords
                and transition.args == (engine.display.transition.NoTransition,)
                and _urmnm_route_stock_modes() and _urmnm_route_stock_with_callback())

    def _urmnm_route_native_pause(node):
        parsed = getattr(node, "parsed", None)
        if not parsed or parsed[0] != ("pause",) or node.code_block or node.subparses:
            return False
        entry = _urmnm_route_engine.statements.registry.get(parsed[0])
        if not entry or entry.get("next") is not None or entry.get("post_execute") is not None:
            return False
        execute = entry.get("execute")
        if (type(execute) is not _urmsg_types.FunctionType or execute.__code__.co_name != "execute_pause"
                or _urmsg_file(execute.__code__.co_filename) != "renpy/common/000statements.rpy"):
            return False
        operands = parsed[1]
        if not isinstance(operands, _urm_builtins.dict) or len(operands) != 1 or "delay" not in operands:
            return False
        engine = _urmnm_route_engine
        bindings = execute.__globals__
        module = bindings.get("renpy")
        delay = operands["delay"]
        if delay is None:
            return _urmnm_route_direct_pause(module)
        if (bindings.get("eval") is not engine.defaultstore.eval or not isinstance(delay, _urmsg_texts)
                or not _urmnm_route_pause_delay(_urmp_parse(delay))):
            return False
        # The first handler always used a transition for a literal delay.
        # Later handlers use it only when their native config opts in.
        if "pause_with_transition" in execute.__code__.co_names:
            if bindings.get("config") is not engine.defaultstore.config:
                return False
            use_transition = engine.config.pause_with_transition
            if use_transition is False:
                return _urmnm_route_direct_pause(module)
            if use_transition is not True:
                return False
        return _urmnm_route_transition_pause(bindings, module)

    def _urmnm_route_next(node, kind):
        if kind in _URMNM_ROUTE_QUIET or isinstance(node, renpy.ast.Say):
            return node.next
        if kind == "Python" and (_urmnm_route_python(node) is not None or _urmnm_route_python_pause(node)):
            return node.next
        if kind == "UserStatement" and (_urmsg_sound_cue(node) or _urmnm_route_native_pause(node)):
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
        if not paths or _urm_builtins.any(not trace for trace, _status in paths):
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
                if statements is None or not _urm_builtins.all(_urmn_write(stmt, snapshot) for stmt in statements):
                    _urmn_forget_snapshot(snapshot)
            elif kind == "UserStatement" and _urmnm_route_native_pause(node):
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

    def _urmnm_stock_presenter(menu):
        if _urmn_presenter(menu) == ("choice", ()):
            return True
        if _urmn_native_menu_name(menu) != "choice":
            return False
        screen = renpy.display.screen.get_screen_variant("choice")
        if screen is None:
            return False
        cache = _urm_kept("story stock viewport", python_dict)
        if screen not in cache:
            children = getattr(screen.ast, "children", ())
            view = children[0] if len(children) == 1 else None
            native = _urmnm_stock_engine.sl2.sldisplayables.sl2viewport
            pure = (getattr(view, "displayable", None) is native and not view.positional
                    and not view.default_keywords and _urmn_presenter_exclusions(view) == ())
            if pure:
                for key, expression in view.keyword:
                    known, value = _urmsg_literal(_urmp_parse(expression))
                    if (key not in ("xsize", "ysize", "xinitial", "yinitial", "mousewheel", "draggable")
                            or not known or type(value) not in _URMN_NUMBERS + (bool,)):
                        pure = False
                        break
            cache[screen] = pure
        return cache[screen]

    def _urmnm_stock_cover(covers, clip, x, y, w, h):
        rect = max(x, clip[0]), max(y, clip[1]), min(x + w, clip[2]), min(y + h, clip[3])
        if rect[0] < rect[2] and rect[1] < rect[3]:
            covers.append(rect)

    def _urmnm_stock_leaf_size(leaf, types, caption=False):
        surface, grid, texture, model, mesh_type = types
        if isinstance(leaf, surface):
            return surface.get_size(leaf)
        kind = type(leaf)
        if kind is grid:
            return grid.get_size(leaf)
        if kind is not texture and kind is not model:
            return None
        mesh = leaf.mesh
        if (leaf.shaders != ("renpy.texture",) or type(mesh) is not mesh_type
                or mesh.points > 16 or mesh.triangles > 16
                or kind is model and type(leaf.get_texture(0)) is not texture):
            return None
        w, h = leaf.get_size()
        points = python_list()
        for x, y, z, weight in mesh.get_points():
            if z or weight != 1:
                return None
            px, py = leaf.reverse.transform(x, y)
            if not (0 <= px <= w and 0 <= py <= h):
                return None
            points.append((px, py))
        # A bounding box suffices for a blocker. For glyphs, the native
        # crop's triangle fan must enclose the whole texture rectangle.
        if caption:
            fan = tuple((0, i, i + 1) for i in range(1, len(points) - 1))
            if tuple(mesh.get_triangles()) != fan:
                return None
            area = 0.0
            for (x, y), (nx, ny) in zip(points, points[1:] + points[:1]):
                if not (x == nx and x in (0, w) or y == ny and y in (0, h)):
                    return None
                area += x * ny - nx * y
            if _urm_builtins.abs(area) != 2 * w * h:
                return None
        return w, h

    def _urmnm_stock_plain_caption(caption, label):
        # Match the already substituted, tokenized text actually painted.
        tokens = caption.tokens or ()
        return (len(tokens) == 1 and tokens[0] == (_urmnm_stock_engine.text.text.TEXT, label)
                and 0 < len(label) <= 256 and label.strip() and not caption.slow
                and caption.style.color and caption.style.color[3] == 255)

    class _URMNMCaptionInk(python_object):
        """Witness the ordinary button's existing glyph draw and its exact native frame."""

        def __init__(self):
            import threading
            self.paint = threading.local()
            self.render = self.draw = self.bounds = self.get_font = None
            self.legacy = False
            self.frames = _urmnm_weakref.WeakValueDictionary()
            self.begin()

        def begin(self):
            self.frames.clear()
            self.presenter = None
            self.glyph_budget = 1024
            self.legacy_budget = 256
            self.legacy_elapsed = 0.0
            self.pixel_budget = 1048576

        def legacy_time_left(self, remaining):
            # Two short answers can share a cold font setup. Limit the
            # longer aggregate work on a dense menu to the normal slice.
            limit = .010 if remaining >= 256 - 64 else .0035
            return limit - self.legacy_elapsed

        def install(self):
            text = _urmnm_stock_engine.text.text
            render = vars(text.Text).get("render")
            draw = vars(text.TextSegment).get("draw")
            native_bounds = vars(text.TextSegment).get("bounds")
            fonts = text.font
            for method, name, module in ((render, "render", text), (draw, "draw", text), (native_bounds, "bounds", text),
                                         (fonts.get_font, "get_font", fonts)):
                if (type(method) is not type(_urmnm_stock_plain_caption) or method.__globals__ is not vars(module)
                        or method.__code__.co_name != name):
                    return

            version = _urmnm_stock_engine.version_tuple[:3]
            self.legacy = version == (7, 3, 5)
            if version[0] == 7 and not self.legacy:
                return
            if self.legacy:
                # This adapter reproduces one specific native implementation.
                # A modified method or a different font dispatch stays neutral.
                import hashlib
                code = native_bounds.__code__
                if (hashlib.sha256(code.co_code).hexdigest() != "7cce058519063b9c3fb00e2c7aff7af67005e21f25dd71bd9f0165442da723f4"
                        or code.co_consts[1:] != (0,)
                        or code.co_names != ("font", "get_font", "size", "bold", "italic", "antialias",
                                             "vertical", "hinting", "oversample", "bounds")):
                    return

            observer = self
            def observe_render(self, width, height, st, at):
                caption = self
                pending = _URMNM_ROUTE_LIVE.pending
                if pending is None or type(caption) is not text.Text:
                    return render(caption, width, height, st, at)
                frame = _urmnm_stock_sys._getframe(1)
                for _ in range(6):
                    if frame is None:
                        break
                    button = frame.f_locals.get("self")
                    if type(button) is _urmnm_stock_engine.display.behavior.Button:
                        if (vars(button).get("child") is caption and type(button.action) is renpy.ui.ChoiceReturn
                                and type(button.action.label) in _urmsg_texts and type(button.action.value) is int
                                and button.action.location == pending[1].name):
                            if observer.presenter is None:
                                observer.presenter = _urmnm_stock_presenter(pending[1])
                            if observer.presenter:
                                return observer.paint_button(render, caption, button.action, width, height, st, at)
                        break
                    frame = frame.f_back
                return render(caption, width, height, st, at)

            def observe_draw(self, glyphs, di, xo, yo, layout):
                result = draw(self, glyphs, di, xo, yo, layout)
                active = getattr(observer.paint, "active", None)
                if active is not None and not di.outline and di.override_color is None:
                    if observer.legacy and getattr(layout, "_urmnm_legacy_spans", None) is None:
                        layout._urmnm_ink_bounds = None
                        return result
                    started = _urmnm_canvas_clock() if observer.legacy else None
                    try:
                        observer.record(active, self, glyphs, di.surface, xo, yo, layout)
                    except Exception:
                        layout._urmnm_ink_bounds = None
                    finally:
                        if started is not None:
                            observer.legacy_elapsed += _urmnm_canvas_clock() - started
                return result

            self.render, self.draw, self.get_font = observe_render, observe_draw, fonts.get_font
            text.Text.render, text.TextSegment.draw = observe_render, observe_draw
            self.bounds = native_bounds
            if self.legacy:
                def observe_bounds(self, glyphs, bounds, layout):
                    active = getattr(observer.paint, "active", None)
                    if (active is None or observer.legacy_budget <= 0
                            or vars(text.TextSegment).get("bounds") is not observe_bounds):
                        return native_bounds(self, glyphs, bounds, layout)
                    face = None
                    try:
                        remaining = observer.legacy_budget - len(glyphs)
                        if (glyphs and len(glyphs) == len(active[1]) and remaining >= 0
                                and observer.legacy_time_left(remaining) > 0 and glyphs[0].y == glyphs[-1].y
                                and not self.underline and not self.strikethrough
                                and _urmnm_stock_plain_caption(*active) and len(layout.paragraphs) == 1
                                and len(layout.paragraphs[0]) == 1 and layout.paragraphs[0][0] == (self, active[1])):
                            face = observer.painted_font(self, layout)
                    except Exception:
                        pass
                    if face is None:
                        return native_bounds(self, glyphs, bounds, layout)
                    resolved = fonts.get_font(self.font, self.size, self.bold, self.italic, 0, self.antialias,
                                              self.vertical, self.hinting, layout.oversample)
                    if resolved is not face:
                        return resolved.bounds(glyphs, bounds)
                    observer.legacy_budget -= len(glyphs)
                    started = _urmnm_canvas_clock()
                    try:
                        return observer.legacy_bounds(face, self, glyphs, bounds, layout)
                    finally:
                        observer.legacy_elapsed += _urmnm_canvas_clock() - started
                self.bounds = text.TextSegment.bounds = observe_bounds

        def legacy_bounds(self, face, segment, glyphs, bounds, layout):
            # Same ordered native glyph visits as the 7.3.5 batch. Its
            # left/top are signed; FreeType bitmap width/rows are unsigned.
            x, y, right, bottom = bounds
            spans = python_list()
            for glyph in glyphs:
                left, top, r, b = face.bounds([glyph], (2147483647, 2147483647, 0, 0))
                x, y = min(x, left), min(y, top)
                if (r & 0xffffffff) > (right & 0xffffffff):
                    right = r
                if (b & 0xffffffff) > (bottom & 0xffffffff):
                    bottom = b
                spans.append((left, r) if top < b else (0, 0))
            layout._urmnm_legacy_spans = (id(segment), id(glyphs), spans)
            return x, y, right, bottom

        def painted_font(self, segment, layout):
            # Read the native cache entry the stock segment just drew with.
            # No font loading, game-supplied fonts or callback dispatch here.
            fonts = _urmnm_stock_engine.text.text.font
            if (fonts.get_font is not self.get_font or type(segment) is not _urmnm_stock_engine.text.text.TextSegment
                    or type(segment.font) not in _urmsg_texts or segment.vertical
                    or getattr(_urmnm_stock_engine.game.preferences, "high_contrast", False)
                    or getattr(_urmnm_stock_engine.config, "debug_text_alignment", False)):
                return None
            replacements = _urmnm_stock_engine.config.font_replacement_map
            if (type(replacements) is not _urm_builtins.dict or type(fonts.image_fonts) is not _urm_builtins.dict
                    or type(fonts.font_cache) is not _urm_builtins.dict):
                return None
            name = segment.font
            base = (name, segment.size, segment.bold, segment.italic)
            if (name, segment.bold, segment.italic) in replacements or base in fonts.image_fonts:
                return None
            key = base + (0, segment.antialias, segment.vertical, segment.hinting, layout.oversample)
            if hasattr(segment, "shaper"):
                if segment.instance or segment.axis or segment.features:
                    return None
                key += (segment.shaper, segment.instance, None if segment.axis is None else (),
                        None if segment.features is None else ())
            face = fonts.font_cache.get(key)
            if type(face) in (fonts.ftfont.FTFont, getattr(getattr(fonts, "hbfont", None), "HBFont", None)):
                return face
            return None

        def record(self, active, segment, glyphs, surface, x, y, layout):
            caption, label = active
            if hasattr(layout, "_urmnm_ink_bounds"):
                layout._urmnm_ink_bounds = None
                return
            layout._urmnm_ink_bounds = None
            width, height = surface.get_size()
            area = width * height
            if (area > min(131072, self.pixel_budget) or len(glyphs) > self.glyph_budget
                    or not _urmnm_stock_plain_caption(caption, label)
                    or len(layout.paragraphs) != 1 or len(layout.paragraphs[0]) != 1
                    or layout.paragraphs[0][0] != (segment, label) or len(glyphs) != len(label)
                    or getattr(segment, "shader", None) or segment.underline or segment.strikethrough):
                return
            self.glyph_budget -= len(glyphs)
            self.pixel_budget -= area
            face = self.painted_font(segment, layout)
            if face is None:
                return
            legacy_spans = None
            if self.legacy:
                packet = getattr(layout, "_urmnm_legacy_spans", None)
                layout._urmnm_legacy_spans = None
                if (packet is None or packet[:2] != (id(segment), id(glyphs))
                        or len(packet[2]) != len(glyphs)
                        or vars(_urmnm_stock_engine.text.text.TextSegment).get("bounds") is not self.bounds):
                    return
                legacy_spans = packet[2]
            # Each native bitmap has its own bearing. A neighboring J can
            # paint inside a missing N's advance cell. Count only pixels
            # outside every other glyph's possible horizontal footprint.
            deadline = _urmnm_canvas_clock() + self.legacy_time_left(self.legacy_budget) if self.legacy else None
            spans = python_list()
            for i, (char, glyph) in enumerate(zip(label, glyphs)):
                if deadline is not None and i % 8 == 0 and _urmnm_canvas_clock() >= deadline:
                    return
                if glyph.character != ord(char):
                    return
                if not glyph.draw:
                    if not char.isspace():
                        return
                    continue
                # The stock layout already recorded every bitmap's overhang.
                # bounds rounds the position; draw truncates it after moving.
                pos = glyph.x + getattr(glyph, "x_offset", 0.0)
                shift = int(int(pos + x) + .5) - int(pos + .5)
                if legacy_spans is not None:
                    left, right = legacy_spans[i]
                    if left >= right:
                        if not char.isspace():
                            return
                        continue
                    left, right = left + shift, right + shift
                else:
                    if not hasattr(glyph, "add_left"):
                        return
                    left = glyph.x - glyph.add_left + shift
                    end = glyph.x + glyph.width + glyph.add_right + shift
                    right = int(end)
                    if right < end:
                        right += 1
                spans.append((left, right, not char.isspace()))
            following = width
            strips = python_list()
            for left, right, required in reversed(spans):
                strips.append((left, right, required, following))
                following = min(following, left)
            preceding = 0
            for i, (left, right, required, following) in enumerate(reversed(strips)):
                if deadline is not None and i % 4 == 0 and _urmnm_canvas_clock() >= deadline:
                    return
                if required:
                    start, end = max(0, left, preceding), min(width, right, following)
                    if start >= end:
                        return
                    box = surface.subsurface((start, 0, end - start, height)).get_bounding_rect(128)
                    if not box.width or not box.height:
                        return
                preceding = max(preceding, right)
            bounds = surface.get_bounding_rect(128)
            if bounds.width and bounds.height:
                layout._urmnm_ink_bounds = tuple(bounds)

        def paint_button(self, render, caption, action, width, height, st, at):
            previous = getattr(self.paint, "active", None)
            self.paint.active = caption, _urmn_seen_render_words(caption, action.label)
            try:
                frame = render(caption, width, height, st, at)
            finally:
                self.paint.active = previous
            try:
                layout = caption.get_layout()
                bounds = getattr(layout, "_urmnm_ink_bounds", None)
                if (bounds and not caption.slow and not layout.displayable_blits
                        and not getattr(layout, "textshaders", None) and len(frame.children) == len(layout.outlines)):
                    for layer, child in zip(layout.outlines, frame.children):
                        if layer[0] == 0 and layer[1] is None:
                            w, h = child[0].get_size()
                            x, y, bw, bh = bounds
                            if 0 <= x < x + bw <= w and 0 <= y < y + bh <= h:
                                # The frame owns this set. The weak entry survives
                                # native layout-cache rotation without keeping the
                                # caption, any Render, or a texture alive.
                                self.frames[(id(frame.parents), action.value)] = frame.parents
                            break
            except Exception:
                pass
            return frame

        def matches(self, frame, index):
            text = _urmnm_stock_engine.text.text
            if (self.draw is None or vars(text.Text).get("render") is not self.render
                    or vars(text.TextSegment).get("draw") is not self.draw
                    or vars(text.TextSegment).get("bounds") is not self.bounds):
                return False
            surface = renpy.display.pgrender.pygame.Surface
            for _ in range(8):
                if frame.cache_killed:
                    return False
                if self.frames.get((id(frame.parents), index)) is frame.parents:
                    return True
                # A native viewport can crop a caption twice even when it
                # keeps every glyph. Follow only the exact same backing
                # pixels, positions and layers back to their witnessed frame.
                parents = frame.depends_on_list
                if not parents or len(parents) != 1:
                    return False
                source = parents[0]
                if (source.render_of != frame.render_of or not frame.children
                        or len(source.children) != len(frame.children)):
                    return False
                for shown, original in zip(frame.children, source.children):
                    a, b = shown[0], original[0]
                    if (shown[1:] != original[1:] or not isinstance(a, surface) or not isinstance(b, surface)
                            or surface.get_size(a) != surface.get_size(b)
                            or a._pixels_address != b._pixels_address or a.get_pitch() != b.get_pitch()
                            or a.get_abs_parent() is not b.get_abs_parent()):
                        return False
                frame = source
            return False

    def _urmnm_stock_caption_clear(frame, x, y, sx, sy, clip, button, covers, types):
        # A viewport can leave an 800-pixel wrapper around a 124-pixel
        # glyph surface. Use the actual painted caption, not the wrapper
        # or the unused padding of the button behind the corner card.
        left, top = max(clip[0], button[0]), max(clip[1], button[1])
        right, bottom = min(clip[2], button[2]), min(clip[3], button[3])
        ink = False
        for child, dx, dy, focus, main in frame.children:
            size = _urmnm_stock_leaf_size(child, types, True)
            if size is None:
                return False
            w, h = size
            if w <= 0 or h <= 0:
                continue
            x1, y1 = x + sx * dx, y + sy * dy
            x2, y2 = x1 + sx * w, y1 + sy * h
            if (not (left <= x1 < x2 <= right and top <= y1 < y2 <= bottom)
                    or _urm_builtins.any(l < x2 and x1 < r and t < y2 and y1 < b for l, t, r, b in covers)):
                return False
            ink = True
        return ink

    def _urmnm_stock_painted(live, available):
        # Front-to-back through the completed native frame. Never query a
        # game mask or render a screen to find which answer might be there.
        renderer = renpy.display.render
        root = renderer.screen_render
        if root is None:
            return {}
        focused = python_dict()
        for spot in renpy.display.focus.focus_list:
            if (spot.screen is live and type(spot.widget) is renpy.display.behavior.Button
                    and spot.x is not None and spot.w > 0 and spot.h > 0):
                focused[spot.widget] = (spot.x, spot.y, spot.w, spot.h)

        modules = _urmnm_stock_sys.modules
        types = (renpy.display.pgrender.pygame.Surface,
                 getattr(modules.get("renpy.gl.gltexture"), "TextureGrid", None),
                 getattr(modules.get("renpy.gl2.gl2texture"), "Texture", None),
                 getattr(modules.get("renpy.gl2.gl2model"), "GL2Model", None),
                 getattr(modules.get("renpy.gl2.gl2mesh2"), "Mesh2", None))
        found, covers = python_dict(), python_list()
        bounds = (0, 0, config.screen_width, config.screen_height)
        todo = [(root, 0, 0, bounds, False, True, 1.0, 1.0, None)]
        for _ in range(512):
            if not todo:
                break
            frame, x, y, clip, inside, interactive, sx, sy, candidate = todo.pop()
            left, top, right, bottom = clip
            if frame is None:  # The button's own caption has now been read.
                _urmnm_stock_cover(covers, clip, x, y, sx, sy)
                continue
            if not isinstance(frame, renderer.Render):
                size = _urmnm_stock_leaf_size(frame, types)
                if size is not None:
                    w, h = size
                    _urmnm_stock_cover(covers, clip, x, y, sx * w, sy * h)
                else:
                    covers.append(clip)
                continue
            if frame.focus_screen is not None:
                inside = frame.focus_screen is live
            x2, y2 = x + sx * frame.width, y + sy * frame.height
            if frame.xclipping:
                left, right = max(left, x), min(right, x2)
            if frame.yclipping:
                top, bottom = max(top, y), min(bottom, y2)
            if left >= right or top >= bottom:
                continue
            clip = left, top, right, bottom
            if (frame.operation != renderer.BLIT or getattr(frame, "draw_func", None) or frame.mesh
                    or frame.shaders or frame.pass_focuses):
                covers.append(clip)
                continue
            if frame.alpha != 1.0:
                candidate = None

            owners = frame.render_of or ()
            button = next((d for d in owners if type(d) is renpy.display.behavior.Button), None)
            if button is not None:
                candidate = None
                action, caption = button.action, vars(button).get("child")
                size = vars(button).get("window_size")
                if size is not None:
                    x2, y2 = min(x2, x + sx * size[0]), min(y2, y + sy * size[1])
                if (size and inside and interactive and sx == sy == frame.alpha == 1.0
                        and left <= x < x + size[0] <= right and top <= y < y + size[1] <= bottom
                        and not frame.forward and not frame.reverse and type(action) is renpy.ui.ChoiceReturn
                        and available.get(action.value) is action and type(caption) is _urmnm_stock_engine.text.text.Text
                        and _urmnm_stock_plain_caption(caption, _urmn_seen_render_words(caption, action.label))):
                    if not action.sensitive and size == (frame.width, frame.height):
                        candidate = caption, action.value, "disabled", (x, y, x2, y2)
                    elif (action.sensitive and focused.get(button) == (x, y) + size
                            and not _urm_builtins.any(f[-1] is not None for f in frame.focuses or ())):
                        candidate = caption, action.value, "offered", (x, y, x2, y2)
                todo.append((None, x, y, clip, False, False, x2 - x, y2 - y, None))
            if frame.forward or frame.reverse:
                matrix = frame.reverse
                if matrix is None:
                    covers.append(clip)
                    continue
                ax, ay = matrix.transform(1, 0)
                bx, by = matrix.transform(0, 1)
                if ay or bx or ax <= 0 or by <= 0:
                    covers.append(clip)
                    continue
                sx *= ax
                sy *= by
                interactive = False
            if candidate and _urm_builtins.any(d is candidate[0] for d in owners):
                if (_URMNM_CAPTION_INK.matches(frame, candidate[1])
                        and _urmnm_stock_caption_clear(frame, x, y, sx, sy, clip, candidate[3], covers, types)):
                    found[candidate[1]] = candidate[2]
            if button is None:
                for focus in frame.focuses or ():
                    fx, fy, fw, fh = focus[2:6]
                    if fx is not None:
                        _urmnm_stock_cover(covers, clip, x + sx * fx, y + sy * fy, sx * fw, sy * fh)
            interactive = interactive and frame.alpha == 1.0
            if len(frame.children) + len(todo) > 512:
                break
            for child, dx, dy, focus, main in frame.children:
                todo.append((child, x + sx * dx, y + sy * dy, clip, inside, interactive and focus, sx, sy, candidate))
        return found

    def _urmnm_route_stock_entries(menu, selected=None):
        """Read the native actions from the unfiltered choice presenter."""
        if (type(menu) is not renpy.ast.Menu or menu.set or menu.arguments
                or renpy.exports.menu is not _URMN_NATIVE_MENU
                or renpy.display_menu is not _URMN_NATIVE_DISPLAY_MENU
                or config.say_menu_text_filter
                or len(menu.items) > 48 or _urm_builtins.any(getattr(menu, "item_arguments", ()) or ())
                or not _urmnm_stock_presenter(menu)):
            return ()
        live = renpy.get_screen("choice", layer=config.choice_layer)
        if (type(live) is not renpy.display.screen.ScreenDisplayable or not live.transient
                or live.screen is not renpy.display.screen.get_screen_variant("choice")):
            return ()
        entries = live.scope.get("items") or live.scope.get("_kwargs", {}).get("items", ())
        entry_type = renpy.exports.MenuEntry
        available = python_dict()
        for item in entries:
            if type(item) is not entry_type:
                return ()
            action = item.action
            if action is None:  # A native menu heading has no option or action.
                continue
            if (type(action) is not renpy.ui.ChoiceReturn or action.location != menu.name
                    or type(action.value) is not int or not 0 <= action.value < len(menu.items)
                    or not menu.items[action.value][2] or action.value in available
                    or type(action.sensitive) is not bool or type(item.caption) not in _urmsg_texts
                    or action.label != item.caption or item.caption != menu.items[action.value][0]):
                return ()
            available[action.value] = action
        if not available or (selected is not None and (
                not selected.sensitive or available.get(selected.value) is not selected)):
            return ()
        return live, available

    def _urmnm_route_stock_options(menu, selected=None):
        entries = _urmnm_route_stock_entries(menu, selected)
        return _urmnm_route_stock_witness(menu, entries) if entries else ()

    def _urmnm_route_stock_witness(menu, entries):
        live, available = entries
        painted = _urmnm_stock_painted(live, available)
        return tuple((at, "hidden" if at not in available else painted.get(at, "unknown"))
                     for at, (caption, _cond, block) in enumerate(menu.items) if caption and block)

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
                    if _urmnm_route_python_pause(node):
                        rows.extend(writes)
                        del writes[:]
                        continue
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
            elif kind == "UserStatement" and _urmsg_sound_cue(node):
                continue
            elif kind == "UserStatement" and _urmnm_route_native_pause(node):
                _urmn_forget_snapshot(snapshot)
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

# Certificates for the next standard Menu under ordinary dialogue controls.
# Only indexes, statement identities, caller frames and small primitive changes
# survive the live selection. A path that stops early has no destination.
init 999 python:

    import re as _urmnm_stock_re
    import sys as _urmnm_stock_sys
    import weakref as _urmnm_weakref
    import renpy as _urmnm_stock_engine

    _URMNMStockArm = _urmnm_namedtuple("URMNMStockArm", "index changes target caller advances options")
    _URMNMStockWalk = _urmnm_namedtuple("URMNMStockWalk", "status node caller advances facts changes")
    _URMNM_STOCK_TAG = _urmnm_stock_re.compile(r"\{\{|\{([^{}]*)\}|[{}]")
    _URMNM_STOCK_FIELD = _urmnm_stock_re.compile(r"\[\[|\[([a-zA-Z_]\w*)\]|\[")
    _URMNM_STOCK_TYPES = _URMN_NUMBERS + (bool, type(None))

    def _urmnm_stock_callbacks(callbacks):
        source = _urmnm_stock_callbacks.__code__.co_filename
        for callback in callbacks or ():
            if type(callback) is not type(_urmnm_stock_callbacks) or callback.__code__.co_filename != source:
                return False
        return True

    def _urmnm_stock_says(node, facts, reads=None):
        engine = _urmnm_stock_engine
        name = node.who or "narrator"
        if name in facts:
            return None  # A projected assignment replaced this speaker.
        speaker = vars(store).get(name)
        if (type(speaker) is not engine.character.ADVCharacter or getattr(node, "arguments", None) is not None
                or vars(speaker).get("dynamic") or vars(speaker).get("condition") is not None
                or vars(speaker).get("show_function") is not engine.character.show_display_say
                or vars(speaker).get("display_args", {}).get("callback")
                or getattr(renpy.config, "character_callback", None)
                or not _urmnm_stock_callbacks(getattr(renpy.config, "all_character_callbacks", ()))):
            return None
        properties = vars(speaker)
        interact = properties.get("display_args", {}).get("interact")
        if type(interact) is not bool:
            return None
        if not node.interact or not interact:
            return 0
        prefix, suffix = properties.get("what_prefix"), properties.get("what_suffix")
        if (type(prefix) not in _urmsg_texts or type(suffix) not in _urmsg_texts
                or type(node.what) not in _urmsg_texts or "[" in prefix or "[" in suffix
                or config.say_menu_text_filter):
            return None
        # Versions substitute and translate the pattern, body and/or
        # separate decorations in different orders. If any of those
        # translations changes the input, defer to the observed count.
        language = renpy.game.preferences.language
        strings = engine.game.script.translator.strings.get(language)
        keys = (prefix, suffix, node.what, prefix + "[[what]" + suffix)
        if strings is not None and (
                type(strings) is not engine.translation.StringTranslator or type(strings.translations) is not _urm_builtins.dict
                or _urm_builtins.any(strings.translations.get(word, word) != word for word in keys)):
            return None
        what = prefix + node.what + suffix
        if config.old_substitutions and "%" in what:
            return None
        # An interpolated name cannot insert an extra wait unless it contains markup.
        for match in _URMNM_STOCK_FIELD.finditer(what):
            if match.group() == "[[":
                continue
            field = match.group(1)
            if not field:
                return None
            value = _urmn_read(field, facts, reads)
            if type(value) not in _urmsg_texts or "[" in value or "{" in value:
                return None
        count = 1
        for match in _URMNM_STOCK_TAG.finditer(what):
            tag = match.group(1)
            if match.group() == "{{" or tag in ("b", "/b", "i", "/i", "u", "/u", "/color", "/size"):
                continue
            if tag in ("p", "w"):
                if not getattr(engine.character, "less_pauses", False):
                    count += 1
            elif not tag or not (tag.startswith("color=#") or tag.startswith("size=")):
                return None
        return count

    def _urmnm_stock_position(name):
        obj = vars(store).get(name)
        engine = _urmnm_stock_engine
        if type(obj) is not getattr(engine.display.motion, "ATLTransform", None):
            return False
        block = obj.atl
        if (type(block) is not engine.atl.RawBlock or block.animation or obj.child is not None
                or getattr(obj.parameters, "parameters", ()) or obj.kwargs or len(block.statements) > 16):
            return False
        for statement in block.statements:
            if (type(statement) is not engine.atl.RawMultipurpose or statement.expressions or statement.warper
                    or getattr(statement, "warp_function", None) or statement.splines or statement.revolution
                    or str(statement.duration) not in ("0", "0.0", "None")
                    or str(statement.circles) not in ("0", "0.0")):
                return False
            for key, expr in statement.properties:
                known, value = _urmsg_literal(_urmp_parse(expr))
                if key not in ("xalign", "yalign", "xpos", "ypos", "xanchor", "yanchor") or not known or type(value) not in _URMN_NUMBERS:
                    return False
        return True

    def _urmnm_stock_picture(node, kind, facts):
        engine = _urmnm_stock_engine
        if (getattr(renpy.config, kind.lower(), None) is not getattr(engine.exports, kind.lower(), None)
                or getattr(renpy.config, "scene_callbacks", ()) or getattr(renpy.config, kind.lower() + "_callbacks", ())
                or not node.imspec or len(node.imspec) != 7
                or getattr(node, "atl", None)):
            return False
        name, expression, tag, positions, layer, zorder, behind = node.imspec
        if expression is not None or tag or layer not in (None, "master") or zorder is not None or behind:
            return False
        if not _urm_builtins.all(position not in facts and _urmnm_stock_position(position) for position in positions or ()):
            return False
        image = engine.display.image.images.get(tuple(name))
        return type(image) is engine.display.im.Image and type(vars(image).get("filename")) in _urmsg_texts

    def _urmnm_stock_with(node, facts):
        expr = _urmp_parse(node.expr)
        known, value = _urmsg_literal(expr)
        if known and value is None:
            return True
        engine = _urmnm_stock_engine
        if not _urmnm_route_stock_with_callback() or not _urmnm_route_stock_modes():
            return False
        wrapper = engine.defaultstore.Dissolve
        if isinstance(expr, _urm_ast.Name):
            transition = None if expr.id in facts else vars(store).get(expr.id)
            if type(transition) is not type(wrapper):
                return False
            function = getattr(transition, "func", None) or vars(transition).get("callable")
            keywords = transition.keywords if hasattr(transition, "keywords") else transition.kwargs
            return (function is engine.display.transition.Dissolve and not keywords
                    and len(transition.args) == 1 and type(transition.args[0]) in _URMN_NUMBERS
                    and transition.args[0] >= 0)
        if (not isinstance(expr, _urm_ast.Call) or not isinstance(expr.func, _urm_ast.Name)
                or len(expr.args) != 1 or expr.keywords or getattr(expr, "starargs", None)
                or getattr(expr, "kwargs", None)):
            return False
        known, seconds = _urmsg_literal(expr.args[0])
        return (known and type(seconds) in _URMN_NUMBERS and seconds >= 0
                and expr.func.id not in facts and vars(store).get(expr.func.id) is wrapper
                and wrapper.args == (engine.display.transition.Dissolve,))

    def _urmnm_stock_options(menu, facts):
        if (menu.set or menu.arguments or _urm_builtins.any(getattr(menu, "item_arguments", ()) or ())
                or len(menu.items) > 48 or not _urmnm_stock_presenter(menu)
                or config.say_menu_text_filter or renpy.exports.menu is not _URMN_NATIVE_MENU
                or renpy.display_menu is not _URMN_NATIVE_DISPLAY_MENU):
            return ()
        options = python_list()
        for index, (caption, guard, block) in enumerate(menu.items):
            if not block:
                continue
            if (type(caption) not in _urmsg_texts or "[" in caption or "{" in caption
                    or config.old_substitutions and "%" in caption):
                return ()
            truth = True if _urmsg_no_test(guard) else _urmn_test(_urmp_parse(guard), facts)
            if truth is None:
                return ()
            status = "offered" if truth else "disabled" if config.menu_include_disabled and config.menu_actions else "hidden"
            options.append((index, status))
        return tuple(options) if _urm_builtins.any(status == "offered" for index, status in options) else ()

    def _urmnm_stock_writes(node, facts, changes, reads=None):
        if node.hide or node.store != "store":
            return False
        tree = _urmsg_tree(getattr(node.code, "source", u""))
        if tree is None or len(tree.body) > 8:
            return False
        for statement in tree.body:
            delta = isinstance(statement, _urm_ast.AugAssign)
            if not delta and not (isinstance(statement, _urm_ast.Assign) and len(statement.targets) == 1):
                return False
            left = statement.target if delta else statement.targets[0]
            if not isinstance(left, _urm_ast.Name) or left.id.startswith("_"):
                return False
            if reads is not None and left.id in reads.frozen:
                return False
            known, value = _urmsg_literal(statement.value)
            if not known or type(value) not in _URMNM_STOCK_TYPES:
                return False
            before = _urmn_read(left.id, facts, reads)
            if delta:
                if (type(value) not in _URMN_NUMBERS or type(before) not in _URMN_NUMBERS
                        or not isinstance(statement.op, (_urm_ast.Add, _urm_ast.Sub))):
                    return False
                value = before + value if isinstance(statement.op, _urm_ast.Add) else before - value
            facts[left.id] = value
            if len(changes) < 12:
                changes.append((left.id, type(before) in _URMNM_STOCK_TYPES,
                                before if type(before) in _URMNM_STOCK_TYPES else None, value))
        return True

    def _urmnm_stock_guard(guard, facts, reads):
        if guard is None or _urmsg_is_else(guard):
            return True
        # A sliced read has to recheck every dependency. Opaque helpers
        # can change binding in the store before the answer is displayed.
        if reads is not None and (len(guard) > 384 or _urm_calls(guard) is not False):
            return None
        tree = _urmp_parse(guard)
        if reads is None:
            return _urmn_test(tree, facts)
        value = _urm_test_value(tree, facts, reads)
        return None if value is _URM_TEST_UNKNOWN else bool(value)

    def _urmnm_stock_walk_steps(node, caller, budget, deadline=None, target=None, reads=None, frames=()):
        """Walk native statements without running them; yield between small batches."""
        facts, seen, changes = python_dict(), python_set(), python_list()
        if reads is not None:
            facts.update((name, _URM_TEST_UNKNOWN) for name in reads.frozen)
        advances = 0
        status = "unknown"
        while budget[0] > 0:
            if budget[0] % 4 == 0:
                if deadline is not None and _urmnm_canvas_clock() >= deadline:
                    break
                yield None
            budget[0] -= 1
            node = _urmnm_route_local(node)
            if node is None or (node, caller) in seen:
                break
            seen.add((node, caller))
            kind = type(node).__name__
            if kind == "Menu":
                status = "menu"
                break
            if isinstance(node, renpy.ast.Say):
                if reads is not None and (type(node.what) not in _urmsg_texts or len(node.what) > 1000):
                    break
                count = _urmnm_stock_says(node, facts, reads)
                if count is None:
                    break
                if target is node and count:
                    status = "reached"
                    break
                advances += count
            elif kind == "Python":
                if reads is not None:
                    source = getattr(node.code, "source", None)
                    if type(source) not in _urmsg_texts or len(source) > 512:
                        break
                if not _urmnm_stock_writes(node, facts, changes, reads):
                    break
            elif kind == "If":
                following = node.next
                for guard, branch in _urmnm_route_if(node):
                    ok = _urmnm_stock_guard(guard, facts, reads)
                    if ok is None:
                        following = None
                        break
                    if ok:
                        following = branch
                        break
                node = following
                continue
            elif kind in ("Scene", "Show", "Hide"):
                if reads is not None or not _urmnm_stock_picture(node, kind, facts):
                    break
            elif kind == "With":
                if reads is not None or not _urmnm_stock_with(node, facts):
                    break
            elif kind in ("Call", "Return", "Jump"):
                if config.label_callback or getattr(renpy.config, "label_callbacks", ()):
                    break
                if kind == "Jump" and node.expression:
                    break
                if kind == "Return" and node.expression is None and not caller[1]:
                    status = "ended"
                    break
                if reads is not None and kind == "Return":
                    if node.expression is not None or not frames or not frames[-1]:
                        break
                    frames = frames[:-1]
                    if "_return" not in reads.frozen:
                        facts["_return"] = None
                node, caller = _urmnm_route_step(node, caller, kind)
                if reads is not None and kind in ("Call", "Return"):
                    if kind == "Call" and node is not None:
                        frames += (True,)
                    # Both transitions replace call arguments. Only the
                    # return value of a bare Return is known here.
                    facts["_args"] = facts["_kwargs"] = _URM_TEST_UNKNOWN
                continue
            elif (kind not in ("Label", "Pass", "EndTranslate") or getattr(node, "parameters", None)
                    or kind == "Label" and (config.label_callback or getattr(renpy.config, "label_callbacks", ()))):
                break
            node = node.next
        yield _URMSGDone(_URMNMStockWalk(status, node, caller, advances, facts, tuple(changes)))

    def _urmnm_stock_arm(menu, index, caller, deadline):
        node = menu.items[index][2][0]
        walk = _urmsg_drain(_urmnm_stock_walk_steps(node, caller, [480], deadline))
        options = _urmnm_stock_options(walk.node, walk.facts) if walk.status == "menu" else ()
        if options:
            return _URMNMStockArm(index, walk.changes, walk.node.name, walk.caller, walk.advances, options)
        return _URMNMStockArm(index, walk.changes, None, None, None, ())

    _URMNMReachOrigin = _urmnm_namedtuple("URMNMReachOrigin",
                                         "context node caller stamp language owner frames frozen")
    _URMNMReachAnswer = _urmnm_namedtuple("URMNMReachAnswer", "status choice origin reads witness")
    _URMNMReachWitness = _urmnm_namedtuple("URMNMReachWitness", "origin screen actions offered")

    class _URMNMReachReads(python_dict):
        """Remember the first primitive read, including a conflict between slices."""
        changed = False
        frozen = ()

        def __setitem__(self, name, value):
            previous = self.get(name, value)
            if type(previous) is not type(value) or previous != value:
                self.changed = True
            python_dict.__setitem__(self, name, value)

        def holds(self):
            if self.changed or len(self) >= 200:
                return False
            live = vars(store)
            return _urm_builtins.all(type(live.get(name)) is type(value) and name in live
                                     and live[name] == value for name, value in self.items())

    def _urmnm_reach_origin():
        """Bind a Search answer to a specific ordinary interaction."""
        context = renpy.game.context()
        if (not context.rollback or len(renpy.game.contexts) != 1 or store._in_replay
                or renpy.in_fixed_rollback()):
            return None
        node = _urmnm_route_node(context.current)
        if type(node) is not renpy.ast.Menu and not isinstance(node, renpy.ast.Say):
            return None
        caller = _urmnm_route_caller(context)
        dynamic = context.dynamic_stack
        if len(dynamic) != len(caller[1]) + 2 or len(caller[0]) != len(caller[1]):
            return None
        # A bare Return sets _return to None, then restores the last
        # dynamic frame. Only the implicit argument slots are safe to skip.
        frames = tuple(len(frame) <= 2 and _urm_builtins.all(name in ("_args", "_kwargs") for name in frame)
                       for frame in dynamic[2:])
        frozen = tuple(name for name, value in _urm_frozen())
        # Holding a nested path can run the game's attribute or item access.
        if _urm_builtins.any("." in name or "[" in name for name in frozen):
            return None
        return _URMNMReachOrigin(context, node, caller, _urm_store_stamp(),
                                renpy.game.preferences.language, _urmnm_route_owner(), frames, frozen)

    def _urmnm_reach_witness(origin):
        if origin is None or type(origin.node) is not renpy.ast.Menu:
            return None
        entries = _urmnm_route_stock_entries(origin.node)
        if not entries:
            return None
        screen, actions = entries
        offered = _urmnm_route_stock_witness(origin.node, entries)
        return _URMNMReachWitness(origin, screen, tuple((at, action, action.sensitive)
                                                       for at, action in actions.items()), offered)

    def _urmnm_reach_observe(opening):
        # Find covers the native buttons. Capture what the player could
        # see before opening it, without keeping a Render or a screenshot.
        if opening:
            state = _urm_kept("search route witness", python_dict)
            state["witness"] = _urmnm_reach_witness(_urmnm_reach_origin())
        else:
            _urm_forget("search route witness")

    def _urmnm_reach_witness_holds(witness, origin):
        if witness.origin != origin:
            return False
        entries = _urmnm_route_stock_entries(origin.node)
        return bool(entries and entries[0] is witness.screen and len(entries[1]) == len(witness.actions)
                    and _urm_builtins.all(entries[1].get(at) is action and action.sensitive is sensitive
                                          for at, action, sensitive in witness.actions))

    def _urmnm_reach_search_steps(origin, original, played):
        witness = _urm_kept("search route witness", python_dict).get("witness")
        return _urmnm_reach_steps(origin, original, played, witness)

    def _urmnm_reach_steps(origin, original, played, witness=None):
        """One straight passage, or one actual painted fork and its local arms."""
        reads = _URMNMReachReads()
        unknown = _URMNMReachAnswer("unknown", None, origin, reads, None)
        if (origin is None or origin != _urmnm_reach_origin()
                or not isinstance(original, renpy.ast.Say) or not isinstance(played, renpy.ast.Say)
                or (played is not original and _urmsg_default_twin(played) is not original)):
            yield _URMWorkDone(unknown)
            return
        current, caller = origin.node, origin.caller
        reads.frozen = origin.frozen
        budget = [96]
        if type(current) is renpy.ast.Menu:
            if witness is None or not _urmnm_reach_witness_holds(witness, origin):
                yield _URMWorkDone(unknown)
                return
            offered = witness.offered
            arms = tuple((index, current.items[index][2][0])
                         for index, status in offered if status == "offered")
            closed = bool(arms) and not _urm_builtins.any(status == "unknown" for index, status in offered)
        else:
            arms, closed, witness = ((None, current),), True, None
        status, choice = "unknown", None
        for index, start in arms:
            for step in _urmnm_stock_walk_steps(start, caller, budget, target=played, reads=reads, frames=origin.frames):
                if isinstance(step, _URMSGDone):
                    outcome = step.result.status
                else:
                    yield None
                    if origin != _urmnm_reach_origin():
                        yield _URMWorkDone(unknown)
                        return
            if outcome == "reached":
                status = "reachable"
                if index is not None:
                    choice = (index, current.items[index][0])
                break
            closed = closed and outcome == "ended"
        else:
            if closed:
                status = "blocked"
        answer = _URMNMReachAnswer(status, choice, origin, reads, witness)
        if not _urmnm_reach_holds(answer):
            yield _URMWorkDone(unknown)
        else:
            yield _URMWorkDone(answer)

    def _urmnm_reach_holds(answer):
        return (answer.origin == _urmnm_reach_origin() and answer.reads.holds()
                and (answer.witness is None or _urmnm_reach_witness_holds(answer.witness, answer.origin)))

    def _urmnm_reach_showable(answer):
        return answer.choice is not None and urmnm_story_ready()

    def _urmnm_reach_show(answer):
        if not _urmnm_reach_showable(answer) or not _urmnm_reach_holds(answer):
            return
        urmnm_story_open(answer.witness.offered)
        view = _urmnm_canvas_active()
        if view is not None and view.stock is not None:
            view.show_section(view.stock)

    _urm_dialogue_route_add(_urmnm_reach_observe, _urmnm_reach_origin, _urmnm_reach_search_steps, _urmnm_reach_holds,
                           _urmnm_reach_showable, _urmnm_reach_show)

    def _urmnm_stock_forecast(menu, caller, offered, selected=None):
        # Divide the click budget between the remaining alternatives, so an
        # opaque or long arm cannot consume the budget of its siblings.
        end = _urmnm_canvas_clock() + .0035
        results = python_list()
        # A dispatched native answer can establish its own effects even if
        # its caption's appearance was unknown. Its siblings keep their status.
        arms = tuple(index for index, status in offered if status == "offered" or index == selected)
        for position, index in enumerate(arms):
            now = _urmnm_canvas_clock()
            deadline = now + (end - now) / (len(arms) - position)
            results.append(_urmnm_stock_arm(menu, index, caller, deadline))
        return tuple(results)

    _URMNMStockSection = _urmnm_namedtuple("URMNMStockSection", "menu caller offered branches selected")

    def _urmnm_stock_section(current, caller, historical=False, offered=None):
        """One standard fork in its actual context, with separately proved outcomes."""
        if offered is None:
            offered = _urmnm_route_stock_options(current)
        if not offered:
            return None
        if not historical:
            return _URMNMStockSection(current, caller, offered,
                                      _urmnm_stock_forecast(current, caller, offered), None)
        previous = _urmnm_route_previous(current, caller)
        if previous is None:
            return None
        row, advances, forecast = previous
        selected = row[3]
        # Only the committed arm owns the new observation. Its sibling's
        # guard, writes and destination always come from the original visit.
        by_index = python_dict((arm.index, arm) for arm in forecast or ())
        old = by_index.get(selected)
        changes = (old.changes if old is not None and old.target == current.name
                   and old.caller == caller and old.advances == advances else None)
        by_index[selected] = _URMNMStockArm(selected, changes, current.name, caller, advances, offered)
        return _URMNMStockSection(_urmnm_route_node(row[1]), row[5], row[4],
                                  tuple(by_index[i] for i, status in row[4] if i in by_index), selected)
