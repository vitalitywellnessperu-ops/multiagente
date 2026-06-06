---
name: vitality-training-plan
description: Genera el Plan de Entrenamiento de Fuerza de 12 semanas para pacientes del Plan Elite de Vitality. Activa este skill cuando el usuario proporcione datos de un paciente y pida generar un plan de entrenamiento, rutina de fuerza, plan de pesas, o programa de ejercicios. También activa cuando el usuario diga "genera el plan de entrenamiento", "arma la rutina", "plan de fuerza para el paciente", o similar. El output es un archivo HTML premium con el plan dividido en 3 bloques progresivos, listo para entregar al cliente.
---

# Vitality — Skill: Plan de Entrenamiento de Fuerza (12 Semanas)

## Propósito

Generar un plan de entrenamiento de fuerza de 12 semanas, progresivo y personalizado, para pacientes del Plan Elite de Vitality. El output es un HTML visual, limpio y fácil de usar directamente en el gimnasio o en casa.

---

## PASO 1 — Recopilar inputs del paciente

Antes de generar el plan, necesitas los siguientes datos. Si el usuario no los proporciona todos, pídelos explícitamente:

### Inputs obligatorios
- **Nombre del paciente**
- **Edad**
- **Sexo** (hombre / mujer)
- **Peso actual** (kg)
- **Nivel de actividad** → clasificar según la tabla de abajo
- **Objetivo principal** → ver opciones abajo

### Inputs opcionales (incluir si el paciente los menciona)
- **Lesiones o limitaciones físicas** (reemplazar ejercicios que las afecten)
- **Días disponibles por semana** (si el paciente tiene restricción específica)
- **Equipamiento disponible** (gimnasio completo / ligas en casa / mixto)

---

## PASO 2 — Clasificar el nivel de actividad

Usa esta tabla para clasificar al paciente según su historial:

| Nivel | Criterio |
|---|---|
| **Sedentario** | No entrena. Camina menos de 5,000 pasos/día. Sin rutina. Trabajo mayormente sentado. Sin historial de ejercicio reciente (6+ meses). |
| **Movilidad Baja** | Actividad esporádica (caminatas ocasionales, deporte recreativo). Sin rutina estructurada. Menos de 2 sesiones/semana. |
| **Movilidad Intermedia** | Entrena 2–3 veces/semana con alguna consistencia. Tiene base física pero sin progresión sistemática. |
| **Alta Actividad** | Entrena 4+ veces/semana con rutina establecida. Busca optimización, composición corporal o rendimiento. |

> **Caso especial — Sedentario sin disposición a levantar pesas:** Si el paciente es sedentario y refiere resistencia al ejercicio o movilidad muy limitada, iniciar con un bloque de caminatas progresivas antes de introducir fuerza. Ver sección de caso especial al final.

---

## PASO 3 — Determinar la estructura del plan

### Estructura por nivel

| Nivel | Bloque 1 (Sem 1–4) | Bloque 2 (Sem 5–8) | Bloque 3 (Sem 9–12) |
|---|---|---|---|
| **Sedentario** | 3 días · 30–40 min · Full Body | 3 días · 40–50 min · Full Body | 4 días · 50–60 min · Upper/Lower |
| **Movilidad Baja** | 3 días · 45 min · Full Body | 4 días · 60 min · Upper/Lower | 4–5 días · 60–75 min · Push/Pull/Legs |
| **Movilidad Intermedia** | 3 días · 60 min · Push/Pull/Legs | 4 días · 60–75 min · Push/Pull/Legs | 5 días · 75 min · Push/Pull/Legs |
| **Alta Actividad** | 4 días · 75 min · Push/Pull/Legs | 4–5 días · 75–90 min · Push/Pull/Legs | 5 días · 90 min · Push/Pull/Legs + especialización |

### Días recomendados por bloque (ajustar si el paciente tiene restricción)

| Bloque | 3 días | 4 días | 5 días |
|---|---|---|---|
| Opción A | Lun / Mié / Vie | Lun / Mar / Jue / Vie | Lun / Mar / Mié / Jue / Vie |
| Opción B | Mar / Jue / Sáb | Lun / Mié / Jue / Sáb | Lun / Mar / Mié / Jue / Sáb |

---

## PASO 4 — Progresión de carga (RIR)

El sistema de progresión usa **RIR (Reps in Reserve)** — cuántas repeticiones le quedan antes del fallo.

| Bloque | Semanas | RIR objetivo | Instrucción al paciente |
|---|---|---|---|
| **Adaptación** | 1–4 | RIR 3–4 | "Al terminar las reps, sientes que te quedan 3–4 más. Aprende el movimiento." |
| **Desarrollo** | 5–8 | RIR 1–2 | "Al terminar las reps, sientes que te queda 1–2 más. Empuja más fuerte." |
| **Intensificación** | 9–12 | RIR 0–1 | "Al terminar las reps, llegas al límite o casi. Máximo esfuerzo controlado." |

**Regla de progresión semanal:** Si el paciente termina la última serie con RIR mayor al objetivo (le sobran más reps de las indicadas), sube el peso en la siguiente sesión.

---

## PASO 5 — Banco de ejercicios por grupo muscular

Selecciona ejercicios de esta lista según el nivel, equipamiento y bloque. Prioriza movimientos compuestos en todos los bloques.

### EMPUJE (Push) — Pecho, Hombro, Tríceps
**Compuestos:**
- Press de banca con barra / mancuernas
- Press inclinado con mancuernas
- Press militar con barra / mancuernas
- Fondos en paralelas (asistidos para principiantes)
- Flexiones de brazos (push-ups) — variantes: inclinadas, normales, declinadas

**Aislamiento:**
- Elevaciones laterales con mancuernas
- Aperturas con mancuernas / cables
- Extensiones de tríceps en polea / copa con mancuerna
- Press francés

### JALÓN (Pull) — Espalda, Bíceps, Isquiotibiales posteriores
**Compuestos:**
- Jalón al pecho en polea / barra fija
- Remo con barra / mancuerna / polea baja
- Peso muerto convencional / rumano
- Face pulls en polea

**Aislamiento:**
- Curl de bíceps con mancuernas / barra
- Curl martillo
- Encogimientos de hombros

### PIERNAS (Legs) — Cuádriceps, Isquiotibiales, Glúteos, Gemelos
**Compuestos:**
- Sentadilla con barra / goblet / búlgara
- Prensa de piernas
- Zancadas / lunges con mancuernas
- Hip thrust con barra / mancuerna
- Step-up con mancuernas

**Aislamiento:**
- Extensión de cuádriceps en máquina
- Curl de isquiotibiales en máquina
- Elevación de gemelos de pie / sentado
- Abducción de cadera en máquina / liga

### EJERCICIOS CON LIGAS (alternativa o complemento)
- Press de pecho con liga anclada
- Jalón con liga
- Curl de bíceps con liga
- Extensión de tríceps con liga
- Sentadilla con liga
- Hip thrust con liga
- Abducción de cadera con liga
- Face pull con liga

---

## PASO 6 — Estructura de ejercicios por nivel y bloque

### Número de ejercicios por sesión

| Nivel | Full Body | Push/Pull | Legs | Upper | Lower |
|---|---|---|---|---|---|
| **Sedentario** | 5–6 | — | — | 4–5 | 4–5 |
| **Movilidad Baja** | 6–7 | 5–6 | 5–6 | 5–6 | 5–6 |
| **Movilidad Intermedia** | — | 6–7 | 6–7 | 6–7 | 6–7 |
| **Alta Actividad** | — | 7–8 | 7–8 | 7–8 | 7–8 |

### Series y repeticiones por bloque

| Bloque | Series | Repeticiones | Descanso |
|---|---|---|---|
| **Adaptación (1–4)** | 3 | 12–15 | 60–75 seg |
| **Desarrollo (5–8)** | 3–4 | 8–12 | 75–90 seg |
| **Intensificación (9–12)** | 4 | 6–10 | 90–120 seg |

> Los compuestos siempre van primero en la sesión. Los aislamientos van al final.

---

## PASO 7 — Generar el HTML

Lee el archivo de referencia de diseño antes de escribir el HTML:
→ `references/html-design.md`

### Estructura del documento HTML

1. **Header del paciente** — Nombre, edad, sexo, peso, nivel, objetivo
2. **Instrucciones generales** — Cómo usar el plan (1 párrafo breve)
3. **BLOQUE 1 — Semanas 1 a 4**
   - Descripción del bloque (1 línea)
   - Una sección por día de entrenamiento con tabla de ejercicios
   - Tabla de progresión de carga (series/reps/RIR por semana)
   - Recordatorio RIR al pie de cada día
4. **BLOQUE 2 — Semanas 5 a 8** (misma estructura)
5. **BLOQUE 3 — Semanas 9 a 12** (misma estructura)

### Regla de eficiencia de contenido
- **No repetir ejercicios semana a semana dentro del mismo bloque.** Mostrar la semana tipo UNA VEZ por bloque.
- La progresión se comunica en la tabla de progresión de carga, no repitiendo el plan.
- Si hay cambio de ejercicios entre semanas dentro del mismo bloque, mostrarlo como variante en una nota.

---

## CASO ESPECIAL — Paciente sedentario sin disposición a levantar pesas

Si el paciente es sedentario y refiere resistencia al ejercicio o movilidad muy limitada:

**Bloque 0 — Semanas 1–4 (antes del plan de fuerza)**
- 3 caminatas/semana de 20–30 minutos a ritmo moderado
- Progresión: +5 minutos cada semana
- Objetivo: crear el hábito de movimiento y preparar articulaciones

A partir de la semana 5, iniciar Bloque 1 del plan de fuerza para nivel Sedentario.
En este caso el plan total es de 16 semanas (4 de caminatas + 12 de fuerza).

---

## NOTAS FINALES PARA EL MODELO

- Adaptar ejercicios si hay lesiones: nunca incluir un ejercicio que afecte directamente la zona lesionada. Ofrecer alternativa.
- Si el equipamiento es solo ligas, reemplazar todos los ejercicios con versiones de liga del banco de ejercicios.
- El plan debe sentirse como una guía de gimnasio, no como un documento clínico. Lenguaje directo, visual, motivador pero austero.
- El HTML debe ser autosuficiente: el paciente lo abre en su teléfono o imprime, y puede seguirlo sin explicación adicional.
- Guardar el archivo como `plan-entrenamiento-[nombre-paciente].html` en `/mnt/user-data/outputs/`.
