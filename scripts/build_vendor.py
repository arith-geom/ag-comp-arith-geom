"""Refresh checked-in browser assets. Run from the repository root on Linux.

Requires Node 22, npm, fonttools[woff]==4.69.1 and Brotli==1.2.1.
Normal Jekyll builds use the committed output and need no network or font tools.
"""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import tarfile
import tempfile


OUT = Path("assets/vendor")
INPUTS = ["_includes", "_layouts", "_pages", "_data", "_teaching", "_research", "assets/js"]


def package(directory, name, checksum):
    archive = subprocess.check_output(
        ["npm", "pack", "--silent", "--ignore-scripts", name], cwd=directory, text=True
    ).strip()
    path = directory / archive
    if sha256(path.read_bytes()).hexdigest() != checksum:
        raise ValueError(f"Unexpected archive for {name}")
    folder = directory / path.stem
    with tarfile.open(path) as tar:
        tar.extractall(folder, filter="data")
    return folder / "package"


def build(tmp):
    inter = package(tmp, "@fontsource-variable/inter@5.3.2",
                    "3f4591ec7f7cf1763ce7afb6dc8c4c351ae7c942f18ec344491acb231b27a409")
    icons = package(tmp, "@fortawesome/fontawesome-free@6.5.2",
                    "1622d514686c299db3ffe9405c4f124778ce812658f66282d4524247e66fff9c")
    bootstrap = package(tmp, "bootstrap@5.3.3",
                        "38cee936dbd80138de6775683149f22e9226fc2d654392337a921f53000c789e")
    OUT.mkdir(parents=True, exist_ok=True)
    for name, license_file in (("Inter", inter / "LICENSE"), ("Bootstrap", bootstrap / "LICENSE"),
                               ("FontAwesome", icons / "LICENSE.txt")):
        (OUT / f"{name}-LICENSE.txt").write_text(license_file.read_text().rstrip() + "\n")

    sources = [Path("index.md")]
    for root in INPUTS:
        sources.extend(p for p in Path(root).rglob("*") if p.suffix in {".html", ".liquid", ".md", ".js", ".yml"})
    text = "\n".join(p.read_text(encoding="utf-8") for p in sources)
    (tmp / "templates.html").write_text(text)
    subprocess.run([
        "npx", "--yes", "purgecss@7.0.2", "--css", bootstrap / "dist/css/bootstrap.min.css",
        "--content", tmp / "templates.html", "--output", tmp,
    ], check=True)
    styles = (tmp / "bootstrap.min.css").read_text().split("/*# sourceMappingURL")[0]
    # Keep the complete icon mapping for future CMS edits. Only download the
    # original font if an editor selects a glyph outside today's solid subset.
    fa = (icons / "css/all.min.css").read_text()
    used = set(re.findall(r"\bfa-[\w-]+", text))
    codes = sorted({code for selectors, code in re.findall(r"([^{}]+)\{content:\"\\([0-9a-f]+)\"}", fa)
                    if used.intersection(re.findall(r"\.([\w-]+):", selectors))})
    subprocess.run(["pyftsubset", icons / "webfonts/fa-solid-900.woff2", "--flavor=woff2",
                    "--unicodes=" + ",".join(codes), f"--output-file={OUT}/icons.woff2"], check=True)
    styles += "\n" + fa.replace("../webfonts/", "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/webfonts/")
    ranges = ",".join(f"U+{code}" for code in codes)
    styles += "\n@font-face{font-family:'Font Awesome 6 Free';font-weight:900;font-display:swap;" \
              "src:url(icons.woff2) format('woff2');unicode-range:" + ranges + "}\n"
    for rule in (inter / "wght.css").read_text().split("}"):
        if "inter-latin" in rule:
            font = re.search(r"files/([^)]*)", rule)[1]
            (OUT / font).write_bytes((inter / "files" / font).read_bytes())
            styles += rule.replace("./files/", "").replace("Inter Variable", "Inter") + "}\n"
    (OUT / "site.css").write_text(styles.rstrip() + "\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        build(Path(directory))
