# INE · Instituto Nacional de Estadística

Se descarga con `scripts/descargar_ine.sh`, en el CSV de JAXI de cada tabla (`https://www.ine.es/jaxiT3/files/t/csv_bdsc/<id>.csv`).

## Ficheros

| Fichero | Qué trae | Periodo |
|---|---|---|
| `epa_ocupados_situacion_edad_65129` | EPA. Ocupados por situación profesional (autónomos, asalariados…), sexo y edad | 2002T1-2026T3 |
| `epa_cuenta_propia_sabado_edad_65755` | EPA. Autónomos según los sábados que trabajan, por edad | 2006-2025 |
| `epa_cuenta_propia_domingo_edad_65756` | EPA. Lo mismo con los domingos | 2006-2025 |
| `epa_cuenta_propia_noche_edad_65758` | EPA. Lo mismo trabajando de noche | 2006-2025 |
| `epa_cuenta_propia_domicilio_edad_65754` | EPA. Lo mismo trabajando desde casa | 2006-2025 |
| `epa_jornada_situacion_65971` | EPA. Jornada completa o parcial por situación profesional | 2006-2025 |
| `ees_salario_medio_sexo_edad_28189` | Estructura Salarial. Salario bruto anual de los asalariados por edad | 2008-2024 |
| `ees_salario_sexo_ccaa_28191` | Estructura Salarial. Salario por comunidad autónoma | 2008-2024 |
| `sociedades_mercantiles_49259` | Sociedades creadas y capital suscrito por provincia y forma jurídica | 2000-2025 |
| `dirce_empresas_ccaa_actividad_estrato_73020` | DIRCE. Empresas por comunidad, actividad y asalariados | 2020-2025 |
| `dirce_empresas_provincia_forma_juridica_302` | DIRCE. Empresas por provincia y forma jurídica, incluidas las de persona física | 1999-2025 |
| `dirce_empresas_antiguedad_estrato_3953` | DIRCE. Empresas por antigüedad | 2013-2025 |
| `dirce_persona_fisica_sexo_estrato_30156` | DIRCE. Empresas de persona física por sexo | 2019-2025 |

**Para qué nos sirve.** Es el detalle de España. Las tablas de sábados, domingos y noches miden **cuánto le cuesta en vida** a un autónomo joven, y el salario por edad es con lo que se compara. La antigüedad de las empresas sirve para la supervivencia (P2) y el capital social nos lo recomendó el profesor al comentarle el proyecto.

## Problemas ya vistos (para el Apartado 4)

| Problema | Ejemplo | Tarea |
|---|---|---|
| Separador `;`, coma decimal y punto de miles | `3.360,5` | Transformación de formatos |
| Marca BOM al principio del fichero | Primera columna con `﻿` | Errores |
| Totales mezclados con el detalle | `Ambos sexos`, `Total`, `Total Nacional` | Redundancia |
| Periodos trimestrales y anuales | `2026T3` frente a `2025` | Transformación |
| Valores absolutos y porcentajes en la misma columna | Columna `Unidad` en las tablas de la EPA | Redundancia |
