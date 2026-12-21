"""
Crea el PDF del CV en UNA sola columna (más fácil de leer para los filtros automáticos).
"""
from pathlib import Path

from fpdf import FPDF

FUENTES_WINDOWS = Path("C:/Windows/Fonts")
TITULOS = {
    "es": {"perfil": "Perfil", "habilidades": "Habilidades", "experiencia": "Experiencia",
           "proyectos": "Proyectos", "educacion": "Educación", "cursos": "Cursos", "idiomas": "Idiomas"},
    "en": {"perfil": "Profile", "habilidades": "Skills", "experiencia": "Experience",
           "proyectos": "Projects", "educacion": "Education", "cursos": "Courses", "idiomas": "Languages"},
}
REEMPLAZOS = {"–": "-", "—": "-", "“": '"', "”": '"', "‘": "'", "’": "'", "•": "-", "…": "..."}


class _PDF(FPDF):
    def __init__(self):
        super().__init__(format="Letter")
        self.set_margins(16, 12, 16)
        self.set_auto_page_break(True, 12)
        self.unicode = False
        normal, negrita = FUENTES_WINDOWS / "arial.ttf", FUENTES_WINDOWS / "arialbd.ttf"
        if normal.exists() and negrita.exists():
            self.add_font("Letra", "", str(normal))
            self.add_font("Letra", "B", str(negrita))
            self.letra, self.unicode = "Letra", True
        else:
            self.letra = "Helvetica"

    def t(self, texto):
        texto = str(texto or "")
        if self.unicode:
            return texto
        for a, b in REEMPLAZOS.items():
            texto = texto.replace(a, b)
        return texto.encode("latin-1", "replace").decode("latin-1")

    def seccion(self, titulo):
        if self.get_y() > self.h - 35:    # que un título no quede solo al final de la página
            self.add_page()
        self.ln(2)
        self.set_font(self.letra, "B", 11.5)
        self.set_text_color(25, 60, 110)
        self.cell(0, 6.5, self.t(titulo.upper()), new_x="LMARGIN", new_y="NEXT", align="L")
        self.set_draw_color(25, 60, 110)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(1)
        self.set_text_color(0, 0, 0)

    def parrafo(self, texto, tam=9.5, estilo=""):
        self.set_font(self.letra, estilo, tam)
        self.multi_cell(0, 4.6, self.t(texto), new_x="LMARGIN", new_y="NEXT", align="L")

    def vineta(self, texto):
        self.set_font(self.letra, "", 9.5)
        self.set_x(self.l_margin + 3)
        self.multi_cell(0, 4.6, self.t("- " + texto), new_x="LMARGIN", new_y="NEXT", align="L")


def crear_pdf(cv, contacto, ruta, idioma="es"):
    """cv: diccionario con perfil, habilidades, experiencia, etc. contacto: datos personales."""
    nombres = TITULOS.get(idioma, TITULOS["es"])
    pdf = _PDF()
    pdf.add_page()

    pdf.set_font(pdf.letra, "B", 18)
    pdf.cell(0, 9, pdf.t(contacto.get("nombre", "")), new_x="LMARGIN", new_y="NEXT", align="L")
    pdf.set_font(pdf.letra, "", 11)
    pdf.cell(0, 6, pdf.t(cv.get("titulo", "")), new_x="LMARGIN", new_y="NEXT", align="L")
    datos = [contacto.get(k) for k in ("ubicacion", "telefono", "email")]
    enlaces = [contacto.get(k) for k in ("linkedin", "github", "portafolio")]
    pdf.parrafo(" | ".join(x for x in datos if x), tam=9)
    pdf.parrafo(" | ".join(x for x in enlaces if x), tam=9)

    pdf.seccion(nombres["perfil"])
    pdf.parrafo(cv.get("perfil", ""))

    if cv.get("habilidades"):
        pdf.seccion(nombres["habilidades"])
        pdf.parrafo(" · ".join(cv["habilidades"]) if pdf.unicode else " | ".join(cv["habilidades"]))

    if cv.get("experiencia"):
        pdf.seccion(nombres["experiencia"])
        for exp in cv["experiencia"]:
            pdf.set_font(pdf.letra, "B", 10.5)
            pdf.multi_cell(0, 5.5, pdf.t(f"{exp['puesto']}  ({exp['fechas']})"), new_x="LMARGIN", new_y="NEXT", align="L")
            pdf.parrafo(exp.get("lugar", ""), tam=9)
            for logro in exp.get("logros", []):
                pdf.vineta(logro)
            pdf.ln(1)

    if cv.get("proyectos"):
        pdf.seccion(nombres["proyectos"])
        for p in cv["proyectos"]:
            pdf.vineta(f"{p['nombre']}: {p['detalle']}")

    if cv.get("educacion"):
        pdf.seccion(nombres["educacion"])
        for e in cv["educacion"]:
            pdf.parrafo(f"{e['titulo']} ({e['fechas']})", estilo="B")
            pdf.parrafo(e.get("lugar", ""), tam=9)

    if cv.get("cursos"):
        pdf.seccion(nombres["cursos"])
        for c in cv["cursos"]:
            pdf.vineta(c)

    if cv.get("idiomas"):
        pdf.seccion(nombres["idiomas"])
        pdf.parrafo(" | ".join(cv["idiomas"]))

    pdf.output(str(ruta))
    return ruta
