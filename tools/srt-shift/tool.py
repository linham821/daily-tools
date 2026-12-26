#!/usr/bin/env python3
"""srt-shift：把整份 SRT 字幕的时间轴整体平移（延后或提前），零依赖纯标准库。

拖到剪映/达芬奇里发现字幕整体比画面晚了 1.5 秒？不用一条条改，
一条命令把整份字幕往前挪 1.5 秒。

示例：
    python3 tool.py 电影.srt -s -1.5 -o 电影-修正.srt    # 整体提前 1.5 秒
    python3 tool.py 电影.srt -s 2                       # 整体延后 2 秒，结果打到终端
    cat 电影.srt | python3 tool.py - -s 0.4 > out.srt   # 从管道读，写到文件
"""

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

TIMECODE_LINE = re.compile(
    r"^\s*(\d{1,2}:\d{2}:\d{2}[,.]\d{1,3})\s*-->\s*(\d{1,2}:\d{2}:\d{2}[,.]\d{1,3})(.*)$"
)
TIMECODE = re.compile(r"(\d{1,2}):(\d{2}):(\d{2})[,.](\d{1,3})")


def parse_timecode(text):
    """'00:01:02,500' -> 62500 毫秒"""
    m = TIMECODE.search(text)
    if not m:
        raise ValueError("无法解析时间码：%r" % text)
    h, mi, s, ms = m.groups()
    ms = (ms + "00")[:3]
    return ((int(h) * 60 + int(mi)) * 60 + int(s)) * 1000 + int(ms)


def format_timecode(total_ms):
    """62500 -> '00:01:02,500'，负数按 0 处理"""
    total_ms = max(0, int(total_ms))
    h, rest = divmod(total_ms, 3600000)
    mi, rest = divmod(rest, 60000)
    s, ms = divmod(rest, 1000)
    return "%02d:%02d:%02d,%03d" % (h, mi, s, ms)


def shift_text(text, seconds):
    """返回 (平移后的全文, 平移的字幕条数)"""
    delta = int(round(seconds * 1000))
    newline = "\r\n" if "\r\n" in text else "\n"
    lines = text.splitlines()
    shifted = 0
    out = []
    for line in lines:
        m = TIMECODE_LINE.match(line)
        if not m:
            out.append(line)
            continue
        start = parse_timecode(m.group(1)) + delta
        end = parse_timecode(m.group(2)) + delta
        tail = m.group(3) or ""
        out.append("%s --> %s%s" % (format_timecode(start), format_timecode(end), tail))
        shifted += 1
    body = newline.join(out)
    if text.endswith("\n") or text.endswith("\r\n"):
        body += newline
    return body, shifted


def write_atomic(path, content, encoding):
    """先写临时文件再替换，中断不会留下半个文件"""
    target = Path(path).expanduser()
    if target.parent and not target.parent.exists():
        raise SystemExit("输出目录不存在：%s" % target.parent)
    fd, tmp = tempfile.mkstemp(dir=str(target.parent or "."), prefix=".srt-shift-")
    try:
        with os.fdopen(fd, "w", encoding=encoding, newline="") as f:
            f.write(content)
        os.replace(tmp, target)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="srt-shift",
        description="把整份 SRT 字幕的时间轴整体平移。",
        epilog=(
            "示例：\n"
            "  python3 tool.py 电影.srt -s -1.5 -o 修正.srt   整体提前 1.5 秒\n"
            "  python3 tool.py 电影.srt -s 2                  整体延后 2 秒，打到终端\n"
            "  cat a.srt | python3 tool.py - -s 0.4 > b.srt   从管道读"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("input", help="输入 SRT 路径，用 - 表示从标准输入读")
    parser.add_argument(
        "-s", "--seconds", type=float, required=True,
        help="平移秒数：正数延后，负数提前，支持小数，例如 -1.5",
    )
    parser.add_argument("-o", "--output", help="输出路径，不填则打到标准输出")
    parser.add_argument("--encoding", default="utf-8-sig", help="编码，默认 utf-8-sig（自动去 BOM）")
    args = parser.parse_args(argv)

    if args.input == "-":
        text = sys.stdin.read()
    else:
        src = Path(args.input).expanduser()
        if not src.is_file():
            parser.error("输入文件不存在：%s" % src)
        try:
            text = src.read_text(encoding=args.encoding, errors="replace")
        except OSError as e:
            parser.error("读不了这个文件：%s（%s）" % (src, e))

    body, count = shift_text(text, args.seconds)
    if count == 0:
        print("没找到任何时间码行，这看起来不是 SRT 文件（需要 00:00:01,000 --> 00:00:02,000 这种行）。", file=sys.stderr)
        return 2

    if args.output:
        if args.input != "-" and Path(args.output).expanduser() == Path(args.input).expanduser():
            print("输出路径和输入路径相同，会覆盖原文件；请换一个输出文件名。", file=sys.stderr)
            return 2
        write_atomic(args.output, body, "utf-8")
        print("已平移 %d 条字幕（%+.3f 秒）→ %s" % (count, args.seconds, args.output), file=sys.stderr)
    else:
        sys.stdout.write(body)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
