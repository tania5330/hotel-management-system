import streamlit as st
import pandas as pd
from controllers.cliente_controller import ClienteController
from config.database import get_db
from datetime import datetime
from utils.validators import validate_email, validate_phone, validate_document

def show_clientes():
    """Vista de gestión de clientes"""
    st.title("👥 Gestión de Clientes")
    
    # Tabs para diferentes operaciones
    tab1, tab2, tab3 = st.tabs(["📋 Lista de Clientes", "➕ Nuevo Cliente", "🔍 Buscar Cliente"])
    
    db = next(get_db())
    controller = ClienteController(db)
    
    with tab1:
        st.subheader("Clientes Registrados")
        
        # Buscador rápido
        search = st.text_input("🔍 Buscar por nombre o documento", key="search_clientes")
        
        clientes = controller.search_clientes(search)
        
        if clientes:
            # Convertir a DataFrame para mostrar
            data = []
            for c in clientes:
                data.append({
                    'ID': c.id,
                    'Documento': f"{c.tipo_documento} {c.numero_documento}",
                    'Nombre': c.nombre_completo,
                    'Email': c.email or '-',
                    'Teléfono': c.telefono or '-',
                    'Acciones': f"Editar|Ver|Reservas"
                })
            
            df = pd.DataFrame(data)
            
            # Mostrar con opciones
            for idx, row in df.iterrows():
                col1, col2, col3, col4, col5, col6 = st.columns([1, 2, 3, 2, 1, 2])
                
                with col1:
                    st.write(row['ID'])
                with col2:
                    st.write(row['Documento'])
                with col3:
                    st.write(row['Nombre'])
                with col4:
                    st.write(row['Email'])
                with col5:
                    st.write(row['Teléfono'])
                with col6:
                    if st.button("✎", key=f"edit_{row['ID']}"):
                        st.session_state['edit_cliente'] = row['ID']
                        st.rerun()
                    if st.button("👁️", key=f"view_{row['ID']}"):
                        st.session_state['view_cliente'] = row['ID']
                        st.rerun()
            
            # Mostrar DataFrame completo como alternativa
            if st.checkbox("Mostrar tabla completa"):
                st.dataframe(df, use_container_width=True)
        else:
            st.info("No se encontraron clientes")
    
    with tab2:
        st.subheader("Registrar Nuevo Cliente")
        
        with st.form("form_nuevo_cliente"):
            col1, col2 = st.columns(2)
            
            with col1:
                tipo_doc = st.selectbox(
                    "Tipo de Documento",
                    options=['DNI', 'Pasaporte', 'Cedula']
                )
                numero_doc = st.text_input("Número de Documento")
                nombre = st.text_input("Nombre(s)")
                fecha_nac = st.date_input(
                    "Fecha de Nacimiento",
                    min_value=datetime(1900, 1, 1),
                    max_value=datetime.now()
                )
            
            with col2:
                apellido = st.text_input("Apellido(s)")
                nacionalidad = st.text_input("Nacionalidad")
                email = st.text_input("Email")
                telefono = st.text_input("Teléfono")
            
            direccion = st.text_area("Dirección")
            
            submitted = st.form_submit_button("Registrar Cliente", use_container_width=True)
            
            if submitted:
                if not numero_doc or not nombre or not apellido:
                    st.error("Los campos obligatorios (*) deben ser completados")
                else:
                    if not validate_document(numero_doc):
                        st.error("Número de documento inválido")
                        st.stop()
                    if email and not validate_email(email):
                        st.error("Email con formato inválido")
                        st.stop()
                    if telefono and not validate_phone(telefono):
                        st.error("Teléfono con formato inválido")
                        st.stop()
                    # Verificar si ya existe
                    if controller.get_cliente_by_documento(numero_doc):
                        st.error(f"Ya existe un cliente con el documento {numero_doc}")
                    else:
                        data = {
                            'tipo_documento': tipo_doc,
                            'numero_documento': numero_doc,
                            'nombre': nombre,
                            'apellido': apellido,
                            'fecha_nacimiento': fecha_nac,
                            'nacionalidad': nacionalidad or None,
                            'direccion': direccion or None,
                            'telefono': telefono or None,
                            'email': email or None
                        }
                        
                        cliente = controller.create_cliente(data)
                        st.success(f"Cliente {cliente.nombre_completo} registrado exitosamente!")
    
    with tab3:
        st.subheader("Buscar Cliente Específico")
        
        search_type = st.radio("Buscar por:", ["Documento", "Email", "Nombre"])
        
        if search_type == "Documento":
            doc = st.text_input("Ingrese número de documento")
            if st.button("Buscar") and doc:
                cliente = controller.get_cliente_by_documento(doc)
                if cliente:
                    mostrar_detalle_cliente(cliente)
                else:
                    st.warning("Cliente no encontrado")
        
        elif search_type == "Email":
            email = st.text_input("Ingrese email")
            if st.button("Buscar") and email:
                clientes = controller.search_clientes(email)
                if clientes:
                    for c in clientes:
                        if c.email == email:
                            mostrar_detalle_cliente(c)
                            break
                    else:
                        st.warning("Cliente no encontrado")
                else:
                    st.warning("Cliente no encontrado")
        
        else:  # Nombre
            nombre = st.text_input("Ingrese nombre o apellido")
            if st.button("Buscar") and nombre:
                clientes = controller.search_clientes(nombre)
                if clientes:
                    for c in clientes:
                        with st.expander(f"{c.nombre_completo} - {c.numero_documento}"):
                            mostrar_detalle_cliente(c, expandido=False)
                else:
                    st.warning("No se encontraron clientes")
    
    db.close()

def mostrar_detalle_cliente(cliente, expandido=True):
    """Mostrar detalles de un cliente"""
    if expandido:
        st.subheader(f"Detalles de {cliente.nombre_completo}")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**Documento:** {cliente.tipo_documento} {cliente.numero_documento}")
        st.write(f"**Nombre:** {cliente.nombre}")
        st.write(f"**Apellido:** {cliente.apellido}")
        st.write(f"**Fecha Nac.:** {cliente.fecha_nacimiento.strftime('%d/%m/%Y') if cliente.fecha_nacimiento else 'N/A'}")
    
    with col2:
        st.write(f"**Nacionalidad:** {cliente.nacionalidad or 'N/A'}")
        st.write(f"**Email:** {cliente.email or 'N/A'}")
        st.write(f"**Teléfono:** {cliente.telefono or 'N/A'}")
        st.write(f"**Dirección:** {cliente.direccion or 'N/A'}")
    
    # Botones de acción
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📝 Editar", key=f"edit_detalle_{cliente.id}"):
            st.session_state['edit_cliente'] = cliente.id
    with col2:
        if st.button("📅 Ver Reservas", key=f"reservas_{cliente.id}"):
            st.session_state['cliente_reservas'] = cliente.id
    with col3:
        if st.button("🔄 Nueva Reserva", key=f"nueva_reserva_{cliente.id}"):
            st.session_state['nueva_reserva_cliente'] = cliente.id
