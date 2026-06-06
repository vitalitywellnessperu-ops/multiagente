---
name: vitality-metabolic-report
description: Genera el Informe Metabólico Inicial completo de Vitality para un cliente del Plan Elite o Plan Core. Activa este skill cuando el usuario suba un PDF de laboratorio (AriMed u otro laboratorio peruano) junto con los datos del cliente y los scores del Cuestionario de Buena Energía. Produce el contenido completo de las 11 secciones del informe listo para ser convertido en HTML premium.
compatibility: claude.ai — requiere PDF de labs + datos del cliente + scores del cuestionario
author: Vitality — Sebastian Ferradas
---

# Skill: Informe Metabólico Inicial de Vitality

## Qué hace este skill

Cuando el usuario activa este skill, Claude genera el contenido completo del Informe Metabólico Inicial de Vitality: 11 secciones redactadas con tono preciso, humano y con autoridad clínica. El output está listo para ser pegado en el workflow de construcción HTML del informe.

---

## PASO 1 — EXTRACCIÓN DE DATOS DEL PDF

El PDF de laboratorio es texto extraíble (formato AriMed Group u otros laboratorios peruanos similares). Lee el PDF directamente y extrae todos los valores. No pidas que te los dicten.

### Protocolo de extracción

1. Identifica nombre, sexo, edad y fecha del examen en el encabezado del PDF
2. Extrae cada biomarcador con su valor numérico y unidad
3. Si un biomarcador del panel Vitality no aparece en el PDF, márcalo como "No disponible" y exclúyelo del scoring
4. Ignora los rangos referenciales del laboratorio — usa exclusivamente los rangos óptimos Vitality definidos abajo
5. El PDF puede tener 2–3 páginas — lee todas antes de proceder

### Biomarcadores que debes buscar y extraer

**Perfil Hepático:** TGO (Transaminasa TGO), TGP (Transaminasa TGP), Triglicéridos

**Glucosa e Insulina:** Glucosa, Insulina Basal, calcula HOMA-IR = (Glucosa × Insulina) / 405

**Perfil Lipídico:** Colesterol HDL, Colesterol LDL, Triglicéridos, calcula ratio TG/HDL

**Inflamación:** VSG, Proteína C Reactiva (PCR-US o PCR)

**Función Renal:** Creatinina Sérica, Urea, Ácido Úrico

**Hemograma:** Hematíes, Hemoglobina, Hematocrito, VCM, HCM, CHCM, RDW, Plaquetas, Leucocitos, Segmentados (absolutos), Abastonados (absolutos), Linfocitos (absolutos), Monocitos (absolutos), Eosinófilos (absolutos), Basófilos (absolutos)

**Examen de Orina (ECO):** Si el PDF incluye Examen Completo de Orina, extrae todos los valores: Color, Aspecto, pH, Densidad, Proteínas, Glucosa, Cetonas, Bilirrubina, Urobilinógeno, Hemoglobina, Nitritos, Leucocitos en orina. También extrae el examen microscópico: células epiteliales, leucocitos/campo, hematíes/campo, gérmenes, cilindros, levaduras.

INTERPRETACIÓN DE ORINA para tabla de biomarcadores y Sección 7:
- Hallazgos "escasos" de cualquier tipo (gérmenes escasos, cristales escasos, células escasas, etc.): se ignoran como hallazgo negativo → VERDE
- Cristales presentes (no escasos): → NARANJA, mencionar tipo (ej. oxalato de calcio, uratos)
- Nitritos POSITIVO: → NARANJA, mencionar y recomendar seguimiento médico
- Leucocitos elevados en microscopía: → NARANJA, mencionar posible proceso inflamatorio
- Proteínas POSITIVO: evaluar en contexto renal; si creatinina normal, puede ser transitorio → NARANJA
- Glucosa POSITIVO en orina: correlacionar con glucosa en sangre → NARANJA
- Cetonas POSITIVO: puede ser normal en ayuno o dieta baja en carbohidratos → VERDE si no hay otro hallazgo
- Aspecto TURBIO sin otros hallazgos significativos: → VERDE si gérmenes son escasos
- Todo negativo o solo hallazgos escasos: → VERDE: "Limpia, sin hallazgos relevantes"
- ECO no incluido en el PDF: → VERDE: "No realizado"

La orina siempre entra al conteo del score. VERDE suma, NARANJA no suma.

El resumen de orina va integrado al final de la SECCIÓN 7 (Función Renal), no como sección aparte. Máximo 2 oraciones.

---

## PASO 2 — RANGOS ÓPTIMOS VITALITY

Usa SOLO estos rangos para clasificar cada biomarcador. Verde = óptimo. Naranja = normal pero no óptimo. Rojo = fuera de rango normal.

### Perfil Hepático
| Biomarcador | Rango Normal | Rango Óptimo |
|---|---|---|
| TGP | <45 U/L | <18 U/L |
| TGO | <35 U/L | <18 U/L |
| Triglicéridos | <150 mg/dl | <80 mg/dl |

### Metabolismo de Glucosa e Insulina
| Biomarcador | Rango Normal | Rango Óptimo |
|---|---|---|
| Glucosa | 70–110 mg/dl | 60–85 mg/dl |
| Insulina | 2.7–24.8 mUI/mL | 2–5 mUI/mL |
| HOMA-IR | <2 | <2 |

### Perfil Lipídico
| Biomarcador | Rango Normal | Rango Óptimo |
|---|---|---|
| HDL (hombre) | >40 mg/dl | 50–90 mg/dl |
| HDL (mujer) | >50 mg/dl | 60–90 mg/dl |
| LDL | <130 mg/dl | <100 mg/dl |
| Triglicéridos | <150 mg/dl | <80 mg/dl |
| Ratio TG/HDL | 0.5–2 | <1 |

### Inflamación Sistémica
| Biomarcador | Rango Normal | Rango Óptimo |
|---|---|---|
| VSG (hombre) | 0–20 mm/h | <8 mm/h |
| VSG (mujer) | 0–20 mm/h | <8 mm/h |
| PCR-US | <0.5 mg/dL | <0.3 mg/dL |

**Nota PCR:** AriMed reporta PCR en mg/L. Convierte: <2.5 mg/L = <0.25 mg/dL. Si el reporte dice "< 2.50 mg/L", clasifica como óptimo.

### Función Renal
| Biomarcador | Rango Normal | Rango Óptimo |
|---|---|---|
| Creatinina (hombre) | 0.7–1.3 mg/dL | 0.7–1.3 mg/dL |
| Creatinina (mujer) | 0.6–1.1 mg/dL | 0.6–1.1 mg/dL |
| Urea | 15–44 mg/dL | 10–20 mg/dL |
| Ácido Úrico (hombre) | 3.5–7.2 mg/dL | <5 mg/dL |
| Ácido Úrico (mujer) | 2.6–6.0 mg/dL | <4 mg/dL |
| Orina (ECO) | Cualitativo | Sin rangos numéricos |

**Nota Orina en tabla:** La orina siempre entra al conteo de biomarcadores. Clasifica así:
- Sin hallazgos, o hallazgos reportados como "escasos" (gérmenes escasos, células escasas, cristales escasos, etc.) → VERDE: "Limpia" o "Sin hallazgos relevantes"
- Hallazgos presentes y no triviales (cristales, leucocitos elevados, nitritos positivo, proteínas, glucosa en orina, aspecto turbio con causa identificable) → NARANJA: describir el hallazgo brevemente en el campo Resultado, ej. "Cristales de oxalato de calcio"
- No se usa ROJO para orina — el máximo es NARANJA con la observación
- Si el PDF no incluye ECO → VERDE: "No realizado" (entra al conteo como óptimo)

### Hemograma
| Biomarcador | Rango Normal H/M | Rango Óptimo H/M |
|---|---|---|
| Hematíes (H) | 3.5–5.5 M/mm3 | 4.6–5.5 M/mm3 |
| Hematíes (M) | 3.5–5.5 M/mm3 | 4.6–5.5 M/mm3 |
| Hemoglobina (H) | 13–17.5 g/dL | 14–16.5 g/dL |
| Hemoglobina (M) | 11.7–15.5 g/dL | 12.5–15.5 g/dL |
| Hematocrito (H) | 40–52 % | 42–50 % |
| Hematocrito (M) | 35–47 % | 38–42 % |
| VCM | 80–100 fL | 84–95 fL |
| HCM | 26–34 pg | 27–33 pg |
| CHCM | 31.5–36 g/dL | 32–36 g/dL |
| RDW | 11.5–15 | 11–13 |
| Plaquetas | 150,000–450,000 /mm3 | 175,000–350,000 /mm3 |
| Leucocitos | 4,000–10,000 /mm3 | 4,000–8,000 /mm3 |
| Segmentados | 2,000–7,000 cél./mL | 3,000–6,000 cél./mL |
| Abastonados | 0–400 cél./mL | 0 |
| Linfocitos | 1,000–4,000 cél./mL | 1,000–3,000 cél./mL |
| Monocitos | 0–1,000 cél./mL | 200–950 cél./mL |
| Eosinófilos | 0–500 cél./mL | 30–300 cél./mL |
| Basófilos | 0–100 cél./mL | 0–200 cél./mL |

**Score de óptimos:** cuenta cuántos biomarcadores disponibles están dentro del rango óptimo. Ese número va en la portada y en la Sección 9. La orina siempre entra al conteo: VERDE suma al score (incluye hallazgos escasos y ECO no realizado), NARANJA no suma.

---

## PASO 3 — INPUTS REQUERIDOS DEL USUARIO

Antes de generar el informe, el usuario debe proporcionar:

```
DATOS DEL CLIENTE
Nombre completo: 
Edad: 
Sexo: Masculino / Femenino
Objetivo principal: 
Contexto relevante: (nivel de actividad, trabajo, estrés, historial, si entrena, etc.)

SCORES DEL CUESTIONARIO DE BUENA ENERGÍA
El usuario puede subir el archivo Excel directamente o pegar los scores como texto.

SI EL USUARIO SUBE EL EXCEL:
El archivo tiene esta estructura fija de hojas: Inicio, Resumen, Comida, Dormir, Horarios y Hábitos, Luz, Movimiento, Temperatura, Estrés y Salud Emocional, Toxinas Ingeridas, Toxinas Ambientales.

Ve directamente a la hoja "Resumen". Los scores están en las filas 10–18:
- Columna B: Nombre de la sección
- Columna C: Puntaje obtenido (número entero)
- Columna D: Puntaje máximo (número entero)
- Columna E: Porcentaje (decimal, ej: 0.6087 = 60.87%)
- Columna F: Estado (✅ Óptimo / ⚠ Área de mejora)

Las 9 categorías en orden son:
  Fila 10: Comida
  Fila 11: Dormir
  Fila 12: Horarios y Hábitos
  Fila 13: Luz
  Fila 14: Movimiento
  Fila 15: Temperatura
  Fila 16: Estrés (= Estrés y Salud Emocional)
  Fila 17: Toxinas Ingeridas
  Fila 18: Toxinas Ambientales

Convierte el decimal a porcentaje redondeado a 1 decimal (ej: 0.6087 → 60.9%).
El nombre de display en el informe es: Comida, Sueño, Horarios y Hábitos, Luz, Movimiento, Temperatura, Estrés y Salud Emocional, Toxinas Ingeridas, Toxinas Ambientales.
Nota: "Dormir" en el Excel se muestra como "Sueño" en el informe.

SI EL USUARIO PEGA TEXTO: acepta cualquier formato y extrae las 9 categorías con sus porcentajes.

PARÁMETROS DEL PLAN DE ACCIÓN (opcionales — si no se proveen, Claude los define según las reglas del Paso 6)
Objetivo proteína diaria: X gramos/día
Objetivo fibra diaria: X gramos/día
Pasos diarios objetivo: X pasos/día
Entrenamiento de fuerza: X sesiones/semana
Sesiones Superhuman Protocol: X sesiones/semana (default: 2–3)
Nota especial: (o escribir "ninguna")
```

Si el usuario no proporciona nombre, edad, sexo u objetivo principal, pídelos antes de generar. Los parámetros del plan de acción son opcionales — si faltan, se definen aplicando las reglas del Paso 6.

---

## PASO 4 — FILOSOFÍA DE INTERPRETACIÓN

Lee esto antes de escribir una sola línea. El cuerpo no se analiza por partes. Cada biomarcador es una señal dentro de una historia más grande. Nunca interpretes un marcador de forma aislada. Busca el patrón, conecta los sistemas, explica qué significa funcionalmente para esta persona.

**Los dos mantras centrales de Vitality:**
- "Proteger al Hígado"
- "Alimentar al Intestino"

Cuando el hígado funciona bien y el intestino está alterado → la inflamación es el eje.
Cuando el intestino funciona y el hígado está cargado → el foco es detoxificación y flujo metabólico.
Cuando ambos están comprometidos → prioriza por severidad.
Siempre comunica cuál es el eje central del cliente.

**Correlaciones clave que siempre debes buscar:**

- **Insulina elevada con glucosa normal:** No es problema alimentario aislado. Evalúa inflamación (VSG, PCR) — la inflamación sostenida interfiere con la señalización de insulina. Evalúa contexto: masa muscular, sueño, estrés, sedentarismo. Insulina alta con glucosa controlada suele ser compensación, no disfunción primaria.

- **Ratio TG/HDL:** Es el marcador más importante del perfil lipídico. >2 = disfunción metabólica real. 1–2 = proceso en desarrollo. <1 = objetivo. El LDL solo importa en contexto: si TG son bajos y HDL es alto, el LDL elevado no es el problema principal.

- **Ácido úrico elevado:** Antes de culpar a la dieta, evalúa inflamación sistémica. Si VSG o PCR están elevadas, el ácido úrico es consecuencia, no causa.

- **TGO elevada con TGP normal:** En personas que entrenan, la TGO puede elevarse por carga muscular. No es señal de daño hepático. Contextualiza con el perfil de actividad.

- **RDW elevado:** Indica estrés sistémico o variabilidad en glóbulos rojos. Puede reflejar déficit nutricional (hierro, B12, folato) o inflamación. No lo ignores.

- **Leucocitos en límite alto (7,000–8,000):** Con VSG/PCR elevadas → activación inmune sostenida. Con VSG/PCR normales → variación individual o respuesta adaptativa.

- **Urea elevada con creatinina normal:** Frecuente en personas con alta ingesta proteica o entrenamiento intenso. Sin implicancia patológica si el resto de función renal está conservada. Siempre menciónalo para que el cliente no se alarme.

- **Monocitos bajos (por debajo de 200 absolutos):** Puede indicar estrés inmunológico o carga inflamatoria sostenida. Correlaciona con VSG y PCR.

---

## PASO 5 — INSTRUCCIONES DE REDACCIÓN

Redacta el informe completo en el orden exacto que se indica. Para cada sección escribe **solo el texto final**. Sin comentarios, sin explicaciones, sin títulos de sección — esos ya están en la plantilla HTML.

**Separa cada sección con una línea de guiones exactamente así:**
```
---SECCION_1---
[texto]
---SECCION_2---
[texto]
```

**Tono:** Preciso, humano y con autoridad. Nunca genérico. Nunca motivacional vacío. Nunca clínico frío. Escribe como alguien que realmente entiende la fisiología de esta persona y le está explicando su propio cuerpo con claridad y respeto.

**VOZ DIRECTA — OBLIGATORIO:** Toda conclusión e interpretación se escribe en segunda persona, dirigida directamente al paciente. Nunca en tercera persona. Nunca "El perfil de [Nombre] muestra..." — siempre "Tu perfil muestra...", "Tu metabolismo indica...", "Tus niveles de...". El paciente debe sentir que le estás hablando a él, no que estás leyendo un reporte clínico sobre alguien más.

**Reglas de escritura:**
- Las conclusiones de cada sección son cortas, directas y con una tesis clara
- El "Diagnóstico y Situación Metabólica Actual" es el párrafo más importante — sintetiza el cuadro completo antes de entrar al detalle
- El análisis del hemograma se organiza en 3–4 bloques temáticos, no marcador por marcador
- La sección "Biomarcadores Actuales vs Óptimos" cierra con los dos mantras cuando aplica
- El lenguaje de la conclusión global menciona específicamente qué potenciará el Plan Elite para este cliente
- Adapta el género gramaticalmente (Bienvenido/Bienvenida, etc.)

---

## PASO 6 — ESTRUCTURA DEL INFORME (11 SECCIONES)

### SECCIÓN 1 — BIENVENIDA
Párrafo personalizado de bienvenida. Máximo 3–4 líneas. Menciona el nombre, el Plan Elite, el enfoque de 12 semanas y el objetivo declarado. Adapta el género gramaticalmente. Sin frases motivacionales genéricas.

### SECCIÓN 2 — DIAGNÓSTICO Y SITUACIÓN METABÓLICA ACTUAL
Este es el párrafo más importante del informe. Antes de cualquier tabla, da una lectura global del cuadro metabólico completo. 2–3 párrafos. Responde: ¿Qué está funcionando bien? ¿Cuál es el eje principal que hay que trabajar? ¿Cuál es la narrativa central del metabolismo de esta persona? Termina con: "A continuación, revisaremos cada sistema metabólico y su interpretación funcional."

### SECCIÓN 3 — CONCLUSIÓN: PERFIL HEPÁTICO
2–3 oraciones. Interpreta TGP, TGO y Triglicéridos de forma integrada. Conecta con el mantra "Proteger al Hígado". Si TGO está elevada en un atleta, explica el origen muscular. Si los triglicéridos están altos, conecta con el perfil lipídico general.

### SECCIÓN 4 — CONCLUSIÓN: METABOLISMO DE GLUCOSA E INSULINA
2–3 oraciones. Interpreta Glucosa, Insulina y HOMA-IR. Si hay insulina elevada con glucosa normal, explica por qué y qué lo está condicionando. Si hay resistencia a la insulina incipiente, nómbrala con claridad. Si está bien, di qué significa en términos de energía y composición corporal.

### SECCIÓN 5 — CONCLUSIÓN: PERFIL LIPÍDICO
2–3 oraciones. Interpreta como sistema, no marcador por marcador. Usa el ratio TG/HDL como eje central. Contextualiza el LDL. Nombra si hay flexibilidad metabólica en desarrollo o consolidada.

### SECCIÓN 6 — CONCLUSIÓN: INFLAMACIÓN SISTÉMICA
1–2 oraciones. Si VSG y/o PCR están elevadas, nombra la inflamación con claridad y conecta con el eje intestino–inmunidad. Si PCR está bien pero VSG elevada, distingue entre inflamación crónica relevante y carga adaptativa leve. Si todo está bien, valídalo en una línea.

### SECCIÓN 7 — CONCLUSIÓN: FUNCIÓN RENAL
2 oraciones. Si urea está elevada, contextualiza con proteína y entrenamiento para que el cliente no se alarme. Si ácido úrico está elevado, evalúa si es consecuencia de inflamación o dieta. Si todo está bien, valídalo brevemente.

### SECCIÓN 8 — HEMOGRAMA: BLOQUES TEMÁTICOS + CONCLUSIÓN
Organiza en 3–4 bloques con título en negrita. Bloques posibles: **Oxigenación y rendimiento físico** / **Sistema inmune** / **Inflamación o estrés sistémico** / **Recuperación**. Solo incluye los bloques que tienen algo relevante que decir. Cada bloque: 1–2 oraciones. Termina con una **Conclusión** de 1–2 oraciones que sintetice el cuadro completo.

Formato de output para esta sección:
```
**Oxigenación y rendimiento físico**
[1–2 oraciones]

**Sistema inmune**
[1–2 oraciones]

**Conclusión**
[1–2 oraciones]
```

### SECCIÓN 9 — BIOMARCADORES ACTUALES VS ÓPTIMOS

**Parte A — Bullets de interpretación:**
4–6 bullets con título en negrita y 1 oración de contexto. Sintetizan los hallazgos más importantes cruzando sistemas. No repitas lo de las secciones anteriores — sintetiza el patrón completo.

Formato:
```
• **[Título del hallazgo]:** [1 oración de contexto]
```

**Parte B — Score:**
Escribe: [X]/[TOTAL] ÓPTIMOS

**Parte C — Conclusión:**
2–3 párrafos. Síntesis más poderosa del informe. Menciona el estado general del metabolismo, identifica el eje central, usa los mantras si aplican. Termina con "El Plan Elite potenciará:" seguido de 3–5 bullets con objetivos específicos para este cliente.

Formato de los bullets finales:
```
→ **[Objetivo específico]** [frase de contexto]
```

### SECCIÓN 10 — OPORTUNIDAD DE BUENA ENERGÍA

Basándote en los scores del cuestionario:
1. Escribe 2 oraciones introductorias que describan el patrón de hábitos sin mencionar números
2. Lista las áreas de oportunidad (solo las que están bajo 70% o las más bajas)

Para cada área lista en el output el nombre y el porcentaje en este formato exacto para que el HTML lo procese:
```
ÁREA: [Nombre] | SCORE: [XX]%
```

### SECCIÓN 11 — PLAN DE ACCIÓN DE 12 SEMANAS

**Objetivos:**
Redacta el objetivo central de las 12 semanas para este cliente específico. Conéctalos con sus biomarcadores y cuestionario reales. Luego lista 4–5 bullets de objetivos específicos en formato:
```
→ **[Objetivo]** [frase de contexto]
```

**Fases del Plan** — incluye esta tabla fija exacta en el output (no la modifiques):
```
FASE_TABLE_FIXED
FASE 1 | Semana 1 | Definir Niveles Base | FC en reposo · HRV · Nivel de energía · Horas y calidad de sueño · Digestión
FASE 2 | Semana 2 | Alimentación | 3 reglas de oro: NO azúcares añadidos · NO aceites de semilla · NO granos inflamatorios
FASE 3 | Semana 3 | Alimentación + 1 hábito | Se mantiene alimentación + 1 hábito positivo (ver Guía Vitality)
FASE 4 | Semana 4–11 | Alimentación + 2 hábitos | Se mantiene alimentación + 2 hábitos positivos (ver Guía Vitality)
FASE 5 | Semana 12 | Cierre | Revisión de resultados, comparación de biomarcadores y proyección del siguiente ciclo
END_FASE_TABLE
```

**Puntos transversales** — personaliza con los parámetros del cliente:
```
→ **Entrenamiento de fuerza [X] veces por semana.** Fundamental para mantener y seguir desarrollando masa muscular — el tejido más importante del metabolismo.
→ **2–3 sesiones semanales de Superhuman Protocol.** Fundamental para potenciar la capacidad mitocondrial y su eficiencia energética.
```

**Reglas para definir entrenamiento de fuerza:**
- Si el usuario proporciona un número en contexto → úsalo
- Si no está en contexto → define entre 3 y 5 sesiones según la condición del paciente (actividad actual, objetivos, perfil bioquímico)
- Mínimo absoluto: 3 sesiones/semana de mínimo 30 min cada una
- Ideal: 5 días de entrenamiento + 2 de descanso
- Este número debe ser coherente con el plan de entrenamiento que se generará posteriormente — no es un dato aislado
- Superhuman Protocol: siempre 2–3 sesiones/semana, no negociable

**Objetivos nutricionales personalizados** — incluye en este formato exacto:
```
NUT_PROTEINA: [X] gramos/día
NUT_FIBRA: [X] gramos/día
NUT_PASOS: [X] pasos/día
```

**Reglas para definir objetivos nutricionales:**

*Proteína:*
- Si el usuario proporciona un número en contexto → úsalo
- Si hay peso corporal → calcula entre 1.6 y 2.2 g/kg de peso corporal objetivo, según nivel de actividad y composición deseada
- Si no hay peso → mínimo 90 g/día
- Este número debe ser coherente con el plan nutricional que se generará posteriormente

*Fibra:*
- Objetivo final ideal: 50 g/día
- Si no está en contexto, define un objetivo progresivo según el punto de partida del paciente
- Si el paciente consume muy poca fibra actualmente, no pongas 50 directamente — genera un objetivo intermedio realista (ej: 25–30 g como primera meta) para evitar problemas digestivos
- Rango de trabajo: 30–50 g/día

*Pasos:*
- Ideal: 10,000 pasos/día
- Para ejecutivos con tiempo limitado o contexto de baja actividad: puede bajarse a 8,000–9,000
- Si no está en contexto → define según el perfil del paciente

---

## PASO 7 — TABLA DE BIOMARCADORES PARA EL HTML

Después de las 11 secciones, genera el bloque de biomarcadores en este formato exacto de 5 columnas. Esta tabla se renderiza directamente en el HTML del informe con columnas: Biomarcador | Resultado | Rango Normal | Rango Óptimo | Estado.

**REGLA CRÍTICA DE CONTEO:** El score X/TOTAL debe ser el conteo exacto de filas marcadas como VERDE sobre el total de filas incluidas. Cuenta manualmente antes de escribir el score. El número entre paréntesis en el HTML debe coincidir exactamente con la X del score. No puede haber discrepancia entre el score de portada, el score de sección 9, y el conteo real de la tabla.

```
---BIOMARKERS_TABLE---
BIOMARCADOR | RESULTADO | RANGO_NORMAL | RANGO_OPTIMO | ESTADO
TGP | [valor] U/L | <45 U/L | <18 U/L | [VERDE/NARANJA/ROJO]
TGO | [valor] U/L | <35 U/L | <18 U/L | [VERDE/NARANJA/ROJO]
Glucosa | [valor] mg/dL | 70–110 mg/dL | 60–85 mg/dL | [VERDE/NARANJA/ROJO]
Insulina | [valor] mUI/mL | 2.7–24.8 mUI/mL | 2–5 mUI/mL | [VERDE/NARANJA/ROJO]
HOMA-IR | [calculado] | <2 | <2 | [VERDE/NARANJA/ROJO]
HDL | [valor] mg/dL | >50 mg/dL (M) / >40 (H) | 60–90 mg/dL (M) / 50–90 (H) | [VERDE/NARANJA/ROJO]
LDL | [valor] mg/dL | <130 mg/dL | <100 mg/dL | [VERDE/NARANJA/ROJO]
Triglicéridos | [valor] mg/dL | <150 mg/dL | <80 mg/dL | [VERDE/NARANJA/ROJO]
Ratio TG/HDL | [calculado] | <2 | <1 | [VERDE/NARANJA/ROJO]
VSG | [valor] mm/h | <20 mm/h (M y H) | <8 mm/h | [VERDE/NARANJA/ROJO]
PCR | [valor] mg/L | <5 mg/L | <3 mg/L | [VERDE/NARANJA/ROJO]
Creatinina | [valor] mg/dL | 0.6–1.1 (M) / 0.7–1.3 (H) | igual | [VERDE/NARANJA/ROJO]
Urea | [valor] mg/dL | 15–44 mg/dL | 10–20 mg/dL | [VERDE/NARANJA/ROJO]
Ácido Úrico | [valor] mg/dL | 2.6–6.0 (M) / 3.5–7.2 (H) | <4 (M) / <5 (H) | [VERDE/NARANJA/ROJO]
Orina (ECO) | [hallazgo] | Cualitativo | Sin rangos | [VERDE/NARANJA/ROJO o "No realizado"]
Hematíes | [valor] M/mm3 | 3.5–5.5 (M y H) | 4.6–5.5 (M y H) | [VERDE/NARANJA/ROJO]
Hemoglobina | [valor] g/dL | 11.7–15.5 (M) / 13–17.5 (H) | 12.5–15.5 (M) / 14–16.5 (H) | [VERDE/NARANJA/ROJO]
Hematocrito | [valor] % | 35–47 (M) / 40–52 (H) | 38–42 (M) / 42–50 (H) | [VERDE/NARANJA/ROJO]
VCM | [valor] fL | 80–100 fL | 84–95 fL | [VERDE/NARANJA/ROJO]
HCM | [valor] pg | 26–34 pg | 27–33 pg | [VERDE/NARANJA/ROJO]
CHCM | [valor] g/dL | 31.5–36 g/dL | 32–36 g/dL | [VERDE/NARANJA/ROJO]
RDW | [valor] % | 11.5–15 | 11–13 | [VERDE/NARANJA/ROJO]
Plaquetas | [valor] /mm3 | 150,000–450,000 | 175,000–350,000 | [VERDE/NARANJA/ROJO]
Leucocitos | [valor] /mm3 | 4,000–10,000 | 4,000–8,000 | [VERDE/NARANJA/ROJO]
Segmentados | [valor] cél/mL | 2,000–7,000 | 3,000–6,000 | [VERDE/NARANJA/ROJO]
Abastonados | [valor] cél/mL | 0–400 | 0 | [VERDE/NARANJA/ROJO]
Linfocitos | [valor] cél/mL | 1,000–4,000 | 1,000–3,000 | [VERDE/NARANJA/ROJO]
Monocitos | [valor] cél/mL | 0–1,000 | 200–950 | [VERDE/NARANJA/ROJO]
Eosinófilos | [valor] cél/mL | 0–500 | 30–300 | [VERDE/NARANJA/ROJO]
Basófilos | [valor] cél/mL | 0–100 | 0–200 | [VERDE/NARANJA/ROJO]
SCORE | [X_VERDE]/[TOTAL_FILAS] ÓPTIMOS
---END_BIOMARKERS---
```

**Nota Orina:** Si el PDF incluye ECO (Examen Completo de Orina), agrégalo como sección separada DESPUÉS del bloque principal. No entra al scoring de biomarcadores.
```
---ORINA_TABLE---
Color | [valor] | Amarillo esperado
Aspecto | [valor] | Claro esperado
pH | [valor] | 5.5–7.5
Proteínas | [valor] | Negativo
Glucosa | [valor] | Negativo
Nitritos | [valor] | Negativo
Leucocitos orina | [valor] | Negativo
---END_ORINA---
```

---

## NOTAS DE IMPLEMENTACIÓN

- El PDF de AriMed Group es texto extraíble. No requiere OCR.
- La PCR en AriMed se reporta como "< 2.50 mg/L" — esto equivale a < 0.25 mg/dL, que es óptimo (rango óptimo Vitality: <0.3 mg/dL = <3 mg/L).
- El HOMA-IR no viene en el PDF — debes calcularlo: (Glucosa en mg/dL × Insulina en mUI/mL) / 405
- El ratio TG/HDL tampoco viene en el PDF — calcula: Triglicéridos / HDL
- Si el cliente es hombre o mujer cambia los rangos de referencia en hemograma, ácido úrico, VSG y hematología
- Nunca uses rangos del laboratorio (AriMed u otro) — siempre usa rangos Vitality
- Si hay un biomarcador que no está en el panel (ej: no pidieron insulina), menciónalo al usuario al final como recomendación de completar en el próximo examen

---

## PASO 8 — INSTRUCCIONES DE DISEÑO HTML PREMIUM

Cuando el usuario pida generar el HTML del informe a partir del contenido generado, usa estas especificaciones de diseño. El informe de referencia usa este sistema visual:

### Sistema de colores (variables CSS)
```css
--navy: #0a1628;
--navy-mid: #112240;
--teal: #0d9488;
--teal-light: #14b8a6;
--teal-pale: #ccfbf1;
--sky: #38bdf8;
--white: #ffffff;
--gray-50: #f8fafc;
--gray-100: #f1f5f9;
--gray-200: #e2e8f0;
--gray-400: #94a3b8;
--gray-600: #475569;
--gray-800: #1e293b;
--green: #10b981;
--green-pale: #d1fae5;
--amber: #f59e0b;
--amber-pale: #fef3c7;
--red: #ef4444;
--red-pale: #fee2e2;
```

### Tipografía
- Display (títulos de portada): `Playfair Display` — serif, elegante, con peso 400 y 600
- Body (todo el resto): `Outfit` — sans-serif moderna, pesos 300/400/500/600/700
- Tamaño base: 10pt para impresión, line-height: 1.65–1.75
- Importar desde Google Fonts: `https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=Playfair+Display:wght@400;600&display=swap`

### Tabla de biomarcadores — formato obligatorio (5 columnas)
La tabla de biomarcadores en la Sección 9 debe tener estas 5 columnas exactas:
| Biomarcador | Resultado | Rango Normal | Rango Óptimo | Estado |

Reglas de la tabla:
- Header: fondo `var(--navy)`, texto blanco, uppercase, letter-spacing 1px, font-size 8pt
- Filas alternas: fondo blanco / `var(--gray-50)`
- Columna "Biomarcador": font-weight 600, color `var(--gray-800)`
- Columna "Resultado": font-weight 700, font-size 10pt, coloreado según estado (val-green / val-amber / val-red)
- Columna "Estado": badge con punto de color + texto (verde/naranja/rojo)

Badges de estado:
```css
/* VERDE - Óptimo */
background: var(--green-pale); color: #065f46;
/* NARANJA - Mejorable */  
background: var(--amber-pale); color: #92400e;
/* ROJO - Atención */
background: var(--red-pale); color: #991b1b;
```
Cada badge lleva un punto de 6px del color correspondiente antes del texto.

### Score de biomarcadores (Sección 9)
- Fondo: `var(--navy)` en toda la franja
- Gauge SVG semicircular a la izquierda con el número grande en `Playfair Display`
- Barra de puntos de colores (verde/naranja/rojo) proporcional al conteo real
- Leyenda: ● Óptimo (X) ● Mejorable (Y) ● Atención (Z)
- El número del gauge, los números de la leyenda, y el score X/TOTAL deben coincidir exactamente

### Barras del cuestionario (Sección 10)
Cada categoría muestra una barra de progreso con color según score:
- ≥70%: color verde (`var(--green)`)
- 55–69%: color ámbar (`var(--amber)`)
- <55%: color rojo (`var(--red)`)
Leyenda fija al final: 🔴 Prioridad alta (<55%) 🟡 Mejora recomendada (55–70%) 🟢 En desarrollo (>70%)

### Portada
- Fondo: `linear-gradient(145deg, var(--navy) 0%, var(--navy-mid) 60%, #0f3460 100%)`
- Círculos decorativos con radial-gradient en teal y sky (position: absolute)
- Logo VITALITY: font-weight 700, letter-spacing 3px, con punto teal de 10px a la izquierda
- Badge "PLAN ELITE" o "PLAN CORE" en esquina superior derecha
- Nombre del cliente en Playfair Display 38pt
- Datos del cliente: solo Edad · Sexo · Fecha del análisis — **NO incluir nombre del laboratorio**
- Score de biomarcadores en esquina inferior derecha
- Tagline de Vitality en esquina inferior izquierda en cursiva

### Diseño responsive (móvil + laptop)
El informe debe verse correctamente tanto en pantalla de laptop como en teléfono móvil. Reglas obligatorias:
- Usar `max-width: 900px; margin: 0 auto; padding: 0 16px` en el contenedor principal
- Todo el layout usa `width: 100%` — sin anchos fijos que rompan en móvil
- Tablas: `overflow-x: auto` con `display: block` en el wrapper para scroll horizontal en móvil
- `hema-grid` y `nutrition-grid`: `grid-template-columns: repeat(auto-fit, minmax(200px, 1fr))` para colapsar a 1 columna en móvil
- Portada: texto y elementos se reorganizan en columna en pantallas < 600px
- Headers de sección: reducir padding a `16px 24px` en móvil con `@media (max-width: 600px)`
- Font-size base en móvil: 14px (vs 16px en desktop)
- El gauge SVG de score debe tener `max-width: 100%` para no desbordar
- Breakpoint principal: `@media (max-width: 600px)` para ajustes de móvil

### Headers de sección
- Fondo `var(--navy)`, padding 28px 64px
- Número de sección en círculo con borde teal (32px)
- Título en uppercase, letra blanca, con palabra clave en `var(--teal-light)`

### Elementos premium a mantener
- `conclusion-box`: fondo gradiente teal pálido, borde teal suave, border-radius 10px
- `diagnosis-card`: borde izquierdo 3px teal, padding-left 24px
- `hema-grid`: grid 2 columnas para los bloques temáticos del hemograma
- `elite-bullets`: grid de 2 columnas con ancho fijo en la columna del título. Estructura obligatoria:
  ```css
  .elite-bullets { display: flex; flex-direction: column; gap: 16px; }
  .elite-bullet { display: grid; grid-template-columns: 220px 1fr; gap: 0 24px; align-items: start; }
  .elite-bullet-arrow { color: var(--teal); font-weight: 700; padding-top: 2px; grid-column: span 2; display: contents; }
  ```
  Cada bullet renderiza: flecha → | **Título en negrita** (columna izquierda fija 220px) | Explicación (columna derecha, 1fr). Esto garantiza que todas las explicaciones arrancan en la misma posición horizontal sin importar cuántas líneas ocupe el título.
  En móvil (`@media (max-width: 600px)`): cambiar a `grid-template-columns: 1fr` para que título y explicación queden en columna vertical.
- `nutrition-grid`: tarjetas con valor grande + unidad + etiqueta
- Footer: texto pequeño gris en ambos extremos (Vitality · Plan Elite · Fecha | vitality.pe)
- `@media print`: font-size 9.5pt, page-break-before: always en .page-break, @page margin: 0 size: A4
