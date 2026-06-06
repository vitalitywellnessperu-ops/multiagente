"""
================================================================
VITALITY — AGENTE DE ONBOARDING PLAN ELITE
================================================================
Uso:
    python agente.py --cliente "nombre_carpeta"

Ejemplo:
    python agente.py --cliente "diego_lopez"

La carpeta del cliente debe existir en clientes/ con esta estructura:
    clientes/
        diego_lopez/
            input/
                labs.pdf
                cuestionario.xlsx
                contexto.txt
            output/         (se crea automáticamente)

El agente genera en output/:
    - informe_metabolico_[nombre].html
    - plan_entrenamiento_[nombre].html
    - plan_nutricion_[nombre].html
    - email_bienvenida_[nombre].txt
================================================================
"""

import os
import sys
import json
import argparse
import anthropic

# ── Configuración ──────────────────────────────────────────────
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
CLIENTES   = os.path.join(BASE_DIR, "clientes")
SKILLS_DIR = os.path.join(BASE_DIR, "skills")

MODEL      = "claude-sonnet-4-6"
MAX_TOKENS = 16000

client = anthropic.Anthropic()  # lee ANTHROPIC_API_KEY del entorno


# ══════════════════════════════════════════════════════════════
# UTILIDADES
# ══════════════════════════════════════════════════════════════

def leer_archivo(ruta: str) -> str:
    with open(ruta, "r", encoding="utf-8") as f:
        return f.read()

def leer_pdf_como_base64(ruta: str) -> str:
    import base64
    with open(ruta, "rb") as f:
        return base64.standard_b64encode(f.read()).decode("utf-8")

def leer_excel_texto(ruta: str) -> str:
    """Convierte el Excel del cuestionario a texto plano para que Claude lo pueda leer."""
    try:
        import openpyxl
        wb = openpyxl.load_workbook(ruta, data_only=True)
        texto = []
        for nombre_hoja in wb.sheetnames:
            hoja = wb[nombre_hoja]
            texto.append(f"\n=== HOJA: {nombre_hoja} ===")
            for fila in hoja.iter_rows(values_only=True):
                fila_texto = [str(c) if c is not None else "" for c in fila]
                linea = " | ".join(fila_texto).strip(" |")
                if linea:
                    texto.append(linea)
        return "\n".join(texto)
    except ImportError:
        return "[ERROR: instala openpyxl con: pip install openpyxl --break-system-packages]"

def guardar(ruta: str, contenido: str):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        f.write(contenido)
    print(f"  ✓ Guardado: {ruta}")

def llamar_claude(system: str, mensajes: list, etiqueta: str, max_tokens: int = MAX_TOKENS) -> str:
    """Llamada a la API de Claude con manejo de errores. Usa streaming para max_tokens > 16000."""
    print(f"\n  → Llamando a Claude: {etiqueta}...")
    try:
        if max_tokens > 16000:
            with client.messages.stream(
                model=MODEL,
                max_tokens=max_tokens,
                system=system,
                messages=mensajes,
            ) as stream:
                mensaje_final = stream.get_final_message()
            return mensaje_final.content[0].text
        else:
            respuesta = client.messages.create(
                model=MODEL,
                max_tokens=max_tokens,
                system=system,
                messages=mensajes,
            )
            return respuesta.content[0].text
    except Exception as e:
        print(f"  ✗ Error en {etiqueta}: {e}")
        raise

def validar_campos_obligatorios(contexto: str) -> list:
    """Detecta campos obligatorios vacíos en el contexto."""
    campos_obligatorios = [
        "* Nombre completo:",
        "* Edad:",
        "* Sexo:",
        "* Peso actual",
        "* % grasa corporal:",
        "* Sesiones de gym por semana:",
        "* Nivel de entrenamiento:",
        "* Síntomas principales:",
        "* Medicamentos actuales:",
        "* Suplementos actuales:",
        "* Alergias o intolerancias",
        "* Nivel de estrés percibido:",
        "* Objetivo del cliente",
        "* Objetivo clínico Vitality",
    ]
    vacios = []
    lineas = contexto.split("\n")
    for campo in campos_obligatorios:
        for linea in lineas:
            if campo.replace("* ", "") in linea and linea.endswith(":"):
                vacios.append(linea.strip())
    return vacios


# ══════════════════════════════════════════════════════════════
# PASO 0 — ORQUESTADOR: construye el objeto cliente
# ══════════════════════════════════════════════════════════════

def orquestador_extraer_objeto(pdf_b64: str, excel_texto: str, contexto: str) -> dict:
    """
    Lee los tres inputs y construye el objeto cliente JSON compacto.
    Este objeto se pasa a todos los agentes especializados.
    """
    system = """Eres el orquestador del sistema de onboarding de Vitality.
Tu única tarea es extraer y estructurar la información del cliente en un JSON compacto.

REGLAS ESTRICTAS:
1. Extrae los biomarkers del PDF usando los rangos óptimos Vitality (no los del laboratorio).
2. Extrae los scores del cuestionario Buena Energía del Excel.
3. Extrae los datos personales y clínicos del archivo de contexto.
4. Calcula HOMA-IR = (Glucosa × Insulina) / 405
5. Calcula ratio TG/HDL = Triglicéridos / HDL
6. Clasifica cada biomarker: "optimo", "mejorable", o "atencion"
7. Devuelve ÚNICAMENTE el JSON, sin texto adicional, sin markdown.

RANGOS ÓPTIMOS VITALITY para clasificar:
- TGP: óptimo <18 | normal <45
- TGO: óptimo <18 | normal <35
- Triglicéridos: óptimo <80 | normal <150
- Glucosa: óptimo 60-85 | normal 70-110
- Insulina: óptimo 2-5 | normal 2.7-24.8
- HOMA-IR: óptimo <2 | normal <2
- HDL(H): óptimo 50-90 | normal >40
- HDL(M): óptimo 60-90 | normal >50
- LDL: óptimo <100 | normal <130
- TG/HDL: óptimo <1 | normal <2
- VSG: óptimo <8 | normal <20
- PCR-US: óptimo <0.3mg/dL | normal <0.5mg/dL (si viene en mg/L divide entre 10)
- Creatinina(H): óptimo 0.7-1.3 | normal 0.7-1.3
- Creatinina(M): óptimo 0.6-1.1 | normal 0.6-1.1
- Urea: óptimo 10-20 | normal 15-44
- Ácido Úrico(H): óptimo <5 | normal 3.5-7.2
- Ácido Úrico(M): óptimo <4 | normal 2.6-6.0
- Hemoglobina(H): óptimo 14-16.5 | normal 13-17.5
- Hemoglobina(M): óptimo 12.5-15.5 | normal 11.7-15.5
- Hematocrito(H): óptimo 42-50 | normal 40-52
- Hematocrito(M): óptimo 38-42 | normal 35-47
- VCM: óptimo 84-95 | normal 80-100
- HCM: óptimo 27-33 | normal 26-34
- CHCM: óptimo 32-36 | normal 31.5-36
- RDW: óptimo 11-13 | normal 11.5-15
- Plaquetas: óptimo 175000-350000 | normal 150000-450000
- Leucocitos: óptimo 4000-8000 | normal 4000-10000
- Segmentados: óptimo 3000-6000 | normal 2000-7000
- Linfocitos: óptimo 1000-3000 | normal 1000-4000
- Monocitos: óptimo 200-950 | normal 0-1000
- Eosinófilos: óptimo 30-300 | normal 0-500
- Basófilos: óptimo 0-200 | normal 0-100
- Abastonados: óptimo 0 | normal 0-400

MAPEO DE NOMBRES ARIMED:
- TRANSAMINASA TGO → TGO
- TRANSAMINASA TGP → TGP
- COLESTEROL HDL → HDL
- COLESTEROL LDL → LDL
- TRIGLICERIDOS aparece en hepático y lipídico — es el mismo valor, úsalo en ambos
- PROTEINA C REACTIVA → PCR, viene en mg/L. Si dice "< 2.50 mg/L" el valor es 0.25 mg/dL → estado "optimo"
- CREATININA SERICA → creatinina
- INSULINA BASAL → insulina
- HEMOGLOBINA (HB) → hemoglobina
- HEMATOCRITO (HTO) → hematocrito
- ACIDO URICO → acido_urico
- Para el hemograma diferencial: usa SIEMPRE los valores de FORMULA DIFERENCIAL ABSOLUTA en Cel/mL, nunca los porcentajes de FORMULA DIFERENCIAL %
- HOMA-IR = glucosa × insulina / 405
- Ratio TG/HDL = trigliceridos / HDL
- Orina ECO: si el aspecto es TURBIO pero gérmenes son escasos y todos los químicos son negativos → estado "optimo", valor "Sin hallazgos relevantes"

REGLA DE CLASIFICACIÓN (aplicar en este orden exacto):
1. Si el valor cae DENTRO del rango óptimo → estado = "optimo". No importa si el laboratorio lo marca diferente.
2. Si el valor cae FUERA del rango óptimo pero DENTRO del rango normal → estado = "mejorable".
3. Si el valor cae FUERA del rango normal → estado = "atencion".

EJEMPLOS CONCRETOS para no equivocarse:
- Glucosa 66 mg/dL → rango óptimo es 60-85 → 66 está dentro → "optimo" ✓
- Glucosa 68 mg/dL → rango óptimo es 60-85 → 68 está dentro → "optimo" ✓
- Glucosa 90 mg/dL → fuera del óptimo (>85) pero dentro del normal (70-110) → "mejorable"
- Ácido Úrico hombre 3.7 mg/dL → rango óptimo es <5 → 3.7 < 5 → "optimo" ✓
- Ácido Úrico hombre 5.8 mg/dL → fuera del óptimo (>5) pero dentro del normal (3.5-7.2) → "mejorable"
- TGO 10 U/L → rango óptimo es <18 → 10 < 18 → "optimo" ✓
- Para rangos con límite inferior (como glucosa 60-85): valores bajos dentro del rango son ÓPTIMOS. No los penalices por estar en el extremo inferior.
- NUNCA clasifiques como "mejorable" un valor que está claramente dentro del rango óptimo.

SCORE TOTAL: siempre sobre 30 biomarcadores. El campo score_biomarkers["total"] debe ser siempre 30. El texto en portada y sección 9 debe decir "X de 30 biomarcadores en rango óptimo".

Estructura del JSON a devolver:
{
  "nombre": "",
  "edad": 0,
  "sexo": "",
  "peso_kg": 0,
  "grasa_pct": 0,
  "masa_muscular_kg": 0,
  "nivel_entrenamiento": "",
  "sesiones_gym_semana": 0,
  "otras_actividades": "",
  "lesiones": "",
  "sintomas": "",
  "medicamentos": "",
  "suplementos": "",
  "alergias": "",
  "alimentos_excluidos": "",
  "nivel_estres": "",
  "objetivo_cliente": "",
  "objetivo_clinico": "",
  "alertas_agente": "",
  "cuestionario": {
    "temperatura": 0,
    "horarios_y_habitos": 0,
    "toxinas_ingeridas": 0,
    "sueno": 0,
    "movimiento": 0,
    "estres_salud_emocional": 0,
    "toxinas_ambientales": 0,
    "comida": 0,
    "luz": 0,
    "score_global": 0,
    "categorias_criticas": [],
    "categorias_fuertes": []
  },
  "biomarkers": {
    "tgp": {"valor": 0, "unidad": "U/L", "estado": ""},
    "tgo": {"valor": 0, "unidad": "U/L", "estado": ""},
    "glucosa": {"valor": 0, "unidad": "mg/dL", "estado": ""},
    "insulina": {"valor": 0, "unidad": "mUI/mL", "estado": ""},
    "homa_ir": {"valor": 0, "unidad": "", "estado": ""},
    "hdl": {"valor": 0, "unidad": "mg/dL", "estado": ""},
    "ldl": {"valor": 0, "unidad": "mg/dL", "estado": ""},
    "trigliceridos": {"valor": 0, "unidad": "mg/dL", "estado": ""},
    "tg_hdl_ratio": {"valor": 0, "unidad": "", "estado": ""},
    "vsg": {"valor": 0, "unidad": "mm/h", "estado": ""},
    "pcr_us": {"valor": 0, "unidad": "mg/dL", "estado": ""},
    "creatinina": {"valor": 0, "unidad": "mg/dL", "estado": ""},
    "urea": {"valor": 0, "unidad": "mg/dL", "estado": ""},
    "acido_urico": {"valor": 0, "unidad": "mg/dL", "estado": ""},
    "hematíes": {"valor": 0, "unidad": "M/mm3", "estado": ""},
    "hemoglobina": {"valor": 0, "unidad": "g/dL", "estado": ""},
    "hematocrito": {"valor": 0, "unidad": "%", "estado": ""},
    "vcm": {"valor": 0, "unidad": "fL", "estado": ""},
    "hcm": {"valor": 0, "unidad": "pg", "estado": ""},
    "chcm": {"valor": 0, "unidad": "g/dL", "estado": ""},
    "rdw": {"valor": 0, "unidad": "%", "estado": ""},
    "plaquetas": {"valor": 0, "unidad": "/mm3", "estado": ""},
    "leucocitos": {"valor": 0, "unidad": "/mm3", "estado": ""},
    "segmentados": {"valor": 0, "unidad": "cel/mL", "estado": ""},
    "abastonados": {"valor": 0, "unidad": "cel/mL", "estado": ""},
    "linfocitos": {"valor": 0, "unidad": "cel/mL", "estado": ""},
    "monocitos": {"valor": 0, "unidad": "cel/mL", "estado": ""},
    "eosinofilos": {"valor": 0, "unidad": "cel/mL", "estado": ""},
    "basofilos": {"valor": 0, "unidad": "cel/mL", "estado": ""},
    "orina": {"valor": "", "unidad": "", "estado": ""}
  },
  "score_biomarkers": {"optimos": 0, "mejorables": 0, "atencion": 0, "total": 30},
  "biomarkers_mejorables": [],
  "biomarkers_atencion": []
}"""

    mensajes = [
        {
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {"type": "base64", "media_type": "application/pdf", "data": pdf_b64},
                },
                {
                    "type": "text",
                    "text": f"""Extrae y estructura toda la información del cliente.

=== EXCEL DEL CUESTIONARIO DE BUENA ENERGÍA ===
{excel_texto}

=== ARCHIVO DE CONTEXTO DEL CLIENTE ===
{contexto}

Devuelve ÚNICAMENTE el JSON completo, sin texto adicional.""",
                },
            ],
        }
    ]

    resultado = llamar_claude(system, mensajes, "Orquestador — extracción objeto cliente")
    # Limpiar markdown o texto previo que Claude pueda haber añadido
    resultado = resultado.strip()
    if resultado.startswith("```"):
        resultado = resultado.split("```")[1]
        if resultado.startswith("json"):
            resultado = resultado[4:]
        resultado = resultado.strip().rstrip("`")
    # Extraer el JSON aunque haya texto antes o después
    if "{" in resultado:
        resultado = resultado[resultado.index("{"):]
    if "}" in resultado:
        resultado = resultado[:resultado.rindex("}") + 1]

    return json.loads(resultado)


# ══════════════════════════════════════════════════════════════
# AGENTE 1 — INFORME METABÓLICO (PARTE 1 y PARTE 2)
# ══════════════════════════════════════════════════════════════

def agente_informe_parte1(pdf_b64: str, excel_texto: str, objeto: dict) -> str:
    skill = leer_archivo(os.path.join(SKILLS_DIR, "vitality-metabolic-report.md"))

    system = f"""Eres el Agente de Informe Metabólico de Vitality.

Genera la PRIMERA PARTE del Informe Metabólico Inicial: el HTML desde <!DOCTYPE html> hasta el cierre de la Sección 7 (Función Renal), siguiendo estrictamente el skill de Vitality.

SKILL COMPLETO:
{skill}

SECCIONES A GENERAR EN ESTA PARTE:
- Portada completa con score de biomarcadores, nombre del cliente y badge PLAN ELITE
- Sección 1: Bienvenida
- Sección 2: Diagnóstico y Situación Metabólica Actual
- Sección 3: Perfil Hepático
- Sección 4: Metabolismo de Glucosa e Insulina
- Sección 5: Perfil Lipídico
- Sección 6: Inflamación Sistémica
- Sección 7: Función Renal

REGLAS CRÍTICAS:
- Incluye el <!DOCTYPE html>, <html>, <head> completo con todo el CSS del skill.
- El nombre del cliente es: {objeto['nombre']}
- Usa los biomarkers y scores ya extraídos en el objeto cliente.
- NO incluyas </body> ni </html> al final — el documento queda abierto para continuar con la Parte 2.
- Devuelve ÚNICAMENTE el HTML, sin texto adicional."""

    mensajes = [
        {
            "role": "user",
            "content": [
                {
                    "type": "document",
                    "source": {"type": "base64", "media_type": "application/pdf", "data": pdf_b64},
                },
                {
                    "type": "text",
                    "text": f"""Genera la Parte 1 del Informe Metabólico (secciones 1-7) para este cliente.

=== OBJETO CLIENTE (datos ya extraídos) ===
{json.dumps(objeto, ensure_ascii=False, indent=2)}

=== EXCEL DEL CUESTIONARIO ===
{excel_texto}

Genera el HTML desde <!DOCTYPE html> hasta el cierre de la Sección 7. NO cierres </body> ni </html>.""",
                },
            ],
        }
    ]

    return llamar_claude(system, mensajes, "Agente 1a — Informe Metabólico Parte 1", max_tokens=32000)


def agente_informe_parte2(objeto: dict, excel_texto: str, proteina_objetivo: int = 90) -> str:
    skill = leer_archivo(os.path.join(SKILLS_DIR, "vitality-metabolic-report.md"))

    system = f"""Eres el Agente de Informe Metabólico de Vitality.

Genera la SEGUNDA PARTE del Informe Metabólico Inicial: únicamente los bloques HTML de las secciones 8 a 11, el footer, y el cierre del documento.

SKILL COMPLETO:
{skill}

SECCIONES A GENERAR EN ESTA PARTE:
- Sección 8: Hemograma (bloques temáticos + conclusión)
- Sección 9: Biomarcadores Actuales vs Óptimos (tabla completa de 30 marcadores + score gauge + bullets + conclusión con bullets "El Plan Elite potenciará:")
- Sección 10: Oportunidad de Buena Energía (barras del cuestionario con colores por score)
- Sección 11: Plan de Acción 12 Semanas (objetivos, tabla de fases, puntos transversales, objetivos nutricionales)
- Footer: "Vitality · Plan Elite · {objeto['nombre']} | vitality.pe"

REGLAS CRÍTICAS:
- NO incluyas <!DOCTYPE>, <html>, <head>, <body> ni ninguna etiqueta de estructura de documento.
- Genera ÚNICAMENTE los divs/secciones de contenido comenzando directamente con el primer div de la Sección 8.
- Termina el output con </body></html> para cerrar correctamente el documento.
- La tabla de biomarcadores debe tener las 30 filas completas con los valores reales del objeto cliente.
- El score del gauge debe coincidir exactamente con objeto['score_biomarkers']['optimos'] / objeto['score_biomarkers']['total'].
- Devuelve ÚNICAMENTE el HTML, sin texto adicional."""

    mensajes = [
        {
            "role": "user",
            "content": f"""Genera la Parte 2 del Informe Metabólico (secciones 8-11 + footer + cierre) para este cliente.

=== OBJETO CLIENTE (datos ya extraídos) ===
{json.dumps(objeto, ensure_ascii=False, indent=2)}

=== EXCEL DEL CUESTIONARIO ===
{excel_texto}

=== VALORES EXACTOS PARA LA SECCIÓN 11 (deben coincidir con el plan de nutrición y entrenamiento) ===
- Score biomarcadores: {objeto['score_biomarkers']['optimos']} de 30 en rango óptimo
- Objetivo proteína diaria: {proteina_objetivo}g/día (mínimo absoluto)
- Sesiones de entrenamiento: {objeto.get('sesiones_gym_semana', 3)} sesiones/semana
- Objetivo fibra: 35g/día (progresivo)
- Objetivo pasos: 8000-10000 pasos/día

Genera solo los divs de las secciones 8-11, el footer y cierra con </body></html>.""",
        }
    ]

    return llamar_claude(system, mensajes, "Agente 1b — Informe Metabólico Parte 2", max_tokens=32000)


def merge_informe_html(parte1: str, parte2: str) -> str:
    """Une las dos partes en un HTML válido con un solo <html>/<head>/<body>."""
    import re
    p1 = parte1.strip()
    # Eliminar cualquier </body></html> que Claude haya puesto al final de parte1
    p1 = re.sub(r'\s*</body>\s*</html>\s*$', '', p1, flags=re.IGNORECASE).rstrip()

    p2 = parte2.strip()
    # Si Claude envolvió parte2 con estructura de documento, extraer solo el body content
    body_match = re.search(r'<body[^>]*>', p2, flags=re.IGNORECASE)
    if body_match:
        p2 = p2[body_match.end():].strip()
    else:
        # Eliminar cualquier <!DOCTYPE>, <html> o <head>...</head> residual
        p2 = re.sub(r'<!DOCTYPE[^>]*>', '', p2, flags=re.IGNORECASE)
        p2 = re.sub(r'<html[^>]*>', '', p2, flags=re.IGNORECASE)
        p2 = re.sub(r'<head>.*?</head>', '', p2, flags=re.IGNORECASE | re.DOTALL)
        p2 = p2.strip()

    return p1 + "\n" + p2


# ══════════════════════════════════════════════════════════════
# AGENTE 2 — PLAN DE ENTRENAMIENTO
# ══════════════════════════════════════════════════════════════

def agente_entrenamiento(objeto: dict) -> str:
    skill = leer_archivo(os.path.join(SKILLS_DIR, "vitality-training-plan.md"))

    # Extraer solo los campos relevantes para el agente de entrenamiento
    contexto_entrenamiento = {
        "nombre": objeto["nombre"],
        "edad": objeto["edad"],
        "sexo": objeto["sexo"],
        "peso_kg": objeto["peso_kg"],
        "grasa_pct": objeto["grasa_pct"],
        "masa_muscular_kg": objeto.get("masa_muscular_kg", 0),
        "nivel_entrenamiento": objeto["nivel_entrenamiento"],
        "sesiones_gym_semana": objeto["sesiones_gym_semana"],
        "otras_actividades": objeto.get("otras_actividades", ""),
        "lesiones": objeto.get("lesiones", "Ninguna"),
        "objetivo_cliente": objeto["objetivo_cliente"],
        "objetivo_clinico": objeto["objetivo_clinico"],
        "alertas_agente": objeto.get("alertas_agente", ""),
        # Biomarkers relevantes para el plan de entrenamiento
        "glucosa": objeto["biomarkers"]["glucosa"],
        "homa_ir": objeto["biomarkers"]["homa_ir"],
        "hemoglobina": objeto["biomarkers"]["hemoglobina"],
        "cuestionario_movimiento": objeto["cuestionario"]["movimiento"],
        "cuestionario_sueno": objeto["cuestionario"]["sueno"],
    }

    system = f"""Eres el Agente de Plan de Entrenamiento de Vitality.

Genera el plan de entrenamiento de fuerza de 12 semanas siguiendo el skill de Vitality.

SKILL COMPLETO:
{skill}

DISEÑO HTML — usa el mismo sistema visual que el informe metabólico Vitality:
- Fuentes: Outfit (body) y Playfair Display (títulos de portada) desde Google Fonts
- Variables CSS: --navy #0a1628 | --navy-mid #112240 | --teal #0d9488 | --teal-light #14b8a6 | --teal-pale #ccfbf1 | --green #10b981 | --amber #f59e0b | --red #ef4444
- Portada: fondo linear-gradient navy, nombre del cliente en Playfair Display 36pt, badge "PLAN ELITE", datos (edad · nivel · objetivo)
- Headers de bloque: fondo --navy, número de bloque en círculo con borde teal, título en uppercase blanco con palabra clave en --teal-light
- Tablas de ejercicios: header fondo --navy texto blanco, filas alternas blanco/gray-50, border-radius 8px
- Badge RIR: verde para RIR 3-4 (adaptación), ámbar para RIR 1-2 (desarrollo), rojo para RIR 0-1 (intensificación)
- Cards de día: borde izquierdo 3px --teal, padding 20px, border-radius 8px, fondo blanco con sombra suave
- Footer: "Vitality · Plan Elite · vitality.pe"
- Responsive: max-width 900px, margin 0 auto, overflow-x auto en tablas, @media (max-width: 600px) columna única
- @media print: font-size 9.5pt, @page margin 0, size A4, page-break-before: always en cada bloque

IMPORTANTE:
- Genera el HTML completo y autosuficiente, listo para abrir en Chrome e imprimir como PDF.
- Personaliza ejercicios según nivel, lesiones y objetivos del cliente.
- Respeta exactamente las sesiones_gym_semana indicadas en los datos del cliente.
- Devuelve ÚNICAMENTE el HTML, sin texto adicional."""

    mensajes = [
        {
            "role": "user",
            "content": f"""Genera el Plan de Entrenamiento de Fuerza de 12 semanas para este cliente.

=== DATOS DEL CLIENTE ===
{json.dumps(contexto_entrenamiento, ensure_ascii=False, indent=2)}

Genera el HTML completo del plan de entrenamiento.""",
        }
    ]

    return llamar_claude(system, mensajes, "Agente 2 — Plan de Entrenamiento", max_tokens=32000)


# ══════════════════════════════════════════════════════════════
# AGENTE 3 — PLAN DE NUTRICIÓN (PARTE 1 y PARTE 2)
# ══════════════════════════════════════════════════════════════

def _construir_contexto_nutricion(objeto: dict, hallazgos_informe: str, proteina_objetivo: int, factor_proteina: float) -> tuple:
    """Construye el contexto y system prompt compartido por ambas partes del plan de nutrición."""
    skill = leer_archivo(os.path.join(SKILLS_DIR, "vitality-macro-calculator.md"))
    peso = objeto["peso_kg"]
    grasa = objeto.get("grasa_pct", 20)
    fibra_objetivo = 35

    contexto_nutricion = {
        "nombre": objeto["nombre"],
        "edad": objeto["edad"],
        "sexo": objeto["sexo"],
        "peso_kg": peso,
        "grasa_pct": grasa,
        "objetivo_cliente": objeto["objetivo_cliente"],
        "objetivo_clinico": objeto["objetivo_clinico"],
        "alergias": objeto.get("alergias", "Ninguna"),
        "alimentos_excluidos": objeto.get("alimentos_excluidos", "Ninguno"),
        "medicamentos": objeto.get("medicamentos", "Ninguno"),
        "suplementos_actuales": objeto.get("suplementos", "Ninguno"),
        "nivel_estres": objeto.get("nivel_estres", ""),
        "alertas_agente": objeto.get("alertas_agente", ""),
        "proteina_objetivo_g": proteina_objetivo,
        "fibra_objetivo_g": fibra_objetivo,
        "glucosa": objeto["biomarkers"]["glucosa"],
        "insulina": objeto["biomarkers"]["insulina"],
        "homa_ir": objeto["biomarkers"]["homa_ir"],
        "trigliceridos": objeto["biomarkers"]["trigliceridos"],
        "hdl": objeto["biomarkers"]["hdl"],
        "tg_hdl": objeto["biomarkers"]["tg_hdl_ratio"],
        "rdw": objeto["biomarkers"]["rdw"],
        "urea": objeto["biomarkers"]["urea"],
        "score_comida": objeto["cuestionario"]["comida"],
        "score_sueno": objeto["cuestionario"]["sueno"],
        "categorias_criticas": objeto["cuestionario"]["categorias_criticas"],
        "biomarkers_mejorables": objeto.get("biomarkers_mejorables", []),
    }

    system_base = f"""Eres el Agente de Nutrición de Vitality.

CONTEXTO DE MACROS (del skill Vitality):
{skill}

FILOSOFÍA NUTRICIONAL VITALITY:
- Sin azúcares añadidos
- Sin aceites de semilla (canola, soja, girasol, maíz)
- Sin granos inflamatorios (trigo convencional, maíz procesado)
- Priorizar proteína de calidad, grasas saludables, vegetales y frutas de bajo índice glucémico
- El plan se introduce de forma progresiva: semana 1-2 establecer las 3 reglas de oro, semana 3 añadir primer hábito positivo, semana 4 en adelante consolidar
- Recetas preferiblemente de la tradición peruana adaptada

PROTEÍNA OBJETIVO: {proteina_objetivo}g/día ({factor_proteina} g/kg · rango Vitality 1.6–2.2 g/kg). Úsalo exactamente. Nunca por debajo de 90g.

Para cada fase incluye:
- Objetivo nutricional de la fase
- Macro objetivo (proteína/fibra/kcal estimadas)
- Mínimo 3 opciones de desayuno, 3 de almuerzo, 3 de cena y 2 de snack, cada una con sus macros (proteína/carbs/grasas/kcal)
- Tabla de semana tipo (lunes a domingo) mostrando cómo rotar las opciones de cada comida
- Lista de alimentos prioritarios para la fase
- Alimentos a evitar o limitar

DISEÑO HTML — mismo sistema visual que el informe metabólico Vitality:
- Fuentes: Outfit (body) y Playfair Display (títulos de portada) desde Google Fonts
- Paleta: --navy #0a1628 | --navy-mid #112240 | --teal #0d9488 | --teal-light #14b8a6 | --teal-pale #ccfbf1 | --green #10b981 | --amber #f59e0b
- Portada: fondo navy gradient, nombre en Playfair Display, badge "PLAN ELITE"
- Headers de fase: fondo navy, número en círculo teal, título uppercase con palabra clave en teal-light
- Tarjetas de fase: borde izquierdo teal, padding generoso, border-radius 10px
- Tablas de macros: header navy, filas alternas
- Footer: "Vitality · Plan Elite · vitality.pe"
- Responsive: max-width 900px, overflow-x auto en tablas, @media (max-width: 600px)
- @media print: font-size 9.5pt, @page margin 0, size A4

RESTRICCIONES (no negociables):
- Avena: PROHIBIDA en todas las fases.
- Quinoa: permitida solo post-entreno, máximo 80–100g cocida una vez al día.
- PROHIBIDOS: aguaymanto, maca, moringa, kiwicha, cañihua y cualquier superfood peruano.
- El ejemplo de día muestra UNA opción por tiempo de comida.
- Proteína total del día tipo: entre 90 y 110g.

IMPORTANTE: Personaliza según alergias, exclusiones y biomarkers. Si RDW elevado → priorizar B12/folato/hierro. Si TGO/TGP elevados → sin aceites refinados. Si glucosa baja → carbohidratos de calidad post-entreno."""

    return contexto_nutricion, system_base, json.dumps(contexto_nutricion, ensure_ascii=False, indent=2), hallazgos_informe


def agente_nutricion_parte1(objeto: dict, hallazgos_informe: str, proteina_objetivo: int, factor_proteina: float) -> str:
    contexto_nutricion, system_base, ctx_json, hallazgos = _construir_contexto_nutricion(
        objeto, hallazgos_informe, proteina_objetivo, factor_proteina
    )

    system = system_base + """

INSTRUCCIÓN PARA ESTA PARTE:
Genera la PRIMERA PARTE del Plan de Alimentación: <!DOCTYPE html> completo con <head> y todo el CSS, la portada, y las Fases 1 y 2.
NO incluyas </body> ni </html> al final — el documento queda abierto para continuar con la Parte 2.
Devuelve ÚNICAMENTE el HTML, sin texto adicional."""

    mensajes = [
        {
            "role": "user",
            "content": f"""Genera la Parte 1 del Plan de Nutrición (portada + Fase 1 + Fase 2) para este cliente.

=== DATOS DEL CLIENTE ===
{ctx_json}

=== HALLAZGOS CLAVE DEL INFORME METABÓLICO ===
{hallazgos}

Genera el HTML desde <!DOCTYPE html> hasta el cierre de la Fase 2. NO cierres </body> ni </html>.""",
        }
    ]

    return llamar_claude(system, mensajes, "Agente 3a — Plan de Nutrición Parte 1", max_tokens=32000)


def agente_nutricion_parte2(objeto: dict, hallazgos_informe: str, proteina_objetivo: int, factor_proteina: float) -> str:
    contexto_nutricion, system_base, ctx_json, hallazgos = _construir_contexto_nutricion(
        objeto, hallazgos_informe, proteina_objetivo, factor_proteina
    )

    system = system_base + """

INSTRUCCIÓN PARA ESTA PARTE:
Genera la SEGUNDA PARTE del Plan de Alimentación: Fases 3 y 4, más el footer y el cierre del documento.
NO incluyas <!DOCTYPE>, <html>, <head>, <body> ni ninguna etiqueta de estructura.
Comienza directamente con el div/sección de la Fase 3.
Termina con el footer y cierra con </body></html>.
Devuelve ÚNICAMENTE el HTML, sin texto adicional."""

    mensajes = [
        {
            "role": "user",
            "content": f"""Genera la Parte 2 del Plan de Nutrición (Fase 3 + Fase 4 + footer + cierre) para este cliente.

=== DATOS DEL CLIENTE ===
{ctx_json}

=== HALLAZGOS CLAVE DEL INFORME METABÓLICO ===
{hallazgos}

Genera solo los divs de Fase 3 y Fase 4, el footer, y cierra con </body></html>.""",
        }
    ]

    return llamar_claude(system, mensajes, "Agente 3b — Plan de Nutrición Parte 2", max_tokens=32000)


# ══════════════════════════════════════════════════════════════
# AGENTE 4 — EMAIL DE BIENVENIDA
# ══════════════════════════════════════════════════════════════

def agente_email(objeto: dict) -> str:
    nombre = objeto["nombre"].split()[0]  # Solo el primer nombre
    categorias_criticas = objeto["cuestionario"].get("categorias_criticas", [])
    mejorables = objeto.get("biomarkers_mejorables", [])

    hallazgos_resumen = f"""
- Score de biomarkers: {objeto['score_biomarkers']['optimos']}/{objeto['score_biomarkers']['total']} en rango óptimo
- Áreas de hábitos con mayor oportunidad: {', '.join(categorias_criticas) if categorias_criticas else 'ninguna crítica'}
- Biomarkers a trabajar: {', '.join(mejorables) if mejorables else 'perfil sólido'}
- Objetivo principal: {objeto['objetivo_cliente']}
"""

    system = """Eres el Agente de Comunicación de Vitality.

Tu tarea es redactar el email de bienvenida al Plan Elite. 

TONO Y ESTILO:
- Premium, cálido, científico pero humano
- Sin jerga médica innecesaria
- Genera confianza y entusiasmo sin sonar comercial
- Refleja que Vitality ve al cliente como individuo, no como paciente genérico
- Máximo 350 palabras en el cuerpo del email

ESTRUCTURA:
1. Saludo personalizado (1 línea)
2. Párrafo de bienvenida — qué significa estar en el Plan Elite (2-3 oraciones)
3. Resumen de hallazgos en positivo — qué está funcionando bien y qué vamos a trabajar (3-4 oraciones, sin términos clínicos crudos)
4. Próximos pasos — qué recibirán y cuándo (3 bullets concretos)
5. Recursos adjuntos — mencionar los 4 documentos (1 oración por cada uno)
6. Cierre motivador (2 oraciones)
7. Firma: Sebastián Ferradas | Vitality | vitality.pe

RECURSOS A MENCIONAR (siempre los 4):
- Guía Metabólica Vitality — el marco de referencia del programa
- Guía de Alimentos Vitality — qué comer, qué evitar y por qué
- Listado de Proveedores — dónde conseguir los mejores insumos en Lima
- Diario de Comidas Vitality — para registrar y hacer seguimiento diario

Devuelve ÚNICAMENTE el email en texto plano, listo para copiar a Gmail."""

    mensajes = [
        {
            "role": "user",
            "content": f"""Redacta el email de bienvenida al Plan Elite para {nombre}.

=== HALLAZGOS CLAVE ===
{hallazgos_resumen}

=== OBJETIVO DEL CLIENTE ===
{objeto['objetivo_cliente']}

=== OBJETIVO CLÍNICO VITALITY ===
{objeto['objetivo_clinico']}

Redacta el email completo.""",
        }
    ]

    return llamar_claude(system, mensajes, "Agente 4 — Email de Bienvenida")


# ══════════════════════════════════════════════════════════════
# FUNCIÓN PRINCIPAL
# ══════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Vitality — Agente de Onboarding Plan Elite")
    parser.add_argument("--cliente", required=True, help="Nombre de la carpeta del cliente en clientes/")
    args = parser.parse_args()

    carpeta_cliente = os.path.join(CLIENTES, args.cliente)
    carpeta_input   = os.path.join(carpeta_cliente, "input")
    carpeta_output  = os.path.join(carpeta_cliente, "output")

    # ── Verificar que la carpeta existe ──
    if not os.path.exists(carpeta_cliente):
        print(f"\n✗ Error: No existe la carpeta del cliente: {carpeta_cliente}")
        print(f"  Crea la carpeta y coloca los archivos en {carpeta_input}/")
        sys.exit(1)

    # ── Verificar archivos de input ──
    ruta_pdf     = os.path.join(carpeta_input, "labs.pdf")
    ruta_excel   = os.path.join(carpeta_input, "cuestionario.xlsx")
    ruta_contexto = os.path.join(carpeta_input, "contexto.txt")

    faltantes = []
    if not os.path.exists(ruta_pdf):      faltantes.append("labs.pdf")
    if not os.path.exists(ruta_excel):    faltantes.append("cuestionario.xlsx")
    if not os.path.exists(ruta_contexto): faltantes.append("contexto.txt")

    if faltantes:
        print(f"\n✗ Error: Faltan archivos en {carpeta_input}/:")
        for f in faltantes:
            print(f"    - {f}")
        sys.exit(1)

    # ── Leer inputs ──
    print(f"\n{'='*60}")
    print(f"  VITALITY — AGENTE DE ONBOARDING PLAN ELITE")
    print(f"  Cliente: {args.cliente}")
    print(f"{'='*60}")

    print("\n[1/7] Leyendo archivos de input...")
    pdf_b64      = leer_pdf_como_base64(ruta_pdf)
    excel_texto  = leer_excel_texto(ruta_excel)
    contexto     = leer_archivo(ruta_contexto)

    # ── Validar campos obligatorios ──
    print("[2/7] Validando campos obligatorios del contexto...")
    vacios = validar_campos_obligatorios(contexto)
    if vacios:
        print("\n  ⚠ Los siguientes campos obligatorios están vacíos:")
        for v in vacios:
            print(f"    - {v}")
        respuesta = input("\n  ¿Continuar de todas formas? (s/N): ")
        if respuesta.lower() != "s":
            print("  Completa los campos y vuelve a correr el agente.")
            sys.exit(0)

    # ── Orquestador: construir objeto cliente ──
    print("\n[3/7] Orquestador — extrayendo y estructurando datos del cliente...")
    try:
        objeto = orquestador_extraer_objeto(pdf_b64, excel_texto, contexto)
        nombre_cliente = objeto.get("nombre", args.cliente)
        nombre_archivo = nombre_cliente.lower().replace(" ", "_")
        print(f"  ✓ Objeto cliente construido — {nombre_cliente}")
        print(f"  ✓ Score biomarkers: {objeto['score_biomarkers']['optimos']}/{objeto['score_biomarkers']['total']} óptimos")
    except Exception as e:
        print(f"  ✗ Error construyendo objeto cliente: {e}")
        sys.exit(1)

    # Guardar objeto cliente para debugging
    guardar(
        os.path.join(carpeta_output, f"objeto_cliente_{nombre_archivo}.json"),
        json.dumps(objeto, ensure_ascii=False, indent=2)
    )

    # Proteína objetivo — calculado una sola vez para coherencia entre informe, nutrición y entrenamiento
    peso = objeto.get("peso_kg", 0)
    nivel = objeto.get("nivel_entrenamiento", "").lower()
    if "alta" in nivel or "avanzado" in nivel:
        factor_proteina = 2.0
    elif "intermedio" in nivel or "intermedia" in nivel:
        factor_proteina = 1.8
    else:  # sedentario, movilidad baja, principiante, o desconocido
        factor_proteina = 1.6
    if peso and peso > 0:
        proteina_objetivo = max(90, round(peso * factor_proteina / 10) * 10)
    else:
        proteina_objetivo = 90

    # ── Agente 1: Informe Metabólico (Parte 1 + Parte 2) ──
    hallazgos_informe = "No disponible"  # inicializado aquí para evitar NameError si el informe falla
    print("\n[4/7] Agente 1 — Generando Informe Metabólico...")
    try:
        print("  → Parte 1: secciones 1–7...")
        html_parte1 = agente_informe_parte1(pdf_b64, excel_texto, objeto)
        print("  → Parte 2: secciones 8–11...")
        html_parte2 = agente_informe_parte2(objeto, excel_texto, proteina_objetivo)
        html_informe = merge_informe_html(html_parte1, html_parte2)
        guardar(
            os.path.join(carpeta_output, f"informe_metabolico_{nombre_archivo}.html"),
            html_informe
        )
        hallazgos_informe = f"""
Biomarkers mejorables: {', '.join(objeto.get('biomarkers_mejorables', []))}
Score cuestionario global: {objeto['cuestionario'].get('score_global', 0)}%
Categorías críticas hábitos: {', '.join(objeto['cuestionario'].get('categorias_criticas', []))}
Objetivo clínico: {objeto['objetivo_clinico']}
Proteína objetivo: {proteina_objetivo}g/día
"""
    except Exception as e:
        print(f"  ✗ Error en agente de informe: {e}")

    # ── Agente 2: Plan de Entrenamiento ──
    print("\n[5/7] Agente 2 — Generando Plan de Entrenamiento...")
    try:
        html_entrenamiento = agente_entrenamiento(objeto)
        guardar(
            os.path.join(carpeta_output, f"plan_entrenamiento_{nombre_archivo}.html"),
            html_entrenamiento
        )
    except Exception as e:
        print(f"  ✗ Error en agente de entrenamiento: {e}")

    # ── Agente 3: Plan de Nutrición (Parte 1 + Parte 2) ──
    print("\n[6/7] Agente 3 — Generando Plan de Nutrición...")
    try:
        print("  → Parte 1: portada + Fases 1 y 2...")
        html_nut_p1 = agente_nutricion_parte1(objeto, hallazgos_informe, proteina_objetivo, factor_proteina)
        print("  → Parte 2: Fases 3 y 4...")
        html_nut_p2 = agente_nutricion_parte2(objeto, hallazgos_informe, proteina_objetivo, factor_proteina)
        html_nutricion = merge_informe_html(html_nut_p1, html_nut_p2)
        guardar(
            os.path.join(carpeta_output, f"plan_nutricion_{nombre_archivo}.html"),
            html_nutricion

        )
    except Exception as e:
        print(f"  ✗ Error en agente de nutrición: {e}")

    # ── Agente 4: Email de Bienvenida ──
    print("\n[7/7] Agente 4 — Generando Email de Bienvenida...")
    try:
        email = agente_email(objeto)
        guardar(
            os.path.join(carpeta_output, f"email_bienvenida_{nombre_archivo}.txt"),
            email
        )
    except Exception as e:
        print(f"  ✗ Error en agente de email: {e}")

    # ── Resumen final ──
    print(f"\n{'='*60}")
    print(f"  ✓ ONBOARDING COMPLETADO — {nombre_cliente}")
    print(f"{'='*60}")
    print(f"\n  Archivos generados en: {carpeta_output}/")
    print(f"    • informe_metabolico_{nombre_archivo}.html")
    print(f"    • plan_entrenamiento_{nombre_archivo}.html")
    print(f"    • plan_nutricion_{nombre_archivo}.html")
    print(f"    • email_bienvenida_{nombre_archivo}.txt")
    print(f"\n  Próximo paso: abre el informe en Chrome e imprime como PDF.")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()
