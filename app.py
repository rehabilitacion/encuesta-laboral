import streamlit as st
import pandas as pd
import os
from datetime import datetime

st.set_page_config(page_title="Portal de Selección", page_icon="📋")

ARCHIVO = "postulaciones.csv"
# Lee la contraseña desde la bóveda secreta de Streamlit (o usa una por defecto en pruebas)
CLAVE_RECLUTADOR = st.secrets.get("CLAVE_ADMIN", "rrhh2026")

st.title("📋 Encuesta de Perfil Laboral")
st.write("Bienvenido al proceso de selección. Completa tus datos en la primera pestaña.")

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
        
        boton_enviar = st.form_submit_button("Enviar Postulación")
        
        if boton_enviar:
            if nombre.strip() and correo.strip() and telefono.strip():
                fecha = datetime.now().strftime("%Y-%m-%d %H:%M")
                nuevo_registro = pd.DataFrame([{
                    "Fecha": fecha,
                    "Nombre": nombre,
                    "Correo": correo,
                    "Teléfono": telefono,
                    "Cargo": cargo,
                    "Experiencia (años)": experiencia,
                    "Perfil": perfil
                }])
                nuevo_registro.to_csv(ARCHIVO, mode="a", header=not os.path.exists(ARCHIVO), index=False)
                st.success(f"¡Gracias {nombre}! Tu postulación ha sido recibida con éxito.")
            else:
                st.warning("⚠️ Por favor completa los campos obligatorios (*).")

# --- VISTA PRIVADA PARA EL RECLUTADOR ---
with tab_reclutador:
    st.subheader("Área restringida")
    clave_usuario = st.text_input("Ingresa la contraseña de administrador:", type="password")
    
    if clave_usuario == CLAVE_RECLUTADOR:
        st.success("Acceso concedido")
        if os.path.exists(ARCHIVO):
            df = pd.read_csv(ARCHIVO)
            st.dataframe(df, use_container_width=True)
            
            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Descargar respuestas en Excel / CSV",
                data=csv_data,
                file_name="aspirantes_registrados.csv",
                mime="text/csv"
            )
        else:
            st.info("Aún no hay aspirantes registrados.")
    elif clave_usuario != "":
        st.error("❌ Contraseña incorrecta.")
