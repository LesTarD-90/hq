"""Router de las 3 IAs. Entrada única: llm.pedir(tarea, proveedor, modelo, prompt, prefijo_fijo=None)."""
from .router import ErrorProveedor, Respuesta, TopeAlcanzado, pedir, pedir_lote  # noqa: F401
