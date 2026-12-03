#!/usr/bin/env python3
"""lucid_check.py: checks a written explanation of a Lean development against the LUCID rules that can be
counted (C4 citations, I1 coverage of the trusted statements, I2 reading level by layer, I3 evidence tags).

Run lucid_extract.py on the repository first; this script reads its decls.json and surface.json.

Usage:
  python3 lucid_check.py --extract OUTDIR --repo ROOT FILE [FILE ...]
  python3 lucid_check.py --extract OUTDIR --repo ROOT --layer school=school.md --layer specialist=a.tex,b.tex
Options:
  --ignore NAME[,NAME]   tokens to treat as "not a Lean name" (commands, product names)
  --json PATH            where to write the full result (default: OUTDIR/check.json)
  --strict               exit with status 1 for unresolved or ambiguous citations or incomplete statement coverage

Explanations may be Markdown (.md) or LaTeX (.tex). Lean names are read from inline code in Markdown and from
\\texttt{}, \\lean{} and \\leantag{} in LaTeX. Fenced code blocks and code listings are not checked.
Evidence tags are [L] [O] [N] [C] [I] in Markdown, and \\tL ... \\tI or \\tg{L} ... in LaTeX.

The checks measure form, not understanding. Only a reader study (rule D5) measures understanding.
"""
import argparse, collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from lucid_extract import strip_comments  # noqa: E402

TAGS = ["L", "O", "N", "C", "I"]
SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
CORE = {"propext", "Quot.sound", "Classical.choice", "sorry", "sorryAx", "Lean.ofReduceBool"}
LABEL = re.compile(r"\b(?:lem|thm|prop|def|sec|eq|cor|rem|fig|tab|app|step)\:[\w\-]+")
NON_LEAN_EXT = (".py", ".json", ".md", ".tex", ".txt", ".csv", ".sh", ".toml", ".yaml", ".yml", ".pdf", ".html")


# ---------- reading the explanation ----------

def is_tex(path):
    return path.endswith(".tex")


def strip_code_blocks(text, tex):
    if tex:
        return re.sub(r"\\begin\{(lstlisting|verbatim|minted)\}.*?\\end\{\1\}", " ", text, flags=re.S)
    return re.sub(r"(?ms)^(```|~~~).*?^\1\s*$", " ", text)


def lean_names(text, tex):
    text = strip_code_blocks(text, tex)
    if tex:
        raw = (re.findall(r"\\texttt\{((?:[^{}]|\{[^{}]*\})*)\}", text)
               + re.findall(r"\\leantag\{((?:[^{}]|\{[^{}]*\})*)\}", text)
               + re.findall(r"\\lean\{((?:[^{}]|\{[^{}]*\})*)\}", text))
        raw = [LABEL.sub(" ", r).replace("\\_", "_").replace("\\textsubscript{", "").replace("}", "").replace("{", "")
               for r in raw]
    else:
        raw = re.findall(r"(?<!`)`([^`\n]+)`(?!`)", text)
    out = []
    for r in raw:
        for tok in re.split(r"[\s,:]+", r):
            tok = tok.strip(".()")
            if re.fullmatch(r"[^\W\d][\w'.*/\-]*", tok) and len(tok) > 1:
                out.append(tok)
    return out


def plain_text(text, tex):
    """Prose only: formulas, code, commands and markup removed, for the reading-level estimate."""
    t = strip_code_blocks(text, tex)
    if tex:
        t = re.sub(r"(?m)%.*$", "", t)
        t = re.sub(r"\\begin\{(equation|align|gather|multline|tikzpicture|tabular|figure|table)\*?\}.*?\\end\{\1\*?\}", " ", t, flags=re.S)
        t = re.sub(r"\\\[.*?\\\]", " ", t, flags=re.S)
        t = re.sub(r"\$\$.*?\$\$", " ", t, flags=re.S)
        t = re.sub(r"\$[^$]*\$", " ", t)
        t = re.sub(r"\\(cite|citep|citet|cref|Cref|ref|label|eqref|url|href|input|includegraphics)\*?(\[[^\]]*\])?\{[^}]*\}", " ", t)
        t = re.sub(r"\\(paragraph|section|subsection|caption|footnote)\*?\{([^}]*)\}", r" \2. ", t)
        t = re.sub(r"\\(emph|textbf|textit|texttt|lean)\*?\{([^}]*)\}", r" \2 ", t)
        t = re.sub(r"\\[A-Za-z]+\*?", " ", t)
        t = re.sub(r"[{}~\\]", " ", t)
    else:
        t = re.sub(r"\$\$.*?\$\$", " ", t, flags=re.S)
        t = re.sub(r"\$[^$\n]*\$", " ", t)
        t = re.sub(r"`[^`\n]*`", " ", t)
        t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", t)
        t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
        t = re.sub(r"\[(?:L|O|N|C|I)\]", " ", t)
        t = re.sub(r"(?m)^\s*(#+|>|[-*+]|\d+\.)\s+", "", t)
        t = re.sub(r"(?m)^\s*\|.*\|\s*$", " ", t)
        t = re.sub(r"[*_]{1,3}", "", t)
    return t


def syllables(w):
    w = w.lower().strip(".,;:!?'\"()")
    if not w:
        return 0
    n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1 and not w.endswith("le"):
        n -= 1
    return max(1, n)


def readability(text):
    sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if re.search(r"[A-Za-z]{2,}", s)]
    words = re.findall(r"[A-Za-z][A-Za-z'\-]*", text)
    if not sents or not words:
        return dict(words=0, sentences=0, words_per_sentence=0, fk_grade=None)
    syl = sum(syllables(w) for w in words)
    wps, spw = len(words) / len(sents), syl / len(words)
    return dict(words=len(words), sentences=len(sents), words_per_sentence=round(wps, 1),
                fk_grade=round(0.39 * wps + 11.8 * spw - 15.59, 1))


def tag_counts(text, tex):
    if tex:
        return {t: len(re.findall(r"\\t" + t + r"(?![A-Za-z])", text)) + len(re.findall(r"\\tg\{" + t + r"\}", text))
                for t in TAGS}
    return {t: len(re.findall(r"\[" + t + r"\]", text)) for t in TAGS}


def untagged_paragraphs(text, tex, min_words=40):
    """Paragraphs of at least min_words words of prose that carry no evidence tag (a prompt for rule I3)."""
    pat = r"\\t[LONCI](?![A-Za-z])|\\tg\{[LONCI]\}" if tex else r"\[[LONCI]\]"
    out = []
    for para in re.split(r"\n\s*\n", strip_code_blocks(text, tex)):
        if re.search(pat, para):
            continue
        words = re.findall(r"[A-Za-z][A-Za-z'\-]*", plain_text(para, tex))
        if len(words) >= min_words:
            out.append(" ".join(words[:12]) + " ...")
    return out


# ---------- resolving names against the repository ----------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*")
    ap.add_argument("--extract", required=True, help="output folder of lucid_extract.py")
    ap.add_argument("--repo", required=True, help="root of the Lean repository that was extracted")
    ap.add_argument("--layer", action="append", default=[], help="NAME=path[,path] (repeatable)")
    ap.add_argument("--ignore", default="")
    ap.add_argument("--json")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()

    layers = collections.OrderedDict()
    for spec in a.layer:
        name, _, paths = spec.partition("=")
        layers[name] = [p for p in paths.split(",") if p]
    for f in a.files:
        layers[os.path.splitext(os.path.basename(f))[0]] = [f]
    if not layers:
        ap.error("give at least one explanation file or --layer")

    decls = json.load(open(os.path.join(a.extract, "decls.json")))
    surface = json.load(open(os.path.join(a.extract, "surface.json")))
    names = set(d["name"].translate(SUB) for d in decls if d["name"])
    suffix_matches = collections.defaultdict(set)
    for n in names:
        parts = n.split(".")
        for k in range(1, len(parts)):
            suffix_matches[".".join(parts[k:])].add(n)
    surface_names = [s["name"].translate(SUB) for s in surface["statements"] if s.get("found", True)]
    root = os.path.abspath(a.repo)
    files, lean_rel, code_text = set(), set(), []
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(".") and d not in ("build", "lake-packages")]
        for d in dn:
            files.add(d); files.add(os.path.relpath(os.path.join(dp, d), root))
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), root)
            files.add(f); files.add(rel)
            if f.endswith(".lean"):
                lean_rel.add(rel); lean_rel.add(rel.split("/", 1)[-1])
                code_text.append(strip_comments(open(os.path.join(dp, f), encoding="utf-8", errors="replace").read())[0])
    code_text = "\n".join(code_text)
    ignore = set(x for x in a.ignore.split(",") if x)

    texts = {ln: [(p, open(p, encoding="utf-8").read()) for p in ps] for ln, ps in layers.items()}
    toks = sorted(set(t for ps in texts.values() for p, x in ps for t in lean_names(x, is_tex(p))))

    def classify(t):
        base = t.rstrip("*").rstrip("_")
        if t in ignore or t in ("lean", "Lean", ".lean") or "://" in t or "github.com" in t \
                or t.rstrip("/") == os.path.basename(root):
            return "not a Lean name"
        if t in names: return "declaration"
        matches = suffix_matches.get(t, ())
        if len(matches) > 1: return "ambiguous declaration"
        if len(matches) == 1 or t in surface_names: return "declaration"
        if t in CORE: return "Lean core"
        if "*" in t and any(n.split(".")[-1].startswith(base) for n in names | set(surface_names)):
            return "declaration (pattern)"
        if (t.rstrip("/") in files or t.split("/")[-1] in files or t.lstrip("./") in files or t + ".lean" in files
                or t.replace(".", "/") + ".lean" in lean_rel):
            return "file or folder"
        if "." in t and any(d["short"].translate(SUB) == t.split(".")[-1] and "/".join(t.split(".")[:-1]) in d["file"]
                            for d in decls):
            return "shortened or file-qualified name"
        if re.search(r"(?<![\w.])" + re.escape(t) + r"(?![\w])", code_text):
            return "used by the code, not declared in it"
        if "-" in t or t.lower().endswith(NON_LEAN_EXT):
            return "not a Lean name"   # Lean identifiers carry no hyphens; repository slugs, model names, commands do
        return "unresolved"

    status = {t: classify(t) for t in toks}

    # coverage of the trusted statements (rule I1: every statement gets a card and is shown to the reader)
    alltext = "\n".join(x for ps in texts.values() for _, x in ps).replace("\\_", "_")
    wild = [w.rstrip("*").rstrip("_") for w in toks if w.endswith("*")]
    wb = lambda x: re.search(r"(?<![\w])" + re.escape(x) + r"(?![\w])", alltext) is not None
    cov = {}
    statement_ids = {}
    for s in surface["statements"]:
        typ = s.get("statement", "").split(":", 1)[-1]
        statement_ids[s["name"]] = {i for i in re.findall(r"[^\W\d][\w']+", typ) if len(i) > 12}
    usage = collections.Counter(i for ids in statement_ids.values() for i in ids)
    for s in surface["statements"]:
        name = s["name"]
        if not s.get("found", True):
            cov[name] = "not covered"
            continue
        if wb(name) and status.get(name.translate(SUB)) != "ambiguous declaration" and (
                name.translate(SUB) in names or len(suffix_matches.get(name.translate(SUB), ())) <= 1):
            cov[name] = "named"
        elif any(usage[i] == 1 and wb(i) and status.get(i.translate(SUB)) != "ambiguous declaration"
                 for i in statement_ids[name]):
            cov[name] = "definition reproduced"
        elif any(s["name"].startswith(w) for w in wild): cov[s["name"]] = "wildcard only"
        else: cov[s["name"]] = "not covered"

    lay = {}
    for ln, ps in texts.items():
        r = readability("\n".join(plain_text(x, is_tex(p)) for p, x in ps))
        tc = collections.Counter()
        unt = []
        for p, x in ps:
            tc.update(tag_counts(x, is_tex(p)))
            unt += untagged_paragraphs(x, is_tex(p))
        r["tags"] = {t: tc[t] for t in TAGS}
        r["tags_per_1000_words"] = round(1000 * sum(tc.values()) / r["words"], 1) if r["words"] else 0
        r["untagged_paragraphs"] = len(unt)
        r["untagged_examples"] = unt[:5]
        lay[ln] = r

    res = dict(cited_names=status, cited_counts=dict(collections.Counter(status.values())),
               coverage=dict(collections.Counter(cov.values())), coverage_by_statement=cov, layers=lay)
    out = a.json or os.path.join(a.extract, "check.json")
    json.dump(res, open(out, "w"), indent=1, ensure_ascii=False)

    # report
    unresolved = [t for t, s in status.items() if s == "unresolved"]
    ambiguous = [t for t, s in status.items() if s == "ambiguous declaration"]
    print("# LUCID check\n")
    print(f"## C4 cited Lean names ({len(status)})\n")
    for k, v in sorted(res["cited_counts"].items(), key=lambda kv: -kv[1]):
        print(f"- {k}: {v}")
    if unresolved:
        print("\nUnresolved (check each by hand; fix or remove):", ", ".join(f"`{t}`" for t in unresolved))
    if ambiguous:
        print("\nAmbiguous (cite full declaration names):", ", ".join(f"`{t}`" for t in ambiguous))
    print(f"\n## I1 trusted statements shown to the reader ({len(cov)})\n")
    for k, v in cov.items():
        print(f"- `{k}`: {v}")
    print("\n## I2 and I3 by layer\n")
    print("| Layer | Words | Words/sentence | FK grade | [L] | [O] | [N] | [C] | [I] | Tags/1,000 words | Untagged paragraphs |")
    print("|---|---|---|---|---|---|---|---|---|---|---|")
    for ln, r in lay.items():
        t = r["tags"]
        print(f"| {ln} | {r['words']} | {r['words_per_sentence']} | {r['fk_grade']} | {t['L']} | {t['O']} | {t['N']} | "
              f"{t['C']} | {t['I']} | {r['tags_per_1000_words']} | {r['untagged_paragraphs']} |")
    print(f"\nFull result: {out}")
    print("These checks measure form, not understanding.")
    if a.strict and (unresolved or ambiguous or any(v in ("not covered", "wildcard only") for v in cov.values())):
        sys.exit(1)


if __name__ == "__main__":
    main()
