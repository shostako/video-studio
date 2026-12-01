"""LibreOffice が日本語と英数字の間に入れる自動の隙間（和欧文の間隔）を切って、pptx を PDF にする。
pptx → odp（LibreOffice）→ text-autospace を none に → PDF。
使い方: noautospace.py <入力.pptx> <出力.pdf>"""
import os, re, shutil, subprocess, sys, tempfile, zipfile

src, dst = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
with tempfile.TemporaryDirectory() as td:
    shutil.copy(src, os.path.join(td, "d.pptx"))
    subprocess.run(["soffice", "--headless", "--convert-to", "odp", "d.pptx"], cwd=td, check=True, timeout=300,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    zin = zipfile.ZipFile(os.path.join(td, "d.odp"))
    out = os.path.join(td, "n.odp")
    n = 0
    with zipfile.ZipFile(out, "w") as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename in ("content.xml", "styles.xml"):
                s = data.decode("utf-8")
                s, k1 = re.subn(r'text-autospace="[^"]*"', 'text-autospace="none"', s)
                s, k2 = re.subn(r"<style:paragraph-properties(?![^>]*text-autospace)", '<style:paragraph-properties style:text-autospace="none"', s)
                n += k1 + k2
                data = s.encode("utf-8")
            comp = zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
            zout.writestr(item, data, compress_type=comp)
    subprocess.run(["soffice", "--headless", "--convert-to", "pdf", "n.odp"], cwd=td, check=True, timeout=300,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.copy(os.path.join(td, "n.pdf"), dst)
    print(f"autospace を切った所: {n}　→ {dst}")
