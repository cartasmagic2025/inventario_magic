# Auditoría técnica y funcional — inventario_magic

## 1) Resumen ejecutivo

La aplicación está bien encaminada para un flujo de **catálogo automático de cartas** (foto → clasificación → inventario → tienda HTML). Sin embargo, el análisis muestra que hoy existen cuellos de botella en cuatro áreas clave:

1. **Configuración y portabilidad:** rutas hardcodeadas a Windows en scripts críticos.
2. **Calidad de datos:** valores fuera de catálogo en `lang` y `condition`, y alto porcentaje sin precio.
3. **Mantenibilidad:** duplicación de HTML/CSS/JS en dos scripts.
4. **Confiabilidad operativa:** faltan validaciones automáticas previas al despliegue y manejo más robusto de errores externos (OpenAI/Scryfall).

## 2) Qué se validó

Se validó:

- Compilación sintáctica de los scripts Python principales.
- Generación del HTML de tienda desde el inventario actual.
- Perfil básico de calidad de datos del CSV.
- Reglas automáticas mínimas de integridad en `inventario_cartas.csv`.

## 3) Hallazgos principales

### 3.1 Configuración no portable

- Los scripts usan rutas absolutas de Windows (`C:\Users\...`) en variables como `RAW_DIR`, `OUTPUT_DIR`, `PROJECT_DIR`, `PROCESADAS_DIR` y `DEPLOY_DIR`.
- Esto impide ejecutar fácilmente en otros equipos/servidores/CI sin editar código.

**Impacto:** alta fricción operativa y riesgo de errores al mover el proyecto.

### 3.2 Calidad de datos del inventario

Resultados observados en el inventario actual:

- 283 filas totales.
- 179 cartas sin `price_clp` (≈63%).
- Idioma inesperado: `ltr` (1 caso).
- Condiciones inesperadas: `ES` (3 casos), `EN` (1 caso).

**Lectura:** hay mezcla entre metadatos de idioma y condición en algunos nombres de archivo o parsing.

### 3.3 Duplicación de plantillas de tienda

- `generar_tienda.py` y `actualizar_tienda.py` replican gran parte de la estructura HTML/CSS/JS.

**Impacto:** cualquier mejora visual o de filtros debe editarse dos veces; aumenta probabilidad de divergencia.

### 3.4 Falta de “quality gate” antes de publicar

- No existía un script dedicado que falle ante errores de integridad y exponga advertencias operativas antes de construir/desplegar.

**Impacto:** se puede publicar inventario con anomalías sin darse cuenta.

## 4) Mejoras propuestas (priorizadas)

## Prioridad alta (1–2 días)

1. **Externalizar configuración**
   - Usar `.env` o argumentos CLI para rutas y parámetros (`USD_TO_CLP`, rate limits, rutas de input/output).
   - Beneficio: ejecución reproducible en cualquier entorno.

2. **Normalizar y validar metadatos al parsear nombres de archivo**
   - Reglas estrictas para `lang` y `condition`.
   - Registrar y corregir automáticamente valores invertidos cuando sea seguro.
   - Beneficio: mejora directa del dato mostrado en la tienda y de precios.

3. **Agregar validación obligatoria pre-build**
   - Ejecutar `validar_inventario.py` antes de generar HTML o publicar.
   - Si hay errores críticos (IDs duplicados, cantidades inválidas), abortar pipeline.

## Prioridad media (3–5 días)

4. **Unificar render de tienda**
   - Mover HTML/CSS/JS a una sola plantilla o función compartida.
   - Beneficio: menor costo de mantenimiento y menos bugs de consistencia.

5. **Manejo robusto de APIs externas**
   - Retries con backoff para Scryfall/OpenAI.
   - Diferenciar errores transitorios de errores permanentes.
   - Beneficio: menos falsos negativos al procesar cartas.

6. **Observabilidad básica**
   - Logs estructurados (JSON o formato consistente) y métricas simples:
     - cartas procesadas,
     - fallos de visión,
     - fallos Scryfall,
     - porcentaje de precio disponible.

## Prioridad baja (evolutivo)

7. **Filtros avanzados en la tienda**
   - Foil sí/no, condición, rango de precio, set.
   - Beneficio: mejor UX para compradores.

8. **Optimización de imágenes web**
   - Generar miniaturas para reducir peso de la grilla inicial.

9. **Automatización CI/CD**
   - Pipeline con lint, validación inventario y build de tienda.

## 5) Cambios añadidos en esta iteración

- Se incorporó `validar_inventario.py`, un validador de integridad para `inventario_cartas.csv`.
- El script entrega:
  - resumen del inventario,
  - errores críticos (duplicados/cantidades inválidas),
  - advertencias (idioma/condición fuera de catálogo, faltantes de precio),
  - código de salida no-cero cuando corresponde.

## 6) Cómo mejoraría el sitio para el usuario final

1. **Datos más confiables**
   - Al corregir/validar `lang`, `condition` y precios, el comprador verá información consistente y útil.

2. **Búsqueda y filtros más útiles**
   - Al incorporar filtros por foil, estado y precio, el usuario encuentra rápido lo que quiere.

3. **Carga más rápida**
   - Con miniaturas/optimización de imágenes, mejora la experiencia móvil y reduce abandono.

4. **Menos quiebres de stock “fantasma”**
   - Con validaciones automáticas y pipeline más robusto, baja el riesgo de publicar inventario incompleto o corrupto.
