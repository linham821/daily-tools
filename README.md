# daily-tools

平时写的一些小工具，自用为主，攒在这里。

基本都是那种"不写脚本就得手动干半小时"的活：格式转换、批量改名、字幕和画面对不上之类。每个都是单文件、零依赖，拷走就能跑。

## 工具

| 工具 | 干什么 | 用法 |
| --- | --- | --- |
| [subs-convert](tools/subs-convert/) | 把字幕在 SRT 和 VTT 之间互相转换，不改时间轴也不改文字 | `python3 tool.py in.srt -o out.vtt` |
| [srt-shift](tools/srt-shift/) | 字幕整体比画面晚了/早了，把整份 SRT 的时间轴一起平移 | `python3 tools/srt-shift/tool.py in.srt -s -1.5 -o out.srt` |

## 目录

- `tools/` 一个工具一个目录，各自带 README 和自己的测试
- `projects/` 做得大一点的放这里，先攒着
- `IDEAS.md` 想到但还没动手的

## 几条自我要求

- 只用 Python 标准库或原生前端，不引入任何第三方依赖
- 每个工具都能 `cd tools/xxx && python3 test.py` 自己跑通测试
- 本地处理，不联网、不上传任何数据
- README 里"已知限制"必须写，写不出来说明没测过边界

## License

MIT，随便用。
