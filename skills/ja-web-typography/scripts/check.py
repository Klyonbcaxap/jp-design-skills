"""日本語ページの組版指定を調べる。ファイルの変更や外部通信はしない。"""
import argparse
import re
from html.parser import HTMLParser
from pathlib import Path


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.lang = ""
        self.section = ""
        self.css = []
        self.text = []
        self.br = False
        self.budoux = False

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "html":
            self.lang = (attr.get("lang") or "").lower()
        if tag in ("style", "script", "pre", "code") and not self.section:
            self.section = tag
        if tag == "br" and not self.section:
            self.br = True
        if tag == "budoux-ja":
            self.budoux = True
        if attr.get("style"):
            self.css.append(tag + "{" + attr["style"] + "}")

    def handle_endtag(self, tag):
        if tag == self.section:
            self.section = ""

    def handle_data(self, data):
        if self.section == "style":
            self.css.append(data)
        elif not self.section:
            self.text.append(data)


def inspect(css, page=None):
    errors, notes = [], []
    if page is not None:
        css += "\n" + "\n".join(page.css)
        if not re.fullmatch(r"ja(?:-[a-z0-9]+)*", page.lang):
            errors.append('html要素に lang="ja" を指定')
        if page.br:
            notes.append("br が画面幅に依存した改行になっていないか")
        if any(t.lstrip(" \n\t\r").startswith("\u3000") for t in page.text):
            notes.append("全角空白による字下げを text-indent に変更できるか")
        if not re.search(r"[ぁ-ヿ一-龯]", "".join(page.text)):
            notes.append("日本語本文を確認できない")

    css = re.sub(r"/\*.*?\*/", "", css.lower(), flags=re.S)
    values = set()
    for selector, block in re.findall(r"([^{}]*)\{([^{}]*)\}", css):
        rules = set()
        for field in block.split(";"):
            key, sep, value = field.partition(":")
            if sep:
                rules.add((key.strip(), re.sub(r"!\s*important\s*$", "", value).strip()))
        values.update(rules)
        label = " ".join(selector.split())[:60]
        if ("text-align", "justify") in rules and ("text-justify", "inter-character") not in rules:
            notes.append(f"{label} の両端揃えで和欧間を確認")
        if not re.search(r"\bh[1-6]\b|heading|title", selector):
            for key, value in rules:
                if key == "font-feature-settings" and "palt" in value:
                    notes.append(f"{label} の本文で palt を使っていないか")
                if key == "letter-spacing" and re.fullmatch(r"(?:\d+\.?\d*|\.\d+)em", value):
                    if float(value[:-2]) >= 0.1:
                        notes.append(f"{label} の字間が広すぎないか")

    if ("line-break", "strict") not in values:
        errors.append("line-break: strict が必要")
    if not any((key, "break-word") in values for key in ("overflow-wrap", "word-wrap")):
        errors.append("overflow-wrap: break-word が必要")
    if ("word-break", "break-all") in values:
        errors.append("word-break: break-all を解除")
    if ("word-break", "auto-phrase") not in values and not (page and page.budoux):
        notes.append("文節改行を確認")
    for pair in [("text-spacing-trim", "trim-start"), ("text-autospace", "normal"),
                 ("text-wrap", "balance")]:
        if pair not in values:
            notes.append(": ".join(pair) + " を検討")
    if not any(k == "line-height" and re.fullmatch(r"1\.[6-9]\d*|2(?:\.0+)?", v)
               for k, v in values):
        notes.append("本文の行間を確認")
    if not any(k in ("max-width", "max-inline-size") and re.search(r"em$|ch$|var\(", v)
               for k, v in values):
        notes.append("本文の行長を確認")
    return errors, notes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+", help="UTF-8のHTMLと共通CSS")
    args = parser.parse_args()
    styles, pages = [], []
    for path in args.files:
        try:
            content = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            parser.error(str(exc))
        if path.suffix.lower() == ".css":
            styles.append(content)
        elif path.suffix.lower() in (".html", ".htm"):
            page = Page()
            page.feed(content)
            page.close()
            pages.append((path, page))
        else:
            parser.error(f"対象外の形式 {path}")
    count = 0
    for path, page in pages or [("CSS", None)]:
        errors, notes = inspect("\n".join(styles), page)
        count += len(errors)
        for label, issues in [("要対応", errors), ("確認", notes)]:
            for message in sorted(set(issues)):
                print(f"[{label}] {path}  {message}")
    print(f"要対応 {count}件。実際の表示も確認してください。")
    return int(count > 0)


if __name__ == "__main__":
    raise SystemExit(main())
