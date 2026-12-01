"""LibreOffice が日本語と英数字の間に入れる自動の隙間（和欧文の間隔、text-autospace）を切って、pptx を PDF にする。
pptx → odp（LibreOffice）→ text-autospace を none に → PDF。
PowerPoint はこの隙間を入れないので、pptx を PowerPoint で見ても気づけない。LibreOffice で絵にするときは必ずこれを通す。
使い方: noautospace.py <入力.pptx> <出力.pdf>"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile


def patch_odp(src, dst):
    """odp の content.xml と styles.xml の段落の設定に text-autospace="none" を入れる。書き換えた所の数を返す"""
    n = 0
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename in ("content.xml", "styles.xml"):
                s = data.decode("utf-8")
                s, k1 = re.subn(r'text-autospace="[^"]*"', 'text-autospace="none"', s)
                s, k2 = re.subn(r"<style:paragraph-properties(?![^>]*text-autospace)",
                                '<style:paragraph-properties style:text-autospace="none"', s)
                n += k1 + k2
                data = s.encode("utf-8")
            comp = zipfile.ZIP_STORED if item.filename == "mimetype" else zipfile.ZIP_DEFLATED
            zout.writestr(item, data, compress_type=comp)
    return n


def _soffice(args, cwd):
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        raise FileNotFoundError("LibreOffice（soffice）が無い。setup.sh を見る")
    # 別の LibreOffice が開いていても動くように、使い捨ての利用者の設定で起動する
    prof = "file://" + os.path.join(cwd, "lo_profile")
    subprocess.run([exe, f"-env:UserInstallation={prof}", "--headless", *args], cwd=cwd, check=True, timeout=600,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def to_pdf(src, dst):
    src, dst = os.path.abspath(src), os.path.abspath(dst)
    with tempfile.TemporaryDirectory() as td:
        shutil.copy(src, os.path.join(td, "d.pptx"))
        _soffice(["--convert-to", "odp", "d.pptx"], td)
        n = patch_odp(os.path.join(td, "d.odp"), os.path.join(td, "n.odp"))
        _soffice(["--convert-to", "pdf", "n.odp"], td)
        shutil.copy(os.path.join(td, "n.pdf"), dst)
    return n


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    n = to_pdf(sys.argv[1], sys.argv[2])
    print(f"autospace を切った所: {n}　→ {sys.argv[2]}")
