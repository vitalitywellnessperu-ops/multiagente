---
name: vitality-macro-calculator
description: "Calculates nutritional macros (protein, fat, carbs, fiber, kcal) for recipes or patient meal logs. Use when the user provides a list of ingredients with quantities — from the Vitality recipe book, a patient food log, or any meal description. Triggers on bullet-format ingredient lists, \"calcula los macros\", \"valida los macros\", or any food intake with quantities. Do NOT use for general nutrition questions without specific ingredient quantities."
---

---
name: vitality-macro-calculator
description: Calculates nutritional macros (protein, fat, carbs, fiber, kcal) for recipes or patient meal logs. Use when the user provides a list of ingredients with quantities — from the Vitality recipe book, a patient food log, or any meal description. Triggers on bullet-format ingredient lists, "calcula los macros", "valida los macros", or any food intake with quantities. Do NOT use for general nutrition questions without specific ingredient quantities.
Vitality Macro Calculator
Calculates and validates nutritional macros for Vitality recipes and patient meal logs.
---
When This Skill Applies
User pastes a recipe with ingredients + quantities (any format)
User wants to validate declared macros from the Vitality recipe book
User describes what a patient ate and needs the macro breakdown
Any food intake log with ingredient quantities
---
Input Format Expected
A) Recipe from the Vitality recipe book:
```
Receta: Bowl de Quinua con Pollo
Porciones: 2

• 200g quinua cocida
• 150g pechuga de pollo a la plancha
• 1 cdta aceite de oliva
• 50g espinaca
• 1 limón (jugo)
```
B) Patient meal log:
```
Paciente: Diego — Almuerzo

• 1 filete de salmón (180g)
• 1 taza arroz blanco cocido
• 100g lechuga + tomate
• 1 cdta aceite de oliva
```
---
Step 1: Parse the Input
Extract:
Recipe/meal name — if not stated, infer from ingredients
Number of servings — default to 1 if not stated; flag it
Each ingredient with quantity → convert to grams (Step 2)
---
Step 2: Convert Measures to Grams
General conversions
Medida	Gramos
1 cdta (teaspoon)	5g
1 cda (tablespoon)	15g
1 puñado (hojas verdes)	20g
1 puñado (frutos secos)	30g
1 limón — jugo	30g
1 diente de ajo	3g
Taza (cup) — por tipo de alimento
Alimento	1 taza ≈
Arroz blanco cocido	185g
Arroz integral cocido	185g
Quinua cocida	185g
Avena cocida	240g
Avena cruda	90g
Leche / bebida vegetal	240ml
Yogur	240g
Legumbres cocidas	180g
Hojas verdes (espinaca, kale, lechuga)	30g
Frutas troceadas (mango, piña, fresa)	150g
Harina	120g
Unidades enteras — defaults
Unidad	Default
1 huevo grande	60g
1 plátano mediano (sin cáscara)	120g
1 manzana mediana	150g
1 palta mediana (sin semilla/cáscara)	150g
1 rebanada pan integral	30g
1 filete de pollo mediano	160g
1 filete de salmón mediano	170g
1 filete de tilapia mediano	150g
Si el usuario especifica el peso exacto entre paréntesis, usar ese valor. Las unidades anteriores son defaults cuando no hay peso indicado.
---
Step 3: Look Up Macros per 100g
Use `references/ingredient-database.md` as primary source.
For ingredients not in the database: use standard USDA / international nutrition knowledge. Proceed normally — flag with ⚠️ only if confidence is genuinely low (uncommon regional product, ambiguous preparation).
Priority rules:
Si el ingrediente está marcado como "cocido/a" en el input → usar valores cocidos de la base de datos
Si no se especifica cocción en granos/legumbres → asumir cocido (más realista en logs de pacientes) y notarlo una vez al final
Condimentos "al gusto" (sal, pimienta, especias en poca cantidad) → omitir del cálculo, nota al pie
---
Step 4: Calculate Totals
Para cada ingrediente:
```
macro_ingrediente = (macro_per_100g / 100) × cantidad_en_gramos
```
Sumar todos los ingredientes → total receta
Dividir por porciones:
```
macro_por_porción = total / porciones
```
Redondear a 1 decimal.
Calorías:
```
KCal = (Proteína × 4) + (Carbohidratos × 4) + (Grasa × 9)
```
---
Step 5: Output Format
Siempre usar este formato exacto:
---
[Nombre de la receta o comida]
X porción(es) — valores por porción
`Proteína - Xg | Grasas - Xg | Carb - Xg | Fibra - Xg | KCal - X`
---
Si el usuario pide también el total de la receta completa, agregar debajo:
Total receta (X porciones)
`Proteína - Xg | Grasas - Xg | Carb - Xg | Fibra - Xg | KCal - X`
No incluir desglose por ingrediente a menos que el usuario lo pida explícitamente.
---
Step 6: Validation Mode
Activar cuando el usuario dice "valida los macros" y proporciona sus propios valores declarados junto con la receta.
Comparar valores calculados vs. declarados:
Macro	Recetario	Calculado	Diferencia
Proteína	Xg	Xg	±Xg
Grasas	Xg	Xg	±Xg
Carbohidratos	Xg	Xg	±Xg
Fibra	Xg	Xg	±Xg
KCal	X	X	±X
Veredicto (una línea):
✅ Macros correctos — diferencia dentro del margen aceptable (≤5%)
⚠️ Diferencia menor — revisar cantidad de [ingrediente específico]
❌ Error significativo — los macros declarados no corresponden a los ingredientes
---
Edge Cases
Caso	Acción
Ingrediente sin cantidad	Flag: "⚠️ [ingrediente] sin cantidad — no incluido en el cálculo"
Cocción no especificada en granos/legumbres	Asumir cocido, nota al pie
Aceite sin cantidad	Default 5g (1 cdta), nota al pie
Fritura	Estimar aceite absorbido (~10–15g por porción si no se indica) y notarlo
"Al gusto"	Omitir, nota: Condimentos al gusto no afectan macros significativamente
Ambigüedad >10% de impacto en macros	Indicar el supuesto tomado y continuar — no interrumpir con pregunta
---
Tone
Directo y preciso. Sin texto innecesario. Si hay supuestos, mencionarlos en una línea al final, no dentro del output principal. Este es un tool clínico/nutricional — exactitud sobre aproximación.


Ingredient Nutritional Database — Vitality Macro Calculator
Values per 100g unless otherwise noted.
Format: Protein (g) | Fat (g) | Carbs (g) | Fiber (g) | KCal
---
PROTEÍNAS ANIMALES
Carnes
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Pechuga de pollo (cruda)	23.1	1.2	0	0	105
Pechuga de pollo (cocida/plancha)	31.0	3.6	0	0	165
Muslo de pollo (sin piel, cocido)	26.0	6.5	0	0	177
Carne molida de res 90/10 (cocida)	26.0	10.0	0	0	196
Carne molida de res 80/20 (cocida)	23.0	15.0	0	0	230
Lomo de res (cocido)	30.0	7.0	0	0	190
Filete de cerdo (cocido)	29.0	4.0	0	0	150
Pavo pechuga (cocido)	29.0	1.0	0	0	135
Pescados y Mariscos
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Salmón (cocido)	25.4	13.4	0	0	208
Salmón (crudo)	20.0	13.0	0	0	208
Atún en agua (escurrido)	26.0	0.5	0	0	110
Atún fresco (cocido)	29.0	1.0	0	0	130
Tilapia (cocida)	26.0	2.7	0	0	128
Trucha (cocida)	26.0	5.0	0	0	150
Camarones (cocidos)	24.0	1.1	0.9	0	99
Pulpo (cocido)	29.0	1.0	3.7	0	164
Huevos
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Huevo entero (crudo/cocido)	12.6	9.5	0.7	0	143
Clara de huevo	10.9	0.2	0.7	0	52
Yema de huevo	15.9	26.5	3.6	0	322
Lácteos
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Leche entera	3.2	3.5	4.8	0	61
Leche descremada	3.4	0.1	5.0	0	35
Yogur griego natural (0%)	10.0	0.4	3.6	0	59
Yogur griego entero	9.0	5.0	4.0	0	97
Queso cottage	11.0	4.3	3.4	0	98
Queso fresco peruano	15.0	14.0	2.0	0	195
Queso parmesano	38.0	27.0	4.0	0	420
Proteína whey (polvo)	80.0	5.0	8.0	0	400
---
PROTEÍNAS VEGETALES
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Quinua (cocida)	4.4	1.9	21.3	2.8	120
Quinua (cruda)	14.1	6.1	64.2	7.0	368
Lentejas (cocidas)	9.0	0.4	20.0	8.0	116
Garbanzos (cocidos)	8.9	2.6	27.4	7.6	164
Frijoles negros (cocidos)	8.9	0.5	23.7	8.7	132
Tofu (firme)	8.0	4.8	1.9	0.3	76
Edamame (cocido)	11.9	5.2	8.9	5.2	122
Tempeh	19.0	11.0	9.0	0	193
---
CEREALES Y CARBOHIDRATOS COMPLEJOS
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Arroz blanco (cocido)	2.7	0.3	28.2	0.4	130
Arroz integral (cocido)	2.6	0.9	23.0	1.8	111
Arroz blanco (crudo)	7.0	0.6	80.0	1.3	365
Avena (cruda)	16.9	6.9	66.3	10.6	389
Avena (cocida con agua)	2.5	1.4	12.0	1.7	71
Pan integral	9.0	3.4	43.0	6.0	247
Pan blanco	8.0	2.7	50.0	2.3	265
Pasta (cocida)	5.0	0.9	31.0	1.8	158
Pasta integral (cocida)	5.5	0.5	26.5	4.5	130
Kiwicha / Amaranto (cocido)	3.8	1.0	19.0	2.1	102
Kiwicha (crudo)	13.6	7.0	65.0	6.7	371
Cañihua (cruda)	15.0	4.0	60.0	9.0	343
---
TUBÉRCULOS Y RAÍCES PERUANAS
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Papa blanca (cocida)	2.0	0.1	17.0	1.8	77
Papa amarilla (cocida)	2.1	0.1	17.0	2.0	78
Camote / boniato (cocido)	1.6	0.1	20.7	3.3	86
Yuca (cocida)	1.4	0.3	38.0	1.8	160
Olluco (cocido)	1.1	0.1	10.0	1.0	46
Oca (cocida)	1.0	0.1	11.0	1.5	50
Mashua	1.5	0.1	10.5	1.8	50
---
VERDURAS Y HOJAS VERDES
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Espinaca (cruda)	2.9	0.4	3.6	2.2	23
Brócoli (crudo)	2.8	0.4	7.0	2.6	34
Brócoli (cocido)	2.4	0.4	6.6	2.6	35
Kale (crudo)	4.3	0.9	8.8	3.6	49
Lechuga romana	1.4	0.2	2.4	2.1	17
Pepino	0.7	0.1	3.6	0.5	16
Tomate	0.9	0.2	3.9	1.2	18
Zanahoria	0.9	0.2	9.6	2.8	41
Zucchini / zapallito	1.2	0.3	3.1	1.0	17
Pimiento rojo	1.0	0.3	6.0	2.1	31
Cebolla roja	1.1	0.1	9.3	1.7	40
Ajo (1 diente ≈ 3g)	6.4	0.5	33.0	2.1	149
Apio	0.7	0.1	3.0	1.6	14
Coliflor (cruda)	1.9	0.3	5.0	2.0	25
Col / repollo	1.3	0.1	5.8	2.5	25
Betarraga (cocida)	1.7	0.2	10.0	2.0	44
Choclo / maíz tierno (cocido)	3.3	1.4	19.0	2.7	96
Vainita / judía verde (cocida)	1.9	0.2	7.9	3.4	35
Espárrago (cocido)	2.4	0.2	4.1	2.1	22
---
FRUTAS
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Plátano / banana (maduro)	1.1	0.3	23.0	2.6	89
Manzana (con cáscara)	0.3	0.2	14.0	2.4	52
Mango	0.8	0.4	17.0	1.8	70
Lúcuma (pulpa)	1.5	0.5	22.0	1.9	99
Maracuyá (pulpa)	2.4	0.7	23.4	10.4	97
Piña	0.5	0.1	13.1	1.4	50
Arándanos / blueberries	0.7	0.3	14.5	2.4	57
Fresa / frutilla	0.7	0.3	7.7	2.0	33
Aguaymanto / physalis	1.9	0.7	16.0	1.9	75
Chirimoya	1.6	0.6	25.0	2.4	101
Papaya	0.5	0.1	11.0	1.8	43
Naranja	0.9	0.1	12.0	2.4	47
Limón (jugo)	0.3	0.1	6.9	0.3	22
Palta / aguacate	2.0	15.0	9.0	6.7	160
---
GRASAS Y ACEITES
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Aceite de oliva	0	100	0	0	884
Aceite de coco	0	100	0	0	892
Aceite de palta	0	100	0	0	884
Mantequilla	0.9	81.1	0.1	0	717
Ghee	0.3	99.5	0	0	876
Mantequilla de maní	25.0	50.0	20.0	6.0	588
Mantequilla de almendras	21.0	56.0	19.0	10.0	614
Aceite de girasol	0	100	0	0	884
---
FRUTOS SECOS Y SEMILLAS
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Almendras	21.2	49.4	21.7	12.5	579
Nueces	15.2	65.2	13.7	6.7	654
Maní / cacahuate	25.8	49.2	16.1	8.5	567
Nueces de Brasil	14.3	67.1	12.3	7.5	656
Chía (semillas)	16.5	30.7	42.1	34.4	486
Linaza (semillas)	18.3	42.2	28.9	27.3	534
Semillas de girasol	20.8	51.5	20.0	8.6	584
Coco rallado (seco)	3.3	33.5	24.2	16.3	354
---
SUPERFOODS PERUANOS
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Maca (polvo)	10.2	2.2	75.0	8.5	325
Cacao puro en polvo	19.6	13.7	57.9	33.2	228
Cacao nibs	13.4	43.1	34.0	8.0	566
Moringa (polvo)	27.1	2.3	38.2	19.2	205
Espirulina (polvo)	57.5	7.7	23.9	3.6	290
---
BEBIDAS VEGETALES
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Leche de almendras (sin azúcar)	0.4	1.1	0.5	0.2	13
Leche de coco (enlatada)	2.3	24.0	6.0	0	230
Leche de coco (bebida, light)	0.5	2.0	2.0	0	25
Leche de avena (sin azúcar)	0.9	1.5	7.0	0.5	45
---
CONDIMENTOS Y OTROS
Ingrediente	Proteína	Grasa	Carbs	Fibra	KCal
Sal	0	0	0	0	0
Pimienta negra (1 cdta ≈ 2.3g)	10.0	3.3	64.0	26.5	255
Comino (1 cdta ≈ 2g)	17.8	22.3	44.2	10.5	375
Cúrcuma (1 cdta ≈ 3g)	9.7	3.3	67.1	22.7	312
Orégano seco	9.0	4.3	69.0	42.5	265
Salsa de soja / tamari	10.5	0.1	9.0	0.8	60
Vinagre de manzana	0	0	0.9	0	3
Mostaza amarilla	3.7	3.3	5.8	3.2	60
Miel de abeja	0.3	0	82.4	0.2	304
Stevia (polvo puro)	0	0	95.0	0	0
---
NOTES FOR CLAUDE
Ingredients not in this list: use USDA / standard international database knowledge and proceed normally without flagging unless genuinely uncertain.
Cooked vs. raw: prioritize cooked values when the recipe/log specifies. If unspecified for grains and legumes, assume cooked (more realistic in patient logs) and note it once at the end of the output.
Stevia KCal = 0 effective (not metabolized).
Peruvian regional products not listed (e.g., specific cuy cuts, uncommon regional tubers): use best available estimate and flag with ⚠️.
Spices used "al gusto" in small amounts (pimienta, comino, cúrcuma): omit from calculation — contribution is negligible.
This database covers the Vitality recipe book ingredients and the most common foods in Peruvian patient meal logs.