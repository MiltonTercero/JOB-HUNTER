# Agente Diario de Empleo

Automatización en Python que rastrea diariamente **vacantes laborales** (locales y remotas) y **proyectos freelance**, evalúa su afinidad contra el CV del usuario mediante LLMs (**Google Gemini** o **Anthropic Claude**) y entrega las mejores oportunidades filtradas a través de **Telegram**.

El sistema funciona bajo un enfoque *human-in-the-loop*: nunca envía postulaciones automáticamente, permitiendo la revisión y validación final antes de aplicar.

## Características principales

* **Filtrado y evaluación inteligente:** Puntuación automática de vacantes y proyectos según palabras clave, ubicación y perfil profesional definidos en `config.yaml`.
* **Generación de entregables:**
  * **Empleos:** CV adaptado en formato PDF (en español o inglés según la vacante) y borrador de mensaje para el reclutador.
  * **Freelance:** Propuesta lista para enviar, estimación de presupuesto sugerido y preguntas clave para aclarar con el cliente.
* **Privacidad por diseño:** Los datos de contacto (teléfono, correo, dirección) nunca se envían a las APIs de los modelos de lenguaje; solo se procesa la experiencia técnica y profesional.
* **Fidelidad de datos:** El modelo selecciona, prioriza y ordena exclusivamente la información existente en los archivos base (`cv_base.yaml` y `cv_base_en.yaml`), sin inventar experiencia.
* **Seguimiento integrado:** Botones interactivos en Telegram (`✅ Postulé` / `❌ No me interesa`) con sincronización automática hacia un registro en CSV (`seguimiento.csv`) y base de datos local SQLite (`historial.db`) para evitar duplicados.

## Estructura del proyecto

| Archivo / Directorio | Descripción |
| :--- | :--- |
| `agente.py` | Módulo principal de orquestación, filtrado y comunicación con Telegram. |
| `fuentes.py` | Conectores a APIs y feeds públicos de bolsas de empleo y plataformas freelance. |
| `cv_pdf.py` | Generador de currículums adaptados en formato PDF. |
| `preparar_cv.py` | Extractor que convierte un archivo `CV.pdf`, `CV.txt` o `CV.md` en plantillas YAML estructuradas. |
| `config.yaml` | Parámetros de búsqueda: palabras clave, ubicación, umbrales de puntuación y modelos LLM. |
| `claves_ejemplo.txt` | Plantilla para las variables de entorno (`.env`). |
| `instalar.bat` | Script de configuración inicial (entorno virtual `.venv`, dependencias y `.env`). |
| `configurar_cv.bat` | Acceso directo para ejecutar `preparar_cv.py`. |
| `ejecutar.bat` | Ejecuta el ciclo diario utilizando **Gemini** (por defecto). |
| `ejecutar_claude.bat` | Ejecuta el ciclo diario utilizando **Claude**. |
| `programar_tarea.bat` | Registra la ejecución automática diaria en el Programador de tareas de Windows (8:00 a. m.). |
| `seguimiento.bat` | Sincroniza las interacciones pendientes de Telegram y abre `seguimiento.csv`. |

### Archivos generados automáticamente

* `cv_base.yaml` y `cv_base_en.yaml`: Perfil estructurado en español e inglés.
* `historial.db`: Base de datos SQLite con el registro de vacantes ya procesadas.
* `salidas\FECHA\`: Carpeta diaria con los PDF generados y un archivo `resumen.csv`.
* `seguimiento.csv`: Registro histórico de oportunidades enviadas y su estado de postulación.
* `registro.txt`: Log de ejecución y diagnóstico de errores.

---

## Instalación y configuración

### 1. Entorno y dependencias
Ejecute `instalar.bat` (solo necesario una vez). Este script creará el entorno virtual `.venv`, instalará las dependencias requeridas y generará el archivo `.env` a partir de `claves_ejemplo.txt`.

### 2. Variables de entorno (`.env`)
Edite el archivo `.env` y complete las credenciales sin comillas ni espacios adicionales:

* **`GEMINI_API_KEY`**: Clave de API obtenida en [Google AI Studio](https://aistudio.google.com/apikey).
* **`TELEGRAM_BOT_TOKEN`**: Token generado por `@BotFather` en Telegram.
* **`TELEGRAM_CHAT_ID`**: Envíe un mensaje inicial (p. ej. `hola`) a su bot en Telegram y ejecute en terminal:
  ```bash
  .venv\Scripts\python.exe agente.py --chat-id
