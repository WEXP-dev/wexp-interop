"""Synthetic tests only; not V-PEA wire conformance."""
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

ROOT = Path(__file__).parent
V = json.loads((ROOT / "extended-vectors.json").read_text())
KEY = Ed25519PrivateKey.from_private_bytes(bytes(range(32))) # public test seed
PUB = KEY.public_key()
BASE = {"profile":"v-pea-mno-1","subject-ref":"device-A","observed-at":960,
        "challenge":"nonce-A","location-commitment":"commitment-A"}

def encode(s):
    # Restricted ASCII/integer fixture subset, not a general JCS implementation.
    return json.dumps(s, sort_keys=True, separators=(",",":"), ensure_ascii=True).encode()

def appraise(s, sig):
    try:
        PUB.verify(sig, encode(s))
    except InvalidSignature:
        return "signature"
    if s.get("profile") != BASE["profile"]: return "profile"
    t = s.get("observed-at")
    if type(t) is not int: return "time-missing"
    if t > 1000: return "future"
    if 1000-t > 60: return "age"
    if s.get("subject-ref") != BASE["subject-ref"]: return "subject"
    if s.get("challenge") != BASE["challenge"]: return "challenge"
    if s.get("location-commitment") != BASE["location-commitment"]: return "commitment"
    return "accept"

def geometry(v):
    b,p = Decimal(v["boundary"]),Decimal(v["point"])
    if v["kind"] == "rounding":
        q = lambda x: x.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
        return [p<b,q(p)<q(b)]
    if v["kind"] == "uncertainty":
        r=Decimal(v["radius"])
        return [0<p<b,0<p-r and p+r<b]
    if v["kind"] == "boundary":
        return [0<p<b,0<=p<=b]
    raise ValueError(v["kind"])

def main():
    for v in V["mno"]:
        s = BASE | v["changes"]
        if s.get("observed-at") is None: s.pop("observed-at",None)
        sig=KEY.sign(encode(s))
        if v["tamper"]: s["subject-ref"]="tampered"
        actual=appraise(s,sig)
        print(v["id"],actual)
        if actual!=v["expected"]: raise AssertionError(v["id"])
    for v in V["geometry"]:
        actual=geometry(v)
        print(v["id"],actual)
        if actual!=v["expected"]: raise AssertionError(v["id"])

if __name__=="__main__": main()
