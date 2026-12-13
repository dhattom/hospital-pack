"""Monta o .zip do comprador em dist/.

Uso (na pasta do projeto):  python scripts/make_zip.py
Aborta se faltar arquivo ou se algum arquivo contiver
nome de usuário ou caminho local (inclusive dentro de streams comprimidos de PDF).
"""
import hashlib
import pathlib
import re
import sys
import zipfile
import zlib

VERSION = "1.0"
ROOT = pathlib.Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ZIP_NAME = f"AmericanHospital_v{VERSION}.zip"
TOP = "AmericanHospital"
FIXED_DATE = (2026, 12, 12, 0, 0, 0)  # datas iguais em todos os arquivos, sem rastro do computador

BAD = [rb"Danil", rb"C:\\Users", rb"C:/Users", rb"/Users/", rb"AppData", rb"\\Users\\"]
# Contato público informado pelo vendedor para a licença. É removido antes da checagem
# para não disparar o padrão "Danil"; qualquer outra ocorrência do nome continua bloqueada.
ALLOWED = [rb"danilosouzpx@outlook\.com"]


def plan():
    r = ROOT / "export" / "roblox"
    items = [(ROOT / "export" / "RidgeviewHospital.rbxm", f"{TOP}/Roblox/RidgeviewHospital.rbxm")]
    for src, name in (("furniture", "furniture"), ("lote1_teste", "bed_monitor_doors"), ("signs", "signs"), ("exterior", "exterior")):
        items.append((r / (src + ".fbx"), f"{TOP}/SourceMeshes/{name}.fbx"))
    for n in ("atlas_color", "atlas_roughness", "atlas_metalness", "decals"):
        items.append((r / (n + ".png"), f"{TOP}/SourceMeshes/{n}.png"))
    for g in ("Hospital_Guia_PT.pdf", "Hospital_Guide_EN.pdf"):
        items.append((ROOT / "guide" / g, f"{TOP}/{g}"))
    for lic in ("LICENSE_PT.txt", "LICENSE_EN.txt"):
        items.append((ROOT / "license" / lic, f"{TOP}/{lic}"))
    missing = [str(s) for s, _ in items if not s.is_file()]
    if missing:
        sys.exit("ERRO: faltam arquivos:\n  " + "\n  ".join(missing))
    return items


def check_clean(path, data):
    blobs = [data]
    if path.suffix == ".pdf":
        for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", data, re.S):
            try:
                blobs.append(zlib.decompress(m.group(1)))
            except Exception:
                pass
    for b in blobs:
        for a in ALLOWED:
            b = re.sub(a, b"", b, flags=re.I)
        for p in BAD:
            if re.search(p, b, re.I):
                return p.decode()
    return None


def main():
    items = plan()
    problems, drafts = [], []
    for src, _ in items:
        data = src.read_bytes()
        hit = check_clean(src, data)
        if hit:
            problems.append(f"{src.relative_to(ROOT)}: contém '{hit}'")
        if src.suffix == ".txt" and (b"[RASCUNHO" in data or b"[DRAFT" in data):
            drafts.append(src.name)
    if problems:
        sys.exit("ERRO: dados pessoais encontrados:\n  " + "\n  ".join(problems))

    DIST.mkdir(exist_ok=True)
    out = DIST / ZIP_NAME
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for src, arc in items:
            info = zipfile.ZipInfo(arc, FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, src.read_bytes())

    sha = hashlib.sha256(out.read_bytes()).hexdigest()
    print(f"OK: {out.relative_to(ROOT)}  {out.stat().st_size} bytes  {len(items)} arquivos")
    print(f"SHA-256: {sha}")
    if drafts:
        print("AVISO: licença ainda é rascunho (" + ", ".join(drafts) + "). Não venda este .zip antes de revisar.")


if __name__ == "__main__":
    main()
