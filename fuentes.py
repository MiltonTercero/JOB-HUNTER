"""
Fuentes de vacantes y proyectos. Todas son APIs o feeds públicos que permiten este uso
(no se "raspa" LinkedIn, Indeed, Upwork, Workana ni otros sitios que lo prohíben).
"""
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

import requests

UA = {"User-Agent": "job-hunter-personal/1.0"}


def _fecha(valor):
    """Convierte la fecha de cada API a datetime (UTC). Devuelve None si no se entiende."""
    if valor in (None, ""):
        return None
    try:
        if isinstance(valor, (int, float)):
            if valor > 10**11:            # milisegundos
                valor = valor / 1000
            return datetime.fromtimestamp(valor, tz=timezone.utc)
        texto = str(valor).strip()
        try:
            fecha = datetime.fromisoformat(texto.replace("Z", "+00:00").replace(" ", "T", 1))
        except ValueError:
            fecha = parsedate_to_datetime(texto)          # formato de RSS: "Mon, 15 Dec 2026 10:00:00 +0000"
        return fecha if fecha.tzinfo else fecha.replace(tzinfo=timezone.utc)
    except (ValueError, TypeError, OSError):
        return None


def _nombres(lista):
    """Convierte una lista de países/ciudades (texto u objetos) en una lista de nombres."""
    if isinstance(lista, str):
        return [lista]
    salida = []
    for x in lista or []:
        if isinstance(x, dict):
            x = x.get("name") or (x.get("attributes") or {}).get("name") or ""
        salida.append(str(x))
    return [x for x in salida if x]


def _vacante(titulo, empresa, ubicacion, remoto, descripcion, url, fuente, fecha, **extra):
    return {"titulo": titulo or "", "empresa": empresa or "", "ubicacion": ubicacion or "",
            "remoto": bool(remoto), "descripcion": descripcion or "", "url": url or "",
            "fuente": fuente, "fecha": _fecha(fecha), "tipo": "empleo", **extra}


def remotive(clave):
    r = requests.get("https://remotive.com/api/remote-jobs", params={"search": clave}, headers=UA, timeout=30)
    r.raise_for_status()
    return [_vacante(j.get("title"), j.get("company_name"), j.get("candidate_required_location"), True,
                     j.get("description"), j.get("url"), "Remotive", j.get("publication_date"))
            for j in r.json().get("jobs", [])]


def arbeitnow():
    r = requests.get("https://www.arbeitnow.com/api/job-board-api", headers=UA, timeout=30)
    r.raise_for_status()
    return [_vacante(j.get("title"), j.get("company_name"), j.get("location"), j.get("remote"),
                     j.get("description"), j.get("url"), "Arbeitnow", j.get("created_at"))
            for j in r.json().get("data", [])]


def jobicy():
    # Jobicy pide no consultar más de una vez por hora: aquí se hace una sola consulta al día.
    r = requests.get("https://jobicy.com/api/jobs", params={"count": 100}, headers=UA, timeout=30)
    r.raise_for_status()
    return [_vacante(j.get("jobTitle"), j.get("companyName"), j.get("jobGeo"), True,
                     j.get("jobDescription") or j.get("jobExcerpt"), j.get("url"), "Jobicy", j.get("pubDate"))
            for j in r.json().get("jobs", [])]


def himalayas(clave, pais="Panama"):
    """Himalayas: remotas abiertas a Panamá (incluye las que aceptan todo el mundo).
    Sus términos piden usar su enlace para postular y citarlos como fuente."""
    r = requests.get("https://himalayas.app/jobs/api/search",
                     params={"q": clave, "country": pais, "sort": "recent"}, headers=UA, timeout=30)
    r.raise_for_status()
    salida = []
    for j in r.json().get("jobs", []):
        paises = _nombres(j.get("locationRestrictions"))
        salida.append(_vacante(j.get("title"), j.get("companyName"), ", ".join(paises) or "Worldwide", True,
                               j.get("description"), j.get("applicationLink") or j.get("guid"),
                               "Himalayas", j.get("pubDate")))
    return salida


def getonbrd(clave):
    """Get on Board: portal de empleos tech de Latinoamérica (API pública)."""
    r = requests.get("https://www.getonbrd.com/api/v0/search/jobs",
                     params={"query": clave, "per_page": 50, "expand": '["company"]'}, headers=UA, timeout=30)
    r.raise_for_status()
    salida = []
    for j in r.json().get("data", []):
        a = j.get("attributes") or {}
        modalidad = a.get("remote_modality") or ("fully_remote" if a.get("remote") else "no_remote")
        paises = _nombres(a.get("countries"))
        if modalidad == "fully_remote":
            ubic, remoto = "Remote LATAM", True
        elif modalidad == "remote_local":              # remota pero hay que vivir en ese país
            ubic, remoto = ", ".join(paises) or "LATAM", True
        else:                                          # híbrida o presencial
            ubic, remoto = ", ".join(paises + _nombres(a.get("location_cities"))), False
        empresa = ((a.get("company") or {}).get("data") or {}).get("attributes", {}).get("name", "")
        desc = " ".join(str(a.get(k) or "") for k in ("description", "functions", "desirable"))
        salida.append(_vacante(a.get("title"), empresa, ubic, remoto, desc,
                               (j.get("links") or {}).get("public_url"), "Get on Board", a.get("published_at")))
    return salida


def greenhouse(empresa):
    r = requests.get(f"https://boards-api.greenhouse.io/v1/boards/{empresa}/jobs",
                     params={"content": "true"}, headers=UA, timeout=30)
    r.raise_for_status()
    salida = []
    for j in r.json().get("jobs", []):
        ubic = (j.get("location") or {}).get("name", "")
        salida.append(_vacante(j.get("title"), empresa, ubic, "remote" in ubic.lower(), j.get("content"),
                               j.get("absolute_url"), "Greenhouse", j.get("updated_at")))
    return salida


def lever(empresa):
    r = requests.get(f"https://api.lever.co/v0/postings/{empresa}", params={"mode": "json"}, headers=UA, timeout=30)
    r.raise_for_status()
    salida = []
    for j in r.json():
        ubic = (j.get("categories") or {}).get("location", "")
        remoto = j.get("workplaceType") == "remote" or "remote" in ubic.lower()
        salida.append(_vacante(j.get("text"), empresa, ubic, remoto, j.get("descriptionPlain"),
                               j.get("hostedUrl"), "Lever", j.get("createdAt")))
    return salida


# ------------------------------------------------------------ portales remotos internacionales
# Categorías de We Work Remotely que encajan con un perfil junior de soporte / web / datos
WWR_CATEGORIAS = ["remote-programming-jobs", "remote-customer-support-jobs",
                  "remote-devops-sysadmin-jobs", "all-other-remote-jobs"]


def weworkremotely(categoria):
    """We Work Remotely (RSS público). Pide citarlos como fuente y postular en su web:
    por eso el enlace que recibes es siempre el de weworkremotely.com."""
    r = requests.get(f"https://weworkremotely.com/categories/{categoria}.rss", headers=UA, timeout=30)
    r.raise_for_status()
    salida = []
    for item in ET.fromstring(r.content).iter("item"):
        t = lambda etiqueta: (item.findtext(etiqueta) or "").strip()
        titulo = t("title")
        empresa, _, puesto = titulo.partition(": ")      # viene como "Empresa: Puesto"
        if not puesto:
            empresa, puesto = "", titulo
        salida.append(_vacante(puesto, empresa, t("region") or "Anywhere in the World", True,
                               t("description"), t("link"), "We Work Remotely", t("pubDate")))
    return salida


def remoteok():
    """Remote OK (API pública). Sus términos piden enlazar a Remote OK como fuente."""
    r = requests.get("https://remoteok.com/api", headers=UA, timeout=30)
    r.raise_for_status()
    salida = []
    for j in r.json():
        if not isinstance(j, dict) or not j.get("position"):   # el primer elemento es el aviso legal
            continue
        salida.append(_vacante(j.get("position"), j.get("company"), j.get("location"), True,
                               j.get("description"), j.get("url"), "Remote OK", j.get("date") or j.get("epoch")))
    return salida


def workingnomads():
    r = requests.get("https://www.workingnomads.com/api/exposed_jobs/", headers=UA, timeout=30)
    r.raise_for_status()
    return [_vacante(j.get("title"), j.get("company_name"), j.get("location"), True,
                     j.get("description"), j.get("url"), "Working Nomads", j.get("pub_date"))
            for j in r.json()]


def ashby(empresa):
    """Empresas que publican en Ashby (jobs.ashbyhq.com/EMPRESA). API pública oficial."""
    r = requests.get(f"https://api.ashbyhq.com/posting-api/job-board/{empresa}", headers=UA, timeout=30)
    r.raise_for_status()
    salida = []
    for j in r.json().get("jobs", []):
        lugares = [j.get("location") or ""] + [x.get("location", "") for x in j.get("secondaryLocations") or []]
        remoto = j.get("isRemote") or j.get("workplaceType") == "Remote"
        salida.append(_vacante(j.get("title"), empresa, ", ".join(x for x in lugares if x), remoto,
                               j.get("descriptionPlain"), j.get("jobUrl"), "Ashby", j.get("publishedAt")))
    return salida


# ------------------------------------------------------------ proyectos freelance
def freelancer(clave, dias=3):
    """Freelancer.com: proyectos abiertos donde la gente manda su propuesta.
    Usa su API pública de búsqueda (solo lectura; no postula ni inicia sesión)."""
    desde = int((datetime.now(timezone.utc) - timedelta(days=dias)).timestamp())
    r = requests.get("https://www.freelancer.com/api/projects/0.1/projects/active/",
                     params={"query": clave, "limit": 50, "full_description": "true", "job_details": "true",
                             "sort_field": "time_updated", "from_time": desde, "compact": "true"},
                     headers=UA, timeout=30)
    r.raise_for_status()
    salida = []
    for p in (r.json().get("result") or {}).get("projects", []):
        if p.get("local") or p.get("nonpublic"):
            continue                                       # "local" = hay que ir en persona
        moneda = p.get("currency") or {}
        presupuesto = p.get("budget") or {}
        minimo, maximo = presupuesto.get("minimum") or 0, presupuesto.get("maximum") or 0
        tasa = moneda.get("exchange_rate") or (1 if moneda.get("code") == "USD" else 0)
        ofertas = (p.get("bid_stats") or {}).get("bid_count")
        habilidades = [j.get("name", "") for j in p.get("jobs") or [] if isinstance(j, dict)]
        salida.append(_vacante(
            p.get("title"), "Cliente en Freelancer.com", "Remoto (proyecto)", True,
            p.get("description") or p.get("preview_description"),
            f"https://www.freelancer.com/projects/{p.get('seo_url')}" if p.get("seo_url") else "",
            "Freelancer.com", p.get("time_submitted") or p.get("submitdate"),
            tipo="proyecto", cobro="por hora" if p.get("type") == "hourly" else "precio fijo",
            moneda=moneda.get("code") or "", presupuesto_min=minimo, presupuesto_max=maximo,
            presupuesto_usd=(maximo or minimo) * tasa if tasa else None,
            ofertas=ofertas, habilidades=habilidades, idioma_publicacion=p.get("language") or ""))
    return salida


def recolectar(cfg):
    """Consulta todas las fuentes activas. Si una falla, sigue con las demás."""
    f = cfg["fuentes"]
    tareas = []
    if f.get("remotive"):
        for clave in cfg["busqueda"]["palabras_clave"][:4]:   # pocas consultas, como pide Remotive
            tareas.append((f"Remotive '{clave}'", lambda c=clave: remotive(c)))
    claves = cfg["busqueda"]["palabras_clave"]
    if f.get("himalayas"):
        for clave in claves[:4]:
            tareas.append((f"Himalayas '{clave}'", lambda c=clave: himalayas(c)))
    if f.get("getonbrd"):
        for clave in (cfg["busqueda"].get("palabras_clave_es") or claves)[:4]:
            tareas.append((f"Get on Board '{clave}'", lambda c=clave: getonbrd(c)))
    if f.get("arbeitnow"):
        tareas.append(("Arbeitnow", arbeitnow))
    if f.get("jobicy"):
        tareas.append(("Jobicy", jobicy))
    for e in f.get("greenhouse") or []:
        tareas.append((f"Greenhouse {e}", lambda e=e: greenhouse(e)))
    for e in f.get("lever") or []:
        tareas.append((f"Lever {e}", lambda e=e: lever(e)))
    for e in f.get("ashby") or []:
        tareas.append((f"Ashby {e}", lambda e=e: ashby(e)))
    if f.get("weworkremotely"):
        for cat in WWR_CATEGORIAS:
            tareas.append((f"We Work Remotely '{cat}'", lambda c=cat: weworkremotely(c)))
    if f.get("remoteok"):
        tareas.append(("Remote OK", remoteok))
    if f.get("workingnomads"):
        tareas.append(("Working Nomads", workingnomads))
    fl = cfg.get("freelance") or {}
    if fl.get("activo") and fl.get("freelancer", True):
        for clave in (fl.get("palabras_clave") or [])[:6]:
            tareas.append((f"Freelancer.com '{clave}'",
                           lambda c=clave: freelancer(c, fl.get("dias_atras", 3))))

    todas = []
    for nombre, funcion in tareas:
        try:
            nuevas = funcion()
            print(f"  OK  {nombre}: {len(nuevas)} vacantes")
            todas += nuevas
        except Exception as e:
            print(f"  X   {nombre}: no se pudo consultar ({e})")
    # Quita repetidas: mismo enlace, o el mismo puesto de la misma empresa publicado en dos portales
    vistas, unicas = set(), []
    for v in todas:
        llave = (v["titulo"].strip().lower(), v["empresa"].strip().lower())
        if not v["url"] or v["url"] in vistas or (v["tipo"] == "empleo" and v["empresa"] and llave in vistas):
            continue
        vistas.update({v["url"], llave})
        unicas.append(v)
    return unicas
