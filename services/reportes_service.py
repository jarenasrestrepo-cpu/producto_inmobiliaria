"""Servicio de exportación de comprobantes PDF (ReportLab) y reportes Excel (OpenPyXL)."""

from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Sequence

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from config import EMPRESA, LOGO_PATH
from models.venta_model import TotalesVenta
from utils.formato import formato_fecha, formato_moneda, to_decimal
from utils.generar_logo import asegurar_logo


class ReportesService:
    """Genera comprobantes PDF de ventas y reportes tabulares en Excel."""

    def generar_pdf_venta(
        self,
        ruta_destino: str,
        venta: dict[str, Any],
        detalles: Sequence[dict[str, Any]],
        totales: TotalesVenta,
    ) -> str:
        """Crea un comprobante/factura PDF profesional con logotipo y detalle."""
        asegurar_logo(LOGO_PATH)
        destino = Path(ruta_destino)
        destino.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(
            str(destino),
            pagesize=LETTER,
            leftMargin=0.6 * inch,
            rightMargin=0.6 * inch,
            topMargin=0.55 * inch,
            bottomMargin=0.55 * inch,
        )

        styles = getSampleStyleSheet()
        estilo_titulo = ParagraphStyle(
            "TituloEmpresa",
            parent=styles["Heading1"],
            fontSize=16,
            textColor=colors.HexColor("#1B365D"),
            spaceAfter=2,
        )
        estilo_sub = ParagraphStyle(
            "SubEmpresa",
            parent=styles["Normal"],
            fontSize=8.5,
            textColor=colors.HexColor("#4A5568"),
            leading=11,
        )
        estilo_doc_num = ParagraphStyle(
            "DocNum",
            parent=styles["Heading2"],
            fontSize=12,
            alignment=2,
            textColor=colors.HexColor("#1B365D"),
        )
        estilo_seccion = ParagraphStyle(
            "Seccion",
            parent=styles["Heading3"],
            fontSize=10,
            textColor=colors.HexColor("#1B365D"),
            spaceBefore=10,
            spaceAfter=4,
        )
        estilo_celda = ParagraphStyle(
            "Celda",
            parent=styles["Normal"],
            fontSize=8.5,
            leading=11,
        )

        elementos: list[Any] = []

        # Encabezado con logotipo y datos de empresa
        logo_flowable: Any = ""
        if LOGO_PATH.exists():
            logo_flowable = RLImage(str(LOGO_PATH), width=0.85 * inch, height=0.85 * inch)

        datos_empresa = Paragraph(
            f"<b>{EMPRESA.nombre}</b><br/>"
            f"{EMPRESA.eslogan}<br/>"
            f"RUC: {EMPRESA.ruc} | Tel: {EMPRESA.telefono}<br/>"
            f"{EMPRESA.direccion}<br/>"
            f"{EMPRESA.correo} | {EMPRESA.sitio_web}",
            estilo_sub,
        )
        num_ref = int(venta["numero_referencia"])
        bloque_doc = Paragraph(
            f"<b>COMPROBANTE DE VENTA</b><br/>"
            f"Referencia N° {num_ref:06d}<br/>"
            f"Fecha: {formato_fecha(venta.get('fecha'))}<br/>"
            f"Estado: {venta.get('estado_actual', '')}",
            estilo_doc_num,
        )

        tabla_header = Table(
            [[logo_flowable, datos_empresa, bloque_doc]],
            colWidths=[1.0 * inch, 3.8 * inch, 2.5 * inch],
        )
        tabla_header.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LINEBELOW", (0, 0), (-1, 0), 1.5, colors.HexColor("#1B365D")),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                ]
            )
        )
        elementos.append(tabla_header)
        elementos.append(Spacer(1, 10))

        # Datos de las partes y de la propiedad
        elementos.append(Paragraph("DATOS DE LA OPERACIÓN Y PARTES", estilo_seccion))
        info_data = [
            [
                Paragraph("<b>Comprador (Cliente):</b>", estilo_celda),
                Paragraph(str(venta.get("comprador_nombre", "")), estilo_celda),
                Paragraph("<b>Vendedor (Propietario):</b>", estilo_celda),
                Paragraph(str(venta.get("vendedor_nombre", "")), estilo_celda),
            ],
            [
                Paragraph("<b>Contacto Comprador:</b>", estilo_celda),
                Paragraph(
                    f"{venta.get('comprador_telefono', '')} / {venta.get('comprador_correo', '')}",
                    estilo_celda,
                ),
                Paragraph("<b>RUC / Doc. Vendedor:</b>", estilo_celda),
                Paragraph(str(venta.get("vendedor_ruc", "")), estilo_celda),
            ],
            [
                Paragraph("<b>Propiedad:</b>", estilo_celda),
                Paragraph(str(venta.get("propiedad_direccion", "")), estilo_celda),
                Paragraph("<b>Tipo / Subtipo:</b>", estilo_celda),
                Paragraph(
                    f"{venta.get('propiedad_tipo', '')} {venta.get('propiedad_subtipo', '')}".strip(),
                    estilo_celda,
                ),
            ],
            [
                Paragraph("<b>Forma de Pago:</b>", estilo_celda),
                Paragraph(str(venta.get("forma_pago", "")), estilo_celda),
                Paragraph("<b>Est. Escrituración:</b>", estilo_celda),
                Paragraph(
                    formato_fecha(venta.get("fecha_estimada_escrituracion")) or "N/D",
                    estilo_celda,
                ),
            ],
        ]
        tabla_info = Table(
            info_data,
            colWidths=[1.35 * inch, 2.3 * inch, 1.45 * inch, 2.2 * inch],
        )
        tabla_info.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F7FAFC")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elementos.append(tabla_info)
        elementos.append(Spacer(1, 10))

        # Tabla de detalle
        elementos.append(Paragraph("DETALLE DE CONCEPTOS FACTURADOS", estilo_seccion))
        filas_detalle: list[list[Any]] = [
            ["#", "Concepto / Descripción", "Cant.", "Valor Unitario", "Subtotal"]
        ]
        for idx, item in enumerate(detalles, start=1):
            filas_detalle.append(
                [
                    str(idx),
                    Paragraph(str(item.get("concepto", "")), estilo_celda),
                    str(item.get("cantidad", 1)),
                    formato_moneda(item.get("valor_unitario", 0)),
                    formato_moneda(item.get("subtotal", 0)),
                ]
            )

        tabla_detalle = Table(
            filas_detalle,
            colWidths=[0.4 * inch, 3.6 * inch, 0.6 * inch, 1.35 * inch, 1.35 * inch],
        )
        tabla_detalle.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1B365D")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 9),
                    ("ALIGN", (0, 0), (0, -1), "CENTER"),
                    ("ALIGN", (2, 0), (2, -1), "CENTER"),
                    ("ALIGN", (3, 0), (-1, -1), "RIGHT"),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EDF2F7")]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
                    ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        elementos.append(tabla_detalle)
        elementos.append(Spacer(1, 12))

        # Totales
        reserva = to_decimal(venta.get("reserva_recibida", 0))
        saldo = max(Decimal("0.00"), totales.total - reserva)
        comision = to_decimal(venta.get("comisiones_generadas", 0))

        filas_totales = [
            ["Subtotal:", formato_moneda(totales.subtotal)],
            ["Impuestos (Exento):", formato_moneda(totales.impuestos)],
            ["TOTAL OPERACIÓN:", formato_moneda(totales.total)],
            ["Reserva Recibida:", formato_moneda(reserva)],
            ["Saldo Pendiente:", formato_moneda(saldo)],
            ["Comisión Generada:", formato_moneda(comision)],
        ]
        tabla_totales = Table(
            filas_totales, colWidths=[1.8 * inch, 1.5 * inch], hAlign="RIGHT"
        )
        tabla_totales.setStyle(
            TableStyle(
                [
                    ("ALIGN", (0, 0), (0, -1), "RIGHT"),
                    ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                    ("FONTNAME", (0, 2), (1, 2), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 2), (1, 2), 10.5),
                    ("BACKGROUND", (0, 2), (1, 2), colors.HexColor("#E2E8F0")),
                    ("LINEABOVE", (0, 2), (1, 2), 1, colors.HexColor("#1B365D")),
                    ("LINEBELOW", (0, 2), (1, 2), 1, colors.HexColor("#1B365D")),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        elementos.append(tabla_totales)

        condiciones = str(venta.get("condiciones_especiales") or "").strip()
        if condiciones:
            elementos.append(Spacer(1, 10))
            elementos.append(Paragraph("CONDICIONES ESPECIALES", estilo_seccion))
            elementos.append(Paragraph(condiciones, estilo_celda))

        elementos.append(Spacer(1, 16))
        elementos.append(
            Paragraph(
                f"Documento emitido el {datetime.now().strftime('%Y-%m-%d %H:%M')} — {EMPRESA.nombre}",
                estilo_sub,
            )
        )

        doc.build(elementos)
        return str(destino)

    def generar_excel_ventas(
        self,
        ruta_destino: str,
        ventas: Sequence[dict[str, Any]],
        fecha_desde: date | None = None,
        fecha_hasta: date | None = None,
    ) -> str:
        """Genera un libro Excel con encabezados en negrita, moneda y fila de total."""
        destino = Path(ruta_destino)
        destino.parent.mkdir(parents=True, exist_ok=True)

        wb = Workbook()
        ws = wb.active
        ws.title = "Operaciones de Venta"

        # Título institucional
        ws.merge_cells("A1:K1")
        ws["A1"] = f"{EMPRESA.nombre} — Reporte de Operaciones de Venta"
        ws["A1"].font = Font(name="Calibri", size=14, bold=True, color="1B365D")
        ws["A1"].alignment = Alignment(horizontal="left", vertical="center")

        rango_txt = (
            f"Rango de fechas: {fecha_desde.strftime('%Y-%m-%d') if fecha_desde else 'Inicio'} "
            f"hasta {fecha_hasta.strftime('%Y-%m-%d') if fecha_hasta else 'Actual'} | "
            f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )
        ws.merge_cells("A2:K2")
        ws["A2"] = rango_txt
        ws["A2"].font = Font(name="Calibri", size=10, italic=True, color="4A5568")

        encabezados = [
            "N° Ref.",
            "Fecha",
            "Propiedad",
            "Tipo",
            "Vendedor",
            "Comprador",
            "Forma de Pago",
            "Estado",
            "Reserva",
            "Comisión",
            "Total Acordado",
        ]

        header_row = 4
        header_fill = PatternFill(start_color="1B365D", end_color="1B365D", fill_type="solid")
        header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
        thin_border = Border(
            left=Side(style="thin", color="CBD5E0"),
            right=Side(style="thin", color="CBD5E0"),
            top=Side(style="thin", color="CBD5E0"),
            bottom=Side(style="thin", color="CBD5E0"),
        )

        for col_idx, titulo in enumerate(encabezados, start=1):
            celda = ws.cell(row=header_row, column=col_idx, value=titulo)
            celda.font = header_font
            celda.fill = header_fill
            celda.alignment = Alignment(horizontal="center", vertical="center")
            celda.border = thin_border
        ws.row_dimensions[header_row].height = 24

        moneda_fmt = '"$"#,##0.00'
        fila_actual = header_row + 1
        primera_fila_datos = fila_actual

        for v in ventas:
            valores = [
                int(v["numero_referencia"]),
                formato_fecha(v.get("fecha")),
                str(v.get("propiedad", "")),
                str(v.get("tipo_propiedad", "")),
                str(v.get("vendedor", "")),
                str(v.get("comprador", "")),
                str(v.get("forma_pago", "")),
                str(v.get("estado_actual", "")),
                float(to_decimal(v.get("reserva_recibida", 0))),
                float(to_decimal(v.get("comisiones_generadas", 0))),
                float(to_decimal(v.get("precio_final_acordado", 0))),
            ]
            for col_idx, val in enumerate(valores, start=1):
                celda = ws.cell(row=fila_actual, column=col_idx, value=val)
                celda.border = thin_border
                if col_idx in (1, 2, 4, 8):
                    celda.alignment = Alignment(horizontal="center", vertical="center")
                elif col_idx in (9, 10, 11):
                    celda.number_format = moneda_fmt
                    celda.alignment = Alignment(horizontal="right", vertical="center")
                else:
                    celda.alignment = Alignment(horizontal="left", vertical="center")
            fila_actual += 1

        ultima_fila_datos = fila_actual - 1

        # Fila de totales en negrita
        total_fill = PatternFill(start_color="E2E8F0", end_color="E2E8F0", fill_type="solid")
        total_font = Font(name="Calibri", size=11, bold=True, color="1B365D")

        ws.cell(row=fila_actual, column=8, value="TOTAL GENERAL:").font = total_font
        ws.cell(row=fila_actual, column=8).alignment = Alignment(horizontal="right")

        for col_idx in range(1, 12):
            c = ws.cell(row=fila_actual, column=col_idx)
            c.fill = total_fill
            c.border = thin_border
            c.font = total_font

        for col_idx in (9, 10, 11):
            col_letra = get_column_letter(col_idx)
            celda_total = ws.cell(row=fila_actual, column=col_idx)
            if ventas:
                celda_total.value = f"=SUM({col_letra}{primera_fila_datos}:{col_letra}{ultima_fila_datos})"
            else:
                celda_total.value = 0.0
            celda_total.number_format = moneda_fmt
            celda_total.alignment = Alignment(horizontal="right", vertical="center")

        # Anchos recomendados
        anchos = [10, 13, 34, 14, 26, 24, 24, 18, 15, 15, 17]
        for idx, ancho in enumerate(anchos, start=1):
            ws.column_dimensions[get_column_letter(idx)].width = ancho

        wb.save(destino)
        return str(destino)
