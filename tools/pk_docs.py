#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""project-knowledge 문서 점검 (pk_docs.py) — 규칙 v2.1

각 프로젝트 저장소의 tools/pk_docs.py 로 복사해 쓴다. 프로젝트에서 고치지 않는다
(새 판은 project-knowledge 스킬의 scripts/pk_docs.py 에서 통째로 바꾼다).
파이썬 3.6 이상 표준 라이브러리만 쓴다. 맥·Windows·리눅스.

  python3 tools/pk_docs.py            시작할 때·커밋 전: 세션마다 읽는 문서의 크기·증감·경고
  python3 tools/pk_docs.py hook       커밋 훅이 부른다: 이번 커밋(staged)의 증감·날짜 제목·중복
  python3 tools/pk_docs.py install    이 저장소·이 기기에 커밋 훅을 넣는다(있는 훅은 덮어쓰지 않음)
  python3 tools/pk_docs.py init --read 파일... --status 파일... --archive 폴더/...
                                      설정(.pk-docs.json)을 만들고 기준 시점을 지금 커밋으로 잡는다
  python3 tools/pk_docs.py baseline   기준 시점을 지금 커밋으로 다시 잡는다
  python3 tools/pk_docs.py rules [--write 파일]
                                      정해진 규칙 블록을 출력하거나 파일에 넣는다(있으면 교체, 없으면 끝에 추가)
  python3 tools/pk_docs.py status-template   상태 문서의 빈 칸 모양을 출력한다
  python3 tools/pk_docs.py links [경로...]    끊긴 상대 링크·없는 앵커를 찾는다
  python3 <스킬>/scripts/pk_docs.py sync [--write]
                                      스킬 경로에서 돌린다: 저장소 tools/ 의 사본(pk_docs.py, records-check.py)을
                                      스킬 판과 비교하고, --write 면 새 판으로 바꾼다(옛 records-check.py 의 상수는
                                      .pk-docs.json 의 records 칸으로 옮긴다. 템플릿 밖 수정이 있으면 바꾸지 않고 알린다)

경고는 판단할 거리를 알려 줄 뿐이다. 한도는 두지 않으며 커밋을 막지 않는다.
"""
import io
import json
import os
import re
import subprocess
import sys
import unicodedata
from datetime import date

VERSION = "2.1"           # 규칙 블록 판
TOOL_VERSION = "2.4.0"    # 스크립트 판(project-knowledge 스킬 판). sync 가 사본의 새·옛 판을 가른다
TOOLS = ("pk_docs.py", "records-check.py")   # 저장소 tools/ 에 복사해 쓰는 스크립트. 프로젝트에서 고치지 않는다
RECORDS_REL = "tools/records-check.py"
# 설정을 파일 안 상수로 고치던 옛 records-check.py 템플릿(상수 줄을 뺀 본문의 sha256 앞 16자리). 이와 같으면 안전하게 옮긴다
LEGACY_RECORDS = {"5fa816464cd5ac01": "v0.1~v2.2", "d4a9adc87e3319d8": "v2.3.0"}
CONFIG = ".pk-docs.json"
HOOK_MARK = "project-knowledge pk_docs hook"
SCRIPT_REL = "tools/pk_docs.py"

RULES = """<!-- project-knowledge 규칙 v2.1 시작: 이 블록은 고쳐 쓰지 않는다. 바꿀 때는 새 판으로 통째로 바꾼다 -->
## 문서 쓰기 규칙 (project-knowledge 규칙 v2.1)
세션마다 읽는 문서(이 지침, 지금 상태, 열린 항목)에는 지금 하는 일에 필요한 것만 둔다.
지난 경과, 끝난 일의 상세, 특정 작업의 긴 절차는 보관 문서에 두고 여기에는 위치만 적는다.
점검 명령: `python3 tools/pk_docs.py` (python3가 없으면 `py -3` 또는 `python`으로 같은 파일을 돌린다)
1. 시작할 때 점검 명령을 돌려 읽을 문서와 크기, 보관 위치를 본다. 경고가 있으면 일을 시작하기 전에 그 부분부터 고친다.
2. 세션마다 읽는 문서에 적기 전에 그 내용이 무엇인지 가른다.
   - 이미 적힌 내용이 바뀐 것 → 그 문장을 고친다. 옛 내용을 두고 덧붙이지 않는다.
   - 새로 정해진 것(결정, 기준, 열린 항목) → 그 주제의 자리 한 곳에 적고, 다른 문서에는 링크만 둔다.
   - 한 일의 경과, 확인 과정, 끝난 항목의 상세 → 여기에 적지 않는다. 커밋 메시지에 적고,
     나중에 찾아볼 내용만 보관 문서에 적는다.
3. 상태 문서에 날짜나 세션 이름의 절을 만들지 않는다. 「지금 상태 / 열린 항목 / 다음 시작점 /
   계속 유효한 결정」 칸을 고쳐 쓰고, 끝난 항목은 지운다. 인수인계를 쓴다는 것은 이 칸을 고친다는 뜻이다.
4. Git이나 스크립트가 아는 값(해시, 건수, 커밋 목록)은 옮겨 적지 않는다.
5. 확인은 종류에 맞게 한다. 스크립트로 판정되는 것은 스크립트로 하고, 배포 뒤에는 배포된 곳에서만
   알 수 있는 것만 본다. 독립 검토는 사실·수치가 바뀐 묶음에 한 번 한다.
6. 사용자가 정한 규칙에서 누가·언제·무엇을 반드시 해야 하는지가 달라지는 수정은, 고치기 전에
   옛 문장과 새 문장을 나란히 보여 주고 승인을 받는다.
7. 커밋 전에 점검 명령을 다시 돌린다(커밋 훅이 설치돼 있으면 커밋할 때 저절로 돈다). 늘었으면 경과가
   쌓인 것은 옮기고, 범위가 넓어져 늘어난 것은 사용자에게 한 줄로 알린다.
8. 확인·조회만 부탁받았더라도 프로젝트와 관련된 새 사실(받은 회신, 확인한 결과, 바뀐 상태)을 확인했으면
   정본과 영향을 받는 문서·웹 기록에 적고 한 줄로 알린다. 출처와 확인 범위를 붙이고, 직접 확인하지 않은 것을
   확인한 것처럼 쓰지 않는다. 답장·신청·결제처럼 바깥으로 나가는 후속 행동만 따로 지시를 받는다.
   「조회만」「고치지 마」라고 했거나 잘못 온 내용으로 보이면 적지 않는다.
<!-- project-knowledge 규칙 v2.1 끝 -->
"""

STATUS_TEMPLATE = """# <주제> 지금 상태
<!-- project-knowledge 상태 문서: 날짜나 세션 이름의 절을 만들지 않는다. 아래 칸을 고쳐 쓴다. 경과는 커밋 메시지로 -->

## 지금 상태
어디까지 왔는지, 진행 중인 일과 막힌 것. 지금 일을 이어가는 데 필요한 지난 사정도 여기에 현재형으로.

## 열린 항목
- 남은 일, 답·확인 대기. 끝나면 지운다. 상세가 길면 주제 문서로 링크.

## 다음 시작점
다음 세션이 처음 할 일과 먼저 읽을 곳.

## 계속 유효한 결정
- 결정과 이유 한 줄, 근거 링크. 바뀌면 그 줄을 고친다.

## 찾아볼 곳
- 보관 문서와 다른 AI·다른 기기의 작업 환경 메모가 어디 있는지 한 줄씩.
"""

STATUS_HEADINGS = ["지금 상태", "열린 항목", "다음 시작점", "계속 유효한 결정"]

BLOCK_RE = re.compile(
    r"<!-- project-knowledge 규칙 v([0-9.]+) 시작.*?-->.*?<!-- project-knowledge 규칙 v\1 끝 -->\n?",
    re.S,
)
DATE_PAT = (
    r"(?:\d{4}\s*[-./년]\s*\d{1,2}\s*[-./월]\s*\d{1,2}"  # 2026-11-27, 2026.11.27, 2026년 11월 27
    r"|\d{1,2}\s*월\s*\d{1,2}\s*일"                     # 11월 27일
    r"|\d{2}\d{2}\d{2}(?:[_-]\d{4})?(?!\d)"             # 261127, 261127_1044
    r"|\d{1,2}/\d{1,2}(?!\d))"                           # 11/27
)
DATE_HEAD_RE = re.compile(
    r"^#{2,6}\s+(?:[\[(]?\s*)?(?:\d+[.)]\s+)?[\[(]?\s*" + DATE_PAT
)
SESSION_HEAD_RE = re.compile(r"^#{2,6}\s+.*(?:세션\s*#?\d+|\d+\s*(?:번째|차)\s*세션|session\s*#?\d+)", re.I)


# ---------------------------------------------------------------- 공통

def setup_stdout():
    for s in (sys.stdout, sys.stderr):
        try:
            s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def git(args, root=None, check=True):
    p = subprocess.Popen(["git", "-c", "core.quotepath=false"] + args, cwd=root,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    out, err = p.communicate()
    if check and p.returncode != 0:
        raise RuntimeError("git %s: %s" % (" ".join(args), err.decode("utf-8", "replace").strip()))
    return out if p.returncode == 0 else None


def repo_root():
    out = git(["rev-parse", "--show-toplevel"], check=False)
    if out is None:
        return None
    return out.decode("utf-8").strip()


def norm_text(b):
    if b is None:
        return None
    if isinstance(b, bytes):
        b = b.decode("utf-8", "replace")
    if b.startswith("﻿"):
        b = b[1:]
    return b.replace("\r\n", "\n").replace("\r", "\n")


def nfc(s):
    return unicodedata.normalize("NFC", s)


def read_work(root, rel):
    p = os.path.join(root, rel)
    if not os.path.isfile(p):
        return None
    with io.open(p, "rb") as f:
        return norm_text(f.read())


def read_rev(root, rev, rel):
    out = git(["show", "%s:%s" % (rev, rel)], root, check=False)
    return norm_text(out)


def has_head(root):
    return git(["rev-parse", "--verify", "-q", "HEAD"], root, check=False) is not None


def load_config(root):
    p = os.path.join(root, CONFIG)
    if not os.path.isfile(p):
        return None
    with io.open(p, encoding="utf-8") as f:
        return json.load(f)


def save_config(root, cfg):
    with io.open(os.path.join(root, CONFIG), "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")


def detect_read(root):
    found = [n for n in ("CLAUDE.md", "AGENTS.md") if os.path.isfile(os.path.join(root, n))]
    for n in list(found):
        for imp in imports_of(read_work(root, n) or ""):
            if imp not in found and os.path.isfile(os.path.join(root, imp)):
                found.append(imp)
    return found


STATUS_NAME_RE = re.compile(r"(state|status|handover|handoff|인수인계|상태)", re.I)


def detect_status(root, read_files):
    """지침 파일이 링크하는 상태·인수인계 문서 후보(설정이 없을 때 진단용)."""
    found = []
    for rel in read_files:
        text = read_work(root, rel) or ""
        for m in re.finditer(r"\]\(([^)\s#]+\.md)(?:#[^)]*)?\)", text):
            tgt = os.path.normpath(os.path.join(os.path.dirname(rel), m.group(1))).replace(os.sep, "/")
            if STATUS_NAME_RE.search(os.path.basename(tgt)) and not re.search(r"archive|history|log|이력|보관|일지", tgt, re.I) \
                    and os.path.isfile(os.path.join(root, tgt)) and tgt not in found and tgt not in read_files:
                found.append(tgt)
    return found


def imports_of(text):
    """CLAUDE.md 같은 지침 파일의 '@경로' 불러오기 줄."""
    res = []
    for line in text.split("\n"):
        m = re.match(r"^@([^\s]+\.md)\s*$", line.strip())
        if m:
            res.append(m.group(1).lstrip("./"))
    return res


def fmt(n):
    return "{:,}".format(n)


def sgn(n):
    return ("+" if n > 0 else "") + fmt(n)


def date_heads(text):
    res = []
    in_code = False
    for i, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if DATE_HEAD_RE.match(line) or SESSION_HEAD_RE.match(line):
            res.append((i, line.strip()))
    return res


def rule_state(text):
    """규칙 블록 상태: (판, 정본과 같은지) 또는 None."""
    m = BLOCK_RE.search(text)
    if not m:
        return None
    ver = m.group(1)
    if ver != VERSION:
        return (ver, False)
    return (ver, m.group(0).rstrip("\n") == RULES.rstrip("\n"))


OLD_READONLY_RE = re.compile(r"읽기\s*전용.{0,40}(확대|넓히|넓혀|쓰기\s*(작업|절차)|실행하지)")


def conflicting_lines(text):
    """규칙 블록 밖에서 '읽기 전용 요청은 쓰기로 넓히지 않는다'류 옛 문장을 찾는다."""
    outside = BLOCK_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    return [(i, l) for i, l in enumerate(outside.split("\n"), 1) if OLD_READONLY_RE.search(l)]


def missing_status_heads(text):
    heads = set(h.strip() for h in re.findall(r"^#{2,3}\s+(.+?)\s*$", text, re.M))
    return [h for h in STATUS_HEADINGS if h not in heads]


def hooks_dir(root):
    out = git(["rev-parse", "--git-path", "hooks"], root)
    d = out.decode("utf-8").strip()
    return d if os.path.isabs(d) else os.path.join(root, d)


def hook_state(root):
    p = os.path.join(hooks_dir(root), "pre-commit")
    if not os.path.isfile(p):
        return "none", p
    with io.open(p, encoding="utf-8", errors="replace") as f:
        body = f.read()
    if HOOK_MARK in body or "pk_docs.py" in body:
        return "ours", p
    return "other", p


def short(s, n=40):
    s = s.strip()
    return s if len(s) <= n else s[: n - 1] + "…"


# ---------------------------------------------------------------- 시작 점검

def cmd_check(root, args):
    cfg = load_config(root)
    warns = []
    if cfg is None:
        files = detect_read(root)
        status_docs = detect_status(root, files)
        files = files + status_docs
        archive = []
        base = None
        warns.append(("설정 파일 %s 이 없다" % CONFIG,
                      "python3 %s init --read <세션마다 읽는 문서...> --status <상태 문서...> --archive <보관 폴더/>" % SCRIPT_REL))
    else:
        files = list(cfg.get("always_read", []))
        status_docs = list(cfg.get("status_docs", []))
        archive = list(cfg.get("archive", []))
        base = cfg.get("baseline") or None
        for extra in detect_read(root):
            if extra not in files:
                warns.append(("%s 는 세션마다 읽히는데 점검 목록에 없다" % extra,
                              "%s 의 always_read 에 넣는다" % CONFIG))
    head_ok = has_head(root)
    rows = []
    total = total_head = total_base = 0
    rules_found = None
    for rel in files:
        t = read_work(root, rel)
        if t is None:
            warns.append(("%s 가 없다" % rel, "파일 이름이 바뀌었으면 %s 를 고친다" % CONFIG))
            continue
        n = len(t)
        total += n
        if head_ok:
            h = read_rev(root, "HEAD", rel)
            total_head += len(h) if h is not None else 0
        if base and base.get("commit"):
            b = read_rev(root, base["commit"], rel)
            total_base += len(b) if b is not None else 0
        note = ""
        rs = rule_state(t)
        if rs:
            rules_found = rs
            note = "규칙 v%s 블록 %s" % (rs[0], "있음" if rs[1] else ("(옛 판)" if rs[0] != VERSION else "이 정본과 다름"))
        rows.append((n, rel, note))
        for i, line in conflicting_lines(t):
            warns.append(('%s %d행: 규칙 8번(확인한 사실은 기록)과 어긋나는 옛 문장 "%s"' % (rel, i, short(line, 40)),
                          "지운다. 사용자 지시로 적힌 문장이면 사용자에게 묻는다"))
        dh = date_heads(t)
        if dh:
            listed = ", ".join('%d행 "%s"' % (i, short(l)) for i, l in dh[:3])
            more = " 외 %d개" % (len(dh) - 3) if len(dh) > 3 else ""
            warns.append(("%s: 날짜·세션 제목 %d개 (%s%s)" % (rel, len(dh), listed, more),
                          "칸(지금 상태/열린 항목/다음 시작점/계속 유효한 결정)으로 옮기고 원문은 보관 위치로"))
        if rel in status_docs:
            miss = missing_status_heads(t)
            if miss:
                warns.append(("%s: 상태 문서 칸이 없다: %s" % (rel, ", ".join(miss)),
                              "python3 %s status-template 의 모양으로 고친다" % SCRIPT_REL))
    if rules_found is None:
        warns.append(("세션마다 읽는 문서에 규칙 블록이 없다",
                      "python3 %s rules --write <지침 파일>" % SCRIPT_REL))
    elif rules_found[0] != VERSION:
        warns.append(("규칙 블록이 옛 판(v%s)이다" % rules_found[0],
                      "%s 를 project-knowledge 스킬의 scripts/pk_docs.py 새 판으로 바꾼 뒤 python3 %s rules --write <지침 파일>" % (SCRIPT_REL, SCRIPT_REL)))
    elif not rules_found[1]:
        warns.append(("규칙 블록 글자가 정본과 다르다(누가 고쳐 썼다)",
                      "python3 %s rules --write <지침 파일> 로 되돌린다. 바꿀 까닭이 있으면 사용자에게 묻는다" % SCRIPT_REL))
    for w in tool_copy_warnings(root):
        warns.append(w)
    hs, hp = hook_state(root)
    if hs == "none":
        warns.append(("이 기기에 커밋 훅이 없다", "python3 %s install" % SCRIPT_REL))
    elif hs == "other":
        warns.append(("pre-commit 훅이 따로 있어 점검이 연결돼 있지 않다",
                      "python3 %s install 이 알려 주는 한 줄을 그 훅에 넣을지 사용자에게 묻는다" % SCRIPT_REL))

    label = "세션마다 읽는 문서" if cfg is not None else "세션마다 읽는 문서 후보(설정이 없어 지침과 지침이 링크한 상태 문서로 추정)"
    print("[문서 점검] %s %d개, %s자" % (label, len(rows), fmt(total)))
    for n, rel, note in sorted(rows, key=lambda r: -r[0]):
        print("  %9s  %s%s" % (fmt(n), rel, ("   " + note) if note else ""))
    parts = []
    if base and base.get("commit"):
        parts.append("기준(%s) 대비 %s" % (base.get("date") or base["commit"][:7], sgn(total - total_base)))
    if head_ok:
        parts.append("직전 커밋 대비 %s" % sgn(total - total_head))
    if parts:
        print("  " + " · ".join(parts))
    if archive:
        print("  보관 위치: " + ", ".join(archive))
    if warns:
        for w, todo in warns:
            print("! " + w)
            print("  → " + todo)
    else:
        print("  경고 없음")
    return 0


# ---------------------------------------------------------------- 훅(이번 커밋)

def staged_files(root):
    out = git(["diff", "--cached", "--name-status", "-z", "-M"], root)
    items = out.decode("utf-8", "replace").split("\0")
    res = []
    i = 0
    while i < len(items) and items[i]:
        st = items[i]
        if st[0] in "RC":
            res.append((st[0], items[i + 1], items[i + 2]))
            i += 3
        else:
            res.append((st[0], items[i + 1], items[i + 1]))
            i += 2
    return res


def norm_line(l):
    l = l.strip()
    l = re.sub(r"^(?:[-*+>]\s+|\d+[.)]\s+|#{1,6}\s+|\|)+", "", l)
    l = re.sub(r"[\s|*`_]+", " ", l).strip()
    return l


def added_lines(old, new):
    """새 판에만 있는 줄(행 번호와 함께). 간단한 다중집합 비교."""
    from collections import Counter
    oc = Counter((old or "").split("\n"))
    res = []
    for i, l in enumerate(new.split("\n"), 1):
        if oc[l] > 0:
            oc[l] -= 1
        else:
            res.append((i, l))
    return res


def cmd_hook(root, args):
    cfg = load_config(root)
    if cfg is None:
        print("[문서 점검] %s 이 없어 건너뜀 → python3 %s init" % (CONFIG, SCRIPT_REL))
        return 0
    files = list(cfg.get("always_read", []))
    status_docs = set(cfg.get("status_docs", []))
    head_ok = has_head(root)
    staged = staged_files(root)
    changed = {}
    for st, old, new in staged:
        if st == "D":
            changed[old] = (old, None)
        else:
            changed[nfc(new)] = (old, new)
    warns = []
    deltas = []
    total = 0
    staged_text = {}
    for rel in files:
        t = norm_text(git(["show", ":%s" % rel], root, check=False))
        staged_text[rel] = t
        total += len(t) if t is not None else 0
    for rel in files:
        if rel not in changed:
            continue
        oldp, newp = changed[rel]
        o = read_rev(root, "HEAD", oldp) if head_ok else None
        n = staged_text.get(rel)
        d = (len(n) if n else 0) - (len(o) if o else 0)
        if d:
            deltas.append((rel, d))
        if n is None:
            continue
        old_heads = set(l for _, l in date_heads(o or ""))
        new_heads = [(i, l) for i, l in date_heads(n) if l not in old_heads]
        if new_heads:
            warns.append(("%s에 날짜·세션 제목이 새로 생김: %s" % (rel, ", ".join('%d행 "%s"' % (i, short(l)) for i, l in new_heads[:3])),
                          "경과는 커밋 메시지에, 바뀐 상태는 칸을 고쳐 쓴다"))
        if rel in status_docs:
            miss = missing_status_heads(n)
            if miss and (o is None or len(missing_status_heads(o)) < len(miss)):
                warns.append(("%s에서 상태 칸이 빠짐: %s" % (rel, ", ".join(miss)), "칸 이름을 되살린다"))
        ro = rule_state(o or "")
        rn = rule_state(n)
        if ro and (rn is None):
            warns.append(("%s에서 규칙 블록이 사라짐" % rel, "python3 %s rules --write %s" % (SCRIPT_REL, rel)))
        elif rn and not rn[1] and rn[0] == VERSION:
            warns.append(("%s의 규칙 블록 글자를 고쳤다" % rel,
                          "규칙 블록은 고쳐 쓰지 않는다. 바꿀 까닭이 있으면 사용자에게 옛·새 문장을 보여 주고 묻는다"))

    # 같은 문장을 두 곳에 새로 쓴 것
    md_changed = [k for k, v in changed.items() if v[1] and k.lower().endswith(".md")]
    seen = {}
    for rel in md_changed:
        oldp, newp = changed[rel]
        n = staged_text.get(rel)
        if n is None:
            n = norm_text(git(["show", ":%s" % newp], root, check=False)) or ""
        o = read_rev(root, "HEAD", oldp) if head_ok else ""
        for i, l in added_lines(o, n):
            k = norm_line(l)
            if len(k) < 25:
                continue
            seen.setdefault(k, []).append((rel, i))
    dup = []
    for k, locs in seen.items():
        rels = sorted(set(r for r, _ in locs))
        if len(rels) >= 2 and any(r in files for r in rels):
            dup.append((k, locs))
    # 세션마다 읽는 문서에 새로 넣은 줄이 다른 세션마다 읽는 문서에 이미 있는 것
    for rel in files:
        if rel not in changed or staged_text.get(rel) is None:
            continue
        others = set()
        for r2 in files:
            if r2 != rel and staged_text.get(r2):
                others |= set(norm_line(x) for x in staged_text[r2].split("\n"))
        o = read_rev(root, "HEAD", changed[rel][0]) if head_ok else ""
        for i, l in added_lines(o, staged_text[rel]):
            k = norm_line(l)
            if len(k) >= 25 and k in others and k not in [d[0] for d in dup]:
                other = [r2 for r2 in files if r2 != rel and staged_text.get(r2) and k in set(norm_line(x) for x in staged_text[r2].split("\n"))]
                dup.append((k, [(rel, i)] + [(r, 0) for r in other]))
    if dup:
        k, locs = dup[0]
        where = ", ".join("%s%s" % (r, (" %d행" % i) if i else "") for r, i in locs[:3])
        more = " 외 %d건" % (len(dup) - 1) if len(dup) > 1 else ""
        warns.append(('같은 문장을 두 문서에 씀: %s "%s"%s' % (where, short(k, 30), more),
                      "한 곳에만 두고 다른 곳은 링크로"))

    dsum = sum(d for _, d in deltas)
    detail = " (" + ", ".join("%s %s" % (r, sgn(d)) for r, d in sorted(deltas, key=lambda x: -abs(x[1]))[:3]) + ")" if deltas else ""
    head = "[문서 점검] 이번 커밋: 세션마다 읽는 문서 %s자%s · 합계 %s자" % (sgn(dsum), detail, fmt(total))
    if not warns:
        print(head + " · 경고 없음")
    else:
        print(head)
        for w, todo in warns:
            print("! " + w)
            print("  → " + todo)
    if dsum > 0:
        print("  늘어난 것이 범위가 넓어진 탓이면 사용자에게 한 줄로 알리고, 경과가 쌓인 것이면 보관 위치로 옮긴다")
    return 0


# ---------------------------------------------------------------- 설치·설정

HOOK_BODY = """#!/bin/sh
# %s — 커밋을 막지 않는다. 지우려면 이 파일을 지운다.
root=$(git rev-parse --show-toplevel 2>/dev/null) || exit 0
f="$root/%s"
[ -f "$f" ] || exit 0
for py in python3 "py -3" python; do
  if $py -c "import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)" >/dev/null 2>&1; then
    $py "$f" hook || echo "[문서 점검] 점검 스크립트 오류 — 커밋은 그대로 진행됨"
    exit 0
  fi
done
echo "[문서 점검] 파이썬 3을 찾지 못해 건너뜀 — 커밋은 그대로 진행됨"
exit 0
""" % (HOOK_MARK, SCRIPT_REL)

HOOK_LINE = 'python3 "$(git rev-parse --show-toplevel)/%s" hook || true' % SCRIPT_REL


def cmd_install(root, args):
    state, path = hook_state(root)
    if state == "other":
        print("[문서 점검] pre-commit 훅이 이미 있어 건드리지 않았다: %s" % path)
        print("  점검을 연결하려면 그 훅의 마지막 exit 앞에 이 한 줄을 넣는다(사용자에게 먼저 묻는다):")
        print("  " + HOOK_LINE)
        return 2
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(HOOK_BODY)
    try:
        os.chmod(path, 0o755)
    except Exception:
        pass
    print("[문서 점검] 커밋 훅을 %s: %s" % ("새로 고쳤다" if state == "ours" else "넣었다", path))
    return 0


def cmd_init(root, args):
    if load_config(root) is not None and not args.force:
        print("[문서 점검] %s 이 이미 있다. 덮어쓰려면 --force" % CONFIG)
        return 1
    read = args.read or detect_read(root)
    for s in args.status or []:
        if s not in read:
            read.append(s)
    old = load_config(root) or {}
    cfg = {
        "rules_version": VERSION,
        "always_read": read,
        "status_docs": args.status or [],
        "archive": args.archive or [],
        "baseline": baseline_value(root),
    }
    if old.get("records"):
        cfg["records"] = old["records"]   # 기록 페이지 설정은 init --force 로 지우지 않는다
    save_config(root, cfg)
    print("[문서 점검] %s 을 만들었다. 세션마다 읽는 문서: %s" % (CONFIG, ", ".join(read) or "(없음)"))
    return 0


def baseline_value(root):
    if not has_head(root):
        return None
    h = git(["rev-parse", "--short", "HEAD"], root).decode().strip()
    return {"commit": h, "date": date.today().isoformat()}


def cmd_baseline(root, args):
    cfg = load_config(root)
    if cfg is None:
        print("[문서 점검] %s 이 없다 → init" % CONFIG)
        return 1
    cfg["baseline"] = baseline_value(root)
    save_config(root, cfg)
    print("[문서 점검] 기준 시점: %s" % (cfg["baseline"] or "(커밋 없음)"))
    return 0


def cmd_rules(root, args):
    if not args.write:
        sys.stdout.write(RULES)
        return 0
    p = os.path.join(root or ".", args.write)
    text = read_work(root or ".", args.write) or ""
    if BLOCK_RE.search(text):
        new = BLOCK_RE.sub(lambda m: RULES, text, count=1)
        how = "교체"
    else:
        new = text.rstrip("\n") + ("\n\n" if text.strip() else "") + RULES
        how = "끝에 추가"
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(new)
    print("[문서 점검] %s: 규칙 v%s 블록 %s" % (args.write, VERSION, how))
    return 0


def cmd_status_template(root, args):
    sys.stdout.write(STATUS_TEMPLATE)
    return 0


# ---------------------------------------------------------------- 링크

def slug(h):
    h = re.sub(r"[`*_~\[\]()<>]", "", h.strip().lower())
    h = re.sub(r"[^\w\- ]", "", h, flags=re.U)
    return h.replace(" ", "-")


def anchors_of(text):
    res = set()
    counts = {}
    for m in re.finditer(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M):
        s = slug(m.group(1))
        c = counts.get(s, 0)
        res.add(s if c == 0 else "%s-%d" % (s, c))
        counts[s] = c + 1
    for m in re.finditer(r'<a\s+(?:name|id)="([^"]+)"', text):
        res.add(m.group(1))
    return res


def cmd_links(root, args):
    try:
        from urllib.parse import unquote
    except ImportError:
        from urllib import unquote
    allf = [nfc(x) for x in git(["ls-files", "-z"], root).decode("utf-8", "replace").split("\0") if x]
    tracked = set(allf)
    tracked_dirs = set()
    for f in allf:
        d = os.path.dirname(f)
        while d and d not in tracked_dirs:
            tracked_dirs.add(d)
            d = os.path.dirname(d)
    targets = [f for f in allf if f.lower().endswith(".md")]
    if args.paths:
        pre = tuple(nfc(p.rstrip("/")) for p in args.paths)
        targets = [t for t in targets if t == pre or t.startswith(pre)]
    bad = []
    cache = {}
    for rel in targets:
        text = read_work(root, rel)
        if text is None:
            continue
        in_code = False
        for i, line in enumerate(text.split("\n"), 1):
            if line.lstrip().startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            for m in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", line):
                url = m.group(1).strip("<>")
                if re.match(r"^[a-z][a-z0-9+.-]*:", url, re.I) or url.startswith("//"):
                    continue
                path, _, frag = url.partition("#")
                path = unquote(path)
                if path:
                    if path.startswith("/"):
                        tgt = path.lstrip("/")
                    else:
                        tgt = os.path.normpath(os.path.join(os.path.dirname(rel), path)).replace(os.sep, "/")
                else:
                    tgt = rel
                tgt = nfc(tgt)
                full = os.path.join(root, tgt)
                if not os.path.exists(full):
                    bad.append((rel, i, url, "없는 파일"))
                    continue
                if tgt not in tracked and tgt.rstrip("/") not in tracked_dirs:
                    bad.append((rel, i, url, "이 기기에만 있고 Git에 없음"))
                    continue
                if frag and not re.match(r"^L\d+(-L\d+)?$", frag) and tgt.lower().endswith(".md") and os.path.isfile(full):
                    if tgt not in cache:
                        cache[tgt] = anchors_of(read_work(root, tgt) or "")
                    if unquote(frag).lower() not in cache[tgt]:
                        bad.append((rel, i, url, "없는 앵커"))
    if not bad:
        print("[링크 점검] md %d개, 끊긴 링크 없음" % len(targets))
        return 0
    from collections import Counter
    kinds = Counter(w for _, _, _, w in bad)
    print("[링크 점검] md %d개, 끊긴 링크 %d개 (%s)" % (len(targets), len(bad),
          ", ".join("%s %d" % (k, n) for k, n in kinds.most_common())))
    if args.all:
        for rel, i, url, why in bad:
            print("  %s:%d  %s  (%s)" % (rel, i, url, why))
    else:
        per = Counter(rel for rel, _, _, _ in bad)
        for rel, n in per.most_common(10):
            print("  %5d  %s" % (n, rel))
        if len(per) > 10:
            print("  … 파일 %d개 더. 한 줄씩 보려면 links --all [경로]" % (len(per) - 10))
    return 1


# ---------------------------------------------------------------- 스크립트 사본

def ver_tuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except ValueError:
        return ()


def tool_version(text):
    m = re.search(r'^TOOL_VERSION\s*=\s*["\']([\d.]+)["\']', text or "", re.M)
    return m.group(1) if m else None


def tool_copy_warnings(root):
    """저장소에 있는 records-check.py 사본이 이 pk_docs.py 와 판이 다르거나 옛 방식이면 경고."""
    t = read_work(root, RECORDS_REL)
    if t is None:
        return []
    v = tool_version(t)
    if v is None:
        return [("%s 가 옛 방식(설정을 파일 안 상수로 고침)이다" % RECORDS_REL,
                 "python3 <스킬>/scripts/pk_docs.py sync --write 로 설정을 %s 로 옮기고 새 판으로 바꾼다" % CONFIG)]
    if v != TOOL_VERSION:
        return [("%s(v%s)와 %s(v%s)의 판이 다르다" % (RECORDS_REL, v, SCRIPT_REL, TOOL_VERSION),
                 "python3 <스킬>/scripts/pk_docs.py sync --write 로 둘 다 스킬 판에 맞춘다")]
    return []


def legacy_records_settings(text):
    """옛 records-check.py 의 상수를 읽는다. 알려진 템플릿과 상수 말고 다른 곳이 같을 때만 (판, 설정)을 돌려준다."""
    import ast
    import hashlib
    lines = norm_text(text).split("\n")
    body = "\n".join(l for l in lines if not re.match(r"(RECORDS_DIR|URL_PREFIX|DOC_MAP|CSS_FILES|ROOT)\s*=", l)).strip()
    known = LEGACY_RECORDS.get(hashlib.sha256(body.encode("utf-8")).hexdigest()[:16])
    if not known:
        return None, None
    s = {}
    for l in lines:
        m = re.match(r"(RECORDS_DIR|URL_PREFIX|DOC_MAP|CSS_FILES)\s*=\s*(.+?)\s*(#.*)?$", l)
        if m:
            try:
                s[m.group(1)] = ast.literal_eval(m.group(2))
            except (ValueError, SyntaxError):
                return None, None
    out = {"dir": s.get("RECORDS_DIR", "site/records"), "url_prefix": s.get("URL_PREFIX", "/records/"),
           "doc_map": s.get("DOC_MAP", "CLAUDE.md"), "css": s.get("CSS_FILES", ["site/records/records.css"])}
    return known, out


def cmd_sync(root, args):
    here = os.path.dirname(os.path.abspath(__file__))
    if os.path.normcase(os.path.abspath(os.path.join(root, "tools"))) == os.path.normcase(here):
        print("[문서 점검] sync 는 저장소의 사본이 아니라 스킬 경로의 pk_docs.py 로 돌린다:")
        print("  python3 <스킬>/scripts/pk_docs.py sync [--write]")
        return 1
    changed, todo, blocked = [], [], []
    cfg = load_config(root)
    for name in TOOLS:
        rel = "tools/" + name
        src = os.path.join(here, name)
        cur = read_work(root, rel)
        if cur is None or not os.path.isfile(src):
            continue   # 저장소에 없는 도구는 새로 넣지 않는다(도입 절차에서 넣는다)
        with io.open(src, "rb") as f:
            new = norm_text(f.read())
        if cur == new:
            print("  ✓ %s  v%s 최신" % (rel, TOOL_VERSION))
            continue
        v = tool_version(cur)
        if v and ver_tuple(v) > ver_tuple(TOOL_VERSION):
            blocked.append("%s 가 스킬보다 새 판(v%s > v%s)이다. 스킬을 먼저 업데이트한다" % (rel, v, TOOL_VERSION))
            continue
        move = None
        if name == "records-check.py" and v is None:
            known, settings = legacy_records_settings(cur)
            if not settings:
                blocked.append("%s 는 템플릿 밖에서 고친 곳이 있는 옛 사본이다. 바꾸지 않았다 — 고친 내용을 보고 사용자에게 묻는다"
                               "(설정만 다르면 %s 의 records 칸으로 옮기고 sync --write)" % (rel, CONFIG))
                continue
            if cfg is not None and cfg.get("records") and cfg["records"] != settings:
                blocked.append("%s 의 상수와 %s 의 records 칸이 다르다. 어느 쪽이 맞는지 보고 하나로 맞춘 뒤 sync --write" % (rel, CONFIG))
                continue
            move = settings
            todo.append("%s: 옛 템플릿(%s)의 상수 → %s records 칸 %s" % (rel, known, CONFIG, json.dumps(settings, ensure_ascii=False)))
        todo.append("%s: %s → v%s" % (rel, "v" + v if v else "판 표시 없는 옛 사본", TOOL_VERSION))
        if args.write:
            if move is not None:
                cfg = cfg if cfg is not None else {}
                cfg["records"] = move
                save_config(root, cfg)
            with io.open(os.path.join(root, rel), "w", encoding="utf-8", newline="\n") as f:
                f.write(new)
            changed.append(rel)
    for t in todo:
        print("  %s %s" % ("→" if args.write else "○", t))
    for b in blocked:
        print("  ! " + b)
    if todo and not args.write:
        print("[문서 점검] 바꿀 사본이 있다 → 같은 명령에 --write")
    elif changed:
        print("[문서 점검] 사본 %d개를 바꿨다. check 를 돌려 보고 함께 커밋한다" % len(changed))
    elif not blocked:
        print("[문서 점검] 저장소의 스크립트 사본이 모두 스킬 판(v%s)과 같다" % TOOL_VERSION)
    return 1 if blocked else 0


# ---------------------------------------------------------------- 시작

def main(argv=None):
    import argparse
    setup_stdout()
    try:
        import signal
        signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    except Exception:
        pass
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd")
    sp.add_parser("check")
    sp.add_parser("hook")
    sp.add_parser("install")
    p = sp.add_parser("init")
    p.add_argument("--read", nargs="*")
    p.add_argument("--status", nargs="*")
    p.add_argument("--archive", nargs="*")
    p.add_argument("--force", action="store_true")
    sp.add_parser("baseline")
    p = sp.add_parser("rules")
    p.add_argument("--write")
    sp.add_parser("status-template")
    p = sp.add_parser("links")
    p.add_argument("paths", nargs="*")
    p.add_argument("--all", action="store_true")
    p = sp.add_parser("sync")
    p.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    cmd = args.cmd or "check"
    if cmd in ("rules", "status-template") and not getattr(args, "write", None):
        return {"rules": cmd_rules, "status-template": cmd_status_template}[cmd](None, args)
    root = repo_root()
    if root is None:
        print("[문서 점검] Git 저장소 안에서 돌려야 한다")
        return 0 if cmd == "hook" else 1
    fn = {"check": cmd_check, "hook": cmd_hook, "install": cmd_install, "init": cmd_init,
          "baseline": cmd_baseline, "rules": cmd_rules, "status-template": cmd_status_template,
          "links": cmd_links, "sync": cmd_sync}[cmd]
    if cmd == "hook":
        try:
            return fn(root, args) or 0
        except Exception as e:  # 훅은 어떤 경우에도 커밋을 막지 않는다
            print("[문서 점검] 점검 중 오류(%s) — 커밋은 그대로 진행됨" % e)
            return 0
    return fn(root, args)


if __name__ == "__main__":
    sys.exit(main())
