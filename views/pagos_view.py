import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from controllers.pago_controller import PagoController
from controllers.estancia_controller import EstanciaController
from services.report_service import ReportService
from config.database import get_db
from models.estancia import Estancia

def show_pagos():
    st.title("💰 Gestión de Pagos")
    
    db = next(get_db())
    pago_controller = PagoController(db)
    estancia_controller = EstanciaController(db)
    current_user_id = st.session_state.get('user', {}).get('id', 1)
    
    tab1, tab2, tab3 = st.tabs(["➕ Registrar Pago", "📋 Historial de Pagos", "📊 Resumen"])
    
    with tab1:
        st.subheader("Registrar Nuevo Pago")
        
        # Seleccionar estancia (prioridad a activas)
        estancias_activas = estancia_controller.get_estancias_activas()
        estancias_finalizadas = db.query(Estancia).filter(
            Estancia.estado_estancia == 'finalizada'
        ).order_by(Estancia.fecha_checkout.desc()).limit(10).all()
        
        todas_estancias = estancias_activas + estancias_finalizadas
        
        if todas_estancias:
            estancia_opciones = {}
            for e in todas_estancias:
                estado = "🟢 ACTIVA" if e.estado_estancia == 'activa' else "🔵 FINALIZADA"
                label = f"{estado} - Hab {e.habitacion.numero_habitacion} - {e.reserva.cliente.nombre_completo}"
                estancia_opciones[e.id] = label
            
            estancia_id = st.selectbox(
                "Seleccionar Estancia",
                options=list(estancia_opciones.keys()),
                format_func=lambda x: estancia_opciones[x]
            )
            
            estancia = db.get(Estancia, estancia_id)
            
            if estancia:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write("**Detalle de la Estancia:**")
                    st.write(f"Cliente: {estancia.reserva.cliente.nombre_completo}")
                    st.write(f"Habitación: {estancia.habitacion.numero_habitacion}")
                    st.write(f"Check-in: {estancia.fecha_checkin.strftime('%d/%m/%Y')}")
                    if estancia.fecha_checkout:
                        st.write(f"Check-out: {estancia.fecha_checkout.strftime('%d/%m/%Y')}")
                
                with col2:
                    # Calcular totales
                    noches = estancia.total_noches
                    total_noches = float(estancia.habitacion.tipo.precio_base) * float(noches)
                    total_consumos = float(estancia.total_consumos or 0)
                    total_factura = float(total_noches + total_consumos)
                    
                    # Pagos realizados
                    pagos_realizados = float(pago_controller.get_total_pagado_estancia(estancia.id))
                    saldo_pendiente = float(total_factura - pagos_realizados)
                    
                    st.write("**Resumen de Cuenta:**")
                    st.write(f"Total noches ({noches}): ${total_noches:.2f}")
                    st.write(f"Total consumos: ${total_consumos:.2f}")
                    st.write(f"**TOTAL FACTURA: ${total_factura:.2f}**")
                    st.write(f"Pagos realizados: ${pagos_realizados:.2f}")
                    
                    if saldo_pendiente > 0:
                        st.error(f"💰 SALDO PENDIENTE: ${saldo_pendiente:.2f}")
                    else:
                        st.success(f"✅ SALDO CUBIERTO: ${abs(saldo_pendiente):.2f} a favor")
                
                st.markdown("---")
                st.subheader("Registrar Pago")
                
                if saldo_pendiente <= 0:
                    st.info("No hay saldo pendiente. No es necesario registrar pagos.")
                else:
                    with st.form("form_registro_pago"):
                        col_a, col_b = st.columns(2)
                        
                        with col_a:
                            monto = st.number_input(
                                "Monto a pagar",
                                min_value=0.01,
                                max_value=float(saldo_pendiente),
                                value=float(saldo_pendiente),
                                step=1.0
                            )
                        
                        with col_b:
                            metodo_pago = st.selectbox(
                                "Método de pago",
                                options=['efectivo', 'tarjeta_credito', 'tarjeta_debito', 'transferencia', 'otros']
                            )
                        
                        referencia = st.text_input("Referencia (últimos 4 dígitos de tarjeta, número de transferencia, etc.)")
                        notas = st.text_area("Notas (opcional)")
                        
                        submitted = st.form_submit_button("Registrar Pago", type="primary", use_container_width=True)
                        
                        if submitted:
                            pago = pago_controller.registrar_pago(
                                estancia_id=estancia.id,
                                usuario_id=current_user_id,
                                monto=monto,
                                metodo_pago=metodo_pago,
                                referencia=referencia if referencia else None
                            )
                            
                            if pago:
                                st.success(f"✅ Pago de ${monto:.2f} registrado exitosamente!")
                                
                                nuevo_saldo = float(saldo_pendiente) - float(monto)
                                if nuevo_saldo <= 0 and estancia.estado_estancia == 'activa':
                                    st.info("💡 El saldo está cubierto. Puede realizar el check-out cuando el huésped se retire.")
                                
                                st.rerun()
        else:
            st.warning("No hay estancias registradas")
    
    with tab2:
        st.subheader("Historial de Pagos")
        
        # Filtros
        col1, col2 = st.columns(2)
        with col1:
            fecha_desde = st.date_input("Desde", value=datetime.now().date() - timedelta(days=30))
        with col2:
            fecha_hasta = st.date_input("Hasta", value=datetime.now().date())
        
        # Buscar pagos
        pagos = pago_controller.get_pagos_por_fecha(
            datetime.combine(fecha_desde, datetime.min.time()),
            datetime.combine(fecha_hasta, datetime.max.time())
        )
        
        if pagos:
            data = []
            for p in pagos:
                data.append({
                    'ID': p.id,
                    'Fecha': p.fecha_pago.strftime('%d/%m/%Y %H:%M'),
                    'Cliente': p.estancia.reserva.cliente.nombre_completo,
                    'Habitación': p.estancia.habitacion.numero_habitacion,
                    'Monto': f"${p.monto:.2f}",
                    'Método': p.metodo_pago,
                    'Referencia': p.comprobante_referencia or '-',
                    'Registrado por': p.usuario_registro.nombre_completo
                })
            
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True)
            
            # Totales
            total = sum(p.monto for p in pagos)
            st.metric("TOTAL PERÍODO", f"${total:.2f}")
        else:
            st.info("No hay pagos en el período seleccionado")
    
    with tab3:
        st.subheader("Resumen de Pagos")
        
        # Estadísticas rápidas
        hoy = datetime.now().date()
        
        # Pagos de hoy
        pagos_hoy = pago_controller.get_pagos_por_fecha(
            datetime.combine(hoy, datetime.min.time()),
            datetime.combine(hoy, datetime.max.time())
        )
        
        # Pagos de la semana
        semana_desde = hoy - timedelta(days=7)
        pagos_semana = pago_controller.get_pagos_por_fecha(
            datetime.combine(semana_desde, datetime.min.time()),
            datetime.combine(hoy, datetime.max.time())
        )
        
        # Pagos del mes
        mes_desde = hoy.replace(day=1)
        pagos_mes = pago_controller.get_pagos_por_fecha(
            datetime.combine(mes_desde, datetime.min.time()),
            datetime.combine(hoy, datetime.max.time())
        )
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            total_hoy = sum(p.monto for p in pagos_hoy)
            st.metric("💰 Hoy", f"${total_hoy:.2f}")
        
        with col2:
            total_semana = sum(p.monto for p in pagos_semana)
            st.metric("📅 Últimos 7 días", f"${total_semana:.2f}")
        
        with col3:
            total_mes = sum(p.monto for p in pagos_mes)
            st.metric("📆 Mes actual", f"${total_mes:.2f}")
        
        # Gráfico de métodos de pago
        if pagos_mes:
            st.subheader("Distribución por Método de Pago")
            metodos = {}
            for p in pagos_mes:
                key = p.metodo_pago or 'otros'
                metodos[key] = float(metodos.get(key, 0.0)) + float(p.monto)
            data_metodos = pd.DataFrame([{'Método': k, 'Monto': v} for k, v in metodos.items()])
            if not data_metodos.empty:
                data_metodos['Monto'] = data_metodos['Monto'].astype(float)
                st.bar_chart(data_metodos.set_index('Método'))
            else:
                st.info("No hay datos de pagos para mostrar gráfico")
    
    db.close()
