Detección y Respuesta a un IDOR con agente IA

Este proyecto es mi solución al challenge técnico de MELI para el proceso de selección.
La idea general es, tomar el archivo de logs (~1.1GB), detectar evidencia de un ataque IDOR y usar el sistema de agentes para analizar lo que pasó y proponer qué hacer.

¿Qué hace este proyecto?
Tiene tres partes principales:

1) Análisis forense (Polars)
Procesa los registros.
Busca patrones típicos de IDOR en /invoices/search.
Identifica IPs sospechosas.
Genera un archivo JSON con la evidencia para los agentes.
Incluye un ajuste manual para leer correctamente el campo http_staus, que viene mal escrito en el dataset.  

2) Agentes de investigación (LangGraph)
Un agente clasifica la severidad.
Otro analiza el patrón del ataque.
Otro recomienda acciones de contención (bloqueo, rate limiting, etc.).
Todo funciona dentro de un grafo de estados.

3) Respuesta estilo NIST
El sistema genera un análisis técnico y un mini‑playbook de mitigación basado en buenas prácticas de respuesta a incidentes.

Arquitectura y Decisiones Técnicas
Forense & Big Data (Polars)
Elegí Polars porque maneja muy bien archivos grandes y permite trabajar en modo Lazy, lo que evita saturar la memoria. Además, aprovecha varios núcleos del procesador y permite filtrar solo lo relevante del ataque.
Integridad de la evidencia
Antes de procesar los logs, genero un hash SHA‑256 del archivo original.
Esto deja constancia de que la evidencia no fue modificada y mantiene la cadena de custodia.

El hash queda guardado en:

Código
data/integrity.txt

Orquestación  (LangGraph)
La respuesta no es lineal: los agentes se coordinan mediante un grafo de estados.
Esto permite separar roles y mantener el flujo claro:

Triage
Análisis
Recomendación

Stack Tecnológico
Python 3.10
Polars
LangGraph / LangChain
GitHub Models (GPT‑4o)
Docker + Docker Compose
Probé varias APIs (Gemini, OpenAI), pero al final usé una API key de GitHub Models (GPt 4) porque es la que tengo disponible con mi suscripción personal. Funcionó bien para este caso.

Instalación y Ejecución
Requisitos previos
Docker y Docker Compose instalados
Archivo three_months.csv dentro de data/
Archivo .env con token de GitHub:

GITHUB_TOKEN=github_pat_aqui

Pasos para ejecutar
1. Construir el entorno
bash
sudo docker-compose build
2. Ejecutar el análisis forense (Componente 1)
bash
sudo docker-compose run analyzer python src/analyzer.py
Esto genera:
Tabla con IPs sospechosas
data/sospechosos_idor.json

3. Ejecutar el orquestador de IA (Componente 2)
bash
sudo docker-compose run analyzer python src/main.py
Esto produce:
Análisis técnico
Nivel de riesgo
Plan de mitigación sugerido

Estructura del proyecto
Código
.
├── src/
│   ├── analyzer.py
│   ├── agents.py
│   └── main.py
├── data/
│   ├── integrity.txt
│   └── sospechosos_idor.json
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md

Notas
El dataset original no está incluido por tamaño.
El archivo .env no se sube por seguridad.
La IA solo usa el JSON procesado, no el CSV completo.
Todo corre dentro de Docker para evitar problemas de versiones.

Autor
ThrashPunk (Ronald Vargas)
