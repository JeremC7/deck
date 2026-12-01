#!/usr/bin/env python3
"""Chiffre (ou déchiffre) le contenu d'une page protégée par mot de passe.

Le site est statique et le dépôt est public : la protection repose donc sur le
chiffrement des fichiers (AES-256-GCM, clé dérivée du mot de passe par
PBKDF2-SHA256). La page <slug>/index.html demande le mot de passe et déchiffre
dans le navigateur. Le mot de passe n'est jamais écrit dans le dépôt.

    DECK_PASSWORD='...' python3 tools/protect.py encrypt <dossier-source> <slug>/data
    DECK_PASSWORD='...' python3 tools/protect.py decrypt <slug>/data <dossier-source>

Le dossier source contient page.html (le contenu de la page) et les fichiers
qu'elle utilise (s-01.jpg ..., deck.pdf, deck.pptx). Il ne doit pas être commité.
"""
import base64, json, os, sys
from pathlib import Path
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITERATIONS = 600_000


def key_for(password, salt, iterations):
    kdf = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=iterations)
    return AESGCM(kdf.derive(password.encode("utf-8")))


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("encrypt", "decrypt"):
        sys.exit(__doc__)
    mode, src, dst = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    password = os.environ.get("DECK_PASSWORD")
    if not password:
        sys.exit("DECK_PASSWORD manquant")
    dst.mkdir(parents=True, exist_ok=True)
    if mode == "encrypt":
        salt = os.urandom(16)
        aes = key_for(password, salt, ITERATIONS)
        for f in sorted(p for p in src.iterdir() if p.is_file()):
            iv = os.urandom(12)
            (dst / (f.name + ".enc")).write_bytes(iv + aes.encrypt(iv, f.read_bytes(), None))
        (dst / "meta.json").write_text(json.dumps(
            {"kdf": "PBKDF2-SHA256", "iterations": ITERATIONS, "salt": base64.b64encode(salt).decode()}))
    else:
        meta = json.loads((src / "meta.json").read_text())
        aes = key_for(password, base64.b64decode(meta["salt"]), meta["iterations"])
        for f in sorted(src.glob("*.enc")):
            raw = f.read_bytes()
            (dst / f.name[:-4]).write_bytes(aes.decrypt(raw[:12], raw[12:], None))


if __name__ == "__main__":
    main()
