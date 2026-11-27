"""Entrypoint NO interactivo de medición v1.2 (spec §19.1, BA-V12-03).

``python -m blackvault.bench --op encrypt|decrypt|verify ...`` nunca abre el
menú. El hook ``bv_v12_measure`` se inyecta en la capa de SERVICIOS (nunca en
``core/``) y registra el pico real de RSS con ``resource.getrusage``. No se
imprimen claves: solo el ``key_id`` público, rutas, tamaños y RSS.
"""
import argparse
import json
import resource
import sys
from pathlib import Path

from .config import settings
from .keys.key import KeyMaterial
from .keys.store import KeyStore
from .services.decryption_service import DecryptionService
from .services.encryption_service import EncryptionService
from .services.verification_service import VerificationService


def bv_v12_measure(phase, info):
    """Hook determinista inyectado en servicios: registra el pico de RSS."""
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform != "darwin":  # macOS: bytes; Linux: KiB
        peak *= 1024
    return {"hook": "bv_v12_measure", "phase": phase, "peak_rss_bytes": peak, **info}


def _select_key(args) -> KeyMaterial:
    store = KeyStore(args.keystore)
    if args.key_id:
        return store.load(args.key_id)
    metadata = store.list_metadata()
    if not metadata:
        key = KeyMaterial.generate()
        store.save(key)
        return key
    return store.load(metadata[0]["key_id"])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m blackvault.bench")
    parser.add_argument("--op", choices=("encrypt", "decrypt", "verify"), required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output")
    parser.add_argument("--keystore", required=True)
    parser.add_argument("--key-id")
    parser.add_argument("--hook", choices=("bv_v12_measure", None), default=None)
    parser.add_argument("--chunk-size", type=int, default=None)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)

    key = _select_key(args)
    hook = None
    events = []
    if args.hook == "bv_v12_measure":
        def hook(phase, info):  # noqa: A001 - nombre del contrato de medición
            events.append(bv_v12_measure(phase, info))

    result = None
    version = None
    if args.op == "encrypt":
        result = EncryptionService().encrypt_file(
            args.input, key, overwrite=args.overwrite, hook=hook,
            chunk_size=args.chunk_size, destination=args.output,
        )
    elif args.op == "decrypt":
        result = DecryptionService().decrypt_file(
            args.input, key, overwrite=args.overwrite, hook=hook,
            destination=args.output,
        )
    else:
        verification = VerificationService().verify_file(args.input, key, hook=hook)
        version = verification.header.version
        # NUNCA se imprime la representación del header: incluiría nonce y
        # key_id en claro. Solo datos públicos y no secretos.
        result = (
            f"verificado: v{version} · kind={verification.header.kind} · "
            f"chunks={verification.header.chunk_count}"
        )

    payload = {
        "op": args.op,
        "key_id": key.key_id.hex(),  # identificador público, nunca la clave
        "input": str(args.input),
        "result": str(result),
        "version": version,
        "chunk_size": args.chunk_size or settings.DEFAULT_CHUNK_SIZE,
        "events": events,
        "peak_rss_bytes": max((event["peak_rss_bytes"] for event in events), default=None),
    }
    print(json.dumps(payload, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
