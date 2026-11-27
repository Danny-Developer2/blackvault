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
    # QA-04: el código v1.1 existe tras la barrera; el texto debe describir el
    # ESTADO de la aprobación, no negar la existencia de la implementación.
    default_message = (
        "El modo streaming de v1.1 está pendiente de la aprobación de "
        "Seguridad; permanece bloqueado en el producto."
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
    # H-6: mensaje neutro: también se emite para contenedores .bvault v2.
    default_message = "El archivo no tiene un formato de cifrado válido."


class UnsupportedVersionError(BlackVaultError):
    default_message = (
        "Versión de formato no soportada; no se realiza degradación a otra versión."
    )


class AuthenticationError(BlackVaultError):
    default_message = (
        "Clave incorrecta o archivo manipulado; verificación fallida, no se generó salida."
    )


# --- v1.1: clases de la tabla §14.1 (BA-V11-06) ---

class UnsupportedFormatError(BlackVaultError):
    """Clase FORMATO/COTA: mensaje operativo, distinto del de autenticidad."""

    default_message = "Formato o cota no soportada; no se realizó ninguna operación."


class InsufficientSpaceError(BlackVaultError):
    """Clase ESPACIO (v1.2 C-2): distinta de formato/cota y de autenticidad.

    Se lanza desde ``files/space.py::ensure_free_space`` antes de crear
    cualquier temporal. El mensaje solo contiene cifras de espacio, el
    volumen de destino y el factor configurado: nunca clave, key_id, nonce,
    etiqueta ni detalle de la primitiva. No crea oráculo criptográfico.
    """

    default_message = "Espacio insuficiente; no se realizó ninguna operación."


class InvalidSpaceFactorError(BlackVaultError):
    """Factor de espacio < 1.0 o no numérico (v1.2 C-6): rechazo operativo.

    Se comprueba ANTES de cualquier lectura o temporal. Un factor por debajo
    de 1.0 reduce el margen de la guarda y aumenta el riesgo de fallo a mitad
    de operación; el margen fijo de 64 MiB nunca se omite.
    """

    default_message = (
        "Factor de espacio inválido; se requiere un valor >= 1.0. Reducir el "
        "margen aumenta el riesgo de fallo a mitad de operación. "
        "No se realizó ninguna operación."
    )


class NonceBudgetExhaustedError(BlackVaultError):
    """El presupuesto GCM de la clave se agotó: se exige rotación de clave."""

    default_message = (
        "Presupuesto de invocaciones agotado para esta clave; se requiere rotación de clave."
    )


class NonceReservationError(BlackVaultError):
    """Dos reservadores concurrentes: fail-fast, nunca el mismo rango."""

    default_message = "No se pudo reservar el contador; concurrencia detectada, inténtelo de nuevo."


class UnsafePathError(BlackVaultError):
    """Ruta no canónica, traversal o tipo de archivo no regular."""

    default_message = "La ruta no es segura o el tipo de archivo no es regular."


class DestinationExistsError(BlackVaultError):
    """Destino del árbol ya existente: se rechaza salvo confirmación explícita."""

    default_message = (
        "El destino ya existe; se requiere confirmación explícita para la vía no atómica."
    )


# H-06: clave incorrecta, manipulación y truncado son el MISMO fallo para el
# usuario. Se mantiene el nombre como alias de compatibilidad, no como un
# error distinguible.
TruncatedFileError = AuthenticationError
