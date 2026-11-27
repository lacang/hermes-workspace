#!/usr/bin/env python3
"""ADV-MSP 汉化扫描（第二轮）：分离 UI 渲染候选与菜单结构候选，带上下文/动态/宽度标注。

用法：
  python3 scan_strings.py <源码目录> [-o ui_out.json] [--out-menu menu_out.json] \
      [--mode ui|all] [--min-len N] [--screen-w 240] [--cjk-threshold 20]

两个输出（--mode ui 默认会同时产出，除非不传对应 -o / --out-menu）：
  ui_out.json     —— 渲染调用点（canvas_draw_str / widget_add_string_element / display. / tft. …）
                     同行出现的字符串字面量，kind=render。
  menu_out.json   —— 菜单结构候选，分两类：
                      kind=menu_api   ：菜单 API 的 label 参数（submenu_add_item / menu_add_item /
                                        variable_item_list_add / addItem / menuItem / optionStr /
                                        Option() / MenuItemInterface() / push_back(...) 等）
                      kind=brace_init ：结构体/数组初始化块里「字符串后紧跟回调/事件标识符」的 label
                                        （{"Option A", cbA} 这种，含多行数组、带类型强转 (Type){...}）。

每条记录字段：
  file / line / text / func（所在函数名，启发式）/ src（该行源码摘要，截断）/
  kind / dynamic / template（仅 dynamic）/ width_cjk（按全角半角折算的中文字符宽）/
  width_risk（> cjk-threshold）/ dup（同文本在别处已出现）

--mode all：保留第一轮的「全量字面量」扫描（用于估总量），不加菜单拆分。

只读源码，不修改任何固件文件。
"""
import argparse, json, os, re, unicodedata

C_EXTS_RE = re.compile(r"\.(c|cc|cpp|cxx|h|hpp|hh|ino)$", re.I)
STR_LIT = re.compile(r'"(?:[^"\\\n]|\\.)*"')
ESC = {"n": "\n", "t": "\t", "r": "\r", "0": "\0", "\\": "\\", '"': '"', "'": "'",
       "a": "\a", "b": "\b", "f": "\f", "v": "\v"}

# ---- 渲染调用点（ui_candidates）。Bruce 走 TFT_eSPI/Arduino，Flipper 走 canvas/widget/dialog。----
UI_CALLS = [
    # Bruce / Arduino
    r"\bdisplay\.", r"\btft\.", r"\bcanvas\.", r"\bui\.", r"\bgfx\.", r"\bspr\.",
    r"\bsetTextDatum\b", r"\bdrawCentreString\b", r"\bdrawString\b", r"\bsetCursor\b",
    r"\bdrawStr\b", r"\bdrawGFXText\b", r"\bbootScreen\b", r"\bsetTextColor\b",
    # Flipper
    r"\bcanvas_draw_str\b", r"\bcanvas_draw_str_aligned\b",
    r"\bwidget_add_string_element\b", r"\bwidget_add_text_box_element\b",
    r"\bwidget_add_button_element\b", r"\bdialog_message\b", r"\bdialog_ex\b",
    r"\belements_multiline_text\b", r"\belements_text_scroll\b",
    r"\bfuri_string_printf\b", r"\bfuri_string_cat_printf\b",
    r"\btext_box_set_text\b", r"\btext_input_set_header_text\b",
    r"\belements_button_left\b", r"\belements_button_right\b", r"\belements_button_center\b",
]
UI_RE = re.compile("|".join(UI_CALLS))

# ---- 菜单 API（label = 调用括号后的第一个字符串字面量）----
MENU_API_RE = re.compile(
    r"\b(?P<api>submenu_add_item(?:_ex|_centered)?|menu_add_item|variable_item_list_add|"
    r"addItem|add_item|menuItem|menu_item|optionStr|option_str|add_option|"
    r"Option|MenuItemInterface|push_back|emplace_back)\s*\("
)

# ---- 动态字符串标记：拼接（+）或格式化函数 ----
FORMAT_RE = re.compile(
    r"\b(?:furi_string_printf|furi_string_cat_printf|snprintf|sprintf|vsnprintf|printf|vprintf)\b"
)
PLUS_RE = re.compile(r"\+")

# 控制流关键字，函数名启发式里排除
CTRL_KW = {"if", "for", "while", "switch", "do", "catch", "return", "else", "case", "sizeof"}

FUNC_HEAD_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)?\s*$")


def decode(lit):
    body, out, i = lit[1:-1], [], 0
    while i < len(body):
        c = body[i]
        if c == "\\" and i + 1 < len(body):
            nxt = body[i + 1]
            if nxt in ESC:
                out.append(ESC[nxt]); i += 2; continue
            if nxt == "x" and i + 3 < len(body):
                try:
                    out.append(chr(int(body[i + 2:i + 4], 16))); i += 4; continue
                except ValueError:
                    pass
            if nxt in "01234567" and i + 3 < len(body) and body[i+1:i+4].isdigit():
                out.append(chr(int(body[i + 1:i + 4], 8))); i += 4; continue
            out.append("\\" + nxt); i += 2; continue
        out.append(c); i += 1
    return "".join(out)


def strip_comments(src):
    out, i, n, st = [], 0, len(src), None
    while i < n:
        c = src[i]; nxt = src[i + 1] if i + 1 < n else ""
        if st is None:
            if c == "/" and nxt == "/": st = "line"; out.append("  "); i += 2; continue
            if c == "/" and nxt == "*": st = "block"; out.append("  "); i += 2; continue
            if c == '"': st = "str"; out.append(c); i += 1; continue
            if c == "'": st = "chr"; out.append(c); i += 1; continue
            out.append(c); i += 1; continue
        if st == "line":
            out.append("\n" if c == "\n" else " "); st = None if c == "\n" else st; i += 1; continue
        if st == "block":
            if c == "*" and nxt == "/": st = None; out.append("  "); i += 2; continue
            out.append("\n" if c == "\n" else " "); i += 1; continue
        if st in ("str", "chr"):
            if c == "\\": out.append(src[i:i + 2]); i += 2; continue
            if (st == "str" and c == '"') or (st == "chr" and c == "'"): st = None
            out.append(c); i += 1; continue
    return "".join(out)


def cjk_width(s):
    """按全角=1.0、半角=0.5 折算，得到字符串占多少「个中文字符宽」。"""
    w = 0.0
    for ch in s:
        if unicodedata.east_asian_width(ch) in ("W", "F"):
            w += 1.0
        else:
            w += 0.5
    return w


def _first_nonspace(line):
    for ch in line:
        if ch not in " \t":
            return ch
    return ""


def _brace_open_before(line, pos):
    """pos 之前是否有一个未闭合的 '{'（跳过字符串/字符里的花括号）。"""
    depth, i = 0, 0
    while i < pos:
        c = line[i]
        if c == '"':
            i += 1
            while i < pos and line[i] != '"':
                i += 2 if line[i] == "\\" else 1
            i += 1
            continue
        if c == "'":
            i += 1
            while i < pos and line[i] != "'":
                i += 2 if line[i] == "\\" else 1
            i += 1
            continue
        if c == "{":
            depth += 1
        elif c == "}":
            depth = max(0, depth - 1)
        i += 1
    return depth > 0


def menu_api_labels(line):
    """返回 (text, span) 列表：每个菜单 API 调用括号后的第一个字符串字面量。

    push_back/emplace_back 只在 `push_back({...}` 这种结构化菜单项时才认（
    `push_back("日志文本")` 是终端输出，不算菜单）。"""
    out = []
    for am in MENU_API_RE.finditer(line):
        api = am.group(1)
        if api in ("push_back", "emplace_back"):
            j = am.end()
            while j < len(line) and line[j] in " \t":
                j += 1
            if j >= len(line) or line[j] != "{":
                continue
        for sm in STR_LIT.finditer(line, am.end()):
            out.append((decode(sm.group(0)), sm.span()))
            break
    return out


def brace_labels(line, lookahead_lines):
    """识别结构体/数组初始化块里的菜单 label：'{"文字", 标识符/&/[lambda}'。
    要求：字面量前有未闭合的 '{'（排除函数调用参数逗号），前面是 '{' 或 ','，
    后面是 ',' + 标识符/&/[。lookahead_lines 处理逗号后换行的多行数组。"""
    out = []
    for sm in STR_LIT.finditer(line):
        start, end = sm.span()
        if not _brace_open_before(line, start):
            continue
        j = start - 1
        while j >= 0 and line[j] in " \t":
            j -= 1
        if j < 0 or line[j] not in "{,":
            continue
        k = end
        while k < len(line) and line[k] in " \t":
            k += 1
        if k >= len(line) or line[k] != ",":
            continue
        k2 = k + 1
        while k2 < len(line) and line[k2] in " \t":
            k2 += 1
        if k2 >= len(line):
            tok = _first_token_of(lookahead_lines)
        else:
            tok = line[k2]
        if tok and (tok.isalpha() or tok in "_&["):
            out.append((decode(sm.group(0)), sm.span()))
    return out


def _first_token_of(lines):
    for ln in lines:
        if ln.strip() == "":
            continue
        return _first_nonspace(ln)
    return ""


def function_tracker(lines):
    """按行生成 (lineno, func_name) 映射的惰性追踪器。func_name 为启发式。"""
    names = {}
    depth = 0
    pending = None
    for idx, line in enumerate(lines):
        s = line
        # 跳过字符串/字符里的花括号
        opens = closes = 0
        i, n, st = 0, len(s), None
        first_open = None
        while i < n:
            c = s[i]
            if st is None:
                if c == '"': st = "str"; i += 1; continue
                if c == "'": st = "chr"; i += 1; continue
                if c == "{":
                    opens += 1
                    if first_open is None:
                        first_open = i
                elif c == "}":
                    closes += 1
                i += 1; continue
            if st in ("str", "chr"):
                if c == "\\": i += 2; continue
                if (st == "str" and c == '"') or (st == "chr" and c == "'"): st = None
                i += 1; continue
        # 函数名：深度从 0 变 1 且该行（或待定头）含 (
        if opens > closes and depth == 0:
            head = s
            if "(" not in s and pending is not None:
                head = pending
            name = _func_name_from(head)
            names[idx + 1] = name if name else (pending or "<lambda/top>")
            pending = None
        elif opens == closes and "(" in s and "{" not in s and ";" not in s and depth == 0:
            nm = _func_name_from(s)
            if nm and nm not in CTRL_KW:
                pending = nm
        depth += opens - closes
        if depth < 0:
            depth = 0
    return names


def _func_name_from(s):
    """从形如 'int foo(' / 'Class::method(' / 'WifiMenu()' 的行取函数名。"""
    p = s.find("(")
    if p <= 0:
        return None
    pre = s[:p]
    m = re.search(r"([A-Za-z_][A-Za-z0-9_]*(?:::[A-Za-z_][A-Za-z0-9_]*)?)\s*$", pre)
    if not m:
        return None
    name = m.group(1)
    return None if name in CTRL_KW else name


def dynamic_info(line, literals):
    """返回 (dynamic, template)。literals 为该行解码后的字符串列表。"""
    is_fmt = bool(FORMAT_RE.search(line))
    is_plus = bool(PLUS_RE.search(line))
    if not (is_fmt or is_plus):
        return False, ""
    if is_fmt:
        # 取含 % 的格式串作为模板；没有则取第一个字面量
        for t in literals:
            if "%" in t:
                return True, t
        return True, (literals[0] if literals else "")
    # 拼接：字面量之间用 ' … ' 占位
    if literals:
        return True, " … ".join(literals)
    return True, ""


def scan(root, mode, min_len, screen_w, cjk_threshold):
    ui_rows, menu_rows, seen = [], [], set()
    files = 0
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in
                       ("build", ".git", "node_modules", "managed_components",
                        "third_party", "lib", ".pio", "cmake-build-debug", "builds")]
        for fn in filenames:
            if not C_EXTS_RE.search(fn):
                continue
            path = os.path.join(dirpath, fn)
            try:
                src = open(path, "r", encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            files += 1
            lines = strip_comments(src).split("\n")
            funcs = function_tracker(lines)
            rel = os.path.relpath(path, root)
            for idx, line in enumerate(lines):
                lineno = idx + 1
                func = funcs.get(lineno, "<top>")
                lits = [decode(m.group(0)) for m in STR_LIT.finditer(line)]
                lits = [t for t in lits if len(t.strip()) >= min_len]

                # 1) 菜单 API label（span 集合）
                api_lbls = {sp: "menu_api" for _, sp in
                            menu_api_labels(line)} if MENU_API_RE.search(line) else {}
                # 2) 结构体/数组初始化 label
                br_lbls = {sp: "brace_init" for _, sp in
                           brace_labels(line, lines[idx + 1:idx + 4])}

                # 逐字面量分类：菜单 span 优先，其余在渲染行上归 ui
                for m in STR_LIT.finditer(line):
                    text = decode(m.group(0))
                    if len(text.strip()) < min_len:
                        continue
                    sp = m.span()
                    if sp in api_lbls:
                        menu_rows.append(_make_row(rel, lineno, text, func, line,
                                                   "menu_api", lits, seen))
                    elif sp in br_lbls:
                        menu_rows.append(_make_row(rel, lineno, text, func, line,
                                                   "brace_init", lits, seen))
                    elif mode == "ui" and UI_RE.search(line):
                        ui_rows.append(_make_row(rel, lineno, text, func, line,
                                                 "render", lits, seen))
    return ui_rows, menu_rows, files


def _make_row(rel, lineno, text, func, line, kind, line_lits, seen):
    dyn, tpl = dynamic_info(line, line_lits)
    w = cjk_width(text)
    key = text
    dup = key in seen
    seen.add(key)
    row = {
        "file": rel, "line": lineno, "text": text, "func": func,
        "src": line.strip()[:160], "kind": kind,
        "dynamic": dyn, "width_cjk": round(w, 2),
        "width_risk": w > 20.0, "dup": dup,
    }
    if dyn:
        row["template"] = tpl
    return row


def _summarize(rows):
    uniq = len({r["text"] for r in rows})
    uniq_ctx = len({(r["text"], r["func"]) for r in rows})
    dyn = sum(1 for r in rows if r["dynamic"])
    risk = sum(1 for r in rows if r["width_risk"])
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    return {"occurrences": len(rows), "unique": uniq, "unique_by_context": uniq_ctx,
            "dynamic": dyn, "width_risk": risk, "kinds": kinds}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("-o", "--out")
    ap.add_argument("--out-menu")
    ap.add_argument("--mode", default="ui", choices=["ui", "all"])
    ap.add_argument("--min-len", type=int, default=2)
    ap.add_argument("--screen-w", type=int, default=240)
    ap.add_argument("--cjk-threshold", type=float, default=20.0)
    a = ap.parse_args()

    root = os.path.abspath(a.root)

    if a.mode == "all":
        # 保留第一轮「全量字面量」：不分类，仅去重标记
        rows, seen, files = [], set(), 0
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in
                           ("build", ".git", "node_modules", "managed_components",
                            "third_party", "lib", ".pio", "cmake-build-debug", "builds")]
            for fn in filenames:
                if not C_EXTS_RE.search(fn):
                    continue
                path = os.path.join(dirpath, fn)
                try:
                    src = open(path, "r", encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
                files += 1
                for lineno, line in enumerate(strip_comments(src).split("\n"), 1):
                    for m in STR_LIT.finditer(line):
                        text = decode(m.group(0))
                        if len(text.strip()) < a.min_len:
                            continue
                        dup = text in seen
                        seen.add(text)
                        rows.append({"file": os.path.relpath(path, root), "line": lineno,
                                     "text": text, "dup": dup})
        result = {"root": root, "mode": "all", "files_scanned": files,
                  "unique": len(seen), "strings": rows}
        if a.out:
            json.dump(result, open(a.out, "w"), ensure_ascii=False, indent=1)
        print(f"mode=all 文件 {files}，唯一字符串 {len(seen)}")
        return

    ui_rows, menu_rows, files = scan(root, "ui", a.min_len, a.screen_w, a.cjk_threshold)

    ui_sum = _summarize(ui_rows)
    menu_sum = _summarize(menu_rows)

    if a.out:
        json.dump({"root": root, "mode": "ui", "files_scanned": files, **ui_sum,
                   "strings": ui_rows}, open(a.out, "w"), ensure_ascii=False, indent=1)
    if a.out_menu:
        json.dump({"root": root, "mode": "menu", "files_scanned": files, **menu_sum,
                   "strings": menu_rows}, open(a.out_menu, "w"), ensure_ascii=False, indent=1)

    print(f"文件 {files}")
    print(f"[ui]   出现 {ui_sum['occurrences']} 去重 {ui_sum['unique']} "
          f"(按上下文 {ui_sum['unique_by_context']}) 动态 {ui_sum['dynamic']} "
          f"宽度风险 {ui_sum['width_risk']}")
    print(f"[menu] 出现 {menu_sum['occurrences']} 去重 {menu_sum['unique']} "
          f"(按上下文 {menu_sum['unique_by_context']}) 动态 {menu_sum['dynamic']} "
          f"宽度风险 {menu_sum['width_risk']} 分类 {menu_sum['kinds']}")


if __name__ == "__main__":
    main()
