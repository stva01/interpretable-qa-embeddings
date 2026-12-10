#!/usr/bin/env python3
"""Deterministic ~20k chunk split for the CUAD 510 run.

Algorithm (reverse-engineered and verified byte-identical against the
stability run's chunks for contracts 0-99):
  - Split contract text on "\\n\\n"; strip '\\n' from each paragraph's ends;
    drop empty paragraphs.
  - Greedily pack paragraphs joined with "\\n" up to 20,000 chars per chunk.
  - Write each chunk file as the chunk text + trailing "\\n".
Manifest shape matches cuad-stability/chunks_manifest.json:
  {str(i): {title, chars, n_chunks, chunk_chars, files}}
chunk_chars are file lengths (including the trailing newline).
"""
import json, os, shutil, sys

BASE = "/home/hatch/workspace/goals/niche-q2-q3-paper-hunt/files"
STAB_CHUNKS = os.path.join(BASE, "cuad-stability/chunks")
STAB_MANIFEST = os.path.join(BASE, "cuad-stability/chunks_manifest.json")
OUT_DIR = os.path.join(BASE, "cuad-510/chunks_510")
MANIFEST = os.path.join(BASE, "cuad-510/chunks_510_manifest.json")
LIMIT = 20000


def split_chunks(text, limit=LIMIT):
    paras = [p.strip("\n") for p in text.split("\n\n")]
    paras = [p for p in paras if p]
    chunks, cur = [], ""
    for p in paras:
        if not cur:
            cur = p
        elif len(cur) + 1 + len(p) <= limit:
            cur = cur + "\n" + p
        else:
            chunks.append(cur)
            cur = p
    if cur:
        chunks.append(cur)
    return chunks


def main():
    data = json.load(open("/tmp/CUAD_v1.json"))["data"]
    assert len(data) == 510, len(data)
    stab = json.load(open(STAB_MANIFEST))
    os.makedirs(OUT_DIR, exist_ok=True)
    manifest = {}
    total_chunks = 0
    for i, entry in enumerate(data):
        text = entry["paragraphs"][0]["context"]
        title = entry["title"]
        chunks = split_chunks(text)
        files = []
        for j, c in enumerate(chunks):
            fname = f"c{i}_chunk{j}.txt"
            path = os.path.join(OUT_DIR, fname)
            with open(path, "w") as f:
                f.write(c + "\n")
            files.append(fname)
        manifest[str(i)] = {
            "title": title,
            "chars": len(text),
            "n_chunks": len(chunks),
            "chunk_chars": [len(c) + 1 for c in chunks],
            "files": files,
        }
        total_chunks += len(chunks)
        if i < 100:
            # verify byte-identical against the stability chunk files
            s = stab[str(i)]
            assert s["n_chunks"] == len(chunks), (i, s["n_chunks"], len(chunks))
            assert s["chunk_chars"] == manifest[str(i)]["chunk_chars"], i
            assert s["title"] == title, i
            for fname in files:
                with open(os.path.join(STAB_CHUNKS, fname), "rb") as f:
                    old = f.read()
                with open(os.path.join(OUT_DIR, fname), "rb") as f:
                    new = f.read()
                assert old == new, fname
    with open(MANIFEST, "w") as f:
        json.dump(manifest, f, indent=1)
    print(f"contracts: 510, total chunks: {total_chunks}")
    print("contracts 0-99: byte-identical to stability chunks (verified)")
    print(f"manifest written: {MANIFEST}")


if __name__ == "__main__":
    main()
