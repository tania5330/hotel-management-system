import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import os
from services.report_service import ReportService
from controllers.estancia_controller import EstanciaController
from controllers.pago_controller import PagoController
from config.database import get_db
from config.settings import settings
from models.estancia import Estancia

def show_reportes():
    st.title("📑 Generación de Reportes")
    
    db = next(get_db())
    estancia_controller = EstanciaController(db)
    pago_controller = PagoController(db)
    
    tab1, tab2, tab3 = st.tabs(["🧾 Facturas", "📊 Reporte de Ocupación", "📈 Reportes Personalizados"])
    
    with tab1:
        st.subheader("Generar Factura")
        
        # Buscar estancia
        busqueda = st.text_input("🔍 Buscar por número de habitación o nombre de cliente")
        
        estancias = db.query(Estancia).order_by(Estancia.fecha_checkin.desc()).limit(50).all()
        
        if busqueda:
            estancias = [
                e for e in estancias 
                if busqueda.lower() in e.habitacion.numero_habitacion.lower() 
                or busqueda.lower() in e.reserva.cliente.nombre_completo.lower()
            ]
        
        if estancias:
            estancia_opciones = {
                e.id: f"{e.habitacion.numero_habitacion} - {e.reserva.cliente.nombre_completo} ({e.fecha_checkin.strftime('%d/%m/%Y')})"
                for e in estancias
            }
            
            estancia_id = st.selectbox(
                "Seleccionar Estancia",
                options=list(estancia_opciones.keys()),
                format_func=lambda x: estancia_opciones[x]
            )
            
            estancia = db.get(Estancia, estancia_id)
            
            if estancia:
                # Mostrar resumen
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Cliente:**", estancia.reserva.cliente.nombre_completo)
                    st.write("**Documento:**", estancia.reserva.cliente.numero_documento)
                    st.write("**Habitación:**", estancia.habitacion.numero_habitacion)
                
                with col2:
                    st.write("**Check-in:**", estancia.fecha_checkin.strftime('%d/%m/%Y %H:%M'))
                    if estancia.fecha_checkout:
                        st.write("**Check-out:**", estancia.fecha_checkout.strftime('%d/%m/%Y %H:%M'))
                    st.write("**Noches:**", estancia.total_noches)
                
                # Consumos
                consumos = estancia.consumos
                if consumos:
                    st.write("**Consumos:**")
                    data_consumos = []
                    for c in consumos:
                        data_consumos.append({
                            'Producto': c.producto.nombre,
                            'Cantidad': c.cantidad,
                            'Precio': f"${c.precio_unitario:.2f}",
                            'Subtotal': f"${c.subtotal:.2f}"
                        })
                    st.dataframe(pd.DataFrame(data_consumos), use_container_width=True)
                
                # Pagos
                pagos = pago_controller.get_pagos_por_estancia(estancia.id)
                
                # Total
                total_noches = estancia.total_noches * estancia.habitacion.tipo.precio_base
                total_consumos = estancia.total_consumos or 0
                total_factura = total_noches + total_consumos
                
                st.markdown("---")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total Noches", f"${total_noches:.2f}")
                with col2:
                    st.metric("Total Consumos", f"${total_consumos:.2f}")
                with col3:
                    st.metric("TOTAL", f"${total_factura:.2f}")
                
                if st.button("📄 Generar Factura PDF", type="primary", use_container_width=True):
                    with st.spinner("Generando factura..."):
                        filepath = ReportService.generar_factura(estancia, consumos, pagos)
                        
                        if filepath and os.path.exists(filepath):
                            with open(filepath, "rb") as pdf_file:
                                pdf_data = pdf_file.read()
                            
                            st.download_button(
                                label="📥 Descargar Factura PDF",
                                data=pdf_data,
                                file_name=os.path.basename(filepath),
                                mime="application/pdf",
                                use_container_width=True
                            )
                            
                            st.success(f"✅ Factura generada: {os.path.basename(filepath)}")
                        else:
                            st.error("Error al generar la factura")
        else:
            st.info("No se encontraron estancias")
    
    with tab2:
        st.subheader("Reporte de Ocupación")
        
        col1, col2 = st.columns(2)
        with col1:
            fecha_inicio = st.date_input(
                "Fecha de inicio",
                value=datetime.now().date() - timedelta(days=30),
                key="ocupacion_inicio"
            )
        with col2:
            fecha_fin = st.date_input(
                "Fecha de fin",
                value=datetime.now().date(),
                key="ocupacion_fin"
            )
        
        if st.button("📊 Generar Reporte de Ocupación", use_container_width=True):
            with st.spinner("Generando reporte..."):
                # Obtener datos de ocupación
                from sqlalchemy import func
                
                ocupacion_diaria = db.query(
                    func.date(Estancia.fecha_checkin).label('fecha'),
                    func.count(Estancia.id).label('ocupadas')
                ).filter(
                    func.date(Estancia.fecha_checkin).between(fecha_inicio, fecha_fin)
                ).group_by('fecha').order_by('fecha').all()
                
                # Obtener ingresos por día
                from models.pago import Pago
                
                ingresos_diarios = db.query(
                    func.date(Pago.fecha_pago).label('fecha'),
                    func.sum(Pago.monto).label('ingresos')
                ).filter(
                    func.date(Pago.fecha_pago).between(fecha_inicio, fecha_fin)
                ).group_by('fecha').order_by('fecha').all()
                
                # Combinar datos
                datos_reporte = []
                fechas_dict = {}
                
                for o in ocupacion_diaria:
                    fechas_dict[o.fecha] = {'ocupadas': o.ocupadas, 'ingresos': 0}
                
                for i in ingresos_diarios:
                    if i.fecha in fechas_dict:
                        fechas_dict[i.fecha]['ingresos'] = float(i.ingresos)
                    else:
                        fechas_dict[i.fecha] = {'ocupadas': 0, 'ingresos': float(i.ingresos)}
                
                for fecha, datos in sorted(fechas_dict.items()):
                    datos_reporte.append({
                        'fecha': fecha,
                        'ocupadas': datos['ocupadas'],
                        'ingresos': datos['ingresos']
                    })
                
                if datos_reporte:
                    # Vista previa
                    df_preview = pd.DataFrame([{
                        'Fecha': d['fecha'].strftime('%d/%m/%Y'),
                        'Habitaciones Ocupadas': d['ocupadas'],
                        'Ingresos': f"${d['ingresos']:.2f}"
                    } for d in datos_reporte])
                    
                    st.dataframe(df_preview, use_container_width=True)
                    
                    # Generar PDF
                    filepath = ReportService.generar_reporte_ocupacion(
                        fecha_inicio, fecha_fin, datos_reporte
                    )
                    
                    if filepath and os.path.exists(filepath):
                        with open(filepath, "rb") as pdf_file:
                            pdf_data = pdf_file.read()
                        
                        st.download_button(
                            label="📥 Descargar Reporte PDF",
                            data=pdf_data,
                            file_name=os.path.basename(filepath),
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.warning("No hay datos para el período seleccionado")
    
    with tab3:
        st.subheader("Reportes Personalizados")
        
        tipo_reporte = st.selectbox(
            "Tipo de Reporte",
            options=[
                "Clientes Frecuentes",
                "Productos Más Vendidos",
                "Ingresos por Método de Pago",
                "Estadísticas por Habitación"
            ]
        )
        
        col1, col2 = st.columns(2)
        with col1:
            fecha_desde = st.date_input("Desde", value=datetime.now().date() - timedelta(days=30))
        with col2:
            fecha_hasta = st.date_input("Hasta", value=datetime.now().date())
        
        if st.button("📊 Generar Reporte", use_container_width=True):
            st.info(f"Generando reporte: {tipo_reporte}")
            from sqlalchemy import func
            
            if tipo_reporte == "Clientes Frecuentes":
                # Top clientes
                from models.cliente import Cliente
                from models.reserva import Reserva
                
                top_clientes = db.query(
                    Cliente,
                    func.count(Reserva.id).label('total_reservas')
                ).join(
                    Reserva, Cliente.id == Reserva.cliente_id
                ).filter(
                    Reserva.fecha_reserva.between(fecha_desde, fecha_hasta)
                ).group_by(Cliente.id).order_by(
                    func.count(Reserva.id).desc()
                ).limit(10).all()
                
                data = []
                for cliente, reservas in top_clientes:
                    data.append({
                        'Cliente': cliente.nombre_completo,
                        'Documento': cliente.numero_documento,
                        'Email': cliente.email or '-',
                        'Reservas': reservas
                    })
                
                st.dataframe(pd.DataFrame(data), use_container_width=True)
            
            elif tipo_reporte == "Productos Más Vendidos":
                from models.consumo import Consumo, Producto
                
                top_productos = db.query(
                    Producto,
                    func.sum(Consumo.cantidad).label('total_vendido'),
                    func.sum(Consumo.cantidad * Consumo.precio_unitario).label('total_recaudado')
                ).join(
                    Consumo, Producto.id == Consumo.producto_id
                ).join(
                    Estancia, Consumo.estancia_id == Estancia.id
                ).filter(
                    Estancia.fecha_checkin.between(fecha_desde, fecha_hasta)
                ).group_by(Producto.id).order_by(
                    func.sum(Consumo.cantidad).desc()
                ).limit(10).all()
                
                data = []
                for prod, cantidad, total in top_productos:
                    data.append({
                        'Producto': prod.nombre,
                        'Categoría': prod.categoria,
                        'Cantidad Vendida': int(cantidad),
                        'Total': f"${float(total):.2f}"
                    })
                
                st.dataframe(pd.DataFrame(data), use_container_width=True)
            
            elif tipo_reporte == "Ingresos por Método de Pago":
                from models.pago import Pago
                
                metodos = db.query(
                    Pago.metodo_pago,
                    func.count(Pago.id).label('transacciones'),
                    func.sum(Pago.monto).label('total')
                ).filter(
                    Pago.fecha_pago.between(
                        datetime.combine(fecha_desde, datetime.min.time()),
                        datetime.combine(fecha_hasta, datetime.max.time())
                    )
                ).group_by(Pago.metodo_pago).all()
                
                data = []
                for metodo, count, total in metodos:
                    data.append({
                        'Método': metodo,
                        'Transacciones': count,
                        'Total': f"${float(total):.2f}",
                        'Promedio': f"${float(total)/count:.2f}" if count > 0 else "$0.00"
                    })
                
                st.dataframe(pd.DataFrame(data), use_container_width=True)
            
            elif tipo_reporte == "Estadísticas por Habitación":
                from models.habitacion import Habitacion
                
                stats_habitaciones = db.query(
                    Habitacion,
                    func.count(Estancia.id).label('veces_ocupada'),
                    func.sum(Estancia.total_consumos).label('total_consumos')
                ).outerjoin(
                    Estancia, Habitacion.id == Estancia.habitacion_id
                ).filter(
                    Estancia.fecha_checkin.between(fecha_desde, fecha_hasta) | (Estancia.id == None)
                ).group_by(Habitacion.id).all()
                
                data = []
                for hab, veces, consumos in stats_habitaciones:
                    data.append({
                        'Habitación': hab.numero_habitacion,
                        'Tipo': hab.tipo.nombre,
                        'Veces Ocupada': veces,
                        'Ingresos por Consumos': f"${float(consumos or 0):.2f}",
                        'Estado Actual': hab.estado
                    })
                
                st.dataframe(pd.DataFrame(data), use_container_width=True)
    
    db.close()
