"""Copia los modelos de este repositorio a Hugging Face (un archivo por modelo, sin partes).
Necesita el secreto HF_TOKEN (token con permiso de escritura). El repositorio de destino es
<usuario-del-token>/torogoz-modelos y se crea público si no existe."""
import hashlib, json, os, shutil, sys
from huggingface_hub import HfApi

tok = os.environ.get("HF_TOKEN", "").strip()
if not tok:
    print("Falta el secreto HF_TOKEN; no se sube nada."); sys.exit(0)
api = HfApi(token=tok)
usuario = api.whoami()["name"]
repo = f"{usuario}/torogoz-modelos"
print("Destino:", f"https://huggingface.co/{repo}")
api.create_repo(repo, repo_type="model", private=False, exist_ok=True)

cat = json.load(open("modelos.json", encoding="utf-8"))
out = "dist"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for k, m in cat["modelos"].items():
    dst = os.path.join(out, m["archivo"]); os.makedirs(os.path.dirname(dst), exist_ok=True)
    partes = [m["archivo"]] if m.get("partes", 1) == 1 else [f'{m["archivo"]}.part{i}' for i in range(m["partes"])]
    h = hashlib.sha256()
    with open(dst, "wb") as f:
        for p in partes:
            with open(p, "rb") as s:
                for b in iter(lambda: s.read(1 << 20), b""): h.update(b); f.write(b)
    if h.hexdigest() != m["sha256"] or os.path.getsize(dst) != m["bytes"]:
        sys.exit(f"{k}: la huella no coincide, no se sube nada")
    m["partes"] = 1
    d = os.path.dirname(m["archivo"])
    for extra in os.listdir(d):
        if not extra.endswith(".onnx") and ".part" not in extra and ".onnx" not in extra:
            shutil.copy(os.path.join(d, extra), os.path.join(out, d, extra))
    print(f"  {k}: {m['bytes'] / 1e6:.0f} MB, huella correcta")
cat["base"] = f"https://huggingface.co/{repo}/resolve/main/"
json.dump(cat, open(os.path.join(out, "modelos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
for f in ("README.md",):
    if os.path.exists(f): shutil.copy(f, out)
if os.path.isdir("android"): shutil.copytree("android", os.path.join(out, "android"))
api.upload_folder(folder_path=out, repo_id=repo, repo_type="model", commit_message="Copia desde GitHub (kevinporsv/torogoz-modelos)")
print("Listo:", f"https://huggingface.co/{repo}")
