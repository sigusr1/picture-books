import base64
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "book.source.html"
WEB_OUTPUT = ROOT / "index.html"
OFFLINE_OUTPUT = ROOT / "offline.html"
FRAGMENT_OUTPUT = ROOT / "book.fragment.html"
COVER_OUTPUT = ROOT / "cover.jpg"
OPTIMIZED = ROOT / "assets" / "optimized"


def document(body):
    return (
        '<!doctype html>\n<html lang="zh-CN">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="theme-color" content="#e9e4d9">\n'
        '<meta name="description" content="根据同名作文创作的杭州湘湖越王城山秋日绘本。">\n'
        '<title>美丽的越王城 · 湘湖秋日绘本</title>\n'
        '</head>\n<body>\n' + body + '\n</body>\n</html>\n'
    )


def main():
    subprocess.run([sys.executable, str(ROOT / "verify_text.py")], check=True)
    OPTIMIZED.mkdir(parents=True, exist_ok=True)
    web_html = SOURCE.read_text()
    embedded_html = web_html
    names = sorted(set(re.findall(r'src="assets/([^"]+\.png)"', web_html)))
    if len(names) != 7:
        raise RuntimeError(f"Expected seven illustrations, found: {names}")

    for name in names:
        source = ROOT / "assets" / name
        if not source.exists():
            raise FileNotFoundError(source)
        stem = Path(name).stem
        target = OPTIMIZED / f"{stem}.webp"
        mobile_target = OPTIMIZED / f"{stem}-900.webp"
        subprocess.run([
            "cwebp", "-quiet", "-q", "82", "-m", "6",
            str(source), "-o", str(target),
        ], check=True, capture_output=True)
        subprocess.run([
            "cwebp", "-quiet", "-q", "80", "-m", "6", "-resize", "900", "0",
            str(source), "-o", str(mobile_target),
        ], check=True, capture_output=True)
        web_html = web_html.replace(
            f'src="assets/{name}"',
            f'src="assets/optimized/{target.name}" '
            f'data-srcset="assets/optimized/{mobile_target.name} 900w, '
            f'assets/optimized/{target.name} 1672w"'
        )
        encoded = base64.b64encode(target.read_bytes()).decode("ascii")
        embedded_html = embedded_html.replace(
            f'src="assets/{name}"', f'src="data:image/webp;base64,{encoded}"'
        )

    manuscript_name = "original-manuscript.jpg"
    manuscript_stem = Path(manuscript_name).stem
    manuscript_target = OPTIMIZED / f"{manuscript_stem}.webp"
    manuscript_mobile_target = OPTIMIZED / f"{manuscript_stem}-900.webp"
    subprocess.run([
        "cwebp", "-quiet", "-q", "90", "-m", "6",
        str(ROOT / "assets" / manuscript_name), "-o", str(manuscript_target),
    ], check=True, capture_output=True)
    subprocess.run([
        "cwebp", "-quiet", "-q", "88", "-m", "6", "-resize", "900", "0",
        str(ROOT / "assets" / manuscript_name), "-o", str(manuscript_mobile_target),
    ], check=True, capture_output=True)
    web_html = web_html.replace(
        f'src="assets/{manuscript_name}"',
        f'src="assets/optimized/{manuscript_target.name}" '
        f'data-srcset="assets/optimized/{manuscript_mobile_target.name} 900w, '
        f'assets/optimized/{manuscript_target.name} 1280w"'
    )
    encoded = base64.b64encode(manuscript_target.read_bytes()).decode("ascii")
    embedded_html = embedded_html.replace(
        f'src="assets/{manuscript_name}"', f'src="data:image/webp;base64,{encoded}"'
    )

    web_html = re.sub(r'(<img\b[^>]*?)\bsrc="', r'\1data-src="', web_html)
    subprocess.run([
        "sips", "-Z", "900", "-s", "format", "jpeg", "-s", "formatOptions", "82",
        str(ROOT / "assets" / "01-cover.png"), "--out", str(COVER_OUTPUT),
    ], check=True, capture_output=True)
    # 离线版不内嵌 PDF（十余 MB），下载链接指向线上同名文件
    embedded_html = embedded_html.replace(
        'href="美丽的越王城.pdf"',
        'href="https://picture-books.coderhuo.tech/books/yuewangcheng/美丽的越王城.pdf"',
    )
    unresolved = re.findall(r'(?:src|href)="(?!data:|#|https://)([^"]+)"', embedded_html)
    if unresolved:
        raise RuntimeError(f"Unresolved external assets: {unresolved}")
    WEB_OUTPUT.write_text(document(web_html))
    OFFLINE_OUTPUT.write_text(document(embedded_html))
    FRAGMENT_OUTPUT.write_text(embedded_html)
    print(
        f"Built web {WEB_OUTPUT.stat().st_size} bytes, "
        f"offline {OFFLINE_OUTPUT.stat().st_size} bytes, and cover.jpg."
    )


if __name__ == "__main__":
    main()
