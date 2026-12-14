# Variable sheet History: primitive values observed at native write boundaries.
init 999 python:

    from collections import OrderedDict as _urmp_history_ordered
    from types import GetSetDescriptorType as _urmp_history_dict_descriptor

    _URMP_HISTORY_MISSING = python_object()
    _URMP_HISTORY_TYPES = _URM_HELD_KINDS + (type(None),)
    _URMP_HISTORY_INT = (type(0), type(1 << 70))
    _URMP_HISTORY_PATHS = 128
    _URMP_HISTORY_ROWS = 12
    _URMP_HISTORY_RECENT = 12
    _URMP_HISTORY_SOURCE = 4096
    _URMP_HISTORY_ACTIVE = python_list()

    def _urmp_history_type(value, types):
        return _urm_builtins.any(type(value) is kind for kind in types)

    def _urmp_history_key(key):
        return (_urmp_history_type(key, _URMP_HISTORY_INT)
                or (_urmp_history_type(key, _urmi_text) and len(key) <= 64))

    def _urmp_history_path(node, namespace="store"):
        """Canonical store name and literal steps through ordinary data."""

        ast = _urmi_ast
        steps = python_list()
        while node is not None and len(steps) < 6:
            if isinstance(node, ast.Name):
                if node.id.startswith("_") or node.id in ("persistent", "renpy"):
                    return None
                steps.reverse()
                if node.id == "store":
                    return ("store", tuple(steps)) if steps and steps[0][0] == "a" else None
                parent = tuple(("a", part) for part in namespace.split(".")[1:])
                return "store", parent + (("a", node.id),) + tuple(steps)
            if isinstance(node, ast.Attribute):
                if node.attr.startswith("_"):
                    return None
                steps.append(("a", node.attr))
            elif isinstance(node, ast.Subscript):
                subscript = node.slice
                if type(subscript).__name__ == "Index":
                    subscript = subscript.value
                known, key = _urmsg_literal(subscript)
                if not known or not _urmp_history_key(key):
                    return None
                steps.append(("i", key))
            else:
                return None
            node = node.value
        return None

    def _urmp_history_from_name(name):
        return _urmp_history_path(_urmp_parse(name))

    def _urmp_history_primitive(value):
        if not _urmp_history_type(value, _URMP_HISTORY_TYPES):
            return _URMP_HISTORY_MISSING
        if type(value) is float and (value != value or abs(value) == float("inf")):
            return _URMP_HISTORY_MISSING
        if _urmp_history_type(value, _urmi_text) and len(value) > 120:
            return _URMP_HISTORY_MISSING
        return value

    def _urmp_history_dict_at(value, key):
        # A normal dictionary may contain objects with a custom equality
        # method. Comparing only literal keys avoids calling them.
        if len(value) > 48:
            return _URMP_HISTORY_MISSING
        native = _urm_test_builtins.dict
        items = getattr(native, "iteritems", native.items)
        for member, entry in items(value):
            if _urmp_history_key(member) and member == key:
                return entry
        return _URMP_HISTORY_MISSING

    def _urmp_history_plain_attribute(value, key):
        # Read a real stored field only. Even an otherwise plain object can
        # supply a property, slot or custom lookup for this exact name.
        kind = type(value)
        if type(kind) is not type:
            return _URMP_HISTORY_MISSING
        descriptor = None
        for base in kind.__mro__:
            data = base.__dict__
            if ("__getattr__" in data or key in data
                    or (base is not _urm_test_builtins.object and "__getattribute__" in data)):
                return _URMP_HISTORY_MISSING
            if descriptor is None and "__dict__" in data:
                descriptor = data["__dict__"]
                if type(descriptor) is not _urmp_history_dict_descriptor:
                    return _URMP_HISTORY_MISSING
        if descriptor is None:
            return _URMP_HISTORY_MISSING
        fields = descriptor.__get__(value, kind)
        if type(fields) is not _urm_test_builtins.dict and type(fields) is not renpy.python.RevertableDict:
            return _URMP_HISTORY_MISSING
        return _urmp_history_dict_at(fields, key)

    def _urmp_history_read(path):
        namespace, steps = path
        dictionaries = renpy.python.store_dicts
        values = dictionaries.get(namespace)
        if values is None:
            return _URMP_HISTORY_MISSING
        value = values.get(steps[0][1], _URMP_HISTORY_MISSING)
        for how, key in steps[1:]:
            kind = type(value)
            if how == "a" and kind is renpy.python.StoreModule:
                data = python_object.__getattribute__(value, "__dict__")
                value = data.get(key, _URMP_HISTORY_MISSING)
            elif how == "a":
                value = _urmp_history_plain_attribute(value, key)
            elif kind is _urm_test_builtins.dict or kind is renpy.python.RevertableDict:
                value = _urmp_history_dict_at(value, key)
            elif (_urmp_history_type(key, _URMP_HISTORY_INT)
                  and (kind is _urm_test_builtins.list or kind is renpy.python.RevertableList or kind is tuple)):
                value = value[key] if -len(value) <= key < len(value) else _URMP_HISTORY_MISSING
            else:
                return _URMP_HISTORY_MISSING
        return _urmp_history_primitive(value)

    def _urmp_history_eligible():
        # Ren'Py can replay the Python leading to a restored interaction.
        # Observe that execution when the log already owns a history.
        # An older save cannot supply observations for its recovery prefix.
        return (len(renpy.game.contexts) == 1 and not store._in_replay
                and renpy.game.context().rollback and not renpy.game.context().init_phase
                and (not renpy.game.after_rollback
                     or getattr(renpy.game.log, "_urmp_history_paths", ())))

    def _urmp_history_plan(node):
        cache = _urm_kept("history_plans", _urmp_history_ordered)
        if node.name in cache:
            return cache[node.name]
        source = getattr(node.code, "source", None)
        if not source or len(source) > _URMP_HISTORY_SOURCE:
            return (), True
        targets = python_list()
        opaque = False
        tree = _urmsg_tree(source)
        if not tree:
            return (), True
        for item in _urmsg_inside(tree.body):
            if isinstance(item, (_urmi_ast.Call, _urmi_ast.Subscript, _urmi_ast.Attribute)):
                opaque = True
            step = getattr(item, "ctx", None)
            if not isinstance(step, (_urmi_ast.Store, _urmi_ast.Del)):
                continue
            path = _urmp_history_path(item, node.store)
            if path is not None and path not in targets:
                targets.append(path)
                if len(targets) == _URMP_HISTORY_RECENT:
                    break
        plan = (tuple(targets), opaque)
        if len(cache) >= 3200:
            cache.popitem(last=False)
        cache[node.name] = plan
        return plan

    def _urmp_history_watch(path):
        if path is None:
            return
        ui = _urmp_bucket("history watches")
        recent = ui.get("recent", ())
        if not recent or recent[-1] != path:
            ui["recent"] = (tuple(other for other in recent if other != path)
                            + (path,))[-_URMP_HISTORY_RECENT:]

    def urmi_history_open(name, opened=True):
        if opened:
            urmi_history_watch(name)
        urmi_ui_set(("history", name), opened)

    def urmi_history_watch(name):
        _urmp_history_watch(_urmp_history_from_name(name))

    def _urmp_history_moment():
        # Ren'Py's own dialogue log supplies the most recent recorded line.
        # Dynamic interpolation and tags which can hide text are left out.
        entries = store.__dict__.get("_history_list")
        kind = type(entries)
        if (kind is renpy.python.RevertableList or kind is _urm_builtins.list) and entries and type(entries[-1]) is renpy.character.HistoryEntry:
            line = getattr(entries[-1], "what", None)
            if _urmp_history_type(line, _urmi_text) and "[" not in line and "{" not in line:
                words = _urmp_plain(line, 72, escape_tags=False)
                if words:
                    return u'After “%s”' % words
        seconds = int(renpy.get_game_runtime())
        return u"Play time %d:%02d" % divmod(seconds, 60)

    def _urmp_history_commit(changes, cause=None):
        if not changes:
            return
        moment = _urmp_history_moment()
        journal = getattr(store, "_urmp_history_journal", None)
        if journal is None:
            journal = renpy.python.RevertableDict()
            store._urmp_history_journal = journal
        serial = getattr(store, "_urmp_history_serial", 0)
        for path, before, after in changes:
            previous = journal.get(path)
            if previous is None:
                if len(journal) >= _URMP_HISTORY_PATHS:
                    del journal[min(journal, key=lambda key: journal[key][-1][0])]
                previous = ()
            serial += 1
            journal[path] = (previous + ((serial, before, after, moment, cause),))[-_URMP_HISTORY_ROWS:]
            _urmp_history_watch(path)
        store._urmp_history_serial = serial
        renpy.game.log._urmp_history_paths = _urmp_bucket("history watches").get("recent", ())

    def _urmp_history_loaded():
        # The supplied paths let the replayed Python observe an opaque
        # write even on a fresh launch. Actual values are read as it runs.
        paths = getattr(renpy.game.log, "_urmp_history_paths", ())
        _urmp_bucket("history watches")["recent"] = paths

    def _urmp_history_after(before):
        changes = python_list()
        for path, old in before:
            new = _urmp_history_read(path)
            if new is _URMP_HISTORY_MISSING:
                continue
            if _urmp_history_different(old, new):
                changes.append((path, old, new))
        return changes

    def _urmp_history_different(old, new):
        return type(old) is not type(new) or old != new

    def _urmp_history_observed(changes, cause=None):
        # A Python statement can pause for an interaction. An edit there
        # supplies a new observation inside the statement's own interval.
        if _URMP_HISTORY_ACTIVE:
            preceding = python_list()
            for path, old, new in changes:
                first = _URMP_HISTORY_MISSING
                for sample in _URMP_HISTORY_ACTIVE:
                    if path in sample:
                        if first is _URMP_HISTORY_MISSING:
                            first = sample[path]
                        sample[path] = new
                if first is not _URMP_HISTORY_MISSING and _urmp_history_different(first, old):
                    preceding.append((path, first, old))
            _urmp_history_commit(preceding)
        _urmp_history_commit(changes, cause)

    _urmp_history_native_python = renpy.ast.Python.execute

    def _urmp_history_python(node, *args, **kwargs):
        if not _urmp_history_eligible() or _urmsg_engine_file(node.filename):
            return _urmp_history_native_python(node, *args, **kwargs)
        targets, opaque = _urmp_history_plan(node)
        if node.hide:
            targets, opaque = (), True
        recent = _urmp_bucket("history watches").get("recent", ())
        paths = targets + tuple(path for path in recent if path not in targets
                                and (opaque or _urm_builtins.any(
                                    path[0] == root[0] and path[1][:len(root[1])] == root[1]
                                    for root in targets)))
        before = python_dict()
        for path in paths:
            old = _urmp_history_read(path)
            if old is not _URMP_HISTORY_MISSING:
                before[path] = old
        _URMP_HISTORY_ACTIVE.append(before)
        try:
            result = _urmp_history_native_python(node, *args, **kwargs)
        finally:
            _URMP_HISTORY_ACTIVE.pop()
        if _urmp_history_eligible():
            for path in targets:
                _urmp_history_watch(path)
            _urmp_history_observed(_urmp_history_after(before.items()))
        return result

    renpy.ast.Python.execute = _urmp_history_python
    config.after_load_callbacks.append(_urmp_history_loaded)

    def _urmp_history_edit_before(name):
        if not _urmp_history_eligible():
            return None
        edited = _urmp_history_from_name(name)
        before = python_dict()
        if edited is not None:
            before[edited] = _urmp_history_read(edited)
        for pending in _URMP_HISTORY_ACTIVE:
            for path in pending:
                if path not in before:
                    before[path] = _urmp_history_read(path)
        return edited, before

    def _urmp_history_edited(observation):
        if observation is None or not _urmp_history_eligible():
            return
        edited, before = observation
        direct = python_list()
        for path, old in before.items():
            new = _urmp_history_read(path)
            readable = old is not _URMP_HISTORY_MISSING and new is not _URMP_HISTORY_MISSING
            if readable and not _urmp_history_different(old, new):
                continue
            if path == edited and readable:
                direct.append((path, old, new))
                continue
            # Another name may reach the same field. If it changed during
            # Set, the older sample no longer brackets a game-only interval.
            for pending in _URMP_HISTORY_ACTIVE:
                if path in pending:
                    if new is _URMP_HISTORY_MISSING:
                        del pending[path]
                    else:
                        pending[path] = new
        _urmp_history_observed(direct, u"Edited in Variable sheet")

    def urmi_history_rows(name):
        if store._in_replay:
            return ()
        journal = getattr(store, "_urmp_history_journal", None)
        return journal.get(_urmp_history_from_name(name), ()) if journal else ()

    def urmi_history_value(value):
        if _urmp_history_type(value, _urmi_text):
            try:
                return (u"“%s”" % value).replace(u"{", u"{{")
            except UnicodeError:
                return (u"“%s”" % value.decode("utf-8", "replace")).replace(u"{", u"{{")
        if value is None:
            return u"None"
        if type(value) is float:
            return u"%s" % (value,)
        return urmi_value_words(value)

    def urmi_history_tone(before, after):
        numbers = _URMP_HISTORY_INT + (float,)
        if _urmp_history_type(before, numbers) and _urmp_history_type(after, numbers):
            return "gain" if after > before else ("loss" if after < before else "ink")
        return "ink"
