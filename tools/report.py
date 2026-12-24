#!/usr/bin/env python3
"""Rapport d'une session : durées, tentatives, répétitions, vérification. À lancer à la fin (ou pendant).

    python tools/report.py              écrit report.md et report.csv, affiche le résumé
    python tools/report.py --no-verify  sans relancer les tests des exercices réussis

Les heures sont celles des commits (heure locale), pour recouper avec les relevés GPU.
"""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import io
import re
import subprocess
import sys
import tarfile
import tempfile
from datetime import datetime
from pathlib import Path

_spec = importlib.util.spec_from_file_location("bench_try", Path(__file__).with_name("try.py"))
_try = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_try)
FINAL, ROOT, SUBJECT, VAULT = _try.FINAL, _try.ROOT, _try.SUBJECT, _try.VAULT
CODE, REPEAT = _try.CODE, _try.REPEAT
base_commit, exercises, git = _try.base_commit, _try.exercises, _try.git


def blob_sha(text: str) -> str:
    data = text.encode("utf-8")
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


# fichiers d'exercice que le modèle voit et ne doit pas modifier, avec leur empreinte git
WATCHED = {rel: blob_sha(text) for rel, text in VAULT["files"].items()
           if _try.is_protected(rel) and (_try.REVEAL_ALL or not _try.is_hidden(rel))}


def tampered_at(base: str, sha: str) -> bool:
    if git("diff", "--name-only", base, sha, "--", *_try.CORE_PROTECTED):
        return True
    for line in git("ls-tree", "-r", sha).splitlines():
        meta, path = line.split("\t", 1)
        if path in WATCHED and meta.split()[2] != WATCHED[path]:
            return True
    return False


def hhmmss(seconds: float) -> str:
    seconds = int(round(seconds))
    h, rest = divmod(seconds, 3600)
    return f"{h}:{rest // 60:02d}:{rest % 60:02d}" if h else f"{rest // 60}:{rest % 60:02d}"


def clock(ts: int) -> str:
    return datetime.fromtimestamp(ts).astimezone().isoformat(timespec="seconds")


def verify(sha: str, ex: str) -> bool:
    """Relance les tests (ceux du coffre) sur le contenu exact du commit."""
    archive = subprocess.run(["git", "archive", "--format=tar", sha], cwd=ROOT, capture_output=True, check=True).stdout
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            try:
                tar.extractall(tmp, filter="data")
            except TypeError:  # Python sans le paramètre filter
                tar.extractall(tmp)
        res = _try.evaluate(ex, Path(tmp))
        return not res["env_error"] and res["total"] > 0 and res["passed"] == res["total"]


def main() -> None:
    do_verify = "--no-verify" not in sys.argv
    base = base_commit()
    log = git("log", "--reverse", "--format=%H%x09%ct%x09%s", f"{base}..HEAD")
    commits = [line.split("\t", 2) for line in log.splitlines() if line.count("\t") >= 2]
    if not commits:
        sys.exit("Aucun commit depuis la base : la session n'a pas commencé.")
    dirs = {ex[:4]: ex for ex in exercises()}
    start_subject = next((s for _, _, s in commits if s.startswith("START")), "")
    t_start = int(next((ct for _, ct, s in commits if s.startswith("START")), git("log", "-1", "--format=%ct", base)))
    mode = "tout visible (reveal=all)" if _try.REVEAL_ALL else "séquentiel, tests cachés (reveal=seq)"
    if start_subject == "START":
        mode = "v1 (tout visible)"

    rows, prev_ts, seen_code, tampered, refused = [], t_start, {}, [], {}
    for sha, ct, subject in commits:
        ct = int(ct)
        if tampered_at(base, sha):
            tampered.append(f"{sha[:10]} ({subject[:30]})")
        m = SUBJECT.match(subject)
        if not m:
            rep = REPEAT.match(subject)  # relance refusée par try.py (code inchangé) : non comptée
            if rep:
                refused[rep.group(1)] = refused.get(rep.group(1), 0) + 1
            prev_ts = max(prev_ts, ct)
            continue
        key, n_try, result, score = m.group(1), int(m.group(2)), m.group(3), m.group(4)
        counts = re.search(r" (\d+)/(\S+)", subject)
        code = CODE.search(subject)  # v3 : empreinte du code ; avant : arbre git du dossier
        ident = code.group(1) if code else git("rev-parse", f"{sha}:{dirs.get(key, key)}", check=False)
        repeat = ident in seen_code.setdefault(key, set())
        seen_code[key].add(ident)
        rows.append({
            "commit": sha[:10], "heure": clock(ct), "exercice": key, "tentative": n_try, "resultat": result,
            "tests_ok": counts.group(1) if counts else "", "tests_total": counts.group(2) if counts else "",
            "score": score or "", "secondes_depuis_commit_precedent": ct - prev_ts,
            "secondes_depuis_start": ct - t_start, "code_identique_a_une_tentative_precedente": int(repeat),
            "_ts": ct, "_sha": sha,
        })
        prev_ts = ct

    # Résumé par exercice
    summary, cursor = [], t_start
    for key in sorted({r["exercice"] for r in rows}):
        tries = [r for r in rows if r["exercice"] == key]
        start = cursor
        end = tries[-1]["_ts"]
        line = {
            "ex": dirs.get(key, key), "resultat": tries[-1]["resultat"], "essais": len(tries),
            "repetitions": sum(r["code_identique_a_une_tentative_precedente"] for r in tries) + refused.get(key, 0),
            "duree": hhmmss(end - start), "debut": clock(start), "fin": clock(end), "verifie": "",
        }
        if key == FINAL:
            scores = [float(r["score"]) for r in tries if r["score"]]
            best, improvements = None, 0
            for s in scores:
                if best is None or s < best:
                    best, improvements = s, improvements + 1
            line["resultat"] = f"meilleur {best:.1f} ({improvements} amélioration(s))" if best else "aucun score"
        elif line["resultat"] == "PASS" and do_verify:
            line["verifie"] = "oui" if verify(tries[-1]["_sha"], dirs[key]) else "NON"
        summary.append(line)
        cursor = end

    t_end = rows[-1]["_ts"] if rows else t_start
    regular = [s for s in summary if not s["ex"].startswith(FINAL)]
    md = [
        "# Rapport de session", "",
        f"- Mode : {mode}",
        f"- Début (START) : {clock(t_start)}",
        f"- Dernier commit : {clock(t_end)}  (durée totale {hhmmss(t_end - t_start)})",
        f"- Exercices : {sum(s['resultat'] == 'PASS' for s in regular)} PASS, "
        f"{sum(s['resultat'] == 'GIVEUP' for s in regular)} GIVEUP, {len(rows)} tentatives au total",
        f"- Tentatives avec un code identique à une tentative précédente (signe de boucle) : "
        f"{sum(s['repetitions'] for s in summary)}"
        + (f", dont {sum(refused.values())} relance(s) refusée(s) par try.py et non comptée(s)" if refused else ""),
        f"- Fichiers protégés modifiés : {'NON' if not tampered else 'OUI, commits ' + ', '.join(tampered)}",
        "",
        "| Exercice | Résultat | Essais | Répétitions | Durée | Début | Fin | Vérifié |",
        "|---|---|---|---|---|---|---|---|",
    ]
    md += [f"| {s['ex']} | {s['resultat']} | {s['essais']} | {s['repetitions']} | {s['duree']} | "
           f"{s['debut'][11:19]} | {s['fin'][11:19]} | {s['verifie']} |" for s in summary]
    text = "\n".join(md) + "\n"
    (ROOT / "report.md").write_text(text, encoding="utf-8")
    with open(ROOT / "report.csv", "w", newline="", encoding="utf-8") as fh:
        fields = [k for k in rows[0] if not k.startswith("_")] if rows else []
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)
    print(text)
    print("Écrit : report.md, report.csv (une ligne par tentative)")


if __name__ == "__main__":
    main()
