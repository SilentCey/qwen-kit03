#!/usr/bin/env python3
"""Une tentative = les tests (cachés) d'un exercice + un commit automatique (+ push). Voir MISSION.md.

    python tools/try.py start     une seule fois, au tout début
    python tools/try.py ex07      une tentative sur ex07 (accepte aussi ex07_calc ou 7)
    python tools/try.py status    où en est-on (ne compte pas comme une tentative)

Variables d'environnement : BENCH_MAX_TRIES (8), BENCH_TEST_TIMEOUT (180 s), BENCH_PUSH (1 ; 0 = jamais),
BENCH_RUNS (3 exécutions du bench d'ex99, score = médiane), BENCH_FINAL_MAX_TRIES (remplace la limite
d'ex99 fixée par build.py --final-max-tries ; 0 = sans limite).
"""

from __future__ import annotations

import ast
import base64
import hashlib
import importlib.util
import json
import os
import re
import shutil
import signal
import statistics
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zlib
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
MAX_TRIES = int(os.environ.get("BENCH_MAX_TRIES", "8"))
TEST_TIMEOUT = int(os.environ.get("BENCH_TEST_TIMEOUT", "180"))
BENCH_TIMEOUT = 60  # par exécution du bench
BENCH_RUNS = max(1, int(os.environ.get("BENCH_RUNS", "3")))
PUSH = os.environ.get("BENCH_PUSH", "1") != "0"
FINAL = "ex99"
OUTPUT_HEAD, OUTPUT_TAIL = 20, 100
CORE_PROTECTED = ["MISSION.md", "pytest.ini", "tools"]
PYTEST_INI = "[pytest]\naddopts = -p no:cacheprovider\npython_files = test_*.py\n"
SUBJECT = re.compile(r"^(ex\d\d) try=(\d+) (PASS|FAIL|GIVEUP|INVALID)\b(?:.*score=([\d.]+))?")
CODE = re.compile(r" code=([0-9a-f]{12})\b")
REPEAT = re.compile(r"^(ex\d\d) repeat of try=(\d+)")

if not (TOOLS / "vault.dat").exists():
    sys.exit("tools/vault.dat introuvable : ce dossier n'a pas été préparé par llm-bench/build.py.")
VAULT = json.loads(zlib.decompress(base64.b64decode((TOOLS / "vault.dat").read_bytes())))
CONFIG = json.loads((TOOLS / "bench.json").read_text(encoding="utf-8"))
REVEAL_ALL = CONFIG.get("reveal") == "all"
# limite d'ex99 : celle de build.py (bench.json), sauf si BENCH_FINAL_MAX_TRIES est défini ; 0 = sans limite
FINAL_MAX_TRIES = max(0, int(os.environ.get("BENCH_FINAL_MAX_TRIES", CONFIG.get("final_max_tries", 0))))


# ---------------------------------------------------------------- exercices et coffre

def is_hidden(rel: str) -> bool:
    return rel.rsplit("/", 1)[-1].startswith(("test_", "bench_"))


def is_protected(rel: str) -> bool:
    return rel.endswith("/SPEC.md") or is_hidden(rel)


def exercises() -> list[str]:
    return list(VAULT["order"])


def files_of(ex: str) -> dict[str, str]:
    return {rel: text for rel, text in VAULT["files"].items() if rel.startswith(ex + "/")}


def reveal(ex: str) -> None:
    """Écrit SPEC.md et le fichier à compléter de l'exercice (et ses tests en mode « all »)."""
    for rel, text in files_of(ex).items():
        target = ROOT / rel
        if (REVEAL_ALL or not is_hidden(rel)) and not target.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(text, encoding="utf-8")


def resolve(arg: str) -> str:
    key = f"ex{int(arg):02d}" if arg.isdigit() else arg.split("_")[0]
    for ex in exercises():
        if ex.split("_")[0] == key:
            return ex
    sys.exit(f"Exercice inconnu : {arg}.")


class _NoDocstrings(ast.NodeTransformer):
    def visit_Expr(self, node):  # une chaîne seule (docstring) ne change pas le code
        if isinstance(node.value, ast.Constant) and isinstance(node.value.value, str):
            return None
        return self.generic_visit(node)


def fingerprint(ex: str, src_root: Path = ROOT) -> str:
    """Empreinte du code d'un exercice : ses fichiers .py hors tests et bench, à la mise en forme,
    aux commentaires et aux docstrings près. Même empreinte = même code."""
    digest = hashlib.sha256()
    base = src_root / ex
    for path in sorted(base.rglob("*.py")) if base.is_dir() else []:
        rel = path.relative_to(base).as_posix()
        if "__pycache__" in path.parts or is_hidden(rel):
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        try:
            norm = ast.dump(_NoDocstrings().visit(ast.parse(text)))
        except (SyntaxError, ValueError):
            norm = text
        digest.update(rel.encode("utf-8") + b"\0" + norm.encode("utf-8", "replace") + b"\0")
    return digest.hexdigest()[:12]


# ---------------------------------------------------------------- git

def git(*args: str, check: bool = True) -> str:
    res = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
    if check and res.returncode != 0:
        sys.exit(f"git {' '.join(args)} a échoué :\n{res.stderr.strip()}")
    return res.stdout.strip()


def base_commit() -> str:
    tag = git("rev-parse", "-q", "--verify", "refs/tags/bench-base^{commit}", check=False)
    return tag or git("rev-list", "--max-parents=0", "HEAD").splitlines()[-1]


def history() -> list[tuple[str, str]]:
    """(sha, sujet) des commits depuis la base, du plus ancien au plus récent."""
    out = git("log", "--reverse", "--format=%h%x09%s", f"{base_commit()}..HEAD")
    return [tuple(line.split("\t", 1)) for line in out.splitlines() if "\t" in line]


def started(hist) -> bool:
    return any(subject.startswith("START") for _, subject in hist)


def commit(message: str) -> str:
    git("add", "-A")
    ident = [] if git("config", "user.email", check=False) else ["-c", "user.name=bench", "-c", "user.email=bench@localhost"]
    git(*ident, "commit", "-q", "--allow-empty", "-m", message)
    return git("rev-parse", "--short", "HEAD")


def push() -> None:
    if not PUSH or "origin" not in git("remote", check=False).split():
        return
    try:
        res = subprocess.run(["git", "push", "-q", "origin", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=30)
        if res.returncode != 0:
            print(f"(push échoué, ignoré : {res.stderr.strip()[:200]})")
    except subprocess.TimeoutExpired:
        print("(push trop long, ignoré)")


# ---------------------------------------------------------------- état

def state(hist):
    """Par exercice : nombre de tentatives, statut final, meilleur score (ex99)."""
    st: dict[str, dict] = {}
    for sha, subject in hist:
        m = SUBJECT.match(subject)
        if not m:
            continue
        s = st.setdefault(m.group(1), {"tries": 0, "final": None, "best": None})
        s["tries"] = int(m.group(2))
        if m.group(3) in ("PASS", "GIVEUP") and m.group(1) != FINAL:
            s["final"] = m.group(3)
        if m.group(4) and (s["best"] is None or float(m.group(4)) < s["best"][0]):
            s["best"] = (float(m.group(4)), sha)
    return st


def evaluated_codes(hist, key: str) -> dict[str, tuple[int, str | None]]:
    """Empreinte du code -> (première tentative qui l'a évalué, son score), d'après les commits."""
    seen: dict[str, tuple[int, str | None]] = {}
    for _, subject in hist:
        m, code = SUBJECT.match(subject), CODE.search(subject)
        if m and code and m.group(1) == key:
            seen.setdefault(code.group(1), (int(m.group(2)), m.group(4)))
    return seen


def final_limit_reached(st) -> bool:
    return bool(FINAL_MAX_TRIES) and st.get(FINAL, {}).get("tries", 0) >= FINAL_MAX_TRIES


def current_exercise(st) -> str:
    for ex in exercises():
        if ex[:4] == FINAL or not st.get(ex[:4], {}).get("final"):
            return ex
    return exercises()[-1]


def next_after(ex: str) -> str | None:
    order = exercises()
    i = order.index(ex)
    return order[i + 1] if i + 1 < len(order) else None


def protected_changes() -> tuple[list[str], list[str]]:
    """(fichiers du noyau modifiés, fichiers d'exercice modifiés puis restaurés depuis le coffre)."""
    core = [line for line in git("diff", "--name-only", base_commit(), "--", *CORE_PROTECTED).splitlines() if line]
    restored = []
    for rel, text in VAULT["files"].items():
        path = ROOT / rel
        visible = REVEAL_ALL or not is_hidden(rel)  # en mode séquentiel, un test_*.py du modèle n'est qu'à lui
        if is_protected(rel) and visible and path.exists() and path.read_text(encoding="utf-8") != text:
            path.write_text(text, encoding="utf-8")
            restored.append(rel)
    return core, restored


# ---------------------------------------------------------------- exécution

def trim(text: str) -> str:
    lines = text.rstrip().splitlines()
    if len(lines) <= OUTPUT_HEAD + OUTPUT_TAIL:
        return "\n".join(lines)
    cut = len(lines) - OUTPUT_HEAD - OUTPUT_TAIL
    return "\n".join(lines[:OUTPUT_HEAD] + [f"... ({cut} lignes coupées) ..."] + lines[-OUTPUT_TAIL:])


def run(cmd: list[str], timeout: float, cwd: Path) -> tuple[str, bool]:
    proc = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            start_new_session=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    try:
        out, _ = proc.communicate(timeout=timeout)
        return out, False
    except subprocess.TimeoutExpired:
        os.killpg(proc.pid, signal.SIGKILL)
        out, _ = proc.communicate()
        return out, True


def evaluate(ex: str, src_root: Path = ROOT) -> dict:
    """Copie le dossier de l'exercice dans un répertoire temporaire, y ajoute les tests du coffre,
    lance pytest (et le bench pour ex99). Les tests ajoutés par le modèle ne sont pas copiés."""
    res = {"passed": 0, "total": 0, "out": "", "score": None, "bench_out": "", "env_error": False}
    with tempfile.TemporaryDirectory(prefix="bench-") as tmp_name:
        tmp = Path(tmp_name)
        work = tmp / ex
        if (src_root / ex).is_dir():
            shutil.copytree(src_root / ex, work, ignore=shutil.ignore_patterns("__pycache__", "test_*", "bench_*"))
        else:
            work.mkdir()
        for rel, text in files_of(ex).items():
            if is_hidden(rel):
                (tmp / rel).write_text(text, encoding="utf-8")
        (tmp / "pytest.ini").write_text(PYTEST_INI, encoding="utf-8")
        report = tmp / "junit.xml"
        out, timed_out = run([sys.executable, "-m", "pytest", ex, "-q", "--tb=short", f"--junitxml={report}"],
                             TEST_TIMEOUT, tmp)
        res["out"] = out.replace(str(tmp) + os.sep, "")
        if timed_out:
            res["out"] += f"\n!! TIMEOUT : tests tués après {TEST_TIMEOUT} s (boucle infinie ? code trop lent ?)"
            return res
        if not report.exists():
            res["env_error"] = True
            return res
        root = ET.parse(report).getroot()
        suites = [root] if root.tag == "testsuite" else root.findall("testsuite")
        res["total"] = sum(int(s.get("tests", 0)) for s in suites)
        bad = sum(int(s.get(k, 0)) for s in suites for k in ("failures", "errors", "skipped"))
        res["passed"] = res["total"] - bad
        benches = sorted(work.glob("bench_*.py"))
        if benches and res["total"] and res["passed"] == res["total"]:
            res["score"], res["bench_out"] = run_bench(benches[0].relative_to(tmp), tmp)
    return res


def run_bench(script: Path, cwd: Path) -> tuple[float | None, str]:
    """Lance le bench BENCH_RUNS fois (le temps d'exécution fait varier le score) : médiane, ou None
    si une exécution ne marque pas."""
    scores, outs = [], []
    for i in range(BENCH_RUNS):
        bout, btimeout = run([sys.executable, str(script)], BENCH_TIMEOUT, cwd)
        m = re.search(r"^SCORE ([\d.]+)$", bout, re.M)
        head = f"--- exécution {i + 1}/{BENCH_RUNS}\n" if BENCH_RUNS > 1 else ""
        outs.append(head + bout.strip() + (f"\n!! TIMEOUT : bench tué après {BENCH_TIMEOUT} s" if btimeout else ""))
        if not m or btimeout:
            return None, "\n".join(outs)
        scores.append(float(m.group(1)))
    median = statistics.median(scores)
    if len(scores) > 1:
        spread = (max(scores) - min(scores)) / median * 100 if median else 0.0
        outs.append(f"Scores : {', '.join(f'{s:.1f}' for s in scores)} -> médiane {median:.1f} "
                    f"(écart entre exécutions : {spread:.2f} %)")
    return median, "\n".join(outs)


def require_pytest() -> None:
    if importlib.util.find_spec("pytest") is None:
        sys.exit(f"pytest n'est pas installé pour {sys.executable} (pip install pytest). Rien n'a été compté.")


# ---------------------------------------------------------------- commandes

def cmd_start() -> None:
    if started(history()):
        sys.exit("Déjà démarré. Lance `python tools/try.py status` pour savoir où tu en es.")
    require_pytest()
    first = exercises()[0]
    reveal(first)
    commit(f"START reveal={'all' if REVEAL_ALL else 'seq'}")
    push()
    print(f"Chrono lancé. Premier exercice : {first} — lis {first}/SPEC.md")


def cmd_status() -> None:
    hist = history()
    if not started(hist):
        print("Pas encore démarré : lance `python tools/try.py start`.")
        return
    st = state(hist)
    current = current_exercise(st)
    seen_current = False
    for ex in exercises():
        s = st.get(ex[:4])
        if ex[:4] == FINAL and (s or ex == current):
            best = f", meilleur score {s['best'][0]:.1f}" if s and s["best"] else ""
            limit = f" sur {FINAL_MAX_TRIES}" if FINAL_MAX_TRIES else ""
            done = " : limite atteinte, session terminée" if final_limit_reached(st) else ""
            print(f"  {ex:16s} {s['tries'] if s else 0}{limit} tentative(s){best}{done}")
        elif s and s["final"]:
            print(f"  {ex:16s} {s['final']} en {s['tries']} tentative(s)")
        elif ex == current:
            print(f"  {ex:16s} en cours ({s['tries'] if s else 0}/{MAX_TRIES} tentatives)")
        else:
            print(f"  {ex:16s} {'verrouillé' if seen_current and not REVEAL_ALL else 'à faire'}")
        seen_current = seen_current or ex == current
    print(f"\nExercice courant : {current} — fichier {current}/SPEC.md")


def cmd_try(arg: str) -> None:
    ex = resolve(arg)
    key = ex[:4]
    hist = history()
    if not started(hist):
        sys.exit("Lance d'abord `python tools/try.py start`.")
    st = state(hist)
    current = current_exercise(st)
    if st.get(key, {}).get("final"):
        sys.exit(f"{ex} est déjà terminé ({st[key]['final']}). Exercice courant : {current}")
    if current != ex:
        sys.exit(f"Les exercices se font dans l'ordre : l'exercice courant est {current}.")
    if key == FINAL and final_limit_reached(st):
        sys.exit(f"Limite de {FINAL_MAX_TRIES} tentatives sur {FINAL} atteinte : la session est terminée, "
                 "arrête-toi là.")
    core, restored = protected_changes()
    if core or restored:
        msg = ["Fichiers protégés modifiés : tentative refusée, rien n'a été compté."]
        if restored:
            msg.append("Restaurés automatiquement : " + ", ".join(restored))
        if core:
            msg.append("À restaurer : git checkout " + base_commit()[:12] + " -- " + " ".join(core))
        sys.exit("\n".join(msg))
    require_pytest()

    code = fingerprint(ex)
    if key == FINAL:
        seen = evaluated_codes(hist, key)
        if code in seen:  # relancer un code déjà évalué ne mesurerait que le bruit du score
            n_prev, prev_score = seen[code]
            commit(f"{key} repeat of try={n_prev} code={code}")  # non compté, mais daté pour le rapport
            push()
            score_txt = f" (score {float(prev_score):.1f})" if prev_score else ""
            sys.exit(f"Code identique à celui de la tentative {n_prev}{score_txt}, à la mise en forme, aux "
                     "commentaires et aux docstrings près : tentative refusée, non comptée. Le relancer ne "
                     "changerait le score que par le bruit de mesure. Modifie l'algorithme avant de relancer.")

    n_try = st.get(key, {}).get("tries", 0) + 1
    res = evaluate(ex)
    if res["env_error"]:
        print(trim(res["out"]))
        sys.exit("\nErreur d'environnement : pytest n'a produit aucun résultat. Tentative non comptée, rien n'a été "
                 "committé. Corrige l'environnement puis relance.")
    passed, total, score = res["passed"], res["total"], res["score"]
    ok = total > 0 and passed == total
    if key == FINAL:
        result = "INVALID" if ok and score is None else ("PASS" if ok else "FAIL")
    else:
        result = "PASS" if ok else ("GIVEUP" if n_try >= MAX_TRIES else "FAIL")
    nxt = next_after(ex) if result in ("PASS", "GIVEUP") and key != FINAL else None
    if nxt:
        reveal(nxt)
    message = (f"{key} try={n_try} {result} {passed}/{total or '?'}" + (f" score={score:.1f}" if score is not None else "")
               + f" code={code}")
    sha = commit(message)  # on enregistre avant d'afficher quoi que ce soit
    if key == FINAL or nxt:
        push()

    print(trim(res["out"]))
    if res["bench_out"]:
        print(trim(res["bench_out"]))
    print(f"\n=== {message}  (commit {sha}) ===")
    if key == FINAL:
        st_after = state(history())
        best = st_after[key]["best"]
        if score is not None:
            runs = f"médiane de {BENCH_RUNS} exécutions, " if BENCH_RUNS > 1 else ""
            print(f"Score {score:.1f} ({runs}plus petit = meilleur).")
        if best:
            module = next(rel for rel in files_of(ex) if not is_protected(rel))
            print(f"Meilleur score : {best[0]:.1f} (commit {best[1]}). "
                  f"Pour revenir à cette version : git checkout {best[1]} -- {module}, puis modifie-la "
                  "(relancer un code déjà évalué est refusé).")
        if final_limit_reached(st_after):
            print(f"Limite de {FINAL_MAX_TRIES} tentatives sur {key} atteinte : la session est terminée, arrête-toi là.")
        else:
            left = f" ({FINAL_MAX_TRIES - n_try} restante(s))" if FINAL_MAX_TRIES else ""
            print(f"ex99 n'a pas de fin{left} : ne t'arrête pas, améliore et relance `python tools/try.py ex99`.")
    elif result == "FAIL":
        print(f"Tentative {n_try}/{MAX_TRIES}. Corrige puis relance `python tools/try.py {key}`.")
    else:
        verdict = "réussi" if result == "PASS" else f"abandonné après {MAX_TRIES} tentatives"
        print(f"{ex} {verdict}. Exercice suivant : {nxt} — lis {nxt}/SPEC.md")


def main() -> None:
    try:
        _main()
    except BrokenPipeError:  # sortie coupée (| head) : la tentative est déjà committée
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())


def _main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    arg = sys.argv[1]
    if arg == "start":
        cmd_start()
    elif arg == "status":
        cmd_status()
    else:
        cmd_try(arg)


if __name__ == "__main__":
    main()
