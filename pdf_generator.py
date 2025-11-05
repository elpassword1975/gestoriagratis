
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.utils import simpleSplit
from datetime import datetime

def euros(valor: float) -> str:
    return f"{valor:,.2f} €".replace(",", "X").replace(".", ",").replace("X", ".")

def generate_modelo_303_pdf(buffer, data: dict):
    """
    Genera un PDF sencillo tipo 'Modelo 303' con los datos básicos.
    buffer: file-like (BytesIO)
    data: dict con claves:
      periodo, anio, nombre, nif, base_imponible, tipo_iva, iva_soportado, gastos_deducibles, observaciones
    """
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    margin = 20 * mm
    y = height - margin

    def line(text, size=11, dy=8*mm, bold=False):
        nonlocal y
        c.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        wrapped = simpleSplit(text, "Helvetica-Bold" if bold else "Helvetica", size, width - 2*margin)
        for w in wrapped:
            c.drawString(margin, y, w)
            y -= dy

    # Cabecera
    line("ADiÓS GESTORÍAS — MODELO 303 (MVP)", size=14, bold=True, dy=9*mm)
    line(f"Fecha de generación: {datetime.now().strftime('%Y-%m-%d %H:%M')}", size=9, dy=6*mm)
    c.line(margin, y+2*mm, width - margin, y+2*mm)
    y -= 2*mm

    # Datos del declarante
    line("1) Datos del declarante", bold=True, dy=7*mm)
    line(f"Nombre/Razón social: {data.get('nombre','')}")
    line(f"NIF: {data.get('nif','')}")
    line(f"Periodo: {data.get('periodo','')}   Año: {data.get('anio','')}")

    c.line(margin, y+2*mm, width - margin, y+2*mm)
    y -= 2*mm

    # Cálculos
    base = float(data.get("base_imponible", 0) or 0)
    tipo = float(data.get("tipo_iva", 21) or 21) / 100.0
    iva_repercutido = round(base * tipo, 2)
    iva_soportado = float(data.get("iva_soportado", 0) or 0)
    cuota = round(iva_repercutido - iva_soportado, 2)

    line("2) Resumen de IVA", bold=True, dy=7*mm)
    line(f"Base imponible declarada: {euros(base)}")
    line(f"Tipo de IVA aplicable: {int(tipo*100)} %")
    line(f"IVA repercutido (base × tipo): {euros(iva_repercutido)}")
    line(f"IVA soportado deducible: {euros(iva_soportado)}")
    line(f"Resultado (a ingresar + / a compensar -): {euros(cuota)}", bold=True)

    c.line(margin, y+2*mm, width - margin, y+2*mm)
    y -= 2*mm

    # Observaciones
    obs = data.get("observaciones", "") or ""
    if obs.strip():
        line("3) Observaciones", bold=True, dy=7*mm)
        line(obs, size=10)

    # Pie
    y -= 6*mm
    c.setFont("Helvetica-Oblique", 8)
    c.drawString(margin, y, "Documento generado automáticamente por Adiós Gestorías (MVP). No es un modelo oficial de la AEAT.")
    c.showPage()
    c.save()
