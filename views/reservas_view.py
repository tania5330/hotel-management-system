import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from controllers.reserva_controller import ReservaController
from controllers.cliente_controller import ClienteController
from controllers.habitacion_controller import HabitacionController
from config.database import get_db

def show_reservas():
    st.title("📅 Gestión de Reservas")
    
    db = next(get_db())
    reserva_controller = ReservaController(db)
    cliente_controller = ClienteController(db)
    hab_controller = HabitacionController(db)
    current_user_id = st.session_state.get('user', {}).get('id', 1)
    
    tab1, tab2, tab3 = st.tabs(["📋 Reservas Activas", "➕ Nueva Reserva", "🔍 Disponibilidad"])
    
    with tab1:
        st.subheader("Reservas Confirmadas")
        
        reservas = reserva_controller.get_reservas_activas()
        
        if reservas:
            data = []
            for r in reservas:
                data.append({
                    'ID': r.id,
                    'Cliente': f"{r.cliente.nombre} {r.cliente.apellido}",
                    'Entrada': r.fecha_entrada.strftime('%d/%m/%Y'),
                    'Salida': r.fecha_salida.strftime('%d/%m/%Y'),
                    'Habitaciones': len(r.habitaciones),
                    'Huespedes': r.num_huespedes,
                    'Estado': r.estado,
                    'Acciones': '...'
                })
            
            df = pd.DataFrame(data)
            
            for idx, row in df.iterrows():
                col1, col2, col3, col4, col5, col6, col7 = st.columns([1, 2, 1, 1, 1, 1, 2])
                
                with col1:
                    st.write(row['ID'])
                with col2:
                    st.write(row['Cliente'])
                with col3:
                    st.write(row['Entrada'])
                with col4:
                    st.write(row['Salida'])
                with col5:
                    st.write(row['Habitaciones'])
                with col6:
                    st.write(row['Huespedes'])
                with col7:
                    if st.button("✅ Check-in", key=f"checkin_{row['ID']}"):
                        st.session_state['checkin_reserva'] = row['ID']
                        st.session_state['page'] = 'checkin'
                        st.rerun()
                    if st.button("❌ Cancelar", key=f"cancel_{row['ID']}"):
                        if reserva_controller.cancelar_reserva(row['ID']):
                            st.success("Reserva cancelada")
                            st.rerun()
        else:
            st.info("No hay reservas activas")
    
    with tab2:
        st.subheader("Nueva Reserva")
        
        # Paso 1: Seleccionar cliente
        st.markdown("### 1. Seleccionar Cliente")
        
        buscar_cliente = st.text_input("Buscar cliente por nombre o documento")
        clientes = cliente_controller.search_clientes(buscar_cliente) if buscar_cliente else []
        
        cliente_seleccionado = None
        if clientes:
            cliente_opts = {c.id: f"{c.nombre_completo} - {c.numero_documento}" for c in clientes}
            cliente_id = st.selectbox(
                "Seleccionar cliente",
                options=list(cliente_opts.keys()),
                format_func=lambda x: cliente_opts[x]
            )
            cliente_seleccionado = cliente_controller.get_cliente(cliente_id)
        else:
            if buscar_cliente:
                st.warning("No se encontraron clientes")
            st.info("Ingrese un nombre para buscar o registre un nuevo cliente")
        
        # Paso 2: Fechas
        if cliente_seleccionado:
            st.markdown("### 2. Fechas de Estadía")
            
            col1, col2 = st.columns(2)
            with col1:
                fecha_entrada = st.date_input(
                    "Fecha de Entrada",
                    min_value=datetime.now().date()
                )
            with col2:
                fecha_salida = st.date_input(
                    "Fecha de Salida",
                    min_value=fecha_entrada + timedelta(days=1),
                    value=fecha_entrada + timedelta(days=1)
                )
            
            num_huespedes = st.number_input("Número de Huéspedes", min_value=1, max_value=10, value=2)
            
            # Validaciones de fechas
            if fecha_salida <= fecha_entrada:
                st.error("La fecha de salida debe ser posterior a la de entrada")
                st.stop()
            
            # Paso 3: Verificación en tiempo real de disponibilidad
            st.markdown("### 3. Habitaciones Disponibles")
            disponibles = reserva_controller.check_disponibilidad(
                fecha_entrada, fecha_salida
            )
            if disponibles:
                st.info(f"Disponibles: {len(disponibles)} habitaciones para las fechas seleccionadas")
            else:
                st.warning("No hay habitaciones disponibles para esas fechas")
            
            # Paso 4: Selección de habitaciones
            if disponibles:
                st.markdown("### 3. Habitaciones Disponibles")
                
                # Agrupar por tipo
                tipos = {}
                for h in disponibles:
                    tipo_nombre = h.tipo.nombre
                    if tipo_nombre not in tipos:
                        tipos[tipo_nombre] = []
                    tipos[tipo_nombre].append(h)
                
                habitaciones_seleccionadas = []
                capacidad_total = 0
                
                for tipo, habs in tipos.items():
                    st.markdown(f"**{tipo}** (${habs[0].tipo.precio_base}/noche)")
                    
                    opciones = {h.id: f"{h.numero_habitacion} - Piso {h.piso}" for h in habs}
                    seleccion = st.multiselect(
                        f"Seleccionar habitaciones {tipo}",
                        options=list(opciones.keys()),
                        format_func=lambda x: opciones[x],
                        key=f"sel_{tipo}"
                    )
                    habitaciones_seleccionadas.extend(seleccion)
                
                # Calcular capacidad total
                for hab_id in habitaciones_seleccionadas:
                    h = next((x for x in disponibles if x.id == hab_id), None)
                    if h:
                        capacidad_total += int(h.tipo.capacidad_maxima)
                
                if habitaciones_seleccionadas:
                    st.caption(f"Capacidad total seleccionada: {capacidad_total} huéspedes")
                    if num_huespedes > capacidad_total:
                        st.error("La capacidad total seleccionada no cubre el número de huéspedes")
                    else:
                        if st.button("Confirmar Reserva", type="primary"):
                            data_reserva = {
                                'cliente_id': cliente_seleccionado.id,
                                'usuario_id': current_user_id,
                                'fecha_reserva': datetime.now().date(),
                                'fecha_entrada': fecha_entrada,
                                'fecha_salida': fecha_salida,
                                'num_huespedes': num_huespedes,
                                'estado': 'confirmada'
                            }
                            
                            try:
                                reserva = reserva_controller.create_reserva(
                                    data_reserva, habitaciones_seleccionadas
                                )
                                st.success(f"¡Reserva #{reserva.id} confirmada exitosamente!")
                                st.toast(f"Reserva confirmada #{reserva.id} para {cliente_seleccionado.nombre_completo}", icon="✅")
                                if st.button("➕ Nueva Reserva", use_container_width=True, key="reserva_new"):
                                    st.rerun()
                            except Exception as e:
                                st.error(f"Error al confirmar la reserva: {e}")
    
    with tab3:
        st.subheader("Verificar Disponibilidad")
        
        col1, col2 = st.columns(2)
        with col1:
            check_entrada = st.date_input("Fecha entrada", key="check_ent")
        with col2:
            check_salida = st.date_input("Fecha salida", key="check_sal")
        
        tipo_filtro = st.selectbox(
            "Filtrar por tipo",
            options=['Todos'] + [t.nombre for t in hab_controller.get_tipos_habitacion()]
        )
        
        if st.button("Buscar Disponibilidad"):
            tipo_id = None
            if tipo_filtro != 'Todos':
                tipos = {t.nombre: t.id for t in hab_controller.get_tipos_habitacion()}
                tipo_id = tipos.get(tipo_filtro)
            
            disponibles = reserva_controller.check_disponibilidad(
                check_entrada, check_salida, tipo_id
            )
            
            if disponibles:
                st.success(f"✅ {len(disponibles)} habitaciones disponibles")
                
                data = []
                for h in disponibles:
                    data.append({
                        'Habitación': h.numero_habitacion,
                        'Tipo': h.tipo.nombre,
                        'Piso': h.piso,
                        'Precio/noche': f"${h.tipo.precio_base:.2f}",
                        'Capacidad': h.tipo.capacidad_maxima
                    })
                
                st.dataframe(pd.DataFrame(data), use_container_width=True)
            else:
                st.warning("❌ No hay habitaciones disponibles para esas fechas")
    
    db.close()
