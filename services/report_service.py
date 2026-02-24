from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from datetime import datetime
import os
from config.settings import settings

class ReportService:
    """Servicio para generar reportes PDF"""
    
    @staticmethod
    def generar_factura(estancia, consumos, pagos):
        """Generar factura de estancia"""
        filename = f"factura_{estancia.id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        filepath = os.path.join(settings.REPORTS_DIR, filename)
        
        # Asegurar que el directorio existe
        os.makedirs(settings.REPORTS_DIR, exist_ok=True)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            alignment=TA_CENTER,
            spaceAfter=30
        )
        story.append(Paragraph("FACTURA DE HOSPEDAJE", title_style))
        
        # Información del hotel
        story.append(Paragraph(f"<b>Hotel:</b> {settings.APP_NAME}", styles['Normal']))
        story.append(Paragraph(f"<b>Fecha:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Información del cliente
        cliente = estancia.reserva.cliente
        story.append(Paragraph("<b>DATOS DEL CLIENTE:</b>", styles['Heading2']))
        story.append(Paragraph(f"<b>Nombre:</b> {cliente.nombre_completo}", styles['Normal']))
        story.append(Paragraph(f"<b>Documento:</b> {cliente.tipo_documento} {cliente.numero_documento}", styles['Normal']))
        story.append(Paragraph(f"<b>Email:</b> {cliente.email or 'N/A'}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Información de la estancia
        story.append(Paragraph("<b>DETALLE DE LA ESTANCIA:</b>", styles['Heading2']))
        data_estancia = [
            ['Habitación', 'Check-in', 'Check-out', 'Noches', 'Precio/noche'],
            [
                estancia.habitacion.numero_habitacion,
                estancia.fecha_checkin.strftime('%d/%m/%Y %H:%M'),
                estancia.fecha_checkout.strftime('%d/%m/%Y %H:%M') if estancia.fecha_checkout else 'N/A',
                str(estancia.total_noches),
                f"${estancia.habitacion.tipo.precio_base:.2f}"
            ]
        ]
        
        table = Table(data_estancia, colWidths=[1.2*inch, 1.5*inch, 1.5*inch, 0.8*inch, 1.2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
        story.append(Spacer(1, 20))
        
        # Consumos
        if consumos:
            story.append(Paragraph("<b>CONSUMOS:</b>", styles['Heading2']))
            data_consumos = [['Producto', 'Cantidad', 'P.Unitario', 'Subtotal']]
            for c in consumos:
                data_consumos.append([
                    c.producto.nombre,
                    str(c.cantidad),
                    f"${c.precio_unitario:.2f}",
                    f"${c.subtotal:.2f}"
                ])
            
            table = Table(data_consumos, colWidths=[3*inch, 1*inch, 1.5*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(table)
            story.append(Spacer(1, 20))
        
        # Pagos
        if pagos:
            story.append(Paragraph("<b>PAGOS REALIZADOS:</b>", styles['Heading2']))
            data_pagos = [['Método', 'Monto', 'Fecha', 'Referencia']]
            for p in pagos:
                data_pagos.append([
                    p.metodo_pago,
                    f"${p.monto:.2f}",
                    p.fecha_pago.strftime('%d/%m/%Y %H:%M'),
                    p.comprobante_referencia or 'N/A'
                ])
            
            table = Table(data_pagos, colWidths=[2*inch, 1.5*inch, 2*inch, 1.5*inch])
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            story.append(table)
            story.append(Spacer(1, 20))
        
        # Totales
        story.append(Paragraph(f"<b>Subtotal noches:</b> ${estancia.total_noches * estancia.habitacion.tipo.precio_base:.2f}", styles['Normal']))
        story.append(Paragraph(f"<b>Total consumos:</b> ${estancia.total_consumos:.2f}", styles['Normal']))
        story.append(Paragraph(f"<b>TOTAL A PAGAR:</b> ${estancia.total_factura:.2f}", styles['Heading2']))
        
        # Generar PDF
        doc.build(story)
        return filepath
    
    @staticmethod
    def generar_reporte_ocupacion(fecha_inicio, fecha_fin, datos):
        """Generar reporte de ocupación"""
        filename = f"reporte_ocupacion_{fecha_inicio.strftime('%Y%m%d')}_{fecha_fin.strftime('%Y%m%d')}.pdf"
        filepath = os.path.join(settings.REPORTS_DIR, filename)
        
        os.makedirs(settings.REPORTS_DIR, exist_ok=True)
        
        doc = SimpleDocTemplate(filepath, pagesize=A4)
        story = []
        styles = getSampleStyleSheet()
        
        # Título
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=20,
            alignment=TA_CENTER,
            spaceAfter=30
        )
        story.append(Paragraph("REPORTE DE OCUPACIÓN", title_style))
        
        # Período
        story.append(Paragraph(f"<b>Período:</b> {fecha_inicio.strftime('%d/%m/%Y')} - {fecha_fin.strftime('%d/%m/%Y')}", styles['Normal']))
        story.append(Paragraph(f"<b>Fecha de generación:</b> {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Tabla de ocupación
        data = [['Fecha', 'Habitaciones Ocupadas', 'Ingresos']]
        for d in datos:
            data.append([
                d['fecha'].strftime('%d/%m/%Y'),
                str(d['ocupadas']),
                f"${d['ingresos']:.2f}"
            ])
        
        table = Table(data, colWidths=[2*inch, 2.5*inch, 2.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        story.append(table)
        
        doc.build(story)
        return filepath