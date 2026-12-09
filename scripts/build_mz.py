"""Encrypt private/mz.html + private/mz.js into the #mzBlob tag of index.html.

AES-GCM 256, key = PBKDF2-SHA256(master, random salt, 310000). The master
password is read from private/master.txt (never committed).
Usage: python -I scripts/build_mz.py
"""
import base64, hashlib, json, os, re, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ITER = 310000


def b64u(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def main():
    rd = lambda p: open(os.path.join(ROOT, p), encoding="utf-8").read()
    pw = re.sub(r"[\s-]", "", rd("private/master.txt")).upper()
    plain = json.dumps({"h": rd("private/mz.html"), "j": rd("private/mz.js")}, ensure_ascii=False).encode()
    salt, iv = os.urandom(16), os.urandom(12)
    key = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, ITER, 32)
    blob = json.dumps({"s": b64u(salt), "i": b64u(iv), "c": b64u(AESGCM(key).encrypt(iv, plain, None))})
    p = os.path.join(ROOT, "index.html")
    s = open(p, encoding="utf-8").read()
    s2, n = re.subn(r'(<script type="application/json" id="mzBlob">).*?(</script>)', lambda m: m.group(1) + blob + m.group(2), s, flags=re.S)
    if n != 1:
        sys.exit("mzBlob tag not found")
    open(p, "w", encoding="utf-8", newline="\n").write(s2)
    print("ok", len(blob))


if __name__ == "__main__":
    main()
