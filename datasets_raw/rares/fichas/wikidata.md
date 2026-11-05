# Wikidata · Países de Europa

Consulta SPARQL a [Wikidata](https://query.wikidata.org/) con los países de Europa: nombre en español e inglés, código ISO de 2 y 3 letras, si es de la UE o usa el euro, capital, población y superficie. Se genera con `scripts/descargar_wikidata_paises.sh`.

**Para qué nos sirve.**
1. **Tabla de referencia para integrar.** Cada fuente nombra los países a su manera (`ES` en Eurostat, `ESP` en el Banco Mundial y la OCDE, `Spain` en el GEM NES).
2. **Enriquecer**, que es una tarea obligatoria del Apartado 4, con población, superficie y capital.

## Problemas ya vistos (para el Apartado 4)

| Problema | Tarea |
|---|---|
| Filas repetidas cuando un país tiene varios valores (Vaticano sale con varias poblaciones) | Redundancia |
| Los Países Bajos salen como «Reino de los Países Bajos» y sin marcar en la UE | Validación contra la lista oficial de los 27 |
| Con la consulta simple faltaban Dinamarca y Países Bajos y salía Reino Unido como miembro. Se corrigió en el script | Validación |
| Grecia es `GR` (ISO), pero Eurostat usa `EL` | Integración |
| La población no dice de qué año es | Validación |
