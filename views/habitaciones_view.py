import streamlit as st
import pandas as pd
from controllers.habitacion_controller import HabitacionController
from config.database import get_db

def show_habitaciones():
    st.title("🛏️ Gestión de Habitaciones")
    
    db = next(get_db())
    controller = HabitacionController(db)
    
    tab1, tab2, tab3 = st.tabs(["📋 Listado", "➕ Nueva Habitación", "📊 Estado Actual"])
    
    with tab1:
        st.subheader("Todas las Habitaciones")
        
        habitaciones = controller.get_all_habitaciones()
        tipos = {t.id: t.nombre for t in controller.get_tipos_habitacion()}
        
        if habitaciones:
            data = []
            for h in habitaciones:
                data.append({
                    'N°': h.numero_habitacion,
                    'Tipo': tipos.get(h.tipo_id, 'N/A'),
                    'Piso': h.piso or '-',
                    'Estado': h.estado.upper(),
                    'Precio': f"${h.tipo.precio_base:.2f}" if h.tipo else 'N/A'
                })
            
            df = pd.DataFrame(data)
            
            # Colorear según estado
            def color_estado(val):
                colors = {
                    'DISPONIBLE': 'background-color: #90EE90',
                    'OCUPADA': 'background-color: #FFB6C1',
                    'RESERVADA': 'background-color: #FFD700',
                    'MANTENIMIENTO': 'background-color: #D3D3D3'
                }
                return colors.get(val, '')
            
            styled_df = df.style.applymap(color_estado, subset=['Estado'])
            st.dataframe(styled_df, use_container_width=True)
        else:
            st.info("No hay habitaciones registradas")
    
    with tab2:
        st.subheader("Registrar Nueva Habitación")
        
        tipos = controller.get_tipos_habitacion()
        tipo_options = {t.id: f"{t.nombre} - ${t.precio_base}" for t in tipos}
        
        with st.form("form_nueva_habitacion"):
            col1, col2 = st.columns(2)
            
            with col1:
                numero = st.text_input("Número de Habitación*")
                tipo_id = st.selectbox(
                    "Tipo de Habitación*",
                    options=list(tipo_options.keys()),
                    format_func=lambda x: tipo_options[x]
                )
            
            with col2:
                piso = st.number_input("Piso", min_value=1, max_value=20, value=1)
                estado = st.selectbox(
                    "Estado Inicial",
                    options=['disponible', 'mantenimiento', 'limpieza']
                )
            
            notas = st.text_area("Notas (opcional)")
            
            submitted = st.form_submit_button("Registrar Habitación", use_container_width=True)
            
            if submitted:
                if not numero:
                    st.error("El número de habitación es obligatorio")
                elif controller.get_habitacion_by_numero(numero):
                    st.error(f"Ya existe una habitación con el número {numero}")
                else:
                    data = {
                        'numero_habitacion': numero,
                        'tipo_id': tipo_id,
                        'piso': piso,
                        'estado': estado,
                        'notas': notas if notas else None
                    }
                    
                    hab = controller.create_habitacion(data)
                    st.success(f"Habitación {hab.numero_habitacion} registrada exitosamente!")
    
    with tab3:
        st.subheader("Estado Actual de Habitaciones")
        
        col1, col2, col3, col4 = st.columns(4)
        
        disponibles = len(controller.get_habitaciones_disponibles())
        ocupadas = len([h for h in controller.get_all_habitaciones() if h.estado == 'ocupada'])
        reservadas = len([h for h in controller.get_all_habitaciones() if h.estado == 'reservada'])
        mantenimiento = len([h for h in controller.get_all_habitaciones() if h.estado in ['mantenimiento', 'limpieza']])
        
        with col1:
            st.metric("🟢 Disponibles", disponibles)
        with col2:
            st.metric("🔴 Ocupadas", ocupadas)
        with col3:
            st.metric("🟡 Reservadas", reservadas)
        with col4:
            st.metric("⚪ Mantenimiento", mantenimiento)
        
        # Mapa de pisos
        st.subheader("Distribución por Pisos")
        pisos = {}
        for h in controller.get_all_habitaciones():
            if h.piso not in pisos:
                pisos[h.piso] = []
            pisos[h.piso].append(h)
        
        for piso in sorted(pisos.keys()):
            with st.expander(f"Piso {piso}"):
                cols = st.columns(4)
                for i, hab in enumerate(pisos[piso]):
                    with cols[i % 4]:
                        color = {
                            'disponible': '🟢',
                            'ocupada': '🔴',
                            'reservada': '🟡',
                            'mantenimiento': '⚪',
                            'limpieza': '⚪'
                        }.get(hab.estado, '⚪')
                        
                        st.markdown(f"{color} **{hab.numero_habitacion}**")
                        st.caption(f"{hab.tipo.nombre if hab.tipo else 'N/A'}")
    
    db.close()