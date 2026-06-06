================================================================
VITALITY — SISTEMA DE ONBOARDING PLAN ELITE
================================================================
Sebastián Ferradas | vitality.pe
================================================================

REQUISITOS
----------
- Python 3.9 o superior
- API Key de Anthropic (claude.ai → Settings → API Keys)

INSTALACIÓN (una sola vez)
--------------------------
1. Abre una terminal en la carpeta vitality/

2. Instala las dependencias:
   pip install anthropic openpyxl --break-system-packages

3. Configura tu API Key de Anthropic:

   En Mac/Linux:
   export ANTHROPIC_API_KEY="sk-ant-..."

   Para que sea permanente, agrégala a tu ~/.zshrc o ~/.bashrc:
   echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> ~/.zshrc

4. Copia los skills a la carpeta skills/:
   - vitality-metabolic-report.md
   - vitality-training-plan.md
   - vitality-macro-calculator.md

ESTRUCTURA DE CARPETAS
----------------------
vitality/
├── agente.py                    ← el script principal
├── README.txt                   ← este archivo
├── skills/
│   ├── vitality-metabolic-report.md
│   ├── vitality-training-plan.md
│   └── vitality-macro-calculator.md
├── recursos/
│   ├── guia_metabolica.pdf
│   ├── guia_alimentos.pdf
│   ├── listado_proveedores.pdf
│   └── diario_comidas.pdf
└── clientes/
    └── [nombre_cliente]/
        ├── input/
        │   ├── labs.pdf           ← PDF de AriMed u otro laboratorio
        │   ├── cuestionario.xlsx  ← Excel del cuestionario Buena Energía
        │   └── contexto.txt       ← Template llenado por ti
        └── output/               ← Se crea automáticamente

USO — ONBOARDING DE UN CLIENTE NUEVO
--------------------------------------
1. Crea la carpeta del cliente:
   mkdir -p clientes/nombre_apellido/input

2. Copia los tres archivos a input/:
   - labs.pdf
   - cuestionario.xlsx
   - contexto.txt (copia de contexto_template.txt y llénalo)

3. Corre el agente:
   python agente.py --cliente nombre_apellido

4. El agente genera en clientes/nombre_apellido/output/:
   - informe_metabolico_nombre.html   → abre en Chrome e imprime como PDF
   - plan_entrenamiento_nombre.html   → envía al cliente
   - plan_nutricion_nombre.md         → convierte a Word si necesitas
   - email_bienvenida_nombre.txt      → copia a Gmail

TIEMPO ESTIMADO
---------------
El agente hace 5 llamadas a Claude en secuencia.
Tiempo total: ~5-8 minutos por cliente.

ERRORES COMUNES
---------------
Error: "No existe la carpeta del cliente"
→ Verifica el nombre exacto de la carpeta (sin espacios, minúsculas)

Error: "Faltan archivos"
→ Verifica que los tres archivos estén en input/ con los nombres exactos

Error: "ANTHROPIC_API_KEY not found"
→ Configura la variable de entorno (ver paso 3 de instalación)

Error al leer Excel: "instala openpyxl"
→ Corre: pip install openpyxl --break-system-packages

SOPORTE
-------
Este sistema fue construido con Claude Code para Vitality.
Para modificaciones o mejoras, abre el archivo agente.py
y edita las secciones marcadas con comentarios.

================================================================
