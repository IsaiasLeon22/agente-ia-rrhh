import os
import warnings
from dotenv import load_dotenv

from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_community.vectorstores import Chroma

warnings.filterwarnings("ignore")

load_dotenv()

print(" Inicializando Agente Inteligente de RRHH...")

# =====================================================
# MODELO LLM
# =====================================================

llm = ChatOpenAI(
    model="gpt-4o",
    api_key=os.getenv("GITHUB_TOKEN"),
    base_url=os.getenv("OPENAI_BASE_URL"),
    temperature=0.2
)

# =====================================================
# BASE DE CONOCIMIENTO (RAG)
# =====================================================

documentos = [
    "Política de Vacaciones: Todo empleado tiene derecho a 15 días hábiles de vacaciones tras cumplir un año de antigüedad.",

    "Política de Licencias: Las licencias médicas deben ser reportadas dentro de las primeras 48 horas al departamento de personas.",

    "Política de Permisos: Cada trabajador dispone de 3 días administrativos pagados por año para trámites personales."
]

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    api_key=os.getenv("GITHUB_TOKEN"),
    base_url=os.getenv("OPENAI_EMBEDDINGS_URL")
)

vectorstore = Chroma.from_texts(
    documentos,
    embeddings
)

retriever = vectorstore.as_retriever(
    search_kwargs={"k": 1}
)

# =====================================================
# MEMORIA
# =====================================================

historial = []

# =====================================================
# HERRAMIENTAS
# =====================================================

def buscar_politica(consulta: str) -> str:

    consulta_lower = consulta.lower()

    if "vacacion" in consulta_lower:
        return documentos[0]

    if "licencia" in consulta_lower:
        return documentos[1]

    if "permiso" in consulta_lower:
        return documentos[2]

    resultado = retriever.invoke(consulta)

    if resultado:
        return resultado[0].page_content

    return "No se encontró información."


def guardar_reporte(texto: str):

    with open(
        "reporte_rrhh.txt",
        "a",
        encoding="utf-8"
    ) as archivo:

        archivo.write("\n")
        archivo.write("=" * 60)
        archivo.write("\n")
        archivo.write(texto)
        archivo.write("\n")

# =====================================================
# PLANIFICACIÓN
# =====================================================

def planificar_accion(mensaje: str) -> str:

    mensaje = mensaje.lower()

    if "vacaciones" in mensaje or "vacacion" in mensaje:
        return "CONSULTAR_POLITICA_Y_GENERAR_CORREO"

    elif "licencia" in mensaje:
        return "CONSULTAR_POLITICA"

    elif "permiso" in mensaje:
        return "CONSULTAR_POLITICA_Y_SOLICITAR_FECHA"

    elif "resumen" in mensaje or "resumen final" in mensaje:
        return "GENERAR_RESUMEN"

    else:
        return "CONSULTAR_MEMORIA"

# =====================================================
# AGENTE
# =====================================================

def ejecutar_agente(mensaje: str):

    global historial

    contexto_memoria = "\n".join(
        [
            f"{item['rol']}: {item['texto']}"
            for item in historial
        ]
    )

    print("\n Consulta recibida")

    mensaje_lower = mensaje.lower()

    contenido_memoria = ""

    # Planificación adaptativa
    plan = planificar_accion(mensaje)
    print(f"Plan generado: {plan}")

    # ==========================================
    # CONSULTAS RRHH
    # ==========================================

    if any(
        palabra in mensaje_lower
        for palabra in [
            "vacaciones",
            "licencia",
            "permiso"
        ]
    ):

        print(" Herramienta utilizada || BuscarPolitica")

        politica = buscar_politica(mensaje)

        prompt = f"""
    Eres un asistente de Recursos Humanos de la empresa Medserv.

    Datos conocidos:
    - Nombre del empleado: Isaias

    Política encontrada:
    {politica}

    Consulta:
    {mensaje}

    Instrucciones:

    - Responde de manera profesional.
    - Utiliza lenguaje corporativo.
    - No uses emojis.
    - No uses expresiones informales.
    - No repitas la consulta del usuario.
    - No reformules la solicitud.
    - No utilices texto entre corchetes [].
    - No uses placeholders.
    - No inventes información.
    - Utiliza únicamente la política proporcionada.
    - Si falta información para responder, indícalo explícitamente.
    - Si el usuario solicita un correo, genera obligatoriamente un correo completo.
    - Si falta información para validar un beneficio, menciona esa limitación dentro del correo.
    - No solicites información fuera del correo.
    - El correo debe quedar listo para enviar.
    - Firma únicamente como:

    Asistente de Recursos Humanos
    Medserv
    """

        respuesta = llm.invoke(prompt)

        contenido = (
            respuesta.content
            if isinstance(respuesta.content, str)
            else str(respuesta.content)
        )

        contenido_memoria = contenido

        print(" Herramienta utilizada || GuardarReporte")

        guardar_reporte(contenido)

        resultado = f"""
Política encontrada:
{politica}

Respuesta generada:
{contenido}

Reporte almacenado correctamente en reporte_rrhh.txt
"""

    else:

        prompt = f"""
    Eres un asistente de Recursos Humanos.

    Historial:

    {contexto_memoria}

    Instrucciones:

    - Responde de forma profesional.
    - No uses emojis.
    - No uses expresiones coloquiales.
    - No repitas la pregunta.
    - Utiliza únicamente la información del historial.
    - No inventes datos.
    - Si la información no existe en el historial, indícalo.
    - Está prohibido escribir texto entre corchetes.
    - Nunca utilices placeholders.

    Pregunta:

    {mensaje}
    """

        respuesta = llm.invoke(prompt)

        resultado = (
            respuesta.content
            if isinstance(respuesta.content, str)
            else str(respuesta.content)
        )

    historial.append(
        {
            "rol": "Usuario",
            "texto": mensaje
        }
    )

    historial.append(
        {
            "rol": "Agente",
            "texto": contenido_memoria if contenido_memoria else resultado
        }
    )

    return resultado

# =====================================================
# CASOS DE PRUEBA
# =====================================================

if __name__ == "__main__":

    casos = [
        (
            "CASO 1 - VACACIONES",
            "Hola, soy Isaias. Necesito solicitar mis vacaciones reglamentarias. Revisa cuántos días me corresponden y redacta un correo."
        ),

        (
            "CASO 2 - MEMORIA",
            "¿Recuerdas mi nombre y qué trámite acabo de solicitar?"
        ),

        (
            "CASO 3 - LICENCIA MÉDICA",
            "Necesito informar una licencia médica. ¿Cuál es el plazo máximo para reportarla?"
        ),

        (
            "CASO 4 - PERMISO ADMINISTRATIVO",
            "Necesito solicitar un permiso administrativo para realizar trámites personales."
        ),

        (
            "CASO 5 - RESUMEN FINAL",
            "Hazme un resumen de todas las solicitudes realizadas durante esta conversación."
        )
    ]

    for titulo, mensaje in casos:

        print("\n")
        print("=" * 80)
        print(f" {titulo}")
        print("=" * 80)

        print(f"\n👤  Usuario || {mensaje}")

        respuesta = ejecutar_agente(mensaje)

        print(f"\n🤖  Agente || {respuesta}")