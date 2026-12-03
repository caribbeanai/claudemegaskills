#!/usr/bin/env python3
"""lucid_extract.py: the Locate and Unfold steps of the LUCID framework, without a Lean toolchain.

Reads the .lean sources of a project and writes:
  inventory.json   files, lines, non-blank lines, code lines, by folder
  surface.json     the trusted statement surface named by a Comparator configuration: each statement's
                   Lean text and docstring, plus `sorry` and `axiom` counts outside comments
  decls.json       every top-level declaration: kind, full name, file, line span, docstring present
  graph.json       a name-occurrence dependency graph and the set reachable from the proof's root module
  cards.md         one statement card per trusted statement, with empty slots for the human layers
  summary.json     the headline numbers

Static analysis only. Names are matched by text, so the graph over-approximates (name collisions) and
under-approximates (lemmas that automation such as simp finds without naming them). It is a map for a
human reader, not a check of the proof; the check is Lean's.

Usage: python3 lucid_extract.py ROOT --comparator comparator.json --out OUTDIR [--label TEXT]
"""
import argparse, json, os, re, sys, time, collections

KINDS = ("theorem", "lemma", "def", "abbrev", "structure", "class", "instance", "inductive", "axiom", "opaque", "example")
DECL = re.compile(r"^\s*(?:@\[[^\]]*\]\s*)*(?:(?:private|protected|noncomputable|partial|unsafe|nonrec|scoped)\s+)*"
                  r"(?:class\s+(?=inductive\b))?"
                  r"(theorem|lemma|def|abbrev|structure|class|instance|inductive|axiom|opaque|example|alias|irreducible_def)\b\s*([^\s:({\[]*)")
# Unicode-aware: Lean names may contain Greek letters, subscripts and primes
IDENT = re.compile(r"[^\W\d][\w'!?]*(?:\.[^\W\d][\w'!?]*)*")


def strip_comments(src):
    """Return (code, doc_spans): code has comments replaced by spaces (newlines kept);
    doc_spans are (start_line, end_line) of /-- ... -/ doc comments (0-based lines)."""
    out, i, n, docs = [], 0, len(src), []
    line = 0
    while i < n:
        if src.startswith("--", i):
            j = src.find("\n", i)
            j = n if j < 0 else j
            out.append(" " * (j - i)); i = j; continue
        if src.startswith("/-", i):
            is_doc = src.startswith("/--", i) and not src.startswith("/---", i)
            start_line = src.count("\n", 0, i)
            depth, j = 1, i + 2
            while j < n and depth:
                if src.startswith("/-", j): depth += 1; j += 2
                elif src.startswith("-/", j): depth -= 1; j += 2
                else: j += 1
            chunk = src[i:j]
            out.append("".join("\n" if c == "\n" else " " for c in chunk))
            if is_doc: docs.append((start_line, src.count("\n", 0, j)))
            i = j; continue
        if src[i] == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1]); i = j + 1; continue
        out.append(src[i]); i += 1
    return "".join(out), docs


def scan_file(path, rel):
    raw = open(path, encoding="utf-8", errors="replace").read()
    code, docs = strip_comments(raw)
    raw_lines, code_lines = raw.split("\n"), code.split("\n")
    doc_end = {e: s for s, e in docs}
    ns = []  # stack of (kind, name)
    decls = []
    for k, ln in enumerate(code_lines):
        s = ln.strip()
        m = re.match(r"^namespace\s+(\S+)", s)
        if m: ns.append(("namespace", m.group(1))); continue
        m = re.match(r"^(?:noncomputable\s+)?section\b\s*(\S*)", s)
        if m: ns.append(("section", m.group(1))); continue
        m = re.match(r"^end\b\s*(\S*)", s)
        if m and ns:
            ns.pop(); continue
        m = DECL.match(ln)
        if m:
            kind, name = m.group(1), m.group(2)
            prefix = ".".join(x for t, x in ns if t == "namespace" and x)
            if name.startswith("_root_."): full = name[7:]
            elif not name: full = ""
            else: full = f"{prefix}.{name}" if prefix else name
            # docstring: walk back over blank and attribute-only lines
            j, has_doc = k - 1, False
            while j >= 0:
                t = raw_lines[j].strip()
                if j in doc_end: has_doc = True; break
                if t == "" or t.startswith("@["): j -= 1; continue
                break
            decls.append(dict(kind=kind, name=full, short=name.split(".")[-1] if name else "", file=rel,
                              line=k + 1, doc=has_doc))
    doc_lines = set()
    for s, e in docs: doc_lines.update(range(s, e + 1))
    for a, b in zip(decls, decls[1:] + [None]):
        end = (b["line"] - 1) if b else len(code_lines)
        while end > a["line"] and ((end - 1) in doc_lines or not raw_lines[end - 1].strip()
                                   or raw_lines[end - 1].strip().startswith("@[")):
            end -= 1
        a["end"] = end
        a["code"] = sum(1 for l in code_lines[a["line"] - 1:end] if l.strip())
    stats = dict(lines=len(raw_lines) - (1 if raw.endswith("\n") else 0),
                 nonblank=sum(1 for l in raw_lines if l.strip()),
                 code=sum(1 for l in code_lines if l.strip()),
                 sorry=len(re.findall(r"(?<![A-Za-z0-9_'.])sorry(?![A-Za-z0-9_'])", code)),
                 axioms=sum(1 for d in decls if d["kind"] == "axiom"))
    return decls, stats, code_lines, raw_lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("--comparator", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--label", default="")
    a = ap.parse_args()
    t0 = time.time()
    os.makedirs(a.out, exist_ok=True)
    root = os.path.abspath(a.root)
    files = []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(".") and d not in ("build", "lake-packages")]
        for f in fn:
            if f.endswith(".lean"):
                files.append(os.path.relpath(os.path.join(dp, f), root))
    files.sort()
    all_decls, per_file, code_of, raw_of = [], {}, {}, {}
    for rel in files:
        d, s, c, r = scan_file(os.path.join(root, rel), rel)
        all_decls += d; per_file[rel] = s; code_of[rel] = c; raw_of[rel] = r
    # inventory by folder (first two path components)
    def folder(rel):
        parts = rel.split("/")
        return "/".join(parts[:2]) if len(parts) > 2 else (parts[0] if len(parts) > 1 else ".")
    inv = collections.defaultdict(lambda: dict(files=0, lines=0, nonblank=0, code=0, sorry=0, axioms=0))
    for rel, s in per_file.items():
        f = inv[folder(rel)]; f["files"] += 1
        for k in ("lines", "nonblank", "code", "sorry", "axioms"): f[k] += s[k]
    totals = {k: sum(s[k] for s in per_file.values()) for k in ("lines", "nonblank", "code", "sorry", "axioms")}
    totals["files"] = len(files)
    json.dump(dict(totals=totals, folders=dict(sorted(inv.items()))), open(os.path.join(a.out, "inventory.json"), "w"), indent=1)

    # trusted surface
    comp = json.load(open(os.path.join(root, a.comparator)))
    def resolve(mod):
        rel = mod.replace(".", "/") + ".lean"
        if rel in per_file: return rel
        cands = sorted(f for f in per_file if f.endswith("/" + rel))
        return cands[0] if cands else rel
    chal = resolve(comp["challenge_module"])
    sol = resolve(comp["solution_module"])
    def find_mod2(m):
        rel = m.replace(".", "/") + ".lean"
        if rel in per_file: return rel
        c = sorted(f for f in per_file if f.endswith("/" + rel))
        return c[0] if c else None
    trusted_files = [chal] + [x for x in (find_mod2(m) for m in re.findall(r"(?m)^import\s+(\S+)", "\n".join(code_of[chal]))) if x]
    names = comp.get("theorem_names", []) + comp.get("definition_names", [])
    surf = []
    by_name = collections.defaultdict(list)
    for d in all_decls: by_name[d["name"]].append(d)
    for nm in names:
        hits = [d for d in by_name.get(nm, []) if d["file"] == chal]
        if not hits:
            hits = [d for d in all_decls if d["file"] == chal and d["name"].endswith("." + nm)]
        if hits:
            d = hits[0]; raw = raw_of[chal]
            start, stop = d["line"] - 1, d["end"]
            raw_stmt = "\n".join(raw[start:stop])
            code_stmt = "\n".join(code_of[chal][start:stop])
            # Masked comments preserve offsets into the original declaration.
            proof = re.search(r":=\s*(?:by|sorry)(?![\w'!?])", code_stmt)
            stmt = raw_stmt[:proof.start()].strip() if proof else raw_stmt.strip()
            # docstring text
            j, doc = d["line"] - 2, []
            while j >= 0 and not raw[j].strip().startswith("/--"):
                doc.insert(0, raw[j]); j -= 1
                if d["line"] - 2 - j > 60: doc = []; break
            if j >= 0 and d["doc"]: doc.insert(0, raw[j])
            surf.append(dict(name=nm, found=True, line=d["line"], statement=stmt,
                             docstring="\n".join(doc).strip() if d["doc"] else ""))
        else:
            surf.append(dict(name=nm, found=False))
    chal_decls = [d for d in all_decls if d["file"] == chal]
    surface = dict(challenge=chal, solution=sol, comparator_names=len(names),
                   found=sum(s["found"] for s in surf),
                   challenge_theorems=sum(d["kind"] in ("theorem", "lemma") for d in chal_decls),
                   challenge_definitions=sum(d["kind"] in ("def", "abbrev", "structure", "inductive") for d in chal_decls),
                   challenge_sorry=per_file.get(chal, {}).get("sorry"),
                   permitted_axioms=comp.get("permitted_axioms", []),
                   sorry_outside_challenge={r: s["sorry"] for r, s in per_file.items()
                                            if s["sorry"] and not (r == chal or r.startswith(comp["challenge_module"] + "/"))},
                   axiom_declarations=totals["axioms"], statements=surf)
    json.dump(surface, open(os.path.join(a.out, "surface.json"), "w"), indent=1)

    # exact file-level import closure from the solution module (what Lean actually loads)
    mod_of = {f[:-5].replace("/", "."): f for f in per_file}
    def find_mod(m):
        if m in mod_of: return mod_of[m]
        for k, f in mod_of.items():
            if k.endswith("." + m): return f
        return None
    imports = {}
    for f in per_file:
        imports[f] = [x for x in (find_mod(m) for m in re.findall(r"(?m)^import\s+(\S+)", "\n".join(code_of[f]))) if x]
    closure, stack = {sol}, [sol]
    while stack:
        x = stack.pop()
        for y in imports.get(x, []):
            if y not in closure: closure.add(y); stack.append(y)
    closure_lines = sum(per_file[f]["code"] for f in closure)
    # declarations and graph
    proj = [d for d in all_decls if d["name"] and d["file"] != chal and d["kind"] != "example"]
    # library = project code outside the trusted and solution files (challenge*, solution*, files the challenge imports)
    cmod, smod = comp["challenge_module"], comp["solution_module"]
    def is_wrapper(f):
        return f in trusted_files or f == sol or f.startswith(chal[:-5]) or f.startswith(sol[:-5] + "/")
    json.dump(proj, open(os.path.join(a.out, "decls.json"), "w"))
    suffix = collections.defaultdict(set)
    for idx, d in enumerate(proj):
        parts = d["name"].split(".")
        for k in range(len(parts)):
            suffix[".".join(parts[k:])].add(idx)
    edges = [set() for _ in proj]
    for idx, d in enumerate(proj):
        body = " ".join(code_of[d["file"]][d["line"] - 1:d["end"]])
        for tok in set(IDENT.findall(body)):
            for tgt in suffix.get(tok, ()):
                if tgt != idx and proj[tgt]["file"] in closure: edges[idx].add(tgt)
    roots = [i for i, d in enumerate(proj) if d["file"] == sol]
    seen, stack = set(roots), list(roots)
    while stack:
        x = stack.pop()
        for y in edges[x]:
            if y not in seen: seen.add(y); stack.append(y)
    # loose variant: also match the last component of every dotted token (catches h.foo dot-notation; more collisions)
    edges_loose = [set(e) for e in edges]
    for idx, d in enumerate(proj):
        body = " ".join(code_of[d["file"]][d["line"] - 1:d["end"]])
        for tok in set(IDENT.findall(body)):
            for part in tok.split(".")[1:]:
                for tgt in suffix.get(part, ()):
                    if tgt != idx and proj[tgt]["file"] in closure: edges_loose[idx].add(tgt)
    seen_l, stack = set(roots), list(roots)
    while stack:
        x = stack.pop()
        for y in edges_loose[x]:
            if y not in seen_l: seen_l.add(y); stack.append(y)
    reach_by_folder = collections.Counter(); size_by_folder = collections.Counter()
    for i, d in enumerate(proj):
        sz = d["code"]
        size_by_folder[folder(d["file"])] += sz
        if i in seen: reach_by_folder[folder(d["file"])] += sz
    kinds = collections.Counter(d["kind"] for d in proj)
    lib = [d for d in proj if not is_wrapper(d["file"])]
    lib_kinds = collections.Counter(d["kind"] for d in lib)
    decl_lines = lambda S: sum(proj[i]["code"] for i in S)
    all_lines = totals["code"]  # shares are of all code lines, the same unit as the import closure
    graph = dict(declarations=len(proj), edges=sum(len(e) for e in edges), roots=len(roots), reachable=len(seen),
                 reachable_share=round(len(seen) / max(1, len(proj)), 4),
                 reachable_loose=len(seen_l), reachable_loose_share=round(len(seen_l) / max(1, len(proj)), 4),
                 reachable_line_share=round(decl_lines(seen) / max(1, all_lines), 4),
                 reachable_loose_line_share=round(decl_lines(seen_l) / max(1, all_lines), 4),
                 import_closure_files=len(closure), import_closure_code_lines=closure_lines,
                 import_closure_file_share=round(len(closure) / max(1, len(per_file)), 4),
                 reachable_lines_by_folder=dict(reach_by_folder), lines_by_folder=dict(size_by_folder),
                 kinds=dict(kinds),
                 docstring_share=round(sum(d["doc"] for d in proj) / max(1, len(proj)), 4),
                 docstring_share_theorems=round(sum(d["doc"] for d in proj if d["kind"] in ("theorem", "lemma"))
                                                / max(1, sum(d["kind"] in ("theorem", "lemma") for d in proj)), 4))
    json.dump(graph, open(os.path.join(a.out, "graph.json"), "w"), indent=1)

    # statement cards
    with open(os.path.join(a.out, "cards.md"), "w") as fh:
        fh.write(f"# Statement cards: {a.label or os.path.basename(root)}\n\n")
        fh.write("Generated by lucid_extract.py from the trusted statement file. The Lean statement and docstring are copied from "
                 "the source; the four slots below them are filled by a human or a model, and every claim in them carries an evidence tag "
                 "([L] checked in Lean, [O] from a human outline, [N] from the author's note, [C] computed here, [I] interpretation).\n\n")
        for s in surf:
            fh.write(f"## `{s['name']}`\n\n")
            if not s.get("found"):
                fh.write("*Not found in the challenge file.*\n\n"); continue
            fh.write(f"Source: `{chal}`, line {s['line']}.\n\n")
            if s["docstring"]:
                fh.write("**Docstring (author's informal account)**\n\n```\n" + s["docstring"] + "\n```\n\n")
            fh.write("**Lean statement**\n\n```lean\n" + s["statement"] + "\n```\n\n")
            # unfold names defined in the trusted files (the challenge file and the files it imports)
            tdefs = {}
            for d in all_decls:
                if d["file"] in trusted_files and d["kind"] in ("def", "abbrev", "structure", "inductive") and d["name"]:
                    tdefs[d["name"]] = d; tdefs.setdefault(d["name"].split(".")[-1], d)
            todo = list(IDENT.findall(s["statement"].split(":", 1)[-1])); shown = []
            while todo:   # unfold through every definition in the trusted files, transitively
                nm = todo.pop(0); d = tdefs.get(nm)
                if not d or d["name"] in shown: continue
                shown.append(d["name"])
                body = "\n".join(raw_of[d["file"]][d["line"] - 1:d["end"]]).strip()
                fh.write(f"**Definition `{d['name']}`** (`{d['file']}`, line {d['line']})\n\n```lean\n" + body + "\n```\n\n")
                todo += IDENT.findall(" ".join(code_of[d["file"]][d["line"] - 1:d["end"]]).split(":=", 1)[-1] + " "
                                      + " ".join(code_of[d["file"]][d["line"] - 1:d["end"]]).split(":=", 1)[0].split(d["short"], 1)[-1])
            for slot in ("Formal statement in standard notation", "Every symbol defined", "Plain-language statement",
                         "What it does not say"):
                fh.write(f"**{slot}:** _to fill_\n\n")
    summary = dict(label=a.label, files=totals["files"], lines=totals["lines"], nonblank=totals["nonblank"],
                   code=totals["code"], declarations=len(proj), theorems=kinds.get("theorem", 0) + kinds.get("lemma", 0),
                   definitions=kinds.get("def", 0) + kinds.get("abbrev", 0), surface_statements=len(names),
                   library_theorems=lib_kinds.get("theorem", 0) + lib_kinds.get("lemma", 0),
                   wrapper_files=sorted(f for f in per_file if is_wrapper(f)),
                   surface_found=surface["found"], challenge_sorry=surface["challenge_sorry"],
                   sorry_elsewhere=sum(surface["sorry_outside_challenge"].values()), axioms=totals["axioms"],
                   reachable=len(seen), reachable_share=graph["reachable_share"],
                   reachable_loose=len(seen_l), reachable_loose_share=graph["reachable_loose_share"],
                   reachable_line_share=graph["reachable_line_share"], reachable_loose_line_share=graph["reachable_loose_line_share"],
                   import_closure_files=len(closure), import_closure_file_share=graph["import_closure_file_share"],
                   docstring_share=graph["docstring_share"], seconds=round(time.time() - t0, 1))
    json.dump(summary, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
