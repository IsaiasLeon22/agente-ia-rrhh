# Sistema Inteligente de Gestión de Recursos Humanos (RRHH)

## Descripción

Este proyecto implementa un agente inteligente para automatizar consultas frecuentes del área de Recursos Humanos. El sistema combina recuperación semántica de información (RAG), memoria conversacional y herramientas de escritura para responder solicitudes relacionadas con vacaciones, licencias médicas y permisos administrativos.

## Objetivo

Optimizar la atención de consultas internas mediante un agente capaz de:

* Recuperar normativas corporativas.
* Mantener contexto conversacional.
* Tomar decisiones según el tipo de solicitud.
* Generar respuestas formales.
* Registrar evidencia de las interacciones.

## Tecnologías Utilizadas

* Python 3.13
* LangChain
* GPT-4o
* ChromaDB
* OpenAI Embeddings
* python-dotenv



## Componentes Principales

### Modelo de Lenguaje

GPT-4o es utilizado para interpretar solicitudes, generar respuestas formales y redactar comunicaciones corporativas.

### Recuperación Semántica (RAG)

Se implementa una base vectorial ChromaDB que almacena políticas internas transformadas mediante embeddings.

### Memoria Conversacional

El historial de interacción se almacena temporalmente para permitir continuidad de contexto entre consultas.



### Herramientas

#### BuscarPolitica

Recupera información corporativa relacionada con la consulta del usuario.

#### GuardarReporte

Almacena automáticamente las respuestas generadas en el archivo reporte_rrhh.txt.


## Planificación de Tareas

El agente analiza cada solicitud y genera un plan de acción:

* CONSULTAR_POLITICA_Y_GENERAR_CORREO
* CONSULTAR_POLITICA
* CONSULTAR_POLITICA_Y_SOLICITAR_FECHA
* GENERAR_RESUMEN
* CONSULTAR_MEMORIA


## Toma de Decisiones

La selección del plan depende del contenido de la consulta recibida.

Ejemplos:

* Vacaciones → Consulta normativa y generación de correo.
* Licencia médica → Consulta normativa y respuesta directa.
* Permiso administrativo → Consulta normativa y solicitud de fecha.
* Resumen → Uso de memoria conversacional.

## Instalación


## Ejecución

1. Configurar variables de entorno en .env.
2. Instalar dependencias.
3. Ejecutar:

python agente_rh.py

## Evidencia

El sistema genera:

* Respuestas automáticas.
* Historial contextual.
* Archivo reporte_rrhh.txt con registros persistentes.
