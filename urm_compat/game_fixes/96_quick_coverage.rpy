# Dialogue coverage uses the original compiled translation blocks, the same
# identities Ren'Py keeps in the game's persistent data. The engine's
# "newly seen" count only counts first-ever reads; our launch count also
# credits previously read blocks once.
init 999 python:

    import math as _urmqc_math
    import sys as _urmqc_sys

    _URMQC_JOB = "dialogue coverage"
    _URMQC_TOTAL_SETTING = "urmcQuickCoverage"
    _URMQC_SESSION_SETTING = "urmcQuickCoverageSession"
    _URMQC_SUPPLEMENT = "_mrm_dialogue_seen"
    _urm_setting_add(_URMQC_TOTAL_SETTING, False)
    _urm_setting_add(_URMQC_SESSION_SETTING, False)

    class _URMQCoverage(python_object):
        def __init__(self):
            self.session = python_set()
            self.during_scan = None
            self.total = None
            self.lifetime = None

    def _urmqc_state():
        return _urm_kept(_URMQC_JOB, _URMQCoverage)

    def _urmqc_originals():
        translator = getattr(renpy.game.script, "translator", None)
        return getattr(translator, "default_translates", None)

    def _urmqc_dialogue(node):
        # The translator also collects custom translatable statements. A
        # genuine dialogue block contains a compiler-produced Say. Menu
        # captions and calls to renpy.say() have no Say in this table.
        filename = node.filename.replace("\\", "/")
        if (filename.startswith(("renpy/", "common/", "urmplus/", "game/urmplus/"))
                or filename in ("_urmfix_hyperlink.rpy", "_urmfix_screens.rpy")):
            return False
        return isinstance(node, renpy.ast.Say) or _urm_builtins.any(
            isinstance(part, renpy.ast.Say) for part in getattr(node, "block", ()))

    _urmqc_seen_translation = getattr(renpy.exports, "seen_translation", None)

    def _urmqc_seen(identifier):
        if _urmqc_seen_translation is not None:
            return _urmqc_seen_translation(identifier)
        return identifier in renpy.game.persistent._seen_translates

    def _urmqc_supplement():
        return getattr(renpy.game.persistent, _URMQC_SUPPLEMENT, None) or ()

    def _urmqc_seen_original(identifier, original, supplement):
        alternate = getattr(original, "alternate", None)
        return (identifier in supplement or _urmqc_seen(identifier)
                or (alternate is not None and _urmqc_seen(alternate)))

    def _urmqc_candidate(identifier):
        """Eligible identity and its previous seen state, once per launch."""
        st = _urmqc_state()
        if identifier is None or identifier in st.session:
            return None
        originals = _urmqc_originals()
        original = originals.get(identifier) if originals is not None else None
        if original is None or not _urmqc_dialogue(original):
            return None
        return identifier, _urmqc_seen_original(identifier, original, _urmqc_supplement())

    def _urmqc_record(candidate):
        if candidate is None:
            return
        identifier, was_seen = candidate
        st = _urmqc_state()
        if identifier in st.session:
            return
        st.session.add(identifier)
        if not was_seen:
            if st.during_scan is not None:
                st.during_scan.add(identifier)
            elif st.lifetime is not None:
                st.lifetime += 1

    def _urmqc_merge_supplement(old, new, current):
        return python_set(old or ()).union(new or ())

    def _urmqc_split_translation(node):
        """The original credited by a spoken line in a split translation."""
        game = renpy.game
        ctx = game.context()
        identifier = ctx.translate_identifier
        if not (ctx.translated and identifier is not None):
            return None
        translator = game.script.translator
        original = translator.default_translates.get(identifier)
        if not isinstance(original, renpy.ast.TranslateSay):
            return None
        group = translator.language_translates.get((identifier, game.preferences.language))
        if not isinstance(group, renpy.ast.Translate):
            return None
        candidate = _urmqc_candidate(identifier)
        if candidate is None:
            return None
        # Walk the engine's structural children, never the execution links
        # that leave the translation. Only match the Say that actually ran.
        unmatched = python_set((node,))
        group.get_children(unmatched.discard)
        return candidate if not unmatched else None

    def _urmqc_record_supplement(candidate):
        if candidate is not None:
            identifier, was_seen = candidate
            if not was_seen:
                ids = getattr(renpy.game.persistent, _URMQC_SUPPLEMENT, None)
                if ids is None:
                    ids = python_set()
                    setattr(renpy.game.persistent, _URMQC_SUPPLEMENT, ids)
                ids.add(identifier)
            _urmqc_record(candidate)

    def _urmqc_hook():
        ast = renpy.ast
        # Older engines credit a block when entering its base Translate or
        # TranslateSay. Ren'Py 8.5 credits it in TranslateSay's finally or
        # EndTranslate instead. Localized wrappers forward to the same base
        # ID, even if Ren'Py matched a translation by its alternate ID.
        if _urmqc_seen_translation is None:
            def observe_entry(execute):
                def run(node):
                    if node.language is None:
                        _urmqc_record(_urmqc_candidate(node.identifier))
                    return execute(node)
                return run

            ast.Translate.execute = observe_entry(ast.Translate.execute)
            if hasattr(ast, "TranslateSay"):
                ast.TranslateSay.execute = observe_entry(ast.TranslateSay.execute)
            return

        translate_say = ast.TranslateSay.execute
        end_translate = ast.EndTranslate.execute
        plain_say = ast.Say.execute

        def say(node):
            ctx = renpy.game.context()
            identifier = (ctx.translate_identifier or node.identifier) if node.language is not None else node.identifier
            candidate = _urmqc_candidate(identifier)
            try:
                return translate_say(node)
            finally:
                # A base node which delegated to another node leaves the
                # context's ID in place. The executing translation closes it.
                if ctx.translate_identifier is None:
                    _urmqc_record(candidate)

        def end(node):
            candidate = _urmqc_candidate(renpy.game.context().translate_identifier)
            result = end_translate(node)
            _urmqc_record(candidate)
            return result

        def say_in_split(node):
            # A compact original can route into a translated block with two
            # or more statements. That block rejoins past the native closing
            # mark. Only a compiled Say in the group earns our fallback.
            # Replay keeps the native rules, including this engine's omission.
            if type(node) is not ast.Say or renpy.store._in_replay:
                return plain_say(node)
            candidate = _urmqc_split_translation(node)
            result = plain_say(node)
            _urmqc_record_supplement(candidate)
            return result

        ast.TranslateSay.execute = say
        ast.EndTranslate.execute = end
        ast.Say.execute = say_in_split
        renpy.register_persistent(_URMQC_SUPPLEMENT, _urmqc_merge_supplement)

    def _urmqc_scan():
        # Walk the engine's dictionary without materializing a second corpus.
        # First reads that land between slices are credited once by the hooks,
        # whether this scan has reached that identity yet or not.
        originals = _urmqc_originals()
        if originals is None:
            yield _URMWorkDone()
            return
        st = _urmqc_state()
        during = st.during_scan
        supplement = _urmqc_supplement()
        if _urmqc_sys.version_info[0] == 2:
            entries = originals.iteritems()
        else:
            entries = originals.items()
        total = lifetime = 0
        for index, (identifier, original) in enumerate(entries):
            if _urmqc_dialogue(original):
                total += 1
                if identifier not in during and _urmqc_seen_original(identifier, original, supplement):
                    lifetime += 1
            if index % 128 == 127:
                yield None
        yield _URMWorkDone((total, lifetime + len(during)))

    def _urmqc_scanned(result):
        st = _urmqc_state()
        st.during_scan = None
        if result is not None:
            st.total, st.lifetime = result
        if urmq_coverage_on():
            renpy.restart_interaction()

    def _urmqc_start():
        if urmq_coverage_on() and _urm_work_state(_URMQC_JOB) is None:
            _urmqc_state().during_scan = python_set()
            _urm_work_slices(_URMQC_JOB, _urmqc_scan, _urmqc_scanned)

    def urmq_coverage_on():
        return urmq_on() and _urm_setting(_URMQC_TOTAL_SETTING)

    def urmq_coverage():
        st = _urmqc_state()
        session = len(st.session) if _urm_setting(_URMQC_SESSION_SETTING) else None
        return st.lifetime, st.total, session

    def urmq_coverage_busy():
        return _urm_work_state(_URMQC_JOB) in ("waiting", "running")

    def urmq_coverage_words(lifetime, total, session):
        if total is None:
            return (("Counting lines" if urmq_coverage_busy() else "Total unavailable"), None, None, None)
        percent = None
        if total:
            tenths = (lifetime * 1000 + total // 2) // total
            if lifetime < total:
                tenths = min(tenths, 999)
            percent = "%d.%d%%" % (tenths // 10, tenths % 10)
        upper = format(lifetime, ",d") + " lines"
        lower = format(total, ",d") + " lines"
        detail = format(session, ",d") + " this session" if session is not None else None
        return upper, lower, percent, detail

    def urmq_coverage_layout(words):
        upper, lower, percent, detail = words
        size = urmk_px(12 * urmk_look.text)
        big = urmk_px(16 * urmk_look.text)
        gap = urmk_px(12 * urmk_look.text)
        pad = urmk_px(12 * urmk_look.text)
        fraction = int(_urmqc_math.ceil(max(urmk_text_width(upper, "urmk_s", size),
                                          urmk_text_width(lower, "urmk_s", size) if lower else 0)))
        aside = int(_urmqc_math.ceil(max(urmk_text_width(percent, "urmk_s_medium", big) if percent else 0,
                                       urmk_text_width(detail, "urmk_s", size) if detail else 0)))
        width = 2 * pad + fraction + (gap + aside if aside else 0)
        return width, fraction, pad, gap, size, big

    _urmqc_hook()
    config.interact_callbacks.append(_urmqc_start)
    _urm_setting_watch("urmcQuick", _urmqc_start)
    _urm_setting_watch(_URMQC_TOTAL_SETTING, _urmqc_start)
    _urm_row_add("quick_coverage", "quick", "Dialogue coverage",
                 "Show lines seen across all playthroughs and the game-wide total.",
                 (("Shown", True), ("Hidden", False)), setting=_URMQC_TOTAL_SETTING, order=12)
    _urm_row_add("quick_coverage_session", "quick", "Show session count",
                 "Count each line once since launch, even if seen in an earlier session.",
                 (("On", True), ("Off", False)), setting=_URMQC_SESSION_SETTING, order=13,
                 parent=_URMQC_TOTAL_SETTING, unavailable="Available when dialogue coverage is shown.")
