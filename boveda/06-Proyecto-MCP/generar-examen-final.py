"""Examen final AYD2 (FerreExpress): convierte las respuestas en markdown al .docx que se sube.

    python3 generar-examen-final.py

Lee  02-Diagramas/examen final/respuestas/Respuestas - Examen Final FerreExpress.md
y escribe el .docx al lado. Formato del paso 6 de `_Método para resolver una tarea`:
sin carátula, monocromo, salto de página solo antes de nivel 1, tablas con encabezado
gris que se repite, láminas como PNG (las anchas en página apaisada propia).
El PDF lo arma el estudiante desde Word.
"""
import os
import re
import sys

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
CARPETA = os.path.join(AQUI, "..", "02-Diagramas", "examen final", "respuestas")
MD = os.path.join(CARPETA, "Respuestas - Examen Final FerreExpress.md")
SALIDA = os.path.join(CARPETA, "Examen Final FerreExpress - Santiago Barrera.docx")

ENCABEZADO = [
    "Análisis y Diseño de Sistemas II, Sección P · Examen final: FerreExpress",
    "Santiago Barrera · Carné: ____________________ · 31 de octubre de 2026",
]
NEGRO = RGBColor(0, 0, 0)


def llano(t):
    # sin rayas largas en lo entregable
    return t.replace(" — ", ": ").replace("—", ", ").replace(" – ", ", ")


def runs(par, texto, tam=None):
    """Inline: **negrita**, *cursiva*, `código`."""
    texto = llano(texto)
    for trozo in re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)", texto):
        if not trozo:
            continue
        if trozo.startswith("**"):
            r = par.add_run(trozo[2:-2]); r.bold = True
        elif trozo.startswith("`"):
            r = par.add_run(trozo[1:-1]); r.font.name = "Consolas"
        elif trozo.startswith("*") and len(trozo) > 2:
            r = par.add_run(trozo[1:-1]); r.italic = True
        else:
            r = par.add_run(trozo)
        r.font.color.rgb = NEGRO
        if tam:
            r.font.size = Pt(tam)


def sombrear(celda, color="D9D9D9"):
    tcPr = celda._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def repetir_encabezado(fila):
    trPr = fila._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader"); el.set(qn("w:val"), "true")
    trPr.append(el)
    cant = OxmlElement("w:cantSplit"); trPr.append(cant)


def celdas(linea):
    return [c.strip() for c in linea.strip().strip("|").split("|")]


def tabla(doc, filas, ancho_util=7.0):
    enc, cuerpo = celdas(filas[0]), [celdas(f) for f in filas[2:]]
    t = doc.add_table(rows=1 + len(cuerpo), cols=len(enc))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    # ancho de columna proporcional al texto (raíz, para no aplastar las cortas)
    peso = []
    for j in range(len(enc)):
        largos = [len(f[j]) for f in [enc] + cuerpo if j < len(f)]
        peso.append(max(6.0, (sum(largos) / len(largos)) ** 0.5 * 1.0 + max(largos) ** 0.5 * 0.4))
    anchos = [Inches(ancho_util * w / sum(peso)) for w in peso]
    for j, col in enumerate(t.columns):      # la grilla manda en Word y en LibreOffice
        col.width = anchos[j]
    for fila in t.rows:
        for j, c in enumerate(fila.cells):
            c.width = anchos[j]
    for i, fila in enumerate([enc] + cuerpo):
        for j in range(len(enc)):
            c = t.rows[i].cells[j]
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            runs(p, fila[j] if j < len(fila) else "", tam=9)
            if i == 0:
                for r in p.runs:
                    r.bold = True
                sombrear(c)
        if i == 0:
            repetir_encabezado(t.rows[0])
        else:
            t.rows[i]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def seccion(doc, apaisada):
    s = doc.add_section(WD_SECTION.NEW_PAGE)
    ancho, alto = Inches(8.5), Inches(11)
    s.orientation = WD_ORIENT.LANDSCAPE if apaisada else WD_ORIENT.PORTRAIT
    s.page_width, s.page_height = (alto, ancho) if apaisada else (ancho, alto)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(s, m, Inches(0.75))
    return s


def es_apaisada(ruta):
    """Apaisada solo si a 7" de ancho la letra quedaría chica (lámina de más de 2700 px a 2x)."""
    if not os.path.exists(ruta):
        return False
    w, h = Image.open(ruta).size
    return w > 2700 and w / float(h) > 1.25


def bloque_apaisado(lineas, i):
    """True si la subsección que abre lineas[i] es solo texto corto + figuras apaisadas
    (sin tablas): entonces el título va en la misma página apaisada que la figura."""
    figs, j = [], i + 1
    while j < len(lineas) and not lineas[j].startswith("#"):
        l = lineas[j]
        if l.startswith("|"):
            return False
        m = re.match(r"!\[(.*?)\]\((.*?)\)", l)
        if m:
            figs.append(os.path.normpath(os.path.join(CARPETA, m.group(2))))
        j += 1
    return len(figs) == 1 and es_apaisada(figs[0])


def figura(doc, ruta, pie, estado):
    if not os.path.exists(ruta):
        p = doc.add_paragraph()
        runs(p, "**[FALTA LA LÁMINA: %s]**" % os.path.basename(ruta))
        print("AVISO: falta", ruta)
        return
    w, h = Image.open(ruta).size
    apaisada = es_apaisada(ruta)
    if apaisada:
        if not estado.get("ya_apaisada"):
            seccion(doc, True)
        estado["ya_apaisada"] = False
        ancho = min(9.5, 5.6 * w / float(h))     # deja lugar al título y al pie
    else:
        ancho = min(7.0, 9.0 * w / float(h))
    doc.add_picture(ruta, width=Inches(ancho))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    runs(p, "*%s*" % pie, tam=9)
    if apaisada:
        seccion(doc, False)
        estado["tras_apaisada"] = True


def main():
    with open(MD, encoding="utf-8") as f:
        texto = f.read()
    texto = re.sub(r"\A---\n.*?\n---\n", "", texto, flags=re.S)
    lineas = texto.split("\n")

    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Arial"; st.font.size = Pt(10.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    st.paragraph_format.space_after = Pt(4)
    for nombre, tam in (("Heading 1", 14), ("Heading 2", 12), ("Heading 3", 11)):
        h = doc.styles[nombre]
        h.font.name = "Arial"; h.font.size = Pt(tam); h.font.bold = True
        h.font.color.rgb = NEGRO
    s0 = doc.sections[0]
    s0.page_width, s0.page_height = Inches(8.5), Inches(11)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(s0, m, Inches(0.75))

    for i, l in enumerate(ENCABEZADO):
        p = doc.add_paragraph(); runs(p, "**%s**" % l if i == 0 else l)
        p.paragraph_format.space_after = Pt(0 if i == 0 else 8)

    estado = {"primer_h1": True, "tras_apaisada": False}
    i = 0
    while i < len(lineas):
        l = lineas[i]
        if not l.strip():
            i += 1; continue
        if l.startswith("# "):
            if estado["primer_h1"]:          # el título ya está en el encabezado
                estado["primer_h1"] = False; i += 1; continue
            h = doc.add_heading(level=1); runs(h, l[2:])
            for r in h.runs:
                r.font.color.rgb = NEGRO; r.font.name = "Arial"
            h.paragraph_format.page_break_before = not estado["tras_apaisada"]
            estado["tras_apaisada"] = False
        elif l.startswith("### "):
            if bloque_apaisado(lineas, i):
                seccion(doc, True); estado["ya_apaisada"] = True
            h = doc.add_heading(level=3); runs(h, l[4:])
            for r in h.runs:
                r.font.color.rgb = NEGRO; r.font.name = "Arial"
            estado["tras_apaisada"] = False
        elif l.startswith("## "):
            if bloque_apaisado(lineas, i):
                seccion(doc, True); estado["ya_apaisada"] = True
            h = doc.add_heading(level=2); runs(h, l[3:])
            for r in h.runs:
                r.font.color.rgb = NEGRO; r.font.name = "Arial"
            estado["tras_apaisada"] = False
        elif l.startswith("|"):
            bloque = []
            while i < len(lineas) and lineas[i].startswith("|"):
                bloque.append(lineas[i]); i += 1
            tabla(doc, bloque); estado["tras_apaisada"] = False
            continue
        elif l.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", l)
            figura(doc, os.path.normpath(os.path.join(CARPETA, m.group(2))), m.group(1), estado)
        elif re.match(r"^(- |\d+\. )", l):
            if l.startswith("- "):
                p = doc.add_paragraph(style="List Bullet")
                runs(p, l[2:])
            else:                            # numeración literal: cada lista arranca en su 1
                p = doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.3)
                p.paragraph_format.first_line_indent = Inches(-0.25)
                runs(p, l)
            estado["tras_apaisada"] = False
        else:
            p = doc.add_paragraph(); runs(p, l)
            estado["tras_apaisada"] = False
        i += 1

    cp = doc.core_properties
    cp.author = cp.last_modified_by = "Santiago Barrera"
    cp.title = "Examen final: FerreExpress"
    doc.save(SALIDA)
    print(SALIDA)
    return 0


if __name__ == "__main__":
    sys.exit(main())
