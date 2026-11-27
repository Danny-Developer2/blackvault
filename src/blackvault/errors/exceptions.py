"""Excepciones tipadas. ``message`` siempre es seguro para mostrar al usuario.

Ninguna excepción de esta capa incluye material de clave, nonce crudo ni
detalles explotables de la primitiva criptográfica.
"""


class BlackVaultError(Exception):
    default_message = "Operación de BLACKVAULT fallida."

    def __init__(self, message: str | None = None):
        self.message = message or self.default_message
        super().__init__(self.message)

    def __str__(self) -> str:
        return self.message


class FileNotFoundBVError(BlackVaultError):
    default_message = "La ruta indicada no existe o no es accesible."


class InvalidPathError(BlackVaultError):
    default_message = "La ruta indicada no es válida."


class FileTooLargeError(BlackVaultError):
    default_message = (
        "El archivo supera el límite documentado de 64 MiB. El modo streaming "
        "está pendiente de revisión criptográfica (decisión 5); no se procesará."
    )


class StreamingNotApprovedError(BlackVaultError):
    default_message = (
        "El modo streaming está bloqueado hasta la aprobación de Seguridad; "
        "no está implementado en v1."
    )


class KdfNotAvailableError(BlackVaultError):
    default_message = (
        "Argon2id no está disponible en v1 (decisión 3 del CO); no se ofrece "
        "derivación desde contraseña."
    )


class OverwriteError(BlackVaultError):
    default_message = (
        "El archivo de destino ya existe; se requiere autorización explícita "
        "para sobrescribirlo."
    )


class InvalidKeyError(BlackVaultError):
    default_message = "Formato de clave inválido: se esperan 32 bytes codificados en Base64."


class KeyIdRequiredError(BlackVaultError):
    default_message = (
        "El respaldo en Base64 no incluye el ID de la clave; no se puede asociar "
        "a los archivos cifrados. Proporcione el ID original o use un respaldo "
        "con formato <id>:<base64>."
    )


class KeyNotFoundError(BlackVaultError):
    default_message = "No se encontró la clave solicitada en el almacén local."


class InvalidFormatError(BlackVaultError):
    default_message = "El archivo no tiene un formato .enc válido."


class UnsupportedVersionError(BlackVaultError):
    default_message = (
        "Versión de formato no soportada; no se realiza degradación a otra versión."
    )


class AuthenticationError(BlackVaultError):
    default_message = (
        "Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida."
    )


# H-06: clave incorrecta, manipulación y truncado son el MISMO fallo para el
# usuario. Se mantiene el nombre como alias de compatibilidad, no como un
# error distinguible.
TruncatedFileError = AuthenticationError
