import json
from pathlib import Path

import joblib
import streamlit as st

from preprocesamiento import limpiar_texto

CARPETA_MODELOS = Path(__file__).parent / "modelos"

MENSAJE_FALLBACK = (
    "No estoy seguro de haber entendido tu pregunta. Puedo ayudarte con: "
    "carreras, admisión, reinscripción, calendario escolar, bajas y cambio de carrera, becas y Beca Embajadores, transporte (el pollo), mapa curricular, parciales y asistencia, guías de asignatura, tutorías, titulación, constancias y kárdex, credencial, pagos que no aparecen, contraseñas del SII y del correo, facturación, estadías y servicio social, idiomas, estacionamiento, posgrado, educación continua y extensiones de las áreas. "
    "¿Puedes escribirla de otra forma? Si es otro tema, comunícate al 442 101 9000 o a comunicacion@upq.mx."
)


@st.cache_resource
def cargar_modelo():
    modelo = joblib.load(CARPETA_MODELOS / "modelo.pkl")
    vectorizador = joblib.load(CARPETA_MODELOS / "vectorizador.pkl")
    config = json.loads((CARPETA_MODELOS / "respuestas.json").read_text(encoding="utf-8"))
    return modelo, vectorizador, config["respuestas"], config["umbral"]


def responder(pregunta, modelo, vectorizador, respuestas, umbral):
    """Regresa (respuesta, intención, confianza). Si es fallback, la intención es None o "fuera_de_tema"."""
    texto = limpiar_texto(pregunta)
    if not texto:
        return MENSAJE_FALLBACK, None, 0.0
    probabilidades = modelo.predict_proba(vectorizador.transform([texto]))[0]
    indice = probabilidades.argmax()
    confianza = float(probabilidades[indice])
    if confianza < umbral:
        return MENSAJE_FALLBACK, None, confianza
    intencion = modelo.classes_[indice]
    if intencion == "fuera_de_tema":
        return MENSAJE_FALLBACK, intencion, confianza
    return respuestas[intencion], intencion, confianza


st.set_page_config(page_title="Asistente UPQ", page_icon="🎓")
modelo, vectorizador, respuestas, umbral = cargar_modelo()

st.title("🎓 Asistente de información UPQ")
st.caption("Información oficial de la UPQ. Modelo SVM con TF-IDF entrenado localmente.")

with st.sidebar:
    st.header("Opciones")
    mostrar_detalle = st.toggle("Mostrar intención y confianza", value=True)
    st.write(f"Umbral de confianza: **{umbral:.2f}**")
    if st.button("Borrar conversación"):
        del st.session_state["mensajes"]
    st.divider()
    st.markdown("**Prueba preguntando:**\n- ¿Qué carreras tiene la UPQ?\n- ¿Cuánto cuesta la reinscripción?\n"
                "- ¿A qué hora pasa el pollo?\n- Olvidé mi contraseña del SII\n- ¿Cuándo es el primer parcial?\n- Requisitos Beca Embajadores")

if "mensajes" not in st.session_state:
    st.session_state.mensajes = [{"rol": "assistant", "texto": respuestas["saludo"]}]

for mensaje in st.session_state.mensajes:
    with st.chat_message(mensaje["rol"]):
        st.markdown(mensaje["texto"])
        if mensaje.get("detalle") and mostrar_detalle:
            st.caption(mensaje["detalle"])

pregunta = st.chat_input("Escribe tu pregunta...")
if pregunta:
    st.session_state.mensajes.append({"rol": "user", "texto": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    respuesta, intencion, confianza = responder(pregunta, modelo, vectorizador, respuestas, umbral)
    if intencion == "fuera_de_tema":
        detalle = f"Fallback: clasificada como fuera de tema · confianza {confianza:.2f}"
    elif intencion:
        detalle = f"Intención: {intencion} · confianza {confianza:.2f}"
    else:
        detalle = f"Fallback: confianza {confianza:.2f} menor al umbral {umbral:.2f}"

    st.session_state.mensajes.append({"rol": "assistant", "texto": respuesta, "detalle": detalle})
    with st.chat_message("assistant"):
        st.markdown(respuesta)
        if mostrar_detalle:
            st.caption(detalle)
