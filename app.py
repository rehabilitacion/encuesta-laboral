import streamlit as st
import pandas as pd
import os
import shutil
from datetime import datetime

st.set_page_config(page_title="Portal de Selección", page_icon="📋")

ARCHIVO = "postulaciones.csv"
CARPETA_DOCS = "documentos_aspirantes"
CLAVE_RECLUTADOR = st.secrets.get("CLAVE_ADMIN", "rrhh2026")

# Creamos la carpeta para guardar los archivos si no existe
os.makedirs(CARPETA_DOCS, exist_ok=True)

st.title("📋 Encuesta de Perfil Laboral")
st.write("Bienvenido al proceso de selección. Completa tus datos y adjunta tus soportes.")

tab_aspirante, tab_reclutador = st.tabs(["📝 Postularme al cargo", "🔒 Ver Resultados (Reclutador)"])

# --- VISTA PÚBLICA PARA EL ASPIRANTE ---
with tab_aspirante:
    with st.form("form_aspirante", clear_on_submit=True):
        nombre = st.text_input("Nombre completo *")
        correo = st.text_input("Correo electrónico *")
        telefono = st.text_input("Teléfono / WhatsApp *")
        cargo = st.selectbox("Cargo al que aspira *", [
            "Auxiliar Administrativo",
            "Atención al Cliente",
            "Desarrollador / TI",
            "Profesional de Salud",
            "Otro"
        ])
        experiencia = st.number_input("Años de experiencia en el cargo", min_value=0, max_value=40, step=1)
        perfil = st.text_area("Resumen de tu perfil y habilidades principales")
        
        st.markdown("---")
        st.subheader("📎 Documentos y Soportes")
        
        hoja_vida = st.file_uploader("Sube tu Hoja de Vida (PDF o Word) *", type=["pdf", "docx"])
        soportes = st.file_uploader(
            "Sube tus Diplomas y Certificados Laborales (puedes elegir varios archivos)", 
            type=["pdf", "jpg", "jpeg", "png", "docx"],
            accept_multiple_files=True
        )
        
        boton_enviar = st.form_submit_button("Enviar Postulación")
        
        if boton_enviar:
            if nombre.strip() and correo.strip() and telefono.strip() and hoja_vida is not None:
                fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
                
                # Limpiamos el nombre para crear una subcarpeta segura por candidato
                nombre_limpio = "".join(c for c in nombre if c.isalnum() or c in (" ", "_")).strip().replace(" ", "_")
                ruta_candidato = os.path.join(CARPETA_DOCS, nombre_limpio)
                os.makedirs(ruta_candidato, exist_ok=True)
                
                # 1. Guardar Hoja de Vida
                ruta_hv = os.path.join(ruta_candidato, f"HV_{hoja_vida.name}")
                with open(ruta_hv, "wb") as f:
                    f.write(hoja_vida.getbuffer())
                
                # 2. Guardar Diplomas y Certificados
                nombres_soportes = []
                for archivo in soportes:
                    ruta_sop = os.path.join(ruta_candidato, archivo.name)
                    with open(ruta_sop, "wb") as f:
                        f.write(archivo.getbuffer())
                    nombres_soportes.append(archivo.name)
                
                # 3. Guardar fila en la tabla CSV
                nuevo_registro = pd.DataFrame([{
                    "Fecha": fecha,
                    "Nombre": nombre,
                    "Correo": correo,
                    "Teléfono": telefono,
                    "Cargo": cargo,
                    "Experiencia (años)": experiencia,
                    "Perfil": perfil,
                    "Hoja de Vida": hoja_vida.name,
                    "Cantidad Soportes": len(nombres_soportes)
                }])
                nuevo_registro.to_csv(ARCHIVO, mode="a", header=not os.path.exists(ARCHIVO), index=False)
                st.success(f"¡Gracias {nombre}! Tu postulación y {1 + len(nombres_soportes)} archivo(s) fueron recibidos.")
            else:
                st.warning("⚠️ Por favor completa los campos obligatorios (*) y adjunta tu Hoja de Vida.")

# --- VISTA PRIVADA PARA EL RECLUTADOR ---
with tab_reclutador:
    st.subheader("Área restringida")
    clave_usuario = st.text_input("Ingresa la contraseña de administrador:", type="password")
    
    if clave_usuario == CLAVE_RECLUTADOR:
        st.success("Acceso concedido")
        if os.path.exists(ARCHIVO):
            df = pd.read_csv(ARCHIVO)
            st.dataframe(df, use_container_width=True)
            
            col1, col2 = st.columns(2)
            
            # Botón 1: Descargar tabla Excel/CSV
            with col1:
                csv_data = df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 1. Descargar Tabla (Excel / CSV)",
                    data=csv_data,
                    file_name="aspirantes_registrados.csv",
                    mime="text/csv"
                )
            
            # Botón 2: Comprimir y descargar todos los PDF/Diplomas en un ZIP
            with col2:
                shutil.make_archive("todos_los_soportes", "zip", CARPETA_DOCS)
                with open("todos_los_soportes.zip", "rb") as zip_file:
                    st.download_button(
                        label="🗂️ 2. Descargar Todos los Documentos (.ZIP)",
                        data=zip_file,
                        file_name="documentos_aspirantes.zip",
                        mime="application/zip"
                    )
        else:
            st.info("Aún no hay aspirantes registrados.")
    elif clave_usuario != "":
        st.error("❌ Contraseña incorrecta.")
