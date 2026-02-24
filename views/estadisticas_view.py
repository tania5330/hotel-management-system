import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
from services.estadisticas_service import EstadisticasService
from config.database import get_db

def show_estadisticas():
    st.title("📈 Estadísticas y Análisis")
    
    db = next(get_db())
    stats_service = EstadisticasService(db)
    
    # Selector de período
    col1, col2 = st.columns(2)
    with col1:
        periodo = st.selectbox(
            "Período de análisis",
            options=['Últimos 7 días', 'Últimos 30 días', 'Últimos 90 días', 'Año actual', 'Personalizado']
        )
    
    # Definir fechas según período
    hoy = datetime.now().date()
    
    if periodo == 'Últimos 7 días':
        fecha_desde = hoy - timedelta(days=7)
        fecha_hasta = hoy
    elif periodo == 'Últimos 30 días':
        fecha_desde = hoy - timedelta(days=30)
        fecha_hasta = hoy
    elif periodo == 'Últimos 90 días':
        fecha_desde = hoy - timedelta(days=90)
        fecha_hasta = hoy
    elif periodo == 'Año actual':
        fecha_desde = datetime(hoy.year, 1, 1).date()
        fecha_hasta = hoy
    else:  # Personalizado
        col1, col2 = st.columns(2)
        with col1:
            fecha_desde = st.date_input("Fecha desde", value=hoy - timedelta(days=30))
        with col2:
            fecha_hasta = st.date_input("Fecha hasta", value=hoy)
    
    st.markdown("---")
    
    # KPIs principales
    kpis = stats_service.get_kpis_diarios()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🏨 Ocupación", f"{kpis['ocupacion']}%", 
                  delta=f"{kpis['habitaciones_disponibles']} libres")
    with col2:
        st.metric("💰 Ingresos Hoy", f"${kpis['ingresos_hoy']:,.2f}")
    with col3:
        st.metric("📅 Reservas Hoy", kpis['reservas_hoy'])
    with col4:
        st.metric("⭐ Rating Promedio", "4.5 ★", delta="0.2 ★")
    
    st.markdown("---")
    
    # Gráfico 1: Ingresos por día
    st.subheader("📊 Ingresos Diarios")
    
    # Obtener datos de ingresos por día
    from sqlalchemy import func
    from models.pago import Pago
    
    ingresos_diarios = db.query(
        func.date(Pago.fecha_pago).label('fecha'),
        func.sum(Pago.monto).label('total')
    ).filter(
        func.date(Pago.fecha_pago).between(fecha_desde, fecha_hasta)
    ).group_by('fecha').order_by('fecha').all()
    
    if ingresos_diarios:
        df_ingresos = pd.DataFrame([{
            'fecha': i.fecha,
            'ingresos': float(i.total)
        } for i in ingresos_diarios])
        
        fig = px.line(
            df_ingresos, 
            x='fecha', 
            y='ingresos',
            title='Evolución de Ingresos Diarios',
            labels={'fecha': 'Fecha', 'ingresos': 'Ingresos ($)'},
            markers=True
        )
        fig.update_traces(line_color='#2E86AB')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay datos de ingresos para el período seleccionado")
    
    # Gráfico 2: Ocupación por tipo de habitación
    st.subheader("🛏️ Ocupación por Tipo de Habitación")
    
    df_ocupacion = stats_service.get_ocupacion_por_tipo()
    
    if not df_ocupacion.empty:
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                df_ocupacion,
                values='ocupadas',
                names='tipo',
                title='Distribución de Ocupación Actual',
                hole=0.4
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            # Tabla de ocupación
            st.dataframe(
                df_ocupacion[['tipo', 'ocupadas', 'total', 'porcentaje']].rename(
                    columns={'tipo': 'Tipo', 'ocupadas': 'Ocupadas', 
                            'total': 'Total', 'porcentaje': '% Ocupación'}
                ),
                use_container_width=True
            )
    else:
        st.info("No hay datos de ocupación disponibles")
    
    # Gráfico 3: Tendencia de reservas
    st.subheader("📅 Tendencia de Reservas")
    
    df_tendencia = stats_service.get_tendencia_reservas(dias=30)
    
    if not df_tendencia.empty:
        fig = px.bar(
            df_tendencia,
            x='fecha',
            y='reservas',
            title='Reservas por Día (Últimos 30 días)',
            labels={'fecha': 'Fecha', 'reservas': 'Cantidad de Reservas'},
            color='reservas',
            color_continuous_scale='Viridis'
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay datos de reservas para mostrar")
    
    # Gráfico 4: Métodos de pago
    st.subheader("💳 Distribución de Métodos de Pago")
    
    from models.pago import Pago
    
    metodos_pago = db.query(
        Pago.metodo_pago,
        func.count(Pago.id).label('cantidad'),
        func.sum(Pago.monto).label('total')
    ).filter(
        Pago.fecha_pago.between(
            datetime.combine(fecha_desde, datetime.min.time()),
            datetime.combine(fecha_hasta, datetime.max.time())
        )
    ).group_by(Pago.metodo_pago).all()
    
    if metodos_pago:
        df_metodos = pd.DataFrame([{
            'Método': m.metodo_pago,
            'Cantidad': m.cantidad,
            'Total': float(m.total)
        } for m in metodos_pago])
        
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.pie(
                df_metodos,
                values='Cantidad',
                names='Método',
                title='Por Cantidad de Transacciones'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fig = px.pie(
                df_metodos,
                values='Total',
                names='Método',
                title='Por Monto Recaudado'
            )
            st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay datos de pagos para el período seleccionado")
    
    # Gráfico 5: Top clientes
    st.subheader("👑 Top Clientes por Gasto")
    
    from models.cliente import Cliente
    from models.reserva import Reserva
    from models.estancia import Estancia
    from models.pago import Pago
    
    top_clientes = db.query(
        Cliente,
        func.count(Reserva.id).label('reservas'),
        func.sum(Pago.monto).label('total_gastado')
    ).join(
        Reserva, Cliente.id == Reserva.cliente_id
    ).join(
        Estancia, Reserva.id == Estancia.reserva_id
    ).join(
        Pago, Estancia.id == Pago.estancia_id
    ).filter(
        Pago.fecha_pago.between(
            datetime.combine(fecha_desde, datetime.min.time()),
            datetime.combine(fecha_hasta, datetime.max.time())
        )
    ).group_by(Cliente.id).order_by(
        func.sum(Pago.monto).desc()
    ).limit(10).all()
    
    if top_clientes:
        data_top = []
        for cliente, reservas, total in top_clientes:
            data_top.append({
                'Cliente': cliente.nombre_completo,
                'Documento': cliente.numero_documento,
                'Reservas': reservas,
                'Total Gastado': f"${float(total):,.2f}"
            })
        
        df_top = pd.DataFrame(data_top)
        st.dataframe(df_top, use_container_width=True)
    else:
        st.info("No hay datos de clientes para mostrar")
    
    # Exportar datos
    st.markdown("---")
    if st.button("📥 Exportar Estadísticas a CSV"):
        # Crear CSV con todas las estadísticas
        import io
        import csv
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        writer.writerow(['ESTADÍSTICAS HOTEL'])
        writer.writerow([f'Período: {fecha_desde} a {fecha_hasta}'])
        writer.writerow([])
        
        writer.writerow(['KPIs Principales'])
        writer.writerow(['Métrica', 'Valor'])
        writer.writerow(['Ocupación', f"{kpis['ocupacion']}%"])
        writer.writerow(['Ingresos Hoy', f"${kpis['ingresos_hoy']}"])
        writer.writerow(['Reservas Hoy', kpis['reservas_hoy']])
        
        st.download_button(
            label="📥 Descargar CSV",
            data=output.getvalue(),
            file_name=f'estadisticas_hotel_{hoy.strftime("%Y%m%d")}.csv',
            mime='text/csv'
        )
    
    db.close()