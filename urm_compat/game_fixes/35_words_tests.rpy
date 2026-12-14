    # ------------------------------------------------------------------
    # Words and tones, part 2: names, values and a test said in words;
    # the map's colours. Moved unchanged from the map (30-34) so the chip
    # needs no map piece (CODE_MAP.md, layers).
    # ------------------------------------------------------------------

    _URMM_TAG = _urmm_re.compile(r"\{[^{}]*\}")
    _URMM_CAMEL_A = _urmm_re.compile(r"([a-z0-9])([A-Z])")
    _URMM_CAMEL_B = _urmm_re.compile(r"([A-Z]+)([A-Z][a-z])")

    def _urmm_pretty(name):
        """Raw variable name with only store./persistent. stripped (DECISIONS
        2026-11-26, 2a: one name everywhere, matching Search and variable sheet)."""

        if name.startswith("persistent."):
            name = name[len("persistent."):]
        if name.startswith("store."):
            name = name[len("store."):]
        return u"%s" % (name,)

    _URMM_STEP = _urmm_re.compile(r"\.([A-Za-z_]\w*)|\[\s*([^\[\]]+?)\s*\]")

    def _urmm_own_name(obj):
        """An object's own name when it is plain words - not a Character's
        "[mc_name]", not text tags, not something that fails to be read."""

        if obj is None:
            return None
        try:
            own = getattr(obj, "name", None)
        except Exception:
            return None
        if not isinstance(own, (str, u"".__class__)):
            return None
        own = own.strip()
        if not own or u"[" in own or u"{" in own or len(own) > 30:
            return None
        return own

    def _urmm_path_words(path):
        """Raw path with only store./persistent. stripped (2a)."""

        if path.startswith("persistent."):
            path = path[len("persistent."):]
        if path.startswith("store."):
            path = path[len("store."):]
        return _urm_clip(path, 48)

    def _urmm_value(text):
        """A literal as a player would say it: "yes" -> yes, True -> on,
        "" -> empty, for example a name the player has not typed."""

        text = text.strip()
        if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
            return text[1:-1] or "empty"
        if text == "True":
            return "true"
        if text == "False":
            return "false"
        if text == "None":
            return "cleared"
        return text

    # A name, or a value reached through a list or a dict:
    # rivals[0].stats['charm'] (Heavenly Vows) - said by _urmm_path_words.
    _URMM_HUMAN = _urmm_re.compile(
        r"^([A-Za-z_][\w.]*(?:\[[^\[\]=]+\][\w.]*)*)\s*(\+=|-=|\*=|/=|=)\s*(.+)$")
    _URMM_NUMBER = _urmm_re.compile(r"^-?\d+(\.\d+)?$")

    def _urmw_names_label(literal):
        """True for a quoted word written in the script that is the name of
        one of its labels: said as written it would put a
        script name on the screen (Being a DIK keeps its events so)."""

        text = (u"%s" % (literal,)).strip()
        while len(text) >= 2 and text[0] in "uUrRbB" and text[1] in "\"'":
            text = text[1:]
        if len(text) < 3 or text[0] != text[-1] or text[0] not in "\"'":
            return False
        try:
            return _urmsg_lookup(text[1:-1]) is not None
        except Exception:
            return False

    # ---- a change as a chip (words, tone)

    def _urmw_value_chip(who, sep, value, tone, with_value):
        prefix = (u"%s%s" % (who, sep)) if who else u""
        words = prefix + value
        if with_value:
            return (words, tone, (len(prefix), len(words)))
        return (words, tone)

    def _urmw_scalar(text):
        try:
            node = _urmsg_parse(text, "eval").body
        except Exception:
            return False, None
        return _urmw_scalar_node(node)

    def _urmw_scalar_node(node):
        if isinstance(node, _urmsg_ast.UnaryOp) and isinstance(node.op, _urmsg_ast.UAdd):
            ok, value = _urmsg_literal(node.operand)
            return (True, value) if ok and _urm_isnum(value) else (False, None)
        return _urmsg_literal(node)

    _URMW_SCRIPT_FILE = _urmm_re.compile(r"\.rpym?c?\b", _urmm_re.I)

    def _urmw_hidden_source(value):
        """Use one neutral description wherever a chip knows a script location."""
        if isinstance(value, type(b"")):
            value = value.decode("utf-8", "replace")
        if not isinstance(value, _urmsg_texts) or not value:
            return None
        if _urmsg_lookup(value) is not None:
            return u"a scene"
        if _URMW_SCRIPT_FILE.search(value):
            return u"a script file"
        return None

    def _urmw_value_words(value):
        """A scalar in plain words, with its type visible and source locations private."""
        hidden = _urmw_hidden_source(value)
        if hidden:
            return hidden
        if value is None:
            return u"cleared"
        if isinstance(value, bool):
            return u"true" if value else u"false"
        if isinstance(value, type(b"")):
            value = value.decode("utf-8", "replace")
        if isinstance(value, _urmsg_texts):
            return u"\u201c%s\u201d" % value if value else u"empty"
        if type(value) in (type(0), type(1 << 70), type(0.0)):
            return u"%s" % (value,)
        if isinstance(value, (python_list, tuple, python_dict, python_set, frozenset)):
            return u"a collection"
        return u"a value"

    def urm_map_chip(text, with_value=False):
        """
        One change as (words, tone). tone is gain, loss, set or other, and
        decides the chip's colour - so "better or worse" reads without
        reading. In core words (from the map, 2026-11-23): every display
        that says a change draws its chip from here.
        """

        m = _URMM_HUMAN.match(text.strip())
        if not m:
            return (_urm_clip(text.strip(), 40), "other")

        name, op, value = m.group(1), m.group(2), m.group(3).strip()
        who = _urmm_path_words(name) if "[" in name else _urmm_pretty(name)
        number = _URMM_NUMBER.match(value) is not None
        negative = number and value.startswith("-")

        if op == "+=":
            if number:
                return _urmw_value_chip(who, " ", ("" if negative else "+") + value,
                                        "loss" if negative else "gain", with_value)
            return ("%s + %s" % (who, _urm_clip(value, 16)), "other")

        if op == "-=":
            if number:
                return _urmw_value_chip(who, " ", value[1:] if negative else "-" + value,
                                        "gain" if negative else "loss", with_value)
            return ("%s - %s" % (who, _urm_clip(value, 16)), "other")

        if op in ("*=", "/="):
            return _urmw_value_chip(who, " ", ("x" if op == "*=" else "/") + _urm_clip(value, 12),
                                    "other", with_value and number)

        literal, scalar = _urmw_scalar(value) if with_value else (False, None)
        if _urmw_names_label(value) or (literal and _urmw_hidden_source(scalar)):
            # A label's name kept in a value (Being a DIK's events): a
            # script name, never said - the change says only what it sets.
            return (who, "set")
        return _urmw_value_chip(who, ": ", _urm_clip(_urmm_value(value), 20), "set", literal)

    _URMM_SAY_OP = python_dict((
        ("==", "is"), ("!=", "is not"), (">=", "is at least"),
        (">", "is over"), ("<=", "is at most"), ("<", "is under"),
    ))

    def urm_map_colour(key):
        """A colour of the displays not yet drawn with the kit (16_kit,
        URMK_OLD_COLOURS); a key it does not know is the words' colour."""

        return URMK_OLD_COLOURS.get(key) or URMK_OLD_COLOURS["ink"]

    # ---- a chip on the route map and the choice cards: the kit's chip (our
    # palette, 16_kit), one look on every ground, the soft pill of the
    # user's pick 1a (2026-11-21), in our colours now (1a, 2026-11-22; light
    # URM themes are not a target). Those two screens still sit on URM's
    # ground and call these names; `loud` (a chip on the map's light "you
    # are here" box) needs nothing of its own any more: the pill is solid.

    def urm_chip_bg(tone, loud=False, faded=False):
        return urmk_pill(urmk_chip_fill(tone, faded), max(4, urmk_px_cut(URMK_LEGACY_CHIP_RADIUS)))

    def urm_chip_ink(tone, loud=False, faded=False):
        return urmk_chip_ink(tone, faded)

    _URMM_COND = _urmm_re.compile(
        r"^\s*(not\s+)?([A-Za-z_][\w.]*)\s*(?:(==|!=|>=|<=|>|<)\s*(.+?))?\s*$")

    # ---- a test in words: the one place every display takes them from

    def _urmw_match(text, quoted=False):
        """_URMM_COND on one plain test, or None for anything it would
        misread (a call, a second test hiding in the value)."""

        text = text.strip()
        m = _URMM_COND.match(text)
        if not m or (m.group(1) and m.group(3)):
            return None
        if m.group(2) in ("True", "False", "None", "not"):
            return None
        if quoted and m.group(3):
            try:
                node = _urmsg_parse(text, "eval").body
            except Exception:
                return None
            if not isinstance(node, _urmsg_ast.Compare):
                return None
        if "(" in text or " and " in text or " or " in text:
            if not quoted or not m.group(3) or not _urmw_scalar(m.group(4))[0]:
                return None
        return m

    def _urmw_simple(text, was=False):
        """'carol_love >= 3' -> 'Carol love is at least 3'; None if not
        plain, or when the value is a label's name (_urmw_names_label)."""

        m = _urmw_match(text)
        if m is None:
            return None
        who = _urmm_pretty(m.group(2))
        if m.group(3):
            if _urmw_names_label(m.group(4)):
                return None
            said = _URMM_SAY_OP.get(m.group(3))
            if was:
                said = "was" + said[2:]
            return "%s %s %s" % (who, said, _urmm_value(m.group(4)))
        return "%s %s %s" % (who, "was" if was else "is", "false" if m.group(1) else "true")

    _URMW_FLIP = python_dict((
        ("==", "!="), ("!=", "=="), (">=", "<"), ("<", ">="),
        (">", "<="), ("<=", ">"),
    ))

    def _urmw_not(text):
        """The opposite of one plain test, as a test; None if not plain."""

        m = _urmw_match(text)
        if m is None:
            return None
        if m.group(3):
            return "%s %s %s" % (m.group(2), _URMW_FLIP[m.group(3)], m.group(4))
        return m.group(2) if m.group(1) else "not " + m.group(2)

    def _urmw_dice(text):
        return "renpy.random" in text or "random." in text

    # Describe tests of known engine variants without asking the engine which
    # one holds. Current-state evaluation is handled by the normal reader.
    _URMW_DEVICES = python_dict((
        ("pc", "a PC"), ("mobile", "a phone or tablet"), ("android", "Android"),
        ("ios", "iOS"), ("touch", "a touch screen"), ("web", "the web"),
        ("tablet", "a tablet"), ("phone", "a phone"), ("tv", "a TV"),
    ))

    def _urmw_device_node(node, negative=False, depth=0, nested=False):
        if depth > 4:
            return None
        kind = _urmsg_kind_of(node)
        if kind == "UnaryOp" and _urmsg_kind_of(node.op) == "Not":
            return _urmw_device_node(node.operand, not negative, depth + 1, nested)
        if kind == "Compare" and len(node.ops) == 1:
            op = _urmsg_kind_of(node.ops[0])
            if op not in ("Eq", "NotEq"):
                return None
            left = node.left
            right = node.comparators[0]
            literal, value = _urmsg_literal(right)
            if not literal or not isinstance(value, bool):
                literal, value = _urmsg_literal(left)
                left = right
            if literal and isinstance(value, bool):
                opposite = value == (op == "NotEq")
                return _urmw_device_node(left, negative != opposite, depth + 1, nested)
            return None
        if kind == "BoolOp" and len(node.values) <= 16:
            parts = tuple(_urmw_device_node(part, negative, depth + 1, nested=True)
                          for part in node.values)
            if _urm_builtins.any(part is None for part in parts):
                return None
            both = (_urmsg_kind_of(node.op) == "And") != negative
            words = (u" and\u00a0" if both else u" or\u00a0").join(parts)
            return u"(%s)" % words if nested else words
        if kind != "Call" or len(node.args) != 1 or node.keywords:
            return None
        if (getattr(node, "starargs", None) is not None
                or getattr(node, "kwargs", None) is not None):
            return None
        fn = node.func
        if (_urmsg_kind_of(fn) != "Attribute" or fn.attr != "variant"
                or _urmsg_kind_of(fn.value) != "Name" or fn.value.id != "renpy"):
            return None
        literal, value = _urmsg_literal(node.args[0])
        device = _URMW_DEVICES.get(value) if literal and isinstance(value, _urmsg_texts) else None
        if device is None:
            return None
        return (u"not on " if negative else u"on ") + device

    def _urmw_device(text):
        if "variant" not in text:
            return None
        try:
            node = _urmsg_parse(text, "eval").body
        except (SyntaxError, ValueError, TypeError):
            return None
        return _urmw_device_node(node)

    def _urmw_one(text, was=False, flags=False):
        """One part of a test in words: a plain test (_urmw_simple), or with
        flags a flag test (_urmw_flag); None for any other call or shape."""

        if flags:
            said = _urmw_flag(text, was)
            if said is not None:
                return said
        if "(" in text:
            return None
        return _urmw_simple(text, was)

    def _urmw_flag_parts(text):
        """(pretty_name, wanted) for a flag test the flags reading knows,
        or None for any other test."""

        try:
            node = _urmsg_parse((u"%s" % (text,)).strip(), "eval").body
        except Exception:
            return None
        on = True
        while _urmsg_kind_of(node) == "UnaryOp" and _urmsg_kind_of(node.op) == "Not":
            on = not on
            node = node.operand
        kind = _urmsg_kind_of(node)
        try:
            if kind not in ("Call", "Compare") or _urmfl_name_of(node) is None:
                return None
        except Exception:
            return None
        if kind == "Call":
            word = _urmsg_version_lits(node.args[0], False)
        else:
            word = _urmsg_version_lits(node.left, False)
            if _urmsg_kind_of(node.ops[0]) == "NotIn":
                on = not on
        if not word or not isinstance(word[0], _urmsg_texts) or _urmsg_lookup(word[0]) is not None:
            # (A flag's word that is a label's name is never said.)
            return None
        return (_urmm_pretty(word[0]), on)

    def _urmw_flag(text, was=False):
        """A flag test the flags reading knows (61, _urmfl_name_of), said as
        its word: 'true("ch6_kim_accept")' -> 'Ch6 kim accept is on',
        'not true("x")' -> 'X is off'; None for any other test (nothing is
        guessed from a function's name)."""

        parts = _urmw_flag_parts(text)
        if parts is None:
            return None
        return u"%s %s %s" % (parts[0], "was" if was else "is", "true" if parts[1] else "false")

    def urm_need_chip(cond, holds=None, named=True, with_value=False):
        """One compact (words, tone) chip for what a test asks and where
        the player stands: 'Rae love 2/3' red while short, green when met;
        'Orphan: true' green when holding, 'Nadia alive: false' red when
        failing (flipped for negative tests); or None when not plain."""

        text = (u"%s" % (cond,)).strip() if cond else u""
        if not text:
            return None
        m = _urmw_match(text, quoted=with_value)
        if m is not None:
            neg, name, op, literal = m.group(1), m.group(2), m.group(3), m.group(4)
            who = _urmm_pretty(name)
            lit = literal.strip() if op else u""
            if op in _URM_GOAL_NEED and _URMM_NUMBER.match(lit) is not None:
                known, now = _urm_now(name)
                if not known or not _urm_isnum(now):
                    return None
                lit_val = float(lit) if "." in lit else int(lit)
                if holds is None:
                    holds = _urm_truth(text)
                tone = "gain" if holds is True else ("loss" if holds is False else "plain")
                goal = urm_goal(name, op, lit_val)
                if goal is None:
                    return None
                return _urmw_value_chip(who if named else None, " ", goal, tone, with_value)
            if op == "==" and _URMM_NUMBER.match(lit) is not None:
                known, now = _urm_now(name)
                if known and _urm_isnum(now) and not isinstance(now, bool):
                    if holds is None:
                        holds = _urm_truth(text)
                    if holds is not None:
                        lit_val = float(lit) if "." in lit else int(lit)
                        ratio = u"%s/%s" % (_urm_number(now), _urm_number(lit_val))
                        return _urmw_value_chip(who if named else None, ": ", ratio,
                                                "gain" if holds else "loss", with_value)
            if op is None or (op in ("==", "!=") and lit in ("True", "False")):
                known, _now = _urm_now(name)
                if not known:
                    return None
                wanted = (not bool(neg)) if op is None else ((lit == "True") == (op == "=="))
                if holds is None:
                    holds = _urm_truth(text)
                if holds is None:
                    return None
                is_true = (bool(holds) == wanted)
                val_word = u"true" if is_true else u"false"
                tone = "gain" if holds else "loss"
                return _urmw_value_chip(who if named else "you", ": ", val_word, tone, with_value)
            if _urmw_names_label(literal):
                return None
            if with_value and ('"' in literal or "'" in literal) and _urmw_hidden_source(_urmw_scalar(literal)[1]):
                return None
            known, now = _urm_now(name)
            if holds is None:
                holds = _urm_truth(text)
            if not known or holds is None:
                return None
            hidden = _urmw_hidden_source(now) if with_value else None
            if hidden:
                val = hidden
            elif now is None:
                val = u"cleared"
            elif isinstance(now, bool):
                val = u"true" if now else u"false"
            elif isinstance(now, ("".__class__, u"".__class__)):
                val = now or u"empty"
            elif _urm_isnum(now):
                val = _urm_number(now)
            elif with_value:
                return None
            else:
                val = _urm_clip(u"%r" % (now,), 24)
            return _urmw_value_chip(who if named else "you", ": ", val,
                                    "gain" if holds else "loss", with_value and not hidden)
        parts = _urmw_flag_parts(text)
        if parts is not None:
            who, wanted = parts
            if holds is None:
                holds = _urm_truth(text)
            if holds is None:
                return None
            is_true = (bool(holds) == wanted)
            val_word = u"true" if is_true else u"false"
            tone = "gain" if holds else "loss"
            return _urmw_value_chip(who if named else "you", ": ", val_word, tone, with_value)
        return None


    def _urmw_first_say(node, steps=12, played=False):
        """Return a leading line reached directly, without crossing a check or choice."""
        translate = renpy.ast.Translate
        translate_say = getattr(renpy.ast, "TranslateSay", translate)
        for _i in range(steps):
            if (played and isinstance(node, (translate, translate_say))
                    and node.language is None and node.identifier):
                try:
                    first = renpy.game.script.translator.lookup_translate(node.identifier, node.alternate)
                except (AttributeError, IndexError, KeyError):
                    return None
                node = first[0] if isinstance(first, tuple) else first
            elif isinstance(node, translate) and node.block:
                node = node.block[0]
            if isinstance(node, renpy.ast.Say):
                return node
            if not isinstance(node, (renpy.ast.Label, renpy.ast.Pass)):
                return None
            node = getattr(node, "next", None)
        return None

    _URMW_CUE_LABEL = _urmm_re.compile(r"\b\w+_\w+\b")

    def urmk_scene_cue(label):
        """A scene's own leading dialogue, when it can safely stand in for a title."""
        node = _urmw_first_say(_urmsg_lookup(label), played=True) if label else None
        if node is None or not node.what:
            return None
        text = _urm_player_text(node.what)
        if not text or "[" in text:
            return None
        text = _urmp_plain(text, escape_tags=False)
        if not text or _URMW_CUE_LABEL.search(text) or _urmw_hidden_source(text):
            return None
        return u"\u201c%s\u201d" % _urm_clip(text, 48)


    import io as _urmw_io
    import tokenize as _urmw_tokenize
    _URMW_BOOL_WORD = _urmm_re.compile(r"\b(?:and|or)\b")

    def _urmw_corner_condition(text):
        """Read the top-level boolean words; keep literals and nested groups intact."""

        if "\n" in text:
            return None, None
        if not _URMW_BOOL_WORD.search(text):
            return (text,), None
        parts = python_list()
        depth = start = 0
        try:
            node = _urmsg_parse(text, "eval").body
            if not isinstance(node, _urmsg_ast.BoolOp):
                return (text,), None
            joiner = "and" if isinstance(node.op, _urmsg_ast.And) else "or"
            for kind, token, position, end, _line in _urmw_tokenize.generate_tokens(_urmw_io.StringIO(text).readline):
                if kind == _urmw_tokenize.OP:
                    if token in ("(", "[", "{"):
                        depth += 1
                    elif token in (")", "]", "}"):
                        depth -= 1
                elif kind == _urmw_tokenize.NAME and not depth and token in ("and", "or"):
                    if token != joiner:
                        return None, None
                    parts.append(text[start:position[1]].strip())
                    start = end[1]
        except (_urmw_tokenize.TokenError, SyntaxError):
            return None, None
        parts.append(text[start:].strip())
        if len(parts) != len(node.values):
            return None, None
        return parts, joiner

    _URMW_RANDOM_RESULTS = frozenset((
        "random", "randint", "randrange", "uniform", "choice", "choices", "sample",
        "getrandbits", "randbytes", "triangular", "gauss", "normalvariate",
        "lognormvariate", "expovariate", "vonmisesvariate", "gammavariate",
        "betavariate", "paretovariate", "weibullvariate", "binomialvariate"))

    def _urmw_corner_chance(node):
        """Recognize result-producing RNG calls without running them."""
        calls = tuple(_urmsg_call_name(child) for child in _urmsg_ast.walk(node)
                      if _urmsg_kind_of(child) == "Call")
        if not calls:
            return False
        for name in calls:
            group, _dot, method = (name or "").rpartition(".")
            if group not in ("random", "renpy.random") or method not in _URMW_RANDOM_RESULTS:
                return False
        return True

    def _urmw_corner_leaf(node):
        if isinstance(node, _urmsg_ast.IfExp):
            return (u"a game check",)
        literal, constant = _urmsg_literal(node)
        if literal and isinstance(constant, bool):
            return (u"true" if constant else u"false",)
        if isinstance(node, _urmsg_ast.Compare) and len(node.ops) == 1:
            path = _urmsg_name(node.left)
            literal, value = _urmw_scalar_node(node.comparators[0])
            op = _urmsg_kind_of(node.ops[0])
            words = (_URMM_SAY_OP.get(_URMSG_OPS.get(op)) if value is not None or op not in ("Is", "IsNot")
                     else (u"is" if op == "Is" else u"is not"))
            if path and literal and words:
                tail = u" %s %s" % (words, _urmw_value_words(value))
                raw = _urmm_pretty(path) + tail if _urmw_match(path) else u"a game check"
                return ((path, tail, raw),)
            return (u"by chance" if _urmw_corner_chance(node) else u"a game check",)
        text = _urmsg_unparse(node)
        m = _urmw_match(text) if text else None
        if m is None:
            return (u"by chance" if _urmw_corner_chance(node) else u"a game check",)
        negated = bool(m.group(1))
        path = _urmsg_name(node.operand if negated else node) or m.group(2)
        tail = u" is false" if negated else u" is true"
        return ((path, tail, _urmm_pretty(path) + tail),)

    def _urmw_corner_group(node, depth=0):
        if depth > 4:
            return None
        kind = _urmsg_kind_of(node)
        inner = _urmsg_helper_test(node) if kind == "Call" else None
        if inner is not None:
            return _urmw_corner_group(inner, depth)
        if depth == 0 or kind in ("Call", "Compare", "UnaryOp"):
            device = _urmw_device_node(node, nested=bool(depth))
            if device is not None:
                return (device,)
        if kind == "BoolOp":
            if len(node.values) > 16:
                return None
            joiner = u" and\u00a0" if _urmsg_kind_of(node.op) == "And" else u" or\u00a0"
            words = python_list((u"(",)) if depth else python_list()
            for i, child in enumerate(node.values):
                part = _urmw_corner_group(child, depth + 1)
                if part is None:
                    return None
                if i:
                    words.append(joiner)
                words.extend(part)
            if depth:
                words.append(u")")
            return tuple(words)
        if (kind == "UnaryOp" and _urmsg_kind_of(node.op) == "Not"
                and _urmsg_kind_of(node.operand) not in ("Name", "Attribute")):
            part = _urmw_corner_group(node.operand, depth + 1)
            if part is None or part == (u"by chance",):
                return part
            if isinstance(part[0], _urmsg_texts) and part[0].startswith("("):
                return (u"not\u00a0",) + part
            return (u"not\u00a0(",) + part + (u")",)
        return _urmw_corner_leaf(node)

    def _urmw_has_location(node):
        for part in _urmsg_ast.walk(node):
            literal, value = _urmsg_literal(part)
            if literal and _urmw_hidden_source(value):
                return True
        return False

    def _urmw_corner_parts(text, hide_locations=False):
        """Capture literal words and canonical variable operands separately."""
        try:
            node = _urmsg_parse(text, "eval").body
            if hide_locations and _urmw_has_location(node):
                return (u"Check about a script location",)
            flag = _urmw_flag(text) if hide_locations else None
            return (flag,) if flag else _urmw_corner_group(node)
        except Exception:
            return None

    def _urmw_corner_words(parts, bound=144, tags=None):
        """Render a captured condition without reading the game again."""
        def show(part):
            if isinstance(part, tuple):
                path, tail, raw = part
                tag = _urm_var_tag(path, tags=tags) if tags else None
                return tag + tail if tag is not None else raw
            return part

        words = u"".join(show(part) for part in parts) if parts else None
        if words is None or (bound is not None and len(words) > bound):
            return u"Depends on a game check"
        if words in (u"by chance", u"a game check") or (
                not isinstance(parts[0], tuple) and words.startswith((u"on ", u"not on "))):
            return words[:1].upper() + words[1:]
        return words

    def _urmw_corner_fallback(text, hide_locations=False, bound=144, tags=None):
        """Say a grouped test, or use a neutral description. Cards with
        room to wrap the whole test can pass bound=None."""
        return _urmw_corner_words(_urmw_corner_parts(text, hide_locations), bound, tags)

    def urm_need_chips(cond, holds=None, named=True, joiners=False, with_value=False):
        """A list of (words, tone, key) chips for one plain test or an
        `and`/`or`-chain of plain tests (up to 4 parts), so compound checks
        like `not a and b` yield one clickable chip per variable. With
        joiners=True, interleaves (joiner, 'join', None) items."""

        text = (u"%s" % (cond,)).strip() if cond else u""
        if not text:
            return python_list()
        if with_value:
            parts, joiner = _urmw_corner_condition(text)
            if parts is None:
                return python_list()
        else:
            has_and = " and " in text
            has_or = " or " in text
            if (has_or and not joiners) or (has_and and has_or):
                return python_list()
            joiner = " and " if has_and else (" or " if has_or else None)
            parts = text.split(joiner) if joiner else [text]
        if len(parts) > 4:
            return python_list()
        if not with_value and len(parts) > 1 and _urm_builtins.any(p.count('"') % 2 or p.count("'") % 2 or p.count("(") != p.count(")") for p in parts):
            return python_list()
        out = python_list()
        for idx, part in enumerate(parts):
            chip = urm_need_chip(part, holds=holds if len(parts) == 1 else None,
                                 named=named or len(parts) > 1, with_value=with_value)
            if chip is None:
                return python_list()
            if joiners and len(parts) > 1 and idx > 0:
                out.append((u"%s" % (joiner.strip(),), "join", None))
            m = _urmw_match(part, quoted=with_value)
            raw_name = m.group(2) if m is not None else None
            norm_name = None
            if raw_name is not None:
                try:
                    norm_name = _urmsg_name(_urmsg_ast.parse(raw_name.strip(), mode="eval").body)
                except Exception:
                    norm_name = None
                if norm_name is None:
                    norm_name = raw_name[6:] if raw_name.startswith("store.") else raw_name
            out.append((chip[0], chip[1], norm_name) + chip[2:])
        return out

    def _urmw_say(cond, was=False, flags=False):
        """
        A test in words: one plain test, two joined by "and", or the part of
        an "or" that holds now. "by chance" for dice. None when it cannot be
        said in words - never code on the chip. flags: a flag test the flags
        reading knows is said as its word too (the new map's; today's
        displays do not ask it, so what they say is as it was).
        """

        text = (u"%s" % (cond,)).strip()
        if _urmw_dice(text):
            return "by chance"
        device = _urmw_device(text)
        if device is not None:
            return device
        if " or " in text:
            if " and " in text:
                return None
            for part in text.split(" or "):
                said = _urmw_one(part, was, flags)
                if said is None:
                    return None
                if _urm_truth(part) is True:
                    return said
            return None
        parts = text.split(" and ")
        if len(parts) > 2:
            return None
        said = None
        for part in parts:
            one = _urmw_one(part, was, flags)
            if one is None:
                return None
            said = one if said is None else said + " and " + one
        return said


    # Native presentation evidence shared by notification and Story line.

    def _urmn_local_next(node):
        """Read the same translation the engine will use, without executing it."""
        translator = renpy.game.script.translator
        if type(node).__name__ == "Translate":
            next_node = translator.lookup_translate(node.identifier, getattr(node, "alternate", None))
            return next_node[0] if isinstance(next_node, tuple) else next_node
        if type(node).__name__ == "TranslateSay":
            language = renpy.game.preferences.language
            if language is not None and getattr(node, "language", None) is None:
                next_node, translated = translator.lookup_translate(node.identifier, node.alternate)
                if translated:
                    return next_node
        return node


    _URMN_NATIVE_MENU = getattr(getattr(renpy, "exports", None), "menu", None)
    _URMN_NATIVE_DISPLAY_MENU = getattr(renpy, "display_menu", None)

    def _urmn_native_menu_name(menu):
        """The screen chosen by the native ADV presentation call."""
        args = getattr(getattr(menu, "arguments", None), "arguments", ())
        if config.menu_arguments_callback is not None or store.menu is not renpy.display_menu:
            return None
        if not args:
            return "choice"
        if len(args) != 1 or args[0][0] != "screen":
            return None
        known, name = _urmsg_literal(_urmp_parse(args[0][1]))
        return name if known and type(name) in _urmsg_texts else None

    def _urmn_presenter(menu):
        """(name, literal exclusions) for a fully understood native presenter."""
        name = _urmn_native_menu_name(menu)
        if name is None:
            return None
        screen = renpy.display.screen.get_screen_variant(name)
        if screen is None:
            return None
        cache = _urm_kept("corner_presenters", python_dict)
        if screen not in cache:
            cache[screen] = _urmn_presenter_exclusions(screen.ast)
        excluded = cache[screen]
        return (name, excluded) if excluded is not None else None

    def _urmn_presenter_exclusions(ast):
        # Prove the entire presenter has exactly one ordinary textbutton per
        # surviving native item. No arbitrary expressions, use, extra rows,
        # transforms or control flow can stand in for this narrow shape.
        def only(node):
            children = getattr(node, "children", None)
            return children[0] if children and len(children) == 1 else None

        def box_property(key, expression):
            known, value = _urmsg_literal(_urmp_parse(expression))
            return known and ((key in ("xpos", "ypos", "spacing") and type(value) is int) or
                              (key == "style_prefix" and type(value) in _urmsg_texts))

        box = only(ast)
        if (getattr(box, "displayable", None) is not renpy.display.layout.MultiBox
                or box.default_keywords != {"layout": "vertical"} or box.positional
                or not _urm_builtins.all(box_property(key, value) for key, value in box.keyword)):
            return None
        loop = only(box)
        if (type(loop).__name__ != "SLFor" or loop.expression != "items" or loop.keyword
                or loop.index_expression not in (None, loop.variable + ".caption")):
            return None
        row = only(loop)
        field = loop.variable + ".caption"
        excluded = ()
        if type(row).__name__ == "SLIf":
            if len(row.entries) != 1:
                return None
            text, block = row.entries[0]
            test = _urmp_parse(text)
            if (not isinstance(test, _urm_ast.Compare) or len(test.ops) != 1
                    or _urmsg_name(test.left) != field):
                return None
            right = test.comparators[0]
            if isinstance(test.ops[0], _urm_ast.NotEq):
                operands = (right,)
            elif isinstance(test.ops[0], _urm_ast.NotIn) and isinstance(right, (_urm_ast.Tuple, _urm_ast.List)):
                operands = right.elts
            else:
                return None
            excluded = tuple(_urmsg_literal(term)[1] for term in operands)
            if _urm_builtins.any(type(value) not in _urmsg_texts for value in excluded):
                return None
            row = only(block)
        if (getattr(row, "displayable", None) is not renpy.ui._textbutton or
                tuple(row.positional) != (field,) or row.children or
                tuple(row.keyword) != (("action", loop.variable + ".action"),)):
            return None
        return excluded

    def _urmn_simple_presenter(menu):
        if not getattr(menu, "arguments", None) and renpy.display.screen.get_screen_variant("choice") is None:
            return store.menu is renpy.display_menu
        presenter = _urmn_presenter(menu)
        return presenter is not None and not presenter[1]

    def _urmn_availability_candidate(menu):
        if (menu.set or renpy.exports.menu is not _URMN_NATIVE_MENU or
                getattr(_URMN_NATIVE_MENU, "__module__", None) not in (
                    "renpy.exports", "renpy.exports.menuexports") or
                renpy.display_menu is not _URMN_NATIVE_DISPLAY_MENU or
                getattr(_URMN_NATIVE_DISPLAY_MENU, "__module__", None) not in (
                    "renpy.exports", "renpy.exports.menuexports") or
                config.say_menu_text_filter or (config.menu_actions and config.menu_include_disabled)):
            return ()
        return tuple(i for i, (caption, cond, block) in enumerate(menu.items)
                     if caption and block and not _urmsg_no_test(cond)
                     and (not config.old_substitutions or u"%" not in caption))

    def _urmn_filter_screen(menu, guarded=(), taking=False):
        presenter = _urmn_presenter(menu)
        if presenter is None or not (presenter[1] or guarded or taking):
            return None
        name, excluded = presenter
        live = renpy.get_screen(name, layer=config.choice_layer)
        if (type(live) is not renpy.display.screen.ScreenDisplayable or not live.transient or
                live.screen is not renpy.display.screen.get_screen_variant(name)):
            return None
        return live, excluded

    def _urmn_passive_picture(d):
        if type(d) is renpy.display.motion.Transform and d.function is None:
            d = d.child
        if type(d) is renpy.display.image.ImageReference:
            # Read an already-resolved image from the native frame. Calling
            # its resolver here could execute game code or instantiate a view.
            d = d.target
        # Ren'Py uses Frame or one of two Tile implementations for its own checkerboard.
        if type(d) in (renpy.display.imagelike.Frame, renpy.display.im.Tile):
            d = d.image
        elif type(d) is renpy.display.layout.Tile:
            d = d.child
        return type(d) in (renpy.display.im.Image, renpy.display.layout.Null, renpy.display.imagelike.Solid)

    def _urmn_filter_scene(scene, live):
        """Allow a single choice producer on the stock scene surfaces we understand."""
        if config.layer_clipping.get(live.layer):
            return False
        if _urm_builtins.any(fn is not _skip_indicator and not _urm_is_nonchoice_surface(fn)
               for fn in config.overlay_functions) or config.window_overlay_functions:
            return False
        if _urm_builtins.any(type(d) is not renpy.display.behavior.Keymap and not _urm_is_nonchoice_surface(d)
               and not _urmn_passive_picture(d)
               for d in config.underlay):
            return False
        for transforms in (scene.layer_at_list, getattr(scene, "camera_list", {})):
            if _urm_builtins.any(at for _time, at in transforms.values()):
                return False
        for layer, entries in scene.layers.items():
            for entry in entries:
                d = entry.displayable
                if d is live or _urm_is_nonchoice_surface(d):
                    continue
                if (layer == _urmi_layer and entry.tag in ("urm_corner", "urmh_button") and
                        type(d) is renpy.display.screen.ScreenDisplayable and
                        d.screen is renpy.display.screen.get_screen_variant(entry.tag)):
                    continue
                if not _urmn_passive_picture(d):
                    return False
        return True

    def _urmn_hidden(menu):
        """Literal presenter omissions shared with Story line."""
        return _urmn_menu_absence(menu)[0]

    def _urmn_menu_absence(menu, guarded=()):
        """Separate a presenter's omissions from choices filtered by Menu."""
        omitted, unavailable, _actions = _urmn_menu_controls(menu, guarded)
        return omitted, unavailable

    def _urmn_take_presenter(menu):
        # Only a matching saved receipt can reach this path. The engine may
        # add its own dismissal control during fixed rollback.
        return _urmn_filter_screen(menu, taking=True) is not None

    if "_urm_offers" in globals():
        _urm_offers().take_menu = _urmn_take_presenter

    def _urmn_menu_controls(menu, guarded, taking=False):
        spec = _urmn_filter_screen(menu, guarded, taking)
        context = renpy.game.context()
        if spec is None or not _urmn_filter_scene(context.scene_lists, spec[0]):
            return (), (), {}
        live, excluded = spec
        location = context.current
        items = live.scope.get("items", ())
        entry = getattr(renpy.exports, "MenuEntry", None)
        kept, rejected, offered = python_dict(), python_set(), python_set()
        withheld = python_dict()
        for item in items:
            if type(item) is not entry:
                return (), (), {}
            action = item.action
            if (type(action) is not renpy.ui.ChoiceReturn or action.location is not location
                    or type(item.caption) not in _urmsg_texts or type(action.value) is not int
                    or not 0 <= action.value < len(menu.items)):
                return (), (), {}
            offered.add(action.value)
            if item.caption in excluded:
                rejected.add(action.value)
                if taking:
                    withheld[action.value] = action
            elif (taking and config.menu_actions and config.menu_include_disabled and action.sensitive is False
                    and not _urmsg_no_test(menu.items[action.value][1])):
                withheld[action.value] = action
            else:
                kept[action.value] = action
        unavailable = tuple(i for i in guarded if i not in offered)
        if not kept or not (taking or rejected or unavailable):
            return (), (), {}
        omitted = rejected.union(unavailable)
        seen = python_set()
        for focus in renpy.display.focus.focus_list:
            if type(focus.widget) is not renpy.display.behavior.Button:
                continue
            action = focus.widget.action
            if (type(action) is not renpy.ui.ChoiceReturn or action.location is not location or
                    type(action.value) is not int):
                continue
            if action.value in omitted:
                return (), (), {}
            if (focus.screen is live and kept.get(action.value) is action and focus.x is not None and
                    focus.w > 0 and focus.h > 0 and 0 <= focus.x <= config.screen_width - focus.w and
                    0 <= focus.y <= config.screen_height - focus.h):
                seen.add(action.value)
        if len(seen) != len(kept):
            return (), (), {}
        if taking:
            kept.update(withheld)
            kept.update((i, None) for i in unavailable)
        return rejected, unavailable, kept if taking else {}


    _URMN_FONTS = python_dict()

    def _urmn_host_fonts():
        import io
        import os
        import sys

        names = python_dict(URMK_FONTS)
        windir = os.environ.get("WINDIR") if sys.platform == "win32" else None
        if not windir:
            return names
        files = python_dict()
        for face, leaf in _URMN_HOST_FONT_FILES:
            path = os.path.join(windir, "Fonts", leaf)
            try:
                with io.open(path, "rb"):
                    pass
            except IOError:
                continue
            alias = _URMN_HOST_FONT_ROOT + leaf
            names[face] = alias
            files[alias] = (path, URMK_FONTS[face])
        if not files:
            return names
        previous = getattr(config, "file_open_callback", None)

        def load(name):
            requested = files.get(name)
            if requested is None:
                return previous(name) if previous is not None else None
            path, fallback = requested
            try:
                return io.open(path, "rb")
            except IOError:
                return renpy.loader.load(fallback)

        config.file_open_callback = load
        return names

    def _urmn_host_face(face):
        if not _URMN_FONTS:
            _URMN_FONTS.update(_urmn_host_fonts())
        return _URMN_FONTS[face]


    # Route and notification facts use a snapshot of primitive values. Retain authored effects
    # even when a branch cannot be previewed. Never run the game's Python here.
    _URMN_NUMBERS = _URM_TEST_NUMBERS
    _URMN_UNKNOWN = _URM_TEST_UNKNOWN
    _urmn_primitive = _urm_test_primitive
    _urmn_name = _urm_test_name
    _urmn_read = _urm_test_read
    _urmn_test = _urm_test_truth
    _urmn_operand = _urm_test_value
    _URMN_COMPARE = {"Eq": u"=", "NotEq": u"\u2260", "Lt": u"<", "LtE": u"\u2264",
                     "Gt": u">", "GtE": u"\u2265", "Is": u"is", "IsNot": u"is not"}

    def _urmn_value_words(value):
        if value is None:
            return u"null"
        if type(value) is bool:
            return u"true" if value else u"false"
        if type(value) in _urmsg_texts:
            location = _urmw_hidden_source(value)
            if location is not None:
                return location
            return u"\u201c%s\u201d" % value
        return u"%s" % value

    def _urmn_token(role, words, operand=None):
        return role, _urm_player_text(words), operand

    def _urmn_source_tokens(tokens, source):
        """Carry an exact source through the word link without changing it."""
        if source is None:
            return tokens
        return tuple((role, words, (operand, source) if role == "variable" and operand else operand)
                     for role, words, operand in tokens)

    def _urmn_forget_snapshot(snapshot):
        snapshot.clear()
        snapshot[None] = _URMN_UNKNOWN

    def _urmn_operand_tokens(node, snapshot):
        name = _urmn_name(node)
        value = _urmn_operand(node, snapshot)
        parts = python_list()
        if name is not None:
            parts.append(_urmn_token("variable", name, name))
            if value is not _URMN_UNKNOWN:
                parts.append(_urmn_token("current", _urmn_value_words(value)))
        elif value is not _URMN_UNKNOWN:
            parts.append(_urmn_token("rule", _urmn_value_words(value)))
        return parts

    _URMN_ARITHMETIC = {"Add": u"+", "Sub": u"\u2212", "Mult": u"\u00d7", "Div": u"/",
                        "FloorDiv": u"//", "Mod": u"%", "Pow": u"**"}

    def _urmn_requirement_operand(node, snapshot, nested=False, fallback=u"an unknown value"):
        """Keep the source identity and read values only for literals and direct store names."""
        if _urmn_name(node) is not None or _urmsg_literal(node)[0]:
            tokens = _urmn_operand_tokens(node, snapshot)
            if tokens:
                return tokens
        name = _urmsg_name(node)
        if name is not None:
            if u"[" in name and _urmw_has_location(node):
                return [_urmn_token("rule", u"a value at a script location")]
            return [_urmn_token("variable", _urmm_pretty(name), name)]
        if isinstance(node, _urm_ast.BinOp) and type(node.op).__name__ in _URMN_ARITHMETIC:
            left = _urmn_requirement_operand(node.left, snapshot, True)
            right = _urmn_requirement_operand(node.right, snapshot, True)
            tokens = left + [_urmn_token("operator", _URMN_ARITHMETIC[type(node.op).__name__])] + right
        elif isinstance(node, _urm_ast.UnaryOp) and isinstance(node.op, (_urm_ast.UAdd, _urm_ast.USub)):
            sign = u"+" if isinstance(node.op, _urm_ast.UAdd) else u"\u2212"
            tokens = [_urmn_token("operator", sign)] + _urmn_requirement_operand(node.operand, snapshot, True)
        else:
            return [_urmn_token("rule", fallback)]
        if nested:
            return [_urmn_token("operator", u"(")] + tokens + [_urmn_token("operator", u")")]
        return tokens

    def _urmn_rule_node(node):
        """Fold pairs of NOT before the parent decides how to group its rule."""
        node = _urm_test_inline(node)
        while isinstance(node, _urm_ast.UnaryOp) and isinstance(node.op, _urm_ast.Not):
            inner = _urm_test_inline(node.operand)
            if not (isinstance(inner, _urm_ast.UnaryOp) and isinstance(inner.op, _urm_ast.Not)):
                break
            node = _urm_test_inline(inner.operand)
        return node

    def _urmn_rule(node, snapshot, prefix=u"", authored=False):
        """Logical groups retain parentheses, including unlike nested joins."""
        node = _urmn_rule_node(node)
        if isinstance(node, _urm_ast.BoolOp):
            join = u"AND" if isinstance(node.op, _urm_ast.And) else u"OR"
            out = python_list()
            for pos, part in enumerate(node.values):
                lead = join if pos else prefix
                part = _urmn_rule_node(part)
                nested = isinstance(part, _urm_ast.BoolOp)
                if nested:
                    lead = (lead + u" (").lstrip()
                child = _urmn_rule(part, snapshot, lead, authored)
                if child is None:
                    return None
                out.extend(child)
                if nested:
                    out.append(_urmn_token("operator", u")"))
            return out
        if isinstance(node, _urm_ast.UnaryOp) and isinstance(node.op, _urm_ast.Not):
            lead = (prefix + u" NOT").lstrip()
            operand_node = _urmn_rule_node(node.operand)
            if isinstance(operand_node, _urm_ast.BoolOp) or (authored and isinstance(
                    operand_node, (_urm_ast.Compare, _urm_ast.UnaryOp))):
                child = _urmn_rule(operand_node, snapshot, lead + u" (", authored)
                return child + [_urmn_token("operator", u")")] if child is not None else None
            return _urmn_rule(operand_node, snapshot, lead, authored)

        operand = _urmn_requirement_operand if authored else _urmn_operand_tokens
        out = python_list([_urmn_token("operator", prefix)]) if prefix else python_list()
        if isinstance(node, _urm_ast.Compare):
            first = operand(node.left, snapshot)
            if not first:
                return None
            out.extend(first)
            for op, ref in zip(node.ops, node.comparators):
                operator = _URMN_COMPARE.get(type(op).__name__)
                if authored and operator is None:
                    operator = {"In": u"in", "NotIn": u"not in"}.get(type(op).__name__)
                if operator is None:
                    return None
                terms = operand(ref, snapshot)
                if not terms:
                    return None
                if len(terms) == 1 and terms[0][0] == "rule":
                    out.append(_urmn_token("rule", operator + u" " + terms[0][1]))
                else:
                    out.append(_urmn_token("rule", operator))
                    out.extend(terms)
            return out

        if authored:
            tokens = _urmn_requirement_operand(node, snapshot, fallback=u"a game check")
        else:
            tokens = operand(node, snapshot)
        return out + tokens if tokens else None

    def _urmn_call(node, snapshot):
        """The literal return and proved mutations of a straight-line helper."""
        body = _urmsg_bound_body(node)
        if not body or len(body) > 20 or not isinstance(body[-1], _urm_ast.Return):
            return _URMN_UNKNOWN, ()
        known, value = _urmsg_literal(body[-1].value)
        if not known or _urmn_primitive(value) is _URMN_UNKNOWN:
            return _URMN_UNKNOWN, ()
        # Validate every operation against the actual primitive it reads.
        effects = python_list()
        state = python_dict(snapshot)
        if vars(renpy.store).get("store") is not renpy.store:
            return _URMN_UNKNOWN, ()
        for stmt in body[:-1]:
            target = (stmt.target if isinstance(stmt, _urm_ast.AugAssign) else
                      stmt.targets[0] if isinstance(stmt, _urm_ast.Assign) and len(stmt.targets) == 1 else None)
            if not isinstance(target, _urm_ast.Attribute) or _urmn_name(target) is None:
                return _URMN_UNKNOWN, ()
            effect = _urmn_write(stmt, state)
            if not effect or state.get(_urmn_name(target)) is _URMN_UNKNOWN:
                return _URMN_UNKNOWN, ()
            effects.append(effect)
        snapshot.update(state)
        return value, tuple(effects)

    def _urmn_write(stmt, snapshot):
        delta = isinstance(stmt, _urm_ast.AugAssign)
        if delta:
            target = stmt.target
        elif isinstance(stmt, _urm_ast.Assign) and len(stmt.targets) == 1:
            target = stmt.targets[0]
        else:
            return ()
        name = _urmn_name(target)
        if name is None:
            return ()
        old = _urmn_read(name, snapshot)
        value = _urmn_operand(stmt.value, snapshot)
        snapshot[name] = _URMN_UNKNOWN
        if value is _URMN_UNKNOWN:
            return ()
        out = python_list([_urmn_token("variable", name, name)])
        if delta:
            if (type(value) not in _URMN_NUMBERS or not isinstance(stmt.op, (_urm_ast.Add, _urm_ast.Sub))
                    or (old is not _URMN_UNKNOWN and type(old) not in _URMN_NUMBERS)):
                return ()
            step = value if isinstance(stmt.op, _urm_ast.Add) else -value
            if old is not _URMN_UNKNOWN:
                snapshot[name] = old + step
            sign = u"\u2212" if step < 0 else u"+"
            out.append(_urmn_token("loss" if step < 0 else "gain", sign + u"%s" % abs(step)))
        else:
            snapshot[name] = value
            if old is not _URMN_UNKNOWN:
                out.append(_urmn_token("current", _urmn_value_words(old)))
                out.append(_urmn_token("arrow", u"\u2192"))
            out.append(_urmn_token("set", _urmn_value_words(value)))
        return ("effect", tuple(out))



    # The native lifetime key is (menu location, original caption). Only
    # identical original captions in one menu need a separate arm receipt.
    _URMN_SEEN_SUFFIX = u" (Seen)"
    _URMN_SEEN_ARMS = "_urm_seen_arms"

    def _urmn_seen_merge(old, new, current):
        return python_set(old or ()).union(new or (), current or ())

    def _urmn_seen_caption(caption):
        return (type(caption) in _urmsg_texts and caption.strip()
                and len(caption) <= 248 and not _urm_builtins.any(c in caption for c in u"[{\n\r"))

    def _urmn_seen_scope(menu, live=None):
        if (type(menu) is not renpy.ast.Menu or config.say_menu_text_filter
                or len(menu.items) > 64 or renpy.exports.menu is not _URMN_NATIVE_MENU
                or renpy.display_menu is not _URMN_NATIVE_DISPLAY_MENU):
            return None
        spec = _urmn_presenter(menu)
        if spec is None:
            return None
        name, excluded = spec
        active = renpy.get_screen(name, layer=config.choice_layer)
        if (type(active) is not renpy.display.screen.ScreenDisplayable or (live is not None and live is not active)
                or not active.transient or active.screen is not renpy.display.screen.get_screen_variant(name)):
            return None
        entries = active.scope.get("items") or (active.scope.get("_kwargs") or python_dict()).get("items", ())
        return active, excluded, entries

    def _urmn_seen_actions(menu, scope):
        _live, excluded, entries = scope
        actions = python_dict()
        for item in entries:
            if type(item) is not renpy.exports.MenuEntry:
                return python_dict()
            action = item.action
            if action is None:
                continue
            if (type(action) is not renpy.ui.ChoiceReturn or action.location != menu.name
                    or type(action.value) is not type(0) or not 0 <= action.value < len(menu.items)
                    or item.caption != action.label or action.label != menu.items[action.value][0]
                    or not menu.items[action.value][2] or action.value in actions):
                return python_dict()
            if (item.caption not in excluded and _urmn_seen_caption(item.caption)
                    and _urmn_seen_caption(renpy.translation.translate_string(item.caption))):
                actions[action.value] = action
        return actions

    def _urmn_seen_repeated(menu):
        counts = python_dict()
        for caption, _test, block in menu.items:
            if block and _urmn_seen_caption(caption):
                counts[caption] = counts.get(caption, 0) + 1
        return counts

    def _urmn_seen_key(menu, at):
        caption, _test, block = menu.items[at]
        return (menu.name, at, caption, block[0].name)

    def _urmn_seen_matching(menu, actions):
        counts = _urmn_seen_repeated(menu)
        persistent = renpy.game.persistent
        native = persistent._chosen or ()
        exact = getattr(persistent, _URMN_SEEN_ARMS, None) or ()
        return python_dict((at, action) for at, action in actions.items()
                           if (_urmn_seen_key(menu, at) in exact if counts[action.label] > 1
                               else (menu.name, action.label) in native))

    def _urmn_seen_previous(menu):
        scope = _urmn_seen_scope(menu)
        if scope is None:
            return ()
        return _urmn_seen_matching(menu, _urmn_seen_actions(menu, scope))

    def _urmn_seen_pending(menu, selected):
        if (not selected.sensitive or not _urmn_seen_caption(selected.label) or len(menu.items) > 64
                or _urmn_seen_repeated(menu).get(selected.label, 0) <= 1):
            return None
        scope = _urmn_seen_scope(menu)
        if scope is None:
            return None
        actions = _urmn_seen_actions(menu, scope)
        return selected.value if actions.get(selected.value) is selected else None

    def _urmn_seen_record(menu, selected, target):
        if selected is None or target is not menu.items[selected][2][0]:
            return
        key = _urmn_seen_key(menu, selected)
        persistent = renpy.game.persistent
        found = getattr(persistent, _URMN_SEEN_ARMS, None)
        if not found or key not in found:
            setattr(persistent, _URMN_SEEN_ARMS, python_set(found or ()).union((key,)))

    def _urmn_seen_render_words(caption, native):
        paint = getattr(caption, "_urmn_seen_caption", None)
        return paint[1] if paint and paint[0] == native else native

    def _urmn_seen_screen(previous):
        def update(live):
            child = live.child
            result = previous(live)
            if (not live.transient or live.layer != config.choice_layer or live.child is None
                    or live.child is child or not renpy.game.contexts):
                return result
            node = renpy.game.script.namemap.get(renpy.game.context().current)
            scope = _urmn_seen_scope(node, live)
            if scope is None:
                return result
            matches = _urmn_seen_matching(node, _urmn_seen_actions(node, scope))
            def decorate(widget):
                if type(widget) is not renpy.display.behavior.Button:
                    return
                action = widget.action
                if type(action) is not renpy.ui.ChoiceReturn:
                    return
                caption = vars(widget).get("child")
                if type(caption) is not renpy.text.text.Text or len(caption.text) != 1:
                    return
                old = caption.text[0]
                stamp = getattr(caption, "_urmn_seen_caption", (None, None))
                seen = matches.get(action.value) is action
                if stamp[1] == old:
                    if seen:
                        return
                    words = stamp[0]
                    del caption._urmn_seen_caption
                elif seen and _urmn_seen_caption(old):
                    words = old + _URMN_SEEN_SUFFIX
                    caption._urmn_seen_caption = (old, words)
                else:
                    return
                caption.text = python_list((words,))
                caption.dirty = True
                renpy.display.render.invalidate(caption)

            live.child.visit_all(decorate)
            return result
        return update

    def _urmn_seen_install():
        # The choice update follows name replacement, so the fixed suffix
        # itself never passes through the character-name replacer.
        renpy.register_persistent(_URMN_SEEN_ARMS, _urmn_seen_merge)
        cls = renpy.display.screen.ScreenDisplayable
        cls.update = _urmn_seen_screen(cls.update)
