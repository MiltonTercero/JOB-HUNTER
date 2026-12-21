"""
PREPARA TU CV AUTOMÁTICAMENTE

Busca un archivo llamado "CV" en esta carpeta (CV.pdf, CV.txt o CV.md) —o usa
la ruta que le pases por parámetro— y genera automáticamente:
  - cv_base.yaml     (en español, con tu sección de contacto)
  - cv_base_en.yaml  (en inglés, con el mismo orden y los mismos id)

Uso:
  python preparar_cv.py                  -> busca CV.pdf / CV.txt / CV.md (usa Gemini)
  python preparar_cv.py mi_cv.pdf        -> usa un archivo específico
  python preparar_cv.py --claude         -> usa Claude en lugar de Gemini
  python preparar_cv.py --sobrescribir   -> reemplaza cv_base.yaml sin preguntar
"""
import json
import os
import sys
from pathlib import Path

import yaml
from dotenv import load_dotenv

import agente

CARPETA = Path(__file__).resolve().parent
EXTENSIONES_PERMITIDAS = (".pdf", ".txt", ".md")

ESQUEMA_CV_SECCION = {
    "type": "object",
    "properties": {
        "titulo": {"type": "string"},
        "perfil": {"type": "string"},
        "habilidades": {"type": "array", "items": {"type": "string"}},
        "experiencia": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string"},
                    "puesto": {"type": "string"},
                    "lugar": {"type": "string"},
                    "fechas": {"type": "string"},
                    "logros": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["id", "puesto", "lugar", "fechas", "logros"],
                "additionalProperties": False,
            },
        },
        "proyectos": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "nombre": {"type": "string"},
                    "detalle": {"type": "string"},
                },
                "required": ["nombre", "detalle"],
                "additionalProperties": False,
            },
        },
        "educacion": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "titulo": {"type": "string"},
                    "lugar": {"type": "string"},
                    "fechas": {"type": "string"},
                },
                "required": ["titulo", "lugar", "fechas"],
                "additionalProperties": False,
            },
        },
        "cursos": {"type": "array", "items": {"type": "string"}},
        "idiomas": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["titulo", "perfil", "habilidades", "experiencia", "proyectos", "educacion", "cursos", "idiomas"],
    "additionalProperties": False,
}

ESQUEMA_PREPARAR_CV = {
    "type": "object",
    "properties": {
        "contacto": {
            "type": "object",
            "properties": {
                "nombre": {"type": "string"},
                "email": {"type": "string"},
                "telefono": {"type": "string"},
                "ubicacion": {"type": "string"},
                "linkedin": {"type": "string"},
                "github": {"type": "string"},
                "portafolio": {"type": "string"},
            },
            "required": ["nombre", "email", "telefono", "ubicacion", "linkedin", "github", "portafolio"],
            "additionalProperties": False,
        },
        "es": ESQUEMA_CV_SECCION,
        "en": ESQUEMA_CV_SECCION,
    },
    "required": ["contacto", "es", "en"],
    "additionalProperties": False,
}

COMENTARIO_ES = (
    "# =====================================================================\n"
    "#  TU CV BASE (una sola columna). El agente SOLO puede elegir y reordenar\n"
    "#  lo que está aquí: nunca agrega habilidades ni experiencia nueva.\n"
    "#  Generado automáticamente por preparar_cv.py — revísalo antes de usar.\n"
    "# =====================================================================\n\n"
)

COMENTARIO_EN = (
    "# =====================================================================\n"
    "#  TU CV BASE EN INGLÉS (para vacantes en inglés). Es la traducción de\n"
    "#  cv_base.yaml: si cambias uno, cambia el otro igual (mismo orden y mismos id).\n"
    "#  Tus datos de contacto se toman de cv_base.yaml.\n"
    "# =====================================================================\n\n"
)


def buscar_archivo_cv(ruta_arg=None):
    """Encuentra el archivo CV indicado o busca CV.pdf / CV.txt / CV.md en la carpeta."""
    if ruta_arg:
        ruta = Path(ruta_arg).expanduser()
        if not ruta.is_absolute():
            ruta = CARPETA / ruta
        if not ruta.exists():
            sys.exit(f"No encontré el archivo: {ruta}")
        if ruta.suffix.lower() not in EXTENSIONES_PERMITIDAS:
            sys.exit("El archivo debe ser .pdf, .txt o .md.")
        return ruta

    encontrados = []
    for item in CARPETA.iterdir():
        if item.is_file() and item.stem.lower() == "cv" and item.suffix.lower() in EXTENSIONES_PERMITIDAS:
            encontrados.append(item)

    if not encontrados:
        sys.exit(
            "No encontré ningún archivo llamado CV (CV.pdf, CV.txt o CV.md) en esta carpeta.\n"
            "Coloca tu CV aquí con ese nombre y vuelve a ejecutar:\n"
            "  .venv\\Scripts\\python.exe preparar_cv.py"
        )

    prioridad = {".pdf": 0, ".txt": 1, ".md": 2}
    encontrados.sort(key=lambda p: (prioridad.get(p.suffix.lower(), 9), p.name.lower()))
    return encontrados[0]


def extraer_texto(ruta):
    """Extrae texto plano de un archivo .pdf, .txt o .md."""
    ext = ruta.suffix.lower()
    if ext in (".txt", ".md"):
        try:
            texto = ruta.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            texto = ruta.read_text(encoding="latin-1", errors="replace")
    elif ext == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            sys.exit("Falta la librería 'pypdf'. Ejecuta instalar.bat para instalarla.")
        lector = PdfReader(str(ruta))
        paginas = [p.extract_text() or "" for p in lector.pages]
        texto = "\n".join(paginas)
    else:
        sys.exit(f"Formato no soportado: {ext}")

    texto = texto.strip()
    if len(texto) < 40:
        sys.exit(
            f"No se pudo leer suficiente texto de '{ruta.name}'.\n"
            "Si es un PDF escaneado (solo imagen), copia el texto de tu CV a un archivo CV.txt "
            "y vuelve a ejecutar este programa."
        )
    return texto[:20000]


def construir_prompt(texto_cv):
    return (
        "Extrae toda la información del siguiente CV y devuélvela ÚNICAMENTE como JSON válido "
        "que cumpla exactamente con la estructura indicada.\n"
        "Reglas estrictas:\n"
        "1. NO inventes experiencia, logros, títulos, cursos, fechas ni datos de contacto. "
        "Usa cadena vacía \"\" o lista vacía [] cuando un dato no aparezca en el CV.\n"
        "2. 'contacto' contiene nombre, email, telefono, ubicacion, linkedin, github y portafolio.\n"
        "3. 'es' debe estar en español natural y profesional. Si el CV original está en otro idioma, tradúcelo.\n"
        "4. 'en' debe ser la traducción fiel al inglés de 'es', manteniendo EXACTAMENTE el mismo orden "
        "de elementos y los MISMOS valores 'id' en 'experiencia' (ids cortos en minúsculas sin espacios ni tildes, "
        "ej. 'soporte', 'web', 'practicas').\n"
        "5. Cada elemento de 'habilidades' debe ser una habilidad corta (ej. 'Python', 'Atención al cliente').\n"
        "6. El campo 'perfil' debe ser un párrafo breve (2 a 4 líneas) basado solo en el CV.\n"
        "7. En los enlaces (linkedin, github, portafolio) deja el formato limpio sin 'https://' si está presente.\n\n"
        "Estructura JSON requerida:\n"
        f"{json.dumps(ESQUEMA_PREPARAR_CV, ensure_ascii=False)}\n\n"
        "<cv>\n"
        f"{texto_cv}\n"
        "</cv>"
    )


def validar_resultado(datos):
    """Verifica que el JSON tenga las claves necesarias antes de escribir los YAML."""
    for clave in ("contacto", "es", "en"):
        if not isinstance(datos.get(clave), dict):
            raise RuntimeError(f"La IA no devolvió la sección '{clave}'.")
    exp_es = datos["es"].get("experiencia") or []
    exp_en = datos["en"].get("experiencia") or []
    ids_es = [e.get("id") for e in exp_es]
    ids_en = [e.get("id") for e in exp_en]
    if ids_es != ids_en:
        # Sincronizar ids desde la versión en español si tienen la misma cantidad
        if len(exp_es) == len(exp_en):
            for e_es, e_en in zip(exp_es, exp_en):
                e_en["id"] = e_es["id"]
        else:
            print("  Aviso: 'experiencia' en español e inglés no tiene la misma cantidad; revisa los archivos.")


def guardar_yaml(ruta, comentario, contenido):
    texto_yaml = yaml.safe_dump(contenido, allow_unicode=True, sort_keys=False, width=100)
    ruta.write_text(comentario + texto_yaml, encoding="utf-8")


def main():
    load_dotenv(CARPETA / ".env")
    args = sys.argv[1:]
    usar_claude = "--claude" in args
    sobrescribir = "--sobrescribir" in args
    posicionales = [a for a in args if not a.startswith("--")]
    ruta_arg = posicionales[0] if posicionales else None

    ruta_cv = buscar_archivo_cv(ruta_arg)
    print(f"Archivo encontrado: {ruta_cv.name}")

    destino_es = CARPETA / "cv_base.yaml"
    destino_en = CARPETA / "cv_base_en.yaml"
    if not sobrescribir and (destino_es.exists() or destino_en.exists()):
        print("Ya existe cv_base.yaml y/o cv_base_en.yaml.")
        resp = input("¿Quieres reemplazarlos con el nuevo CV? (s/N): ").strip().lower()
        if resp not in ("s", "si", "sí", "y", "yes"):
            print("Cancelado. No se modificó ningún archivo.")
            return

    if usar_claude:
        if not os.getenv("ANTHROPIC_API_KEY"):
            sys.exit("Falta ANTHROPIC_API_KEY en el archivo .env.")
    else:
        if not os.getenv("GEMINI_API_KEY"):
            sys.exit(
                "Falta GEMINI_API_KEY en el archivo .env.\n"
                "Crea tu clave gratis en https://aistudio.google.com/apikey y pégala en .env."
            )

    texto_cv = extraer_texto(ruta_cv)
    print(f"Texto extraído ({len(texto_cv)} caracteres). Analizando con {'Claude' if usar_claude else 'Gemini'}...")

    cfg = agente.leer_yaml("config.yaml")
    ia = dict(cfg["ia"])
    ia["proveedor"] = "claude" if usar_claude else "gemini"
    ia["claude"] = cfg.get("claude") or {}

    prompt = construir_prompt(texto_cv)
    datos = agente.consultar_ia(prompt, ESQUEMA_PREPARAR_CV, ia)
    validar_resultado(datos)

    cv_es = {"contacto": datos["contacto"], **datos["es"]}
    cv_en = datos["en"]

    guardar_yaml(destino_es, COMENTARIO_ES, cv_es)
    guardar_yaml(destino_en, COMENTARIO_EN, cv_en)

    print("Listo! Se crearon:")
    print(f"  - {destino_es.name}")
    print(f"  - {destino_en.name}")
    print("\nRevisa ambos archivos antes de correr el agente para confirmar que todo esté correcto.")
    print("Si tu perfil o país son distintos, ajusta también 'config.yaml'.")


if __name__ == "__main__":
    main()
