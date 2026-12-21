# Agente diario de empleo

Cada día busca **empleos** (en Panamá y remotos en el extranjero) y **proyectos freelance**, elige los que mejor encajan con tu CV y te lo manda por **Telegram**:
- Para cada empleo: un **CV adaptado en PDF** y un **mensaje para el reclutador**.
- Para cada proyecto freelance: una **propuesta lista para pegar**, un **precio sugerido** y las dudas que conviene aclarar con el cliente.

Nunca postula por ti: tú revisas y envías.

## Qué hay en esta carpeta

| Archivo | Para qué sirve |
|---|---|
| `agente.py` | El agente (no hace falta tocarlo) |
| `fuentes.py`, `cv_pdf.py` | Partes del agente: dónde busca y cómo crea el PDF |
| `config.yaml` | **Lo que buscas**: palabras clave, cuántas vacantes, nota mínima… |
| `preparar_cv.py` | Lee tu archivo `CV.pdf`, `CV.txt` o `CV.md` y crea `cv_base.yaml` y `cv_base_en.yaml` automáticamente |
| `configurar_cv.bat` | Ejecuta `preparar_cv.py` con doble clic |
| `claves_ejemplo.txt` | Modelo del archivo donde van tus claves |
| `instalar.bat` | Crea el entorno virtual e instala lo necesario (una vez) |
| `ejecutar.bat` | Corre el agente una vez con Gemini |
| `ejecutar_claude.bat` | Corre el agente una vez con Claude |
| `programar_tarea.bat` | Lo deja corriendo solo todos los días a las 8:00 a. m. |
| `seguimiento.bat` | Guarda los botones que tocaste en Telegram y abre `seguimiento.csv` |

Se crean solos: `cv_base.yaml` y `cv_base_en.yaml` (con `preparar_cv.py`), `historial.db` (vacantes ya vistas, para no repetirlas), `salidas\FECHA\` (los PDF y un `resumen.csv` para Excel), `seguimiento.csv` (todo lo que te llegó y si postulaste) y `registro.txt` (lo que pasó en cada corrida).

## Paso 1: instalar (una sola vez)
Doble clic en **`instalar.bat`**. Si no existe la carpeta `.venv`, la crea automáticamente, instala las librerías y copia `claves_ejemplo.txt` como `.env`.

## Paso 2: poner tus claves en `.env`
Abre `.env` con el Bloc de notas y completa (sin comillas ni espacios):

1. **`GEMINI_API_KEY`**: créala gratis en https://aistudio.google.com/apikey
2. **`TELEGRAM_BOT_TOKEN`**: el token de tu bot (te lo dio @BotFather).
3. **`TELEGRAM_CHAT_ID`**: abre tu bot en Telegram y mándale "hola". Luego, en una terminal dentro de esta carpeta, escribe:
   ```
   .venv\Scripts\python.exe agente.py --chat-id
   ```
   Copia la línea `TELEGRAM_CHAT_ID=...` que aparece y pégala en `.env`.

Guarda el archivo. **No compartas `.env` con nadie** ni lo subas a GitHub.

## Paso 3: generar tu CV base automáticamente
Coloca tu CV en esta carpeta con el nombre **`CV.pdf`**, **`CV.txt`** o **`CV.md`** y haz doble clic en **`configurar_cv.bat`** (o ejecuta en terminal):
```
.venv\Scripts\python.exe preparar_cv.py
```
El programa extrae el texto de tu CV, usa Gemini (o Claude con `--claude`) y crea automáticamente:
- `cv_base.yaml` (en español, con tu sección `contacto`)
- `cv_base_en.yaml` (en inglés, con el mismo orden y los mismos `id`)

Revisa ambos archivos para confirmar que todo esté correcto y ajusta `config.yaml` según tu país, palabras clave y perfil.

## Paso 4: probar
En una terminal dentro de esta carpeta:
```
.venv\Scripts\python.exe agente.py --probar-telegram
```
Te debe llegar un "Hola" a Telegram. Después haz una corrida real:
```
.venv\Scripts\python.exe agente.py
```
Tarda unos minutos: hace una pausa entre cada consulta a Gemini para no pasar el límite gratis. Si quieres probar sin mandar nada a Telegram, usa `--sin-telegram` y mira la carpeta `salidas`.

## Usar Claude en lugar de Gemini
Puedes elegir cuál usar cada vez:
```
.venv\Scripts\python.exe agente.py            (usa Gemini, gratis)
.venv\Scripts\python.exe agente.py --claude   (usa Claude, de pago)
```
Para Claude:
1. Corre otra vez `instalar.bat` (instala la librería de Claude).
2. Agrega esta línea a tu `.env` con tu clave de https://platform.claude.com (sección API Keys):
   `ANTHROPIC_API_KEY=tu-clave`
3. El modelo se elige en `config.yaml`, sección `claude`. Por defecto es `claude-opus-5-5` (el más capaz, aprox. US$0.70 por corrida). `claude-haiku-5-5` cuesta unos US$0.02 por corrida. Son estimados: el costo real lo ves en platform.claude.com > Usage.

## Paso 5: dejarlo automático
Doble clic en **`programar_tarea.bat`**. Desde mañana correrá a las 8:00 a. m. con Gemini (tu PC debe estar encendida). Si prefieres Claude en la tarea diaria, abre `programar_tarea.bat` con el Bloc de notas y cambia `ejecutar.bat` por `ejecutar_claude.bat`. Si algo falla, mira `registro.txt`.

## Cosas importantes
- **Revisa cada CV y cada mensaje antes de enviarlos.** La IA puede equivocarse.
- **No inventa experiencia**: solo elige y ordena lo que está en `cv_base.yaml`. Lo único que redacta es el párrafo de "Perfil" y el mensaje: léelos.
- **Tus datos de contacto nunca se envían a Gemini.** En el plan gratis, Google puede usar y revisar lo que se le envía; por eso solo va tu CV sin teléfono, correo ni dirección.
- Si aprendes algo nuevo (por ejemplo JavaScript o Git), agrégalo a `cv_base.yaml` **y** a `cv_base_en.yaml`, en el mismo orden.
- **Dónde busca empleos:** We Work Remotely, Remote OK, Working Nomads, Remotive, Jobicy y Himalayas (remotos internacionales, en inglés), Get on Board (tech en Latinoamérica, en español) y las páginas de empleo de algunas empresas que contratan remoto (Canonical, Wikimedia, Hostinger y Supabase; puedes agregar más en `config.yaml`). Todas tienen una API o feed público que lo permite. No toca LinkedIn, Indeed, Konzerta ni Computrabajo, que lo prohíben y pueden bloquear tu cuenta.
- **Dónde busca proyectos freelance:** Freelancer.com, con su API pública de búsqueda. Descarta los que pagan menos de US$30, los que ya tienen más de 40 propuestas y los que son en persona. Todo eso se cambia en la sección `freelance` de `config.yaml`.
- **Upwork y Workana** no se pueden revisar de forma automática: Upwork quitó sus feeds en 2024 y sus reglas lo prohíben, y Workana no tiene API. Crea tu perfil en ambas y activa sus alertas por correo o en la app.
- **Cuidado con las estafas en freelance:** nunca pagues para "desbloquear" un proyecto, no hagas trabajo gratis "de prueba" y no aceptes cobrar fuera de la plataforma.
- **Qué ubicaciones acepta:** presenciales o híbridas **en Panamá**, y remotas abiertas a Panamá, Latinoamérica o todo el mundo. Una remota "solo USA" o "solo Europa" se descarta. En cada corrida verás cuántas se descartaron y por qué.
- Para vacantes presenciales en Panamá, revisa también a mano **Empleos Panamá** (empleospanama.gob.pa, del Mitradel), Konzerta y Computrabajo, y activa sus alertas por correo.
- **Botones en Telegram:** debajo de cada tarjeta hay "✅ Postulé" y "❌ No me interesa". Al tocarlos, el botón puede quedarse cargando un momento: es normal. La marca se guarda en la siguiente corrida diaria, o al instante si haces doble clic en `seguimiento.bat`. Luego abre `seguimiento.csv` con Excel para ver todo lo que te llegó y su estado.
  - Si tu bot también lo usa otro programa que está siempre encendido, ese programa puede "quedarse" con los toques y el agente no los verá. En ese caso crea un segundo bot solo para el agente con @BotFather y pon su token en `.env`.
- **Nota mínima:** ahora es 70 de 100 para empleos y 65 para proyectos (antes 60). Te llegarán menos, pero mejores. Si un día no te llega nada, puedes bajarla en `config.yaml`.
- Si Gemini está saturado, el agente espera y reintenta, y luego prueba con el modelo de respaldo. Lo que no alcance a revisar queda para la próxima corrida.
