"""Render a terminal log to PNG with headless Chrome (a reproducible "screenshot" of command output).

    python3 tools/render_log.py Task4/plan.log Task4/plan.png "terraform plan — Task4"
"""
import html
import os
import subprocess
import sys
import tempfile

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def main(src, dst, title):
    text = open(src, encoding="utf-8").read()
    lines = text.count("\n") + 1
    body = html.escape(text)
    for key, color in (("+ ", "#8ae234"), ("Plan:", "#fce94f"), ("Error", "#ef2929"), ("Success!", "#8ae234")):
        pass  # colouring is kept minimal: lines starting with "  + " are tinted below
    out = []
    for ln in body.split("\n"):
        s = ln.lstrip()
        if s.startswith("+ "):
            out.append(f"<span style='color:#8ae234'>{ln}</span>")
        elif s.startswith("Plan:") or s.startswith("Apply complete") or s.startswith("Success!"):
            out.append(f"<span style='color:#fce94f;font-weight:bold'>{ln}</span>")
        elif s.startswith("Error") or s.startswith("│ Error"):
            out.append(f"<span style='color:#ef2929;font-weight:bold'>{ln}</span>")
        elif ln.startswith("$ "):
            out.append(f"<span style='color:#729fcf;font-weight:bold'>{ln}</span>")
        else:
            out.append(ln)
    w, h = 1100, min(16 * lines + 70, 16000)
    page = ("<!doctype html><html><head><meta charset='utf-8'><style>"
            "html,body{margin:0;background:#1e1e1e}"
            ".bar{background:#2d2d2d;color:#ddd;font:13px -apple-system,Helvetica;padding:8px 14px;border-bottom:1px solid #444}"
            "pre{margin:0;padding:12px 14px;color:#d3d7cf;font:12px/16px Menlo,Monaco,monospace;white-space:pre-wrap}"
            f"</style></head><body><div class='bar'>{html.escape(title)}</div><pre>" + "\n".join(out)
            + "</pre></body></html>")
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as f:
        f.write(page)
        tmp = f.name
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                    f"--window-size={w},{h}", "--force-device-scale-factor=2", "--virtual-time-budget=3000",
                    f"--screenshot={os.path.abspath(dst)}", f"file://{tmp}"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.unlink(tmp)
    print(dst, f"{w}x{h}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else sys.argv[1])
