# ---------------------------------------------------------------------------
# Alerts: stop and say so when the game checks something the player marked
# ---------------------------------------------------------------------------
#
# A player picks "feet fetish" early on, then skips scenes - and wants to be
# told when a scene checks that choice. Any variable or flag can be marked
# (the bell in its dialog, in the flag dialog, or on the Flags list). When an
# if-statement or a menu the game is running tests a marked name, the skip
# stops and a banner says what was checked, in which scene, and whether it
# passed - so the player knows whether the gated scene is about to play.
#
# The test is read from the condition itself - the same names the script
# index records - when the game executes the if or the menu, so it covers
# every way in: jumps, calls, replays. Checks made inside the game's own
# python functions are not seen, as everywhere else in URM+.
#
# The marks are kept in URM+'s own per-game settings.

init 999 python:

    _urm_setting_add("urmcAlerts", None)

    class _URMALState(python_object):
        def __init__(self):
            self.names = python_dict()   # id(node) -> [(arm, condition, option, marked names)]
            self.menu = None             # pending native choice display

    def _urmal_state():
        return _urm_kept("alerts", _URMALState)

    def urmal_marked():
        return _urm_setting("urmcAlerts") or ()

    def urmal_is(name):
        return name in urmal_marked()

    def urmal_toggle(name):
        marks = python_list(urmal_marked())
        if name in marks:
            marks.remove(name)
            words = "MRM: no longer alerting for %s"
            receipt = "MRM: Alert removed"
        else:
            marks.append(name)
            words = "MRM: you will be alerted when the game checks %s"
            receipt = "MRM: Alert set"
        try:
            _urm_setting_set("urmcAlerts", marks)
        except Exception as error:
            renpy.notify("MRM: could not save the alert (%s)" % (error,))
            return
        # The game's own notification screen may interpolate plain text.
        # The MRM alert banner is where we can show the tag literally.
        renpy.notify(receipt if _urm_var_tag(name) is not None else words % name)
        renpy.restart_interaction()

    def _urmal_tests(index, node):
        """Every condition of an if or a menu, with the marked names it tests."""

        ast = renpy.ast
        out = python_list()
        marks = urmal_marked()
        # The tests are the story graph's list (rework move 8); a menu
        # line with nothing under it is a caption, not an option.
        is_if = isinstance(node, ast.If)
        items = None if is_if else node.items
        for arm, cond, option in _urmsg_conds(node):
            if not is_if and items[arm][2] is None:
                continue
            if not cond or cond.strip() == "True":
                continue
            hit = sorted(n for n in _urmp_names_of(index, cond) if n in marks)
            if hit:
                out.append((arm, cond, option, hit))
        return out

    def _urmal_watched(node):
        marks = urmal_marked()
        if not marks:
            return
        index = _urmi_index()
        if index is None or index.state != "ready":
            return
        st = _urmal_state()
        key = (id(node), tuple(marks))
        tests = st.names.get(key)
        if tests is None:
            if len(st.names) > 5000:
                st.names.clear()
            tests = _urmal_tests(index, node)
            st.names[key] = tests
        return (index, tests) if tests else None

    def _urmal_stop_skip():
        stopped = bool(config.skipping or _urm_skip_held())
        config.skipping = None
        _urm_skip_forget()
        return stopped

    def _urmal_if_arm(node, target):
        if target is node.next:
            return len(node.entries)
        for arm, (_cond, block) in enumerate(node.entries):
            if block and block[0] is target:
                return arm
        return None

    def _urmal_report(node, watched, stopped, selected=None, offered=None, forced=False):
        index, tests = watched
        cue = urmk_scene_cue(_urmp_scene(index, node, node.filename, node.linenumber))
        rows = python_list()
        named = python_list()
        is_menu = isinstance(node, renpy.ast.Menu)
        for arm, cond, option, hit in tests:
            for name in hit:
                if name not in named:
                    named.append(name)
            if is_menu:
                what = u'The choice "%s" needs it' % _urmp_plain(option, 60, escape_tags=False)
                if offered is None or (arm in offered and offered[arm] is None):
                    verdict, tone = u"can't tell", "plain"
                elif arm not in offered:
                    verdict, tone = u"hidden", "loss"
                elif not offered[arm]:
                    verdict, tone = u"unavailable", "loss"
                else:
                    verdict, tone = u"shown", "gain"
            else:
                what = _urmw_corner_parts(cond, hide_locations=True)
                if selected is None:
                    verdict, tone = u"can't tell", "plain"
                elif arm == selected:
                    verdict = (u"chosen: what it gates plays now" if forced
                               else u"passes: what it gates plays now")
                    tone = "gain"
                elif forced:
                    verdict, tone = u"another branch was chosen", "warn"
                elif arm > selected:
                    verdict, tone = u"an earlier branch plays instead", "warn"
                else:
                    verdict, tone = u"doesn't pass", "loss"
                # Only direct store values may supply a number chip. A
                # compound path may call a game's property getter again.
                if not forced and tone in ("gain", "loss"):
                    verdict = urm_goal_words(cond, direct=True) or verdict
            rows.append((what, verdict, tone))

        groups, was_stopped = _urmal_banner()
        # Screen arguments may be saved. Keep canonical names, captured
        # wording parts and verdicts as plain values, never ASTs or actions.
        group = ("names", cue, tuple(rows), tuple(named))
        if group not in groups:
            groups += (group,)
        renpy.show_screen("urmal_alert", (groups, was_stopped or stopped), _layer=_urmi_layer)

    def _urmal_banner():
        screen = renpy.get_screen("urmal_alert", layer=_urmi_layer)
        if screen is not None:
            args = screen.scope.get("_args")
            return args[0] if args else screen.scope.get("report") or ((), False)
        return (), False

    def _urmal_wrap(previous):
        def execute(self, *args, **kwargs):
            try:
                watched = _urmal_watched(self)
                menu = isinstance(self, renpy.ast.Menu)
                forced = watched and not menu and _urm_builtins.any(
                    node is self for node, _arm in _urm_take_state().pending)
            except Exception:
                watched = None
            if not watched:
                return previous(self, *args, **kwargs)
            if menu:
                return _urmal_menu(self, watched, previous, args, kwargs)
            context = renpy.game.context()
            answer = previous(self, *args, **kwargs)
            try:
                arm = _urmal_if_arm(self, context.next_node)
                _urmal_report(self, watched, _urmal_stop_skip(), selected=arm, forced=forced)
            except Exception as error:
                print("MRM: the alert could not show (%s)" % (error,))
            return answer
        execute._urmal = True
        # Keep the force-a-path patch's marker visible through this wrapper.
        execute._urmf = getattr(previous, "_urmf", False)
        return execute

    def _urmal_menu(node, watched, previous, args, kwargs):
        # Read choices after presentation. Game-store menu functions can
        # filter rows further and saves can hold references to those functions.
        st = _urmal_state()
        outer = st.menu
        pending = _URMALMenu(renpy.game.context(), node, watched, _urmal_stop_skip())
        st.menu = pending
        try:
            answer = previous(node, *args, **kwargs)
            if st.menu is pending:
                native_empty = pending.native and pending.context.next_node is node.next
                _urmal_publish_menu(pending, {} if native_empty else None)
            return answer
        finally:
            st.menu = outer

    def _urmal_menu_displayables(context):
        for layer in context.scene_lists.layers.values():
            for entry in layer:
                yield entry.displayable

    class _URMALMenu(python_object):
        def __init__(self, context, node, watched, stopped):
            self.context = context
            self.location = context.current
            self.node = node
            self.watched = watched
            self.stopped = stopped
            self.before = python_set(id(d) for d in _urmal_menu_displayables(context))
            menu = renpy.store.menu
            self.native = (_urmal_native_menu is not None and _urmal_native_nvl is not None
                           and renpy.exports.menu is _urmal_native_menu
                           and renpy.store.nvl_menu is _urmal_native_nvl
                           and (menu is renpy.display_menu or menu is _urmal_native_nvl))

    def _urmal_publish_menu(pending, offered):
        try:
            _urmal_report(pending.node, pending.watched, pending.stopped, offered=offered)
        except Exception as error:
            print("MRM: the alert could not show (%s)" % (error,))

    def _urmal_menu_offered(pending):
        # A choice screen can change its options after receiving them.
        # The engine's classic buttons are already built by this point.
        screen_type = renpy.display.screen.ScreenDisplayable
        layout = renpy.display.layout
        button = renpy.display.behavior.Button
        offered = python_dict()
        todo = python_list(d for d in _urmal_menu_displayables(pending.context)
                           if id(d) not in pending.before)
        while todo:
            d = todo.pop()
            if type(d) is screen_type:
                return None
            elif type(d) is button:
                action = d.action
                if (type(action) is not renpy.ui.ChoiceReturn or type(action.value) is not int
                        or action.location is not pending.location):
                    continue
                # A disabled choice may hold a game object with its own truth test.
                sensitive = action.sensitive
                if type(sensitive) is not bool:
                    sensitive = True if pending.native and not config.menu_include_disabled else None
                offered[action.value] = sensitive
            elif type(d) in (layout.MultiBox, layout.Window):
                todo.extend(d.children)
        return offered or None

    def _urmal_menu_interact():
        st = _urmal_state()
        pending = st.menu
        if pending is None or pending.context is not renpy.game.context():
            return
        st.menu = None
        _urmal_publish_menu(pending, _urmal_menu_offered(pending))

    for _urmal_cls in (renpy.ast.If, renpy.ast.Menu):
        try:
            _urmal_prev = _urmal_cls.execute
            _urmal_prev = getattr(_urmal_prev, "__func__", _urmal_prev)
            if not getattr(_urmal_prev, "_urmal", False):
                _urmal_cls.execute = _urmal_wrap(_urmal_prev)
        except Exception as error:
            print("MRM: alerts not watching %s (%s)" % (_urmal_cls.__name__, error))

    _urmal_native_menu = getattr(getattr(renpy, "exports", None), "menu", None)
    if getattr(_urmal_native_menu, "__module__", None) not in ("renpy.exports", "renpy.exports.menuexports"):
        _urmal_native_menu = None
    _urmal_native_nvl = getattr(renpy.store, "nvl_menu", None)
    _urmal_nvl_code = getattr(_urmal_native_nvl, "__code__", None)
    if (_urmal_nvl_code is None
            or not _urmal_nvl_code.co_filename.replace("\\", "/").endswith("renpy/common/00nvl_mode.rpy")):
        _urmal_native_nvl = None
    if _urmal_native_menu is not None:
        config.interact_callbacks.append(_urmal_menu_interact)

    # The banner is shown on the URM+ layer, so a plain Hide('urmal_alert')
    # looks on the default "screens" layer, finds nothing, and the OK button,
    # "Stop alerting" and the timer all did nothing (2026-11-17). Hide it on
    # whichever layer it is on.
    def urmal_close():
        for layer in python_list(config.layers) + python_list(getattr(config, "top_layers", ())):
            try:
                if renpy.get_screen("urmal_alert", layer=layer) is not None:
                    renpy.hide_screen("urmal_alert", layer=layer)
            except Exception:
                continue

    def urmal_stop(name):
        urmal_toggle(name)
        urmal_close()

    config.after_load_callbacks.append(urmal_close)

    def _urmal_head(cue, names):
        words = u", ".join(urmal_name_words(name, escape_tags=False) for name in names)
        return u"%s checked near %s" % (words, cue) if cue else u"The game checked %s" % words

    def _urmal_display_group(group, tags):
        if len(group) == 3:
            head, rows, names = group
            # Older rows have no operand identities, including for values
            # that were never marked. A tag may apply anywhere in the text.
            if tags:
                rows = tuple((u"Game check", verdict, tone) for _words, verdict, tone in rows)
                if _urm_builtins.any(name in tags for name in names):
                    head = _urmal_head(None, names)
            return head, rows, names
        _format, cue, rows, names = group
        shown = tuple((what if isinstance(what, _urmsg_texts) else _urmw_corner_words(what, tags=tags), verdict, tone)
                      for what, verdict, tone in rows)
        return _urmal_head(cue, names), shown, names

    def urmal_view(report=None, include_groups=False):
        """What the banner shows: (headline, rows, whether a skip stopped,
        the names it is about)."""

        groups, stopped = _urmal_banner() if report is None else report
        tags = _urm_var_tags()
        groups = tuple(_urmal_display_group(group, tags) for group in groups)
        names = python_list()
        rows = python_list()
        for _head, group_rows, group_names in groups:
            rows.extend(group_rows)
            for name in group_names:
                if name not in names:
                    names.append(name)
        head = groups[0][0] if len(groups) == 1 else u"The game checked marked values" if groups else u""
        view = (head, rows, stopped, names)
        return view + (groups,) if include_groups else view

    def urmal_name_words(name, escape_tags=True):
        """Say a marked name as it appears to the player."""
        tag = _urm_var_tag(name)
        if tag is not None:
            return tag.replace(u"{", u"{{") if escape_tags else tag
        if '"' in name or "'" in name:
            try:
                if _urmw_has_location(_urmsg_parse(name, "eval").body):
                    return u"a marked value"
            except (SyntaxError, ValueError, TypeError):
                pass
            flag = _urmw_flag_parts(name)
            if flag is not None:
                name = flag[0]
        return _urmp_plain(_urmm_pretty(name), 60, escape_tags=escape_tags)

    # ---- the URM+ menu (the registry, 01_urm_door): only while something
    # is marked, since there is nothing to stop otherwise

    def _urmal_count():
        return u"%d on" % len(urmal_marked())

    def _urmal_items():
        """Each marked name in words, with a Stop that unmarks it."""
        return [(_urmp_plain(name, 60), u"Stop", (lambda n=name: urmal_toggle(n)))
                for name in urmal_marked()]

    # The menu folds the marked names out under it (the user's pick a,
    # 2026-11-22).
    _urm_entry_add("alerts", "Alerts", u"\ue7f4", None, count=_urmal_count,
                   shown=lambda: bool(urmal_marked()), items=_urmal_items, group=1, order=30)
