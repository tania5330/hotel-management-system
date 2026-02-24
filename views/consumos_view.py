import streamlit as st
import pandas as pd
from datetime import datetime
from controllers.consumo_controller import ConsumoController
from controllers.estancia_controller import EstanciaController
from config.database import get_db
from models.estancia import Estancia
from models.consumo import Producto

def show_consumos():
    st.title("🍽️ Gestión de Consumos")
    
    db = next(get_db())
    consumo_controller = ConsumoController(db)
    estancia_controller = EstanciaController(db)
    current_user_id = st.session_state.get('user', {}).get('id', 1)
    
    tab1, tab2, tab3 = st.tabs(["➕ Registrar Consumo", "📋 Listado de Consumos", "📦 Productos"])
    
    with tab1:
        st.subheader("Registrar Nuevo Consumo")
        
        # Seleccionar estancia activa
        estancias_activas = estancia_controller.get_estancias_activas()
        
        if estancias_activas:
            estancia_opciones = {
                e.id: f"Habitación {e.habitacion.numero_habitacion} - {e.reserva.cliente.nombre_completo}"
                for e in estancias_activas
            }
            
            estancia_id = st.selectbox(
                "Seleccionar Estancia",
                options=list(estancia_opciones.keys()),
                format_func=lambda x: estancia_opciones[x]
            )
            
            # Obtener productos por categoría
            categorias = ['Restaurante', 'Bar', 'Lavanderia', 'Spa', 'Otros']
            categoria = st.selectbox("Categoría", options=categorias)
            
            productos = consumo_controller.get_productos_por_categoria(categoria)
            
            if productos:
                producto_opciones = {
                    p.id: f"{p.nombre} - ${p.precio_unitario:.2f}"
                    for p in productos
                }
                
                col1, col2 = st.columns(2)
                
                with col1:
                    producto_id = st.selectbox(
                        "Producto",
                        options=list(producto_opciones.keys()),
                        format_func=lambda x: producto_opciones[x]
                    )
                
                with col2:
                    cantidad = st.number_input("Cantidad", min_value=1, max_value=99, value=1)
                
                notas = st.text_area("Notas (opcional)")
                
                if st.button("Registrar Consumo", type="primary", use_container_width=True):
                    producto = consumo_controller.db.get(Producto, producto_id)
                    
                    consumo = consumo_controller.registrar_consumo(
                        estancia_id=estancia_id,
                        producto_id=producto_id,
                        usuario_id=current_user_id,
                        cantidad=cantidad
                    )
                    
                    if consumo:
                        st.success(f"✅ Consumo registrado: {producto.nombre} x{cantidad} = ${consumo.subtotal:.2f}")
                        if st.button("➕ Registrar otro consumo", use_container_width=True, key="consumo_new"):
                            st.rerun()
                    else:
                        st.error("Error al registrar consumo")
                        
            else:
                st.warning(f"No hay productos disponibles en la categoría {categoria}")
        else:
            st.warning("No hay estancias activas para registrar consumos")
    
    with tab2:
        st.subheader("Consumos por Estancia")
        
        # Seleccionar estancia (activas o finalizadas)
        todas_estancias = db.query(Estancia).order_by(Estancia.fecha_checkin.desc()).limit(20).all()
        
        if todas_estancias:
            estancia_opciones = {
                e.id: f"{e.habitacion.numero_habitacion} - {e.reserva.cliente.nombre_completo} ({e.fecha_checkin.strftime('%d/%m/%Y')})"
                for e in todas_estancias
            }
            
            estancia_id = st.selectbox(
                "Seleccionar Estancia",
                options=list(estancia_opciones.keys()),
                format_func=lambda x: estancia_opciones[x],
                key="select_consumos_list"
            )
            
            consumos = consumo_controller.get_consumos_por_estancia(estancia_id)
            
            if consumos:
                data = []
                for c in consumos:
                    data.append({
                        'ID': c.id,
                        'Fecha': c.fecha_consumo.strftime('%d/%m/%Y %H:%M'),
                        'Producto': c.producto.nombre,
                        'Cantidad': c.cantidad,
                        'P.Unitario': f"${c.precio_unitario:.2f}",
                        'Subtotal': f"${c.subtotal:.2f}",
                        'Registrado por': c.usuario_registro.nombre_completo,
                        'Acciones': 'Eliminar'
                    })
                
                df = pd.DataFrame(data)
                
                # Mostrar con opción de eliminar
                for idx, row in df.iterrows():
                    col1, col2, col3, col4, col5, col6, col7, col8 = st.columns([1, 2, 2, 1, 1, 1, 2, 1])
                    
                    with col1:
                        st.write(row['ID'])
                    with col2:
                        st.write(row['Fecha'])
                    with col3:
                        st.write(row['Producto'])
                    with col4:
                        st.write(row['Cantidad'])
                    with col5:
                        st.write(row['P.Unitario'])
                    with col6:
                        st.write(row['Subtotal'])
                    with col7:
                        st.write(row['Registrado por'])
                    with col8:
                        if st.button("🗑️", key=f"del_cons_{row['ID']}"):
                            if consumo_controller.eliminar_consumo(row['ID']):
                                st.success("Consumo eliminado")
                                st.rerun()
                
                # Total
                total = sum(c.subtotal for c in consumos)
                st.metric("TOTAL CONSUMOS", f"${total:.2f}")
            else:
                st.info("No hay consumos registrados para esta estancia")
        else:
            st.info("No hay estancias registradas")
    
    with tab3:
        st.subheader("Productos Disponibles")
        
        # Mostrar productos por categoría
        categorias = ['Restaurante', 'Bar', 'Lavanderia', 'Spa', 'Otros']
        
        for cat in categorias:
            productos = consumo_controller.get_productos_por_categoria(cat)
            
            if productos:
                with st.expander(f"{cat} ({len(productos)})"):
                    data = []
                    for p in productos:
                        data.append({
                            'Código': p.codigo or '-',
                            'Producto': p.nombre,
                            'Precio': f"${p.precio_unitario:.2f}",
                            'Estado': '✅ Activo' if p.activo else '❌ Inactivo'
                        })
                    
                    st.dataframe(pd.DataFrame(data), use_container_width=True)
        
        # Botón para recargar productos (simulado)
        if st.button("🔄 Recargar Lista de Productos"):
            st.rerun()
    
    db.close()
