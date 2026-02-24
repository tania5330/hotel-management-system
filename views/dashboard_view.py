import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from services.estadisticas_service import EstadisticasService
from config.database import get_db
from datetime import datetime

def show_dashboard():
    """Mostrar dashboard principal"""
    # st.set_page_config(
    #     page_title="Dashboard - Hotel Management",
    #     page_icon="📊",
    #     layout="wide"
    # )
    
    # Verificar autenticación
    if 'user' not in st.session_state:
        st.warning("Por favor inicie sesión")
        st.session_state['page'] = 'login'
        st.rerun()
        return
    
    st.title("📊 Dashboard Hotel")
    st.markdown(f"Bienvenido, **{st.session_state['user']['nombre']}**")
    
    # Obtener datos
    db = next(get_db())
    stats_service = EstadisticasService(db)
    
    # KPIs
    kpis = stats_service.get_kpis_diarios()
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            label="🏨 Ocupación Actual",
            value=f"{kpis['ocupacion']}%",
            delta=f"{kpis['habitaciones_disponibles']} disponibles"
        )
    
    with col2:
        st.metric(
            label="💰 Ingresos Hoy",
            value=f"${kpis['ingresos_hoy']:,.2f}",
            delta=None
        )
    
    with col3:
        st.metric(
            label="📅 Reservas Hoy",
            value=kpis['reservas_hoy'],
            delta=None
        )
    
    with col4:
        st.metric(
            label="🛏️ Habitaciones Libres",
            value=kpis['habitaciones_disponibles'],
            delta=None
        )
    
    st.markdown("---")
    
    # Gráficos
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Ingresos Mensuales")
        df_ingresos = stats_service.get_ingresos_mensuales()
        
        fig = px.bar(
            df_ingresos,
            x='mes',
            y='ingresos',
            title="Ingresos por Mes",
            labels={'mes': 'Mes', 'ingresos': 'Ingresos ($)'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("🛏️ Ocupación por Tipo")
        df_ocupacion = stats_service.get_ocupacion_por_tipo()
        
        fig = px.pie(
            df_ocupacion,
            values='ocupadas',
            names='tipo',
            title="Distribución de Ocupación"
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Ocupación actual por estado
    st.subheader("🏨 Estado de Habitaciones (Actual)")
    from models.habitacion import Habitacion
    db_states = {
        'disponible': stats_service.db.query(Habitacion).filter(Habitacion.estado == 'disponible').count(),
        'ocupada': stats_service.db.query(Habitacion).filter(Habitacion.estado == 'ocupada').count(),
        'reservada': stats_service.db.query(Habitacion).filter(Habitacion.estado == 'reservada').count(),
        'mantenimiento': stats_service.db.query(Habitacion).filter(Habitacion.estado == 'mantenimiento').count(),
        'limpieza': stats_service.db.query(Habitacion).filter(Habitacion.estado == 'limpieza').count(),
    }
    df_estados = pd.DataFrame([
        {'estado': k.capitalize(), 'cantidad': v} for k, v in db_states.items()
    ])
    fig_estados = px.bar(df_estados, x='estado', y='cantidad', title="Estado Actual de Habitaciones")
    st.plotly_chart(fig_estados, use_container_width=True)
    
    # Tendencia de reservas
    st.subheader("📊 Tendencia de Reservas")
    df_tendencia = stats_service.get_tendencia_reservas()
    
    if not df_tendencia.empty:
        fig = px.line(
            df_tendencia,
            x='fecha',
            y='reservas',
            title="Reservas en los Últimos 30 Días",
            markers=True
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No hay datos suficientes para mostrar la tendencia")
    
    db.close()
