import streamlit as st
import pandas as pd
from datetime import datetime
from controllers.estancia_controller import EstanciaController
from controllers.reserva_controller import ReservaController
from controllers.habitacion_controller import HabitacionController
from config.database import get_db
from models.estancia import Estancia

def show_checkin_checkout():
    st.title("✅ Check-in / Check-out")
    
    db = next(get_db())
    estancia_controller = EstanciaController(db)
    reserva_controller = ReservaController(db)
    hab_controller = HabitacionController(db)
    current_user_id = st.session_state.get('user', {}).get('id', 1)
    
    tab1, tab2, tab3 = st.tabs(["📋 Check-in", "🚪 Check-out", "🏨 Estancias Activas"])
    
    with tab1:
        st.subheader("Realizar Check-in")
        
        # Reservas para hoy
        reservas_hoy = reserva_controller.get_reservas_hoy()
        
        if reservas_hoy:
            st.success(f"📅 {len(reservas_hoy)} reservas para hoy")
            
            for reserva in reservas_hoy:
                with st.expander(f"Reserva #{reserva.id} - {reserva.cliente.nombre_completo}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Cliente:** {reserva.cliente.nombre_completo}")
                        st.write(f"**Documento:** {reserva.cliente.tipo_documento} {reserva.cliente.numero_documento}")
                        st.write(f"**Huespedes:** {reserva.num_huespedes}")
                    
                    with col2:
                        st.write(f"**Entrada:** {reserva.fecha_entrada.strftime('%d/%m/%Y')}")
                        st.write(f"**Salida:** {reserva.fecha_salida.strftime('%d/%m/%Y')}")
                        st.write(f"**Estado:** {reserva.estado}")
                    
                    # Habitaciones reservadas
                    st.write("**Habitaciones reservadas:**")
                    habitaciones_reservadas = [rh.habitacion for rh in reserva.habitaciones]
                    
                    for hab in habitaciones_reservadas:
                        if hab.estado in ['disponible', 'reservada']:
                            col_a, col_b, col_c = st.columns([2, 2, 1])
                            with col_a:
                                st.write(f"🏨 {hab.numero_habitacion} - {hab.tipo.nombre}")
                            with col_b:
                                st.write(f"💰 ${hab.tipo.precio_base}/noche")
                            with col_c:
                                if st.button("✅ Check-in", key=f"checkin_{reserva.id}_{hab.id}"):
                                    estancia = estancia_controller.realizar_checkin(
                                        reserva_id=reserva.id,
                                        habitacion_id=hab.id,
                                        usuario_id=st.session_state['user']['id'],
                                        num_huespedes=reserva.num_huespedes
                                    )
                                    if estancia:
                                        st.success(f"✅ Check-in realizado para habitación {hab.numero_habitacion}")
                                        st.rerun()
                                    else:
                                        st.error("Error al realizar check-in")
        else:
            st.info("No hay reservas programadas para hoy")
            
            # Opción de check-in sin reserva (walk-in)
            with st.expander("➕ Check-in sin reserva (Walk-in)"):
                st.write("Registrar entrada directa")
                
                # Buscar cliente
                buscar_cliente = st.text_input("Buscar cliente por documento", key="walkin_cliente")
                
                from controllers.cliente_controller import ClienteController
                cliente_controller = ClienteController(db)
                
                if buscar_cliente:
                    cliente = cliente_controller.get_cliente_by_documento(buscar_cliente)
                    if cliente:
                        st.success(f"Cliente encontrado: {cliente.nombre_completo}")
                        
                        # Seleccionar habitación disponible
                        disponibles = hab_controller.get_habitaciones_disponibles()
                        
                        if disponibles:
                            opciones = {
                                h.id: f"{h.numero_habitacion} - {h.tipo.nombre} (${h.tipo.precio_base}/noche)"
                                for h in disponibles
                            }
                            
                            hab_id = st.selectbox(
                                "Seleccionar habitación",
                                options=list(opciones.keys()),
                                format_func=lambda x: opciones[x]
                            )
                            
                            num_huespedes = st.number_input("Número de huéspedes", min_value=1, max_value=4, value=1)
                            
                            if st.button("Realizar Check-in Directo", type="primary"):
                                # Crear reserva express
                                from datetime import timedelta
                                
                                data_reserva = {
                                    'cliente_id': cliente.id,
                                    'usuario_id': st.session_state['user']['id'],
                                    'fecha_reserva': datetime.now().date(),
                                    'fecha_entrada': datetime.now().date(),
                                    'fecha_salida': datetime.now().date() + timedelta(days=1),
                                    'num_huespedes': num_huespedes,
                                    'estado': 'confirmada'
                                }
                                
                                reserva = reserva_controller.create_reserva(data_reserva, [hab_id])
                                
                                # Hacer check-in
                                estancia = estancia_controller.realizar_checkin(
                                    reserva_id=reserva.id,
                                    habitacion_id=hab_id,
                                    usuario_id=current_user_id,
                                    num_huespedes=num_huespedes
                                )
                                
                                if estancia:
                                    st.success("✅ Check-in realizado exitosamente!")
                                    st.rerun()
                        else:
                            st.warning("No hay habitaciones disponibles")
                    else:
                        st.warning("Cliente no encontrado")
    
    with tab2:
        st.subheader("Realizar Check-out")
        
        estancias_activas = estancia_controller.get_estancias_activas()
        
        if estancias_activas:
            for estancia in estancias_activas:
                with st.container():
                    col1, col2, col3, col4, col5 = st.columns([2, 2, 1, 1, 1])
                    
                    with col1:
                        st.write(f"**{estancia.habitacion.numero_habitacion}**")
                    with col2:
                        st.write(f"{estancia.reserva.cliente.nombre_completo}")
                    with col3:
                        st.write(f"Check-in: {estancia.fecha_checkin.strftime('%d/%m/%Y')}")
                    with col4:
                        noches = (datetime.now() - estancia.fecha_checkin).days
                        st.write(f"{noches} noches")
                    with col5:
                        if st.button("🚪 Check-out", key=f"checkout_{estancia.id}"):
                            st.session_state['checkout_estancia'] = estancia.id
                            st.rerun()
                    
                    st.divider()
            
            # Si hay una estancia seleccionada para checkout
            if 'checkout_estancia' in st.session_state:
                estancia_id = st.session_state['checkout_estancia']
                estancia = estancia_controller.db.get(Estancia, estancia_id)
                
                if estancia:
                    st.markdown("---")
                    st.subheader(f"Check-out: Habitación {estancia.habitacion.numero_habitacion}")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Datos del Huésped:**")
                        st.write(f"Nombre: {estancia.reserva.cliente.nombre_completo}")
                        st.write(f"Documento: {estancia.reserva.cliente.numero_documento}")
                        st.write(f"Email: {estancia.reserva.cliente.email or 'N/A'}")
                    
                    with col2:
                        st.write("**Detalle de Estadía:**")
                        noches = (datetime.now() - estancia.fecha_checkin).days
                        st.write(f"Check-in: {estancia.fecha_checkin.strftime('%d/%m/%Y %H:%M')}")
                        st.write(f"Noches: {noches}")
                        st.write(f"Total consumos: ${estancia.total_consumos:.2f}")
                    
                    # Mostrar consumos
                    if estancia.consumos:
                        st.write("**Consumos registrados:**")
                        data = []
                        for c in estancia.consumos:
                            data.append({
                                'Producto': c.producto.nombre,
                                'Cantidad': c.cantidad,
                                'P.Unitario': f"${c.precio_unitario:.2f}",
                                'Subtotal': f"${c.cantidad * c.precio_unitario:.2f}",
                                'Fecha': c.fecha_consumo.strftime('%d/%m/%Y %H:%M')
                            })
                        st.dataframe(pd.DataFrame(data), use_container_width=True)
                    
                    # Total
                    total_noches = noches * estancia.habitacion.tipo.precio_base
                    total_final = total_noches + (estancia.total_consumos or 0)
                    
                    st.markdown("---")
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Noches", f"${total_noches:.2f}")
                    with col2:
                        st.metric("Total Consumos", f"${estancia.total_consumos:.2f}")
                    with col3:
                        st.metric("TOTAL A PAGAR", f"${total_final:.2f}", delta_color="off")
                    
                    if st.session_state.get('checkout_success'):
                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button("🧹 Limpiar", use_container_width=True, key="checkout_clear"):
                                del st.session_state['checkout_success']
                                del st.session_state['checkout_estancia']
                                st.rerun()
                        with col_b:
                            if st.button("➕ Nuevo Check-out", use_container_width=True, key="checkout_new"):
                                del st.session_state['checkout_success']
                                del st.session_state['checkout_estancia']
                                st.rerun()
                    else:
                        col_a, col_b = st.columns(2)
                        with col_a:
                            if st.button("✅ Confirmar Check-out", type="primary", use_container_width=True):
                                estancia_finalizada = estancia_controller.realizar_checkout(
                                    estancia_id=estancia.id,
                                    usuario_id=st.session_state['user']['id']
                                )
                                if estancia_finalizada:
                                    st.success("✅ Check-out realizado exitosamente!")
                                    st.session_state['checkout_success'] = True
                        with col_b:
                            if st.button("❌ Cancelar", use_container_width=True):
                                del st.session_state['checkout_estancia']
                                st.rerun()
        else:
            st.info("No hay estancias activas en este momento")
    
    with tab3:
        st.subheader("Estancias Activas")
        
        estancias = estancia_controller.get_estancias_activas()
        
        if estancias:
            data = []
            for e in estancias:
                noches = (datetime.now() - e.fecha_checkin).days
                data.append({
                    'Habitación': e.habitacion.numero_habitacion,
                    'Cliente': e.reserva.cliente.nombre_completo,
                    'Check-in': e.fecha_checkin.strftime('%d/%m/%Y %H:%M'),
                    'Noches': noches,
                    'Consumos': f"${e.total_consumos:.2f}",
                    'Estado': e.estado_estancia
                })
            
            df = pd.DataFrame(data)
            
            # Colorear según días
            def color_dias(val):
                if isinstance(val, int) and val > 3:
                    return 'background-color: #FFE4B5'
                return ''
            
            styled_df = df.style.applymap(color_dias, subset=['Noches'])
            st.dataframe(styled_df, use_container_width=True)
            
            # Resumen
            total_habitaciones = len(estancias)
            total_huespedes = sum(e.num_huespedes for e in estancias)
            
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Habitaciones Ocupadas", total_habitaciones)
            with col2:
                st.metric("Total Huéspedes", total_huespedes)
            with col3:
                st.metric("Consumos Totales", f"${sum(e.total_consumos or 0 for e in estancias):.2f}")
        else:
            st.info("No hay estancias activas")
    
    db.close()
