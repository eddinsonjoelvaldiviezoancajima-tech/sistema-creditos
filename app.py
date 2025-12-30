import streamlit as st
import pandas as pd
import json
from datetime import datetime, timedelta

# --- CONFIGURACIÓN VISUAL (Paso 5) ---
st.set_page_config(page_title="Sistema de Créditos Sr. XXX", layout="wide")

if 'db' not in st.session_state:
    st.session_state.db = []

# Título con Logo dinámico
st.title("🏦 Sistema de Créditos y Cobranzas")
st.sidebar.header("Opciones del Sistema")

# --- PASO 1: REGISTRO DE CLIENTES ---
def registrar_cliente():
    st.subheader("1. Registro de Nuevo Crédito")
    with st.form("form_registro"):
        col1, col2 = st.columns(2)
        with col1:
            nombre = st.text_input("Nombre Completo")
            dni = st.text_input("DNI (Perú)")
            monto = st.number_input("Capital a prestar (S/.)", min_value=0.0, step=10.0)
        with col2:
            interes_flat = st.number_input("% Interés Mensual (Flat)", value=10.0)
            tiempo = st.selectbox("Frecuencia", ["Diario", "Semanal", "Quincenal", "Mensual"])
            cuotas = st.number_input("Número de cuotas", min_value=1, step=1)
            fecha_inicio = st.date_input("Fecha primer pago", datetime.now())
        
        if st.form_submit_button("Generar Plan de Pagos"):
            # Cálculo Interés Flat (Paso 1)
            total_interes = monto * (interes_flat / 100)
            monto_total = monto + total_interes
            valor_cuota = monto_total / cuotas
            
            cronograma = []
            for i in range(1, int(cuotas) + 1):
                cronograma.append({
                    "Cuota": i,
                    "Fecha": (fecha_inicio + timedelta(days=i*30 if tiempo=="Mensual" else i*1)).strftime("%Y-%m-%d"),
                    "Monto": round(valor_cuota, 2),
                    "Estado": "Pendiente"
                })
            
            nuevo_registro = {
                "cliente": nombre, "dni": dni, "monto": monto, 
                "total": monto_total, "cronograma": cronograma
            }
            st.session_state.db.append(nuevo_registro)
            st.success(f"Crédito para {nombre} generado con éxito.")

# --- PASO 2: CONTRATO LEGAL PERÚ ---
def imprimir_contrato():
    st.subheader("2. Impresión de Contrato")
    if not st.session_state.db:
        st.warning("No hay clientes registrados.")
        return
    
    cliente = st.selectbox("Seleccionar Cliente", [c['cliente'] for c in st.session_state.db])
    datos = next(item for item in st.session_state.db if item["cliente"] == cliente)
    
    contrato = f"""
    **CONTRATO DE MUTUO DE DINERO**
    Conste por el presente documento el contrato de préstamo que celebran:
    De una parte el **Sr. XXX**, con DNI ________, en adelante EL PRESTAMISTA.
    Y de la otra parte el Sr(a). **{datos['cliente']}** con DNI **{datos['dni']}**, en adelante EL PRESTATARIO.
    
    **PRIMERO:** EL PRESTAMISTA entrega la suma de S/. {datos['monto']} soles.
    **SEGUNDO:** EL PRESTATARIO se obliga a devolver el monto total de S/. {datos['total']} en cuotas fijas.
    **TERCERO:** En caso de mora, se aplicarán las leyes vigentes del Código Civil Peruano y la Ley N° 31143.
    """
    st.info(contrato)
    st.button("Descargar Contrato (PDF)")

# --- PASO 3 Y 4: KARDEX Y PAGOS ---
def registro_pagos():
    st.subheader("3. Registro de Pagos (Kardex)")
    search = st.text_input("Buscar por Nombre o DNI")
    
    for i, c in enumerate(st.session_state.db):
        if search.lower() in c['cliente'].lower() or search in c['dni']:
            st.write(f"**Cliente:** {c['cliente']} | **Monto Total:** S/. {c['total']}")
            df = pd.DataFrame(c['cronograma'])
            st.dataframe(df)
            
            cuota_num = st.number_input(f"Cuota a pagar para {c['cliente']}", 1, len(c['cronograma']), key=f"pago_{i}")
            if st.button(f"Confirmar Pago Cuota {cuota_num}", key=f"btn_{i}"):
                st.session_state.db[i]['cronograma'][cuota_num-1]['Estado'] = "PAGADO"
                st.success("Pago registrado en Kardex.")

# --- PASO 6: RESPALDO JSON ---
def backup_sistema():
    st.subheader("6. Respaldo de Seguridad")
    data_json = json.dumps(st.session_state.db, indent=4)
    st.download_button(label="📥 Descargar Respaldo JSON", data=data_json, file_name="backup_cobranzas.json")

# NAVEGACIÓN
menu = st.sidebar.selectbox("Menú", ["Registro", "Contrato", "Pagos/Kardex", "Reportes", "Respaldo"])

if menu == "Registro": registrar_cliente()
elif menu == "Contrato": imprimir_contrato()
elif menu == "Pagos/Kardex": registro_pagos()
elif menu == "Respaldo": backup_sistema()
