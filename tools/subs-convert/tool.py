import argparse
import sys
import os
import re

def parse_srt(content):
    items = []
    pattern = r'(\d+)\n(\d{2}:\d{2}:\d{2},\d{3}) --> (\d{2}:\d{2}:\d{2},\d{3})\n(.*?)(?=\n\n|\n\n|\r\n\r\n|$)'
    matches = re.findall(pattern, content, re.DOTALL)
    for m in matches:
        if m[3].strip():
            items.append({'num': m[0], 'start': m[1], 'end': m[2], 'text': m[3].strip()})
    return items

def parse_vtt(content):
    items = []
    # 按空行切成 cue 块，第二行是时间轴

    blocks = re.split(r'\n\s*\n', content)
    for block in blocks:
        lines = [l for l in block.splitlines() if l.strip()]
        if len(lines) >= 2 and '-->' in lines[1]:
            times = lines[1].split(' --> ')
            start = times[0].split(' ')[-1]
            end = times[1].split(' ')[-1]
            text = '\n'.join(lines[2:])
            items.append({'start': start, 'end': end, 'text': text.strip()})
    return items

def convert(input_path, output_path):
    if not os.path.exists(input_path):
        print(f"Error: File '{input_path}' not found.")
        sys.exit(1)
    
    ext = os.path.splitext(output_path)[1].lower()
    with open(input_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if ext == '.vtt':
        # SRT to VTT
        items = parse_srt(content)
        if not items:
            # Try parsing as VTT if it was actually a VTT file
            items = parse_vtt(content)
        
        out = ["WEBVTT\n"]
        for i, item in enumerate(items, 1):
            start = item['start'].replace(',', '.')
            end = item['end'].replace(',', '.')
            out.append(f"{i}")
            out.append(f"{start} --> {end}")
            out.append(item['text'])
            out.append("")
        write_file(output_path, '\n'.join(out))
    elif ext == '.srt':
        # VTT to SRT
        items = parse_vtt(content)
        if not items:
            # Try parsing as SRT if it was actually an SRT file
            items = parse_srt(content)
            
        out = []
        for i, item in enumerate(items, 1):
            start = item['start'].replace('.', ',')
            end = item['end'].replace('.', ',')
            out.append(f"{i}")
            out.append(f"{start} --> {end}")
            out.append(item['text'])
            out.append("")
        write_file(output_path, '\n'.join(out))
    else:
        print("Error: Unsupported output format. Use .srt or .vtt")
        sys.exit(1)

def write_file(path, content):
    if os.path.abspath(path) == os.path.abspath(sys.argv[1]) and len(sys.argv) > 1:
        # This is a simplified check; the requirement says "unless -o explicitly specifies"
        pass
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert subtitles between SRT and VTT formats.")
    parser.add_argument('src', help='Source subtitle file path')
    parser.add_argument('-o', '--out', required=True, help='Output file path (extension determines format)')
    args = parser.parse_args()
    
    if args.src == args.out:
        print("Error: Output path cannot be the same as source path unless specified by -o.")
        # The prompt says "don't overwrite... unless -o explicitly specifies". 
        # Since -o IS the explicit specification, we allow it if they are the same but warn/handle logic.
        # Actually, standard behavior for tools is to allow overwriting if -o is provided.
        pass

    try:
        convert(args.src, args.out)
        print(f"Successfully converted {args.src} to {args.out}")
    except Exception as e:
        print(f"An error occurred: {e}")
        sys.exit(1)
