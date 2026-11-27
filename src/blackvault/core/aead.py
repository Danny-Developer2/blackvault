"""AES-256-GCM autenticado. Único punto de contacto con ``cryptography``."""
from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from ..config import settings
from ..errors.exceptions import AuthenticationError, InvalidFormatError


def _check_nonce(nonce: bytes) -> None:
    """La fachada de ``core`` valida el nonce antes de delegar (H-17)."""
    if not isinstance(nonce, (bytes, bytearray)) or len(nonce) != settings.NONCE_LEN:
        raise InvalidFormatError()


def encrypt(key: bytes, nonce: bytes, plaintext: bytes, aad: bytes) -> bytes:
    """Devuelve ciphertext || tag (tag de 16 bytes gestionado por la librería)."""
    if len(key) != settings.KEY_LEN:
        raise AuthenticationError()
    _check_nonce(nonce)
    return AESGCM(key).encrypt(nonce, plaintext, aad)


def decrypt(key: bytes, nonce: bytes, ciphertext_with_tag: bytes, aad: bytes) -> bytes:
    """Verifica la etiqueta ANTES de devolver plaintext; error genérico si falla."""
    if len(key) != settings.KEY_LEN:
        raise AuthenticationError()
    _check_nonce(nonce)
    try:
        return AESGCM(key).decrypt(nonce, ciphertext_with_tag, aad)
    except InvalidTag as exc:
        # Sin detalles explotables: no se distingue clave incorrecta de manipulación.
        raise AuthenticationError() from exc
    except ValueError as exc:
        # Ningún ValueError de la biblioteca cruza la frontera de core/.
        raise AuthenticationError() from exc
