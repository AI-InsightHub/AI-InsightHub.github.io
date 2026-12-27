"""Translate changed deal text locally with the Argos English-Korean model."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile
import ctranslate2
import sentencepiece

folder = Path("data/deals")
path = folder / "ko.json"
cache = json.loads(path.read_text()) if path.exists() else {}
texts = set()
for name in ("witratio", "perq"):
    for row in json.loads((folder / (name + ".json")).read_text())["offers"]:
        for field in ("title", "credit_value", "eligibility"):
            if row.get(field):
                texts.add(row[field])
todo = sorted(texts - cache.keys())
print("Changed strings:", len(todo))
if todo:
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / "model.zip"
        subprocess.run(["curl", "-fsSL", "--retry", "2", "--max-time", "160",
                        "https://argos-net.com/v1/translate-en_ko-1_1.argosmodel",
                        "-o", str(archive)], check=True)
        if hashlib.sha256(archive.read_bytes()).hexdigest() != "e03d8e65e6d44525ec5808c3409fcf8728c76c2c76925372b6d3dc3278de17fc":
            raise ValueError("Model checksum mismatch")
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        root = Path(tmp) / "en_ko"
        sp = sentencepiece.SentencePieceProcessor(model_file=str(root / "sentencepiece.model"))
        model = ctranslate2.Translator(str(root / "model"), compute_type="int8", intra_threads=2)
        results = model.translate_batch(sp.encode(todo, out_type=str), beam_size=2,
                                        max_batch_size=32, max_decoding_length=150)
        for text, result in zip(todo, results):
            cache[text] = sp.decode(result.hypotheses[0])
out = {key: cache[key] for key in sorted(texts)}
temp = path.with_suffix(".tmp")
temp.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
temp.replace(path)
