import pathlib, subprocess
root = pathlib.Path(__file__).resolve().parent.parent
src = (root/"index.html").read_text(encoding="utf-8")
text = set(src)
text.update("0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
text.update(" !\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~")
text.update("·…→←↗↘✓×‘’“”〈〉「」『』《》~₩%+")
text.update("일월화수목금토년평")
text = "".join(sorted(text))
txt = root/".build"/"chars.txt"
txt.write_text(text, encoding="utf-8")
print("chars:", len(text))
jobs = [
 ("GothicA1-Regular.ttf","gothic-a1-400.woff2"),
 ("GothicA1-Medium.ttf","gothic-a1-500.woff2"),
 ("GothicA1-Bold.ttf","gothic-a1-700.woff2"),
 ("GothicA1-ExtraBold.ttf","gothic-a1-800.woff2"),
 ("Pretendard-Regular.otf","pretendard-400.woff2"),
 ("Pretendard-Medium.otf","pretendard-500.woff2"),
 ("Pretendard-Bold.otf","pretendard-700.woff2"),
]
out = root/"fonts"; out.mkdir(exist_ok=True)
for ttf, woff in jobs:
    srcf = root/".build"/"ttf"/ttf
    dst = out/woff
    cmd = ["pyftsubset", str(srcf), "--text-file="+str(txt), "--flavor=woff2",
           "--output-file="+str(dst), "--layout-features=*", "--no-hinting", "--desubroutinize",
           "--notdef-outline", "--recommended-glyphs"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("ERR", ttf, r.stderr[-500:])
    else:
        print(woff, dst.stat().st_size//1024, "KB")
