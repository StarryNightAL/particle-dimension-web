# build_font_subset.py
# 从站点实际用字生成 Noto Sans SC 的 WOFF2 子集，供 font/fonts.css 引用。
#
# 依赖：fontTools、brotli（仅构建字体时需要，站点运行不需要）。
# 源字体：Google Fonts 的 Noto Sans SC 可变字体 NotoSansSC[wght].ttf（SIL OFL 1.1）。
#
# 运行：
#   python build/script/build_font_subset.py
#   python build/script/build_font_subset.py --download-source
#
# 注意：子集只包含当前站点文本、脚本和 build/data 中出现的字符。
# 新增内容后如出现字体回退，请重新运行本脚本。

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCE = ROOT / "local" / "aiagent" / "font-source" / "NotoSansSC[wght].ttf"
DEFAULT_OUTPUT = ROOT / "font" / "NotoSansSC-subset.woff2"
SOURCE_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/notosanssc/NotoSansSC%5Bwght%5D.ttf"

# 除页面文本外，再保留的常用字符（ASCII、空格、常用数学符号等）
EXTRA_CODEPOINTS = (
    list(range(0x20, 0x7F))
    + [0x00A0, 0x00D7, 0x00F7, 0x200B, 0x200C, 0x200D,
       0x2013, 0x2014, 0x2026, 0x2190, 0x2191, 0x2192, 0x2193,
       0x2248, 0x2260, 0x2264, 0x2265, 0x3000]
)


def add_chars(chars: set[str], path: Path) -> None:
    try:
        chars.update(path.read_text(encoding="utf-8"))
    except UnicodeDecodeError:
        pass


def collect_chars() -> set[str]:
    chars: set[str] = set()

    for name in ("index.html", "404.html", "style.css", "script.js"):
        add_chars(chars, ROOT / name)

    for folder in ("page", "tool", "fun"):
        base = ROOT / folder
        for path in base.glob("*.html"):
            if not path.name.startswith("new_"):
                add_chars(chars, path)
        for path in base.glob("*.js"):
            add_chars(chars, path)
        for path in base.glob("*.txt"):
            add_chars(chars, path)

    for path in (ROOT / "build" / "data").glob("*"):
        if path.suffix in {".json", ".txt"}:
            add_chars(chars, path)

    chars.update(chr(cp) for cp in EXTRA_CODEPOINTS)
    return {c for c in chars if ord(c) >= 0x20 or c in "\n\r\t"}


def download_source(destination: Path) -> None:
    import urllib.request

    destination.parent.mkdir(parents=True, exist_ok=True)
    print(f"下载源字体：{SOURCE_URL}")
    urllib.request.urlretrieve(SOURCE_URL, destination)
    print(f"已保存：{destination}")


def build_font(source: Path, output: Path, chars: set[str]) -> int:
    try:
        from fontTools.ttLib import TTFont
        from fontTools.subset import Options, Subsetter
    except ImportError as exc:
        raise SystemExit("缺少依赖 fontTools，请先安装：python -m pip install fonttools brotli") from exc

    if not source.exists():
        raise SystemExit(
            f"找不到源字体：{source}\n"
            f"请下载 NotoSansSC[wght].ttf 到该路径，或运行：\n"
            f"  python build/script/build_font_subset.py --download-source\n"
            f"源地址：{SOURCE_URL}"
        )

    font = TTFont(source)
    options = Options()
    options.flavor = "woff2"
    subsetter = Subsetter(options=options)
    subsetter.populate(unicodes=[ord(c) for c in chars])
    subsetter.subset(font)

    output.parent.mkdir(parents=True, exist_ok=True)
    font.flavor = "woff2"
    font.save(output)
    font.close()
    return output.stat().st_size


def main() -> int:
    parser = argparse.ArgumentParser(description="生成站点定制 Noto Sans SC 字体子集")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE, help="源字体 TTF 路径")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="输出 WOFF2 路径")
    parser.add_argument("--download-source", action="store_true", help="源字体不存在时自动下载")
    args = parser.parse_args()

    if args.download_source and not args.source.exists():
        download_source(args.source)

    chars = collect_chars()
    try:
        size = build_font(args.source, args.output, chars)
    except ImportError as exc:
        print(f"生成失败：{exc}", file=sys.stderr)
        return 1

    print(f"字符数：{len(chars)}")
    print(f"已生成：{args.output}（{size / 1024:.1f} KiB）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
