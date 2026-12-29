"""Makes effect_scripts.py: the renderer's own effect scripts, turned into Python.

Only needed when the renderer changes:  python tools/translate_effects.py <folder with Drizzle.Ported/Translated>
"""
import os
import re
import sys

BEHAVIOURS = ["Standard", "Joar", "LB", "Addy", "April", "Alduris", "Dakras", "Cappin", "Nautillo", "Misc", "Intrepid", "Init"]
MOVIES = ["spelrelaterat", "fiffigt", "TEdraw", "lvl", "levelRendering", "cappinEditorUtils", "comEditorUtils", "fezTreeRenderer", "LSlime", "LMats"]
# done by hand in effects.py or lingo.py, because they are slow or only make sense inside the renderer
BY_HAND = {"restrict", "lerp", "solidafamv", "afamvlvledit", "withinboundsoflevel", "givegridpos", "givemiddleoftile", "diag",
           "copypixelstoeffectcolor", "copypixelstorooteffectcolor", "writemessage", "seedfortile", "rotatetoquad", "movetopoint",
           "degtovec", "depthpnt", "lookatpoint", "applyblackgoo", "applydarkslime", "applystandarderosion", "drfslimeapply"}
WORDS = {"from", "in", "is", "not", "and", "or", "lambda", "pass", "del", "def", "None", "True", "False", "global", "with", "yield",
         "try", "len", "int", "float", "str", "type", "list", "min", "max", "abs", "G", "L", "P", "R", "range"}
# what lingo.py has, so that a variable never hides it
WORDS |= {"amount", "atan", "bitand", "cat", "chars", "color", "copypixelstoeffectcolor", "cos", "degtovec", "diag", "div", "eq", "givegridpos",
          "givemiddleoftile", "gradient", "image", "kind", "layer", "length", "lerp", "lookatpoint", "low", "lsqrt", "member", "mod",
          "movetopoint", "nothing", "painted", "pi", "power", "random", "rect", "restrict", "rotatetoquad", "seedfortile", "sin", "solid",
          "solidafamv", "afamvlvledit", "span", "strayed", "string", "tan", "tb", "things", "tofloat", "toint", "withinboundsoflevel"}
TOKEN = re.compile(r'\s+|//[^\n]*|@?"(?:[^"]|"")*"|\d+\.\d+|\d+|@?[A-Za-z_]\w*|\?\?|\?\.|\+\+|==|!=|<=|>=|=>|&&|\|\||\+=|[-+*/%&|!<>=(){}\[\],.;:?]')
TYPES = {"dynamic", "LingoNumber", "LingoPoint", "LingoRect", "LingoList", "LingoImage", "string", "bool", "int", "object", "LingoColor",
         "LingoPropertyList", "LingoSymbol", "LingoMask", "var"}
MATHS = {"sin": "sin", "cos": "cos", "tan": "tan", "atan": "atan", "sqrt": "lsqrt", "power": "power", "abs": "abs", "min": "min", "max": "max",
         "bitand": "bitand", "op_mod": "mod", "point": "P", "rect": "rect", "chars": "chars", "length": "length"}
COMPARE = {"gt": ">", "lt": "<", "ge": ">=", "le": "<="}


class Script:
    def __init__(self, text, owner, names):
        self.tokens = [t for t in TOKEN.findall(text) if not t.isspace() and not t.startswith("//")]
        joined = re.sub(r"\s+|//[^\n]*", "", text)
        assert len(joined) - len(re.sub(r"\s", "", "".join(self.tokens))) == 0, "unknown characters in " + owner
        self.i, self.owner, self.names, self.out, self.depth = 0, owner, names, [], 0

    # ---- reading
    def peek(self, k=0):
        return self.tokens[self.i + k] if self.i + k < len(self.tokens) else ""

    def next(self):
        self.i += 1
        return self.tokens[self.i - 1]

    def eat(self, token):
        got = self.next()
        assert got == token, f"{self.owner}: expected {token}, got {got} near {' '.join(self.tokens[self.i - 12:self.i + 12])}"

    def take(self, token):
        if self.peek() == token:
            self.i += 1
            return True
        return False

    def name(self, n):
        n = n.lstrip("@")
        return n + "_" if n in WORDS else n

    # ---- expressions: each is (python, kind), kind is one of bool, int, float, str, any
    def expr(self):
        a = self.either()
        if self.take("??"):
            b = self.either()
            return f"({a[0]} if {a[0]} is not None else {b[0]})", "any"
        return a

    def binary(self, inner, ops):
        a = inner()
        while self.peek() in ops:
            op = self.next()
            b = inner()
            if op == "/":
                a = self.divide(a, b)
            elif op == "%":
                a = f"mod({a[0]}, {b[0]})", "any"
            elif op in ("==", "!="):
                a = self.same(a, b, op == "!=")
            elif op in "+-*":
                a = f"({a[0]} {op} {b[0]})", "float" if "float" in (a[1], b[1]) else "any"
            else:
                a = f"({a[0]} {op} {b[0]})", "bool"
        return a

    def either(self):
        return self.binary(self.both, ("|",))

    def both(self):
        return self.binary(self.equal, ("&",))

    def equal(self):
        return self.binary(self.order, ("==", "!="))

    def order(self):
        return self.binary(self.total, ("<", ">", "<=", ">="))

    def total(self):
        return self.binary(self.product, ("+", "-"))

    def product(self):
        return self.binary(self.unary, ("*", "/", "%"))

    def unary(self):
        t = self.peek()
        if t == "-":
            self.next()
            a = self.unary()
            return ("-" + a[0] if a[0][0].isdigit() else f"(-{a[0]})"), a[1]
        if t == "!":
            self.next()
            return f"(not {self.unary()[0]})", "bool"
        if t == "(" and self.peek(1) in TYPES:
            self.next()
            kind = self.next()
            optional = self.take("?")
            self.eat(")")
            a = self.unary()
            return (f"toint({a[0]})", "int") if kind == "int" and not optional else a
        return self.postfix()

    def divide(self, a, b):
        if "float" in (a[1], b[1]):
            return f"({a[0]} / {b[0]})", "any"
        return f"div({a[0]}, {b[0]})", "any"

    def same(self, a, b, differ):
        for x, y in ((a, b), (b, a)):
            if x[0] in ("0", "None") and y[1] != "bool":
                if x[0] == "0":
                    return (f"bool({y[0]})" if differ else f"(not {y[0]})"), "bool"
                return f"nothing({y[0]})" if not differ else f"(not nothing({y[0]}))", "bool"
            if x[1] == "str" and x[0][0] == '"':
                return f"(low({y[0]}) {'!=' if differ else '=='} {x[0].lower()})", "bool"
            if x[1] in ("int", "float") or re.fullmatch(r"-?[\d.]+", x[0]):
                return f"({a[0]} {'!=' if differ else '=='} {b[0]})", "bool"
        return f"({'not ' if differ else ''}eq({a[0]}, {b[0]}))", "bool"

    def args(self, end=")"):
        out = []
        while not self.take(end):
            out.append(self.expr())
            self.take(",")
        return out

    def primary(self):
        t = self.next()
        if t == "(":
            a = self.expr()
            self.eat(")")
            return a
        if t == "new":
            return self.new()
        if t[0] == '"' or t.startswith('@"'):
            return repr(t.lstrip("@")[1:-1]).replace("'", '"') if '"' not in t.lstrip("@")[1:-1] else repr(t.lstrip("@")[1:-1]), "str"
        if t[0].isdigit():
            return self.number(t)
        if t in ("default", "null"):
            return "None", "any"
        if t in ("true", "false"):
            return t.capitalize(), "bool"
        if t == "LingoGlobal":
            self.eat(".")
            return self.library(self.next())
        if t == "LingoImage":
            self.eat(".")
            self.next()
            return "PXL", "any"
        if t == "_global":
            self.eat(".")
            return self.program(self.next())
        if t in ("_movieScript", "this"):
            self.eat(".")
            n = self.next()
            if self.peek() == "(":
                self.next()
                return self.call(n, self.args(), t == "this")
            return "G." + n, "any"
        if t == "int":
            self.eat(".")
            self.next()
            return "2147483647", "int"
        return self.name(t), "any"

    def number(self, t):
        return (repr(float(t)), "float") if "." in t else (t, "int")

    def new(self):
        t = self.next()
        if t == "LingoNumber":
            self.eat("(")
            a = self.args()[0]
            return a
        if t == "LingoSymbol":
            self.eat("(")
            return self.args()[0][0].lower(), "str"
        if t == "LingoList":
            if self.take("("):
                self.args()
            items = self.args("}") if self.take("{") else []
            return "L([" + ", ".join(a for a, _ in items) + "])", "any"
        if t == "LingoPropertyList":
            if self.take("("):
                self.args()
            out = []
            if self.take("{"):
                while not self.take("}"):
                    self.eat("[")
                    key = self.expr()[0]
                    self.eat("]")
                    self.eat("=")
                    out.append(f"{key}: {self.expr()[0]}")
                    self.take(",")
            return "D({" + ", ".join(out) + "})", "any"
        raise ValueError("new " + t)

    def call(self, name, args, own=False):
        a = [x for x, _ in args]
        while a and a[-1] == "None":
            a.pop()
        return f"{self.names.get((self.owner, name) if own else name, self.names.get(name, name))}({', '.join(a)})", "any"

    def library(self, n):
        if n in ("TRUE", "FALSE", "PI"):
            return {"TRUE": ("1", "int"), "FALSE": ("0", "int"), "PI": ("pi", "float")}[n]
        if n == "VOID":
            return "None", "any"
        self.eat("(")
        a = self.args()
        if n in ("op_add", "op_sub", "op_mul"):
            op = {"op_add": "+", "op_sub": "-", "op_mul": "*"}[n]
            if op == "+" and a[1][0][0] == "-" and a[1][0][1:].replace(".", "").isdigit():
                return f"({a[0][0]} - {a[1][0][1:]})", a[0][1]
            if all(re.fullmatch(r"-?\d+", x) for x, _ in a):
                return str(eval(a[0][0] + op + "(" + a[1][0] + ")")), "int"
            kinds = {k for _, k in a}
            return f"({a[0][0]} {op} {a[1][0]})", "float" if kinds == {"float"} else "any" if "any" in kinds else "float" if "float" in kinds else "int"
        if n == "op_div":
            return self.divide(*a)
        if n in ("op_eq", "op_eq_b", "op_ne", "op_ne_b"):
            return self.same(*a, "ne" in n)
        if n[3:] in COMPARE:
            return f"({a[0][0]} {COMPARE[n[3:]]} {a[1][0]})", "bool"
        if n in ("op_and", "op_or"):
            b = [x if k == "bool" else f"tb({x})" for x, k in a]
            return f"({b[0]} {'&' if n == 'op_and' else '|'} {b[1]})", "bool"
        if n == "ToBool":
            return a[0] if a[0][1] == "bool" else (f"tb({a[0][0]})", "bool")
        if n == "concat":
            return f"cat({', '.join(x for x, _ in a)})", "str"
        if n in MATHS:
            kind = "float" if n in ("sin", "cos", "tan", "atan", "power") else "any"
            return f"{MATHS[n]}({', '.join(x for x, _ in a)})", kind
        raise ValueError("LingoGlobal." + n)

    def program(self, n):
        n = n.lstrip("@")
        if n == "the_randomSeed":
            return "G.the_randomseed", "any"
        self.eat("(")
        a = self.args()
        x = ", ".join(v for v, _ in a)
        if n == "member":
            m = re.fullmatch(r'cat\((.*)\)', x)
            if m:
                parts = m.group(1)
                for pattern, new in ((r'"layer", string\((.*)\), "dc"', r"painted(\1)"), (r'"layer", string\((.*)\)', r"layer(\1)"),
                                     (r'"gradient([AB])", string\((.*)\)', r'gradient("\1", \2)'), (r'"gradient", ([\w.]+), string\((.*)\)', r"gradient(\1, \2)")):
                    k = re.fullmatch(pattern, parts)
                    if k and "cat(" not in parts and self.closed(k.groups()[-1]):
                        return k.expand(new), "any"
            return f"member({x})", "any"
        if n == "script":
            self.eat(".")
            f = self.next()
            self.eat("(")
            args = [v for v, _ in self.args()]
            owner = a[0][0].strip('"')
            return f"{self.names[owner, f.lstrip('@')]}({', '.join(args)})", "any"
        if n in ("random", "color", "string", "image", "rgb", "integer", "float"):
            return {"integer": "toint", "float": "tofloat"}.get(n, n) + f"({x})", {"random": "int", "integer": "int", "float": "float", "string": "str"}.get(n, "any")
        return f"{n}({x})", "any"

    @staticmethod
    def closed(text):
        d = 0
        for c in text:
            d += (c == "(") - (c == ")")
            if d < 0:
                return False
        return d == 0

    def postfix(self):
        a = self.primary()
        while True:
            if self.take("."):
                n = self.next().lstrip("@")
                if self.peek() == "(":
                    self.next()
                    args = ", ".join(x for x, _ in self.args())
                    if n in ("ToString", "ToLowerInvariant"):
                        continue
                    if n in ("integer", "float"):
                        a = ("toint" if n == "integer" else "tofloat") + f"({a[0]})", "int" if n == "integer" else "float"
                    else:
                        a = f"{a[0]}.{n.lower()}({args})", "any"
                elif n == "integer":
                    a = f"toint({a[0]})", "int"
                elif n == "float":
                    a = f"tofloat({a[0]})", "float"
                elif n == "abs":
                    a = f"abs({a[0]})", "any"
                elif n == "length":
                    a = f"length({a[0]})", "int"
                elif n == "image" and re.match(r"(member|layer|painted|gradient)\(", a[0]):
                    pass
                else:
                    a = f"{a[0]}.{n if a[0] == 'G' else n.lower()}", "int" if n == "count" else "any"
            elif self.take("["):
                i = self.expr()
                self.eat("]")
                a = self.index(a, i)
            elif self.peek() == "?" and self.peek(1) == ".":
                self.next()
            elif self.take("?."):
                self.i -= 1
                self.tokens[self.i] = "."
            else:
                return a

    def index(self, a, i):
        if i[1] == "str":
            return f"{a[0]}.{i[0].strip(chr(34)).lower()}", "any"
        m = re.fullmatch(r"G\.gLEProps\.matrix\[(.*)\]\[(.*)\]\[(.*)\]", a[0])
        if m and i[0] in ("1", "2") and all(self.closed(v) and "][" not in v for v in m.groups()):
            return f"{'kind' if i[0] == '1' else 'things'}({', '.join(m.groups())})", "any"
        m = re.fullmatch(r"(?:G\.gEEprops\.effects\[G\.r\]|effectr)\.mtrx\[(.*)\]", a[0])
        if m and self.closed(m.group(1)):
            return f"amount({m.group(1)}, {i[0]})", "any"
        m = re.fullmatch(r"G\.solidMtrx\[(.*)\]\[(.*)\]", a[0])
        if m and all(self.closed(v) and "][" not in v for v in m.groups()):
            return f"solid({m.group(1)}, {m.group(2)}, {i[0]})", "any"
        return f"{a[0]}[{i[0]}]", "any"

    # ---- statements
    def put(self, line):
        self.out.append("    " * self.depth + line)

    def block(self, loops):
        """One statement, or many between braces. loops: what is around it, the innermost last."""
        start = len(self.out)
        self.depth += 1
        if self.take("{"):
            while not self.take("}"):
                self.statement(loops)
        else:
            self.statement(loops)
        if len(self.out) == start:
            self.put("pass")
        self.depth -= 1

    def condition(self):
        self.eat("(")
        a = self.expr()
        self.eat(")")
        text = a[0] if a[1] == "bool" else f"tb({a[0]})"
        return text[1:-1] if text[0] == "(" and self.closed(text[1:-1]) else text

    def statement(self, loops):
        t = self.peek()
        if t == ";":
            self.next()
        elif t == "if":
            self.next()
            word = "if"
            while True:
                self.put(f"{word} {self.condition()}:")
                self.block(loops)
                if not self.take("else"):
                    break
                if self.take("if"):
                    word = "elif"
                    continue
                self.put("else:")
                self.block(loops)
                break
        elif t == "while":
            self.next()
            self.put(f"while {self.condition()}:")
            self.block(loops + ["while"])
        elif t == "for":
            self.loop(loops)
        elif t == "foreach":
            self.next()
            self.eat("(")
            self.next()
            v = self.name(self.next())
            self.eat("in")
            a = self.expr()[0]
            self.eat(")")
            self.put(f"for {v} in list({a}):")
            self.block(loops + ["while"])
        elif t == "switch":
            self.choose(loops)
        elif t == "return":
            self.next()
            if self.take(";"):
                self.put("return")
            else:
                a = self.expr()[0]
                self.put("return" if a == "None" else "return " + a)
                self.eat(";")
        elif t == "break":
            self.next()
            self.eat(";")
            assert loops, "break outside a loop"
            assert loops[-1] != "switch", self.owner + ": break inside a case"
            self.put("break")
        elif t == "continue":
            self.next()
            self.eat(";")
            around = [k for k in loops if k != "switch"][-1]
            if around != "while" and around != "range":
                self.put(around)
            self.put("continue")
        elif t in TYPES and re.match(r"@?[A-Za-z_?]", self.peek(1)):
            self.next()
            self.take("?")
            v = self.name(self.next())
            self.eat("=")
            a = self.expr()[0]
            self.eat(";")
            self.put(f"{v} = {a}")
        else:
            a = self.expr()
            if self.take("="):
                b = self.expr()[0]
                m = re.fullmatch(r"(member\(.*\))", a[0])
                self.put(f"replace_picture{a[0][6:-1]}, {b})" if m else f"{a[0]} = {b}")
            elif self.take("+="):
                self.put(f"{a[0]} += {self.expr()[0]}")
            else:
                self.put(a[0])
            self.eat(";")

    def loop(self, loops):
        self.next()
        self.eat("(")
        self.next()
        t = self.next()
        self.eat("=")
        a = self.expr()[0]
        self.eat(";")
        assert self.next() == t
        op = self.next()
        b = self.expr()[0]
        self.eat(";")
        assert self.next() == t
        step = self.next()
        if step != "++":
            assert step == "-" and self.next() == "-", step
        self.eat(")")
        assert op == ("<=" if step == "++" else ">="), op
        # look ahead: does the body change the counter, or anything that the end depends on?
        start, d = self.i, 0
        while True:
            d += (self.tokens[self.i] == "{") - (self.tokens[self.i] == "}")
            self.i += 1
            if d == 0:
                break
        body = self.tokens[start:self.i]
        self.i = start
        self.eat("{")
        v = self.name(self.next())
        self.eat("=")
        self.expr()
        self.eat(";")
        assert body[-6:-1] == [")", v if v[-1] != "_" else body[-3], ";"][:0] + body[-6:-1]
        changed = {self.name(body[k]) for k in range(6, len(body) - 6) if body[k + 1] in ("=", "+=") and body[k - 1] != "." and body[k - 1] != "tmp"}
        dots = {body[k + 1] for k in range(len(body) - 2) if body[k] == "." and body[k + 2] == "="} | {"add", "append", "deleteone", "deleteat"} & set(body)
        used = set(re.findall(r"\w+", b))
        first = re.sub(r"^toint\((.*)\)$", r"\1", a) if re.fullmatch(r"toint\(-?\d+\)", a) else a
        plain = v not in changed and not used & changed and not used & dots and "random" not in b and not ("count" in used and dots)
        one = "1" if step == "++" else "-1"
        if plain:
            self.put(f"for {v} in span({first}, {b}):" if step == "++" else f"for {v} in span_down({first}, {b}):")
            loops = loops + ["range"]
        else:
            self.put(f"{t} = {first}")
            self.put(f"while {t} {op} {b}:")
            loops = loops + [f"{t} += {one}"]
        self.depth += 1
        if not plain:
            self.put(f"{v} = {t}")
        size = len(self.out)
        while not (self.peek() == t and self.peek(1) == "="):
            self.statement(loops)
        while not self.take("}"):
            self.next()
        if not plain:
            self.put(f"{t} = toint({v}) + {one}")
        elif len(self.out) == size:
            self.put("pass")
        self.depth -= 1

    def choose(self, loops):
        self.next()
        self.eat("(")
        a = self.expr()[0]
        self.eat(")")
        self.eat("{")
        self.count = getattr(self, "count", 0) + 1
        v = f"case{self.count}"
        words = self.peek(1)[0] in '@"' or self.peek() == "default"
        self.put(f"{v} = low({a})" if words else f"{v} = {a}")
        word, final, first = "if", None, len(self.out)
        while not self.take("}"):
            labels, other = [], False
            while self.peek() in ("case", "default"):
                if self.next() == "case":
                    labels.append(self.expr()[0].lower())
                else:
                    other = True
                self.eat(":")
            at = len(self.out)
            if other:
                self.put("else:")
            else:
                self.put(f"{word} {v} == {labels[0]}:" if len(labels) == 1 else f"{word} {v} in ({', '.join(labels)}):")
            size = len(self.out)
            self.depth += 1
            while not (self.peek() == "break" and self.peek(2) in ("case", "default", "}")):
                self.statement(loops + ["switch"])
            self.next()
            self.eat(";")
            if len(self.out) == size:
                self.put("pass")
            self.depth -= 1
            if other:
                final = self.out[at:]
                del self.out[at:]
            else:
                word = "elif"
        if final:
            if word == "if":
                final[0] = final[0].replace("else:", "if True:")
            self.out += final

    def functions(self, wanted):
        """Every function of the script that is wanted, as {name: lines}."""
        found = {}
        while self.i < len(self.tokens):
            if not (self.peek() == "public" and self.peek(1) in TYPES and self.peek(3) == "("):
                self.i += 1
                continue
            self.next(), self.next()
            n = self.next().lstrip("@")
            self.eat("(")
            params = []
            while not self.take(")"):
                self.next()
                params.append(self.name(self.next()) + "=None")
                self.eat("=")
                self.next()
                self.take(",")
            if n not in wanted or n in BY_HAND:
                continue
            self.out, self.depth = [], 0
            self.put(f"def {self.names.get((self.owner, n), n)}({', '.join(params)}):")
            self.block([])
            while len(self.out) > 2 and self.out[-1] == "    return":
                self.out.pop()
            found[n] = self.out
        return found


def main(folder):
    texts = {}
    for n in ["renderEffects"] + [b + "Effects" for b in BEHAVIOURS]:
        texts[n] = open(os.path.join(folder, f"Behavior.{n}.cs"), encoding="utf-8").read()
    for n in MOVIES:
        path = os.path.join(folder, f"Movie.{n}.cs")
        if not os.path.isfile(path):
            path = os.path.join(folder, "..", "Ported", f"Movie.{n}.cs")
        texts[n] = open(path, encoding="utf-8").read()
    defined = {n: re.findall(r"public \w+ @?(\w+)\(", t) for n, t in texts.items()}
    names = {}
    for n in MOVIES:
        for f in defined[n]:
            names.setdefault(f, "shape_" + f if f in WORDS and f not in BY_HAND else f)
    for n, fs in defined.items():
        if n not in MOVIES:
            for f in fs:
                names[n, f] = f"{n[:-7].lower() if n != 'renderEffects' else 'do'}_{f}"
    done, lines = set(), {}
    todo = [("renderEffects", "effectontile"), ("AldurisEffects", "initmosaicplants")]
    movie_of = {f: n for n in reversed(MOVIES) for f in defined[n]}
    bodies = {}
    for n in texts:
        cut = re.split(r"\n    public \w+ @?(\w+)\(", "\n" + texts[n])
        for f, body in zip(cut[1::2], cut[2::2]):
            bodies.setdefault((n, f), body)
    while todo:
        n, f = todo.pop()
        if (n, f) in done or f in BY_HAND:
            continue
        done.add((n, f))
        body = bodies[n, f]
        for owner, g in re.findall(r'script\(@"(\w+)"\)\.@?(\w+)\(', body):
            todo.append((owner, g))
        for g in re.findall(r"(?:this|_movieScript)\.@?(\w+)\(", body):
            if (n, g) in bodies:
                todo.append((n, g))
            elif g in movie_of:
                todo.append((movie_of[g], g))
            elif g not in BY_HAND:
                print("not found:", n, f, g)
    for n in texts:
        wanted = {f for m, f in done if m == n}
        for f, code in Script(re.sub(r"^.*?class ", "class ", texts[n], flags=re.S), n, names).functions(wanted).items():
            lines[n, f] = code
    missing = {k for k in done if k not in lines}
    if missing:
        print("not translated:", missing)
    head = '''"""The effects of Rain World's level editor. Made by tools/translate_effects.py from the renderer's own scripts, so don't edit it.

The scripts are part of Drizzle and the community editor, see README.md.
"""
from lingo import *


'''
    text = head + "\n\n\n".join("\n".join(code) for code in lines.values()) + "\n"
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "effect_scripts.py")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.replace("givemiddleoftile(P(q2, c2))", "strayed(P(q2, c2))"))
    compile(text, "effect_scripts.py", "exec")
    print(len(lines), "functions,", text.count("\n"), "lines")


if __name__ == "__main__":
    main(sys.argv[1])
