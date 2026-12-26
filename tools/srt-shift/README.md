# srt-shift · 字幕时间轴整体平移

字幕和画面整体错位时，一条命令把整份 SRT 往前或往后挪，不用一条条改时间码。

**English**: Shift an entire SRT subtitle file forward or backward in one command. Zero dependencies, pure Python standard library, all processing stays local — nothing is uploaded anywhere.

## 为什么需要它

剪片时最常见的返工：字幕整份比画面晚了 1-2 秒（或者早了）。Premiere、剪映里逐条拖时间码很烦，在线工具又要上传整部片子。这个脚本只做一件事：把每一条时间码加上同样的偏移量。

## 用法

```bash
# 整体提前 1.5 秒（字幕出现得太晚）
python3 tool.py 电影.srt -s -1.5 -o 电影-修正.srt

# 整体延后 2 秒，结果直接打到终端
python3 tool.py 电影.srt -s 2

# 从管道读、写到文件
cat 电影.srt | python3 tool.py - -s 0.4 > out.srt
```

参数：

| 参数 | 说明 |
| --- | --- |
| `input` | 输入 SRT 路径，`-` 表示从标准输入读 |
| `-s, --seconds` | 平移秒数，正数延后、负数提前，支持小数 |
| `-o, --output` | 输出路径；不填则打到标准输出 |
| `--encoding` | 输入编码，默认 `utf-8-sig`，GBK 字幕用 `--encoding gbk` |

时间码被夹到 0 就会停在 `00:00:00,000`（不会变成负数）。原文的 CRLF / LF 换行会保留，输出编码统一为 UTF-8。

## 已知限制

- 只处理时间码行，不做格式转换：SRT ↔ VTT/ASS 互转是另一个待做的工具。
- 负数平移会把开头已经贴到 0 的字幕压成 `00:00:00,000 --> 00:00:00,000`（零时长），这种边界字幕需要自己手动删或调。
- 不校验编号顺序与时间码是否递增；原文件本身乱序，输出还是乱序。
- 输入编码猜错会读到乱码（时间码通常是 ASCII，一般不影响平移结果，但中文字幕会花），请用 `--encoding` 指定。

## 测试

```bash
cd tools/srt-shift && python3 test.py
```
