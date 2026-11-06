#!/usr/bin/env bash
# Descarga tablas del INE en su CSV de JAXI (separado por «;», decimales con coma y miles con punto).
# Uso: bash scripts/descargar_ine.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/ine"
mkdir -p "$DESTINO"

TABLAS=(
  "65129 epa_ocupados_situacion_edad"            # EPA. Ocupados por situación profesional, sexo y edad (trimestral)
  "65754 epa_cuenta_propia_domicilio_edad"       # EPA. Autónomos que trabajan desde casa, por edad
  "65755 epa_cuenta_propia_sabado_edad"          # EPA. Autónomos que trabajan en sábado, por edad
  "65756 epa_cuenta_propia_domingo_edad"         # EPA. Autónomos que trabajan en domingo, por edad
  "65758 epa_cuenta_propia_noche_edad"           # EPA. Autónomos que trabajan de noche, por edad
  "65971 epa_jornada_situacion"                  # EPA. Jornada completa o parcial por situación profesional
  "28189 ees_salario_medio_sexo_edad"            # Estructura Salarial. Salario bruto de los asalariados por edad
  "28191 ees_salario_sexo_ccaa"                  # Estructura Salarial. Salario bruto por comunidad autónoma
  "49259 sociedades_mercantiles"                 # Sociedades creadas y capital por provincia y forma jurídica
  "73020 dirce_empresas_ccaa_actividad_estrato"  # DIRCE. Empresas por comunidad, actividad y asalariados
  "302   dirce_empresas_provincia_forma_juridica" # DIRCE. Empresas por provincia y forma jurídica
  "3953  dirce_empresas_antiguedad_estrato"       # DIRCE. Empresas por antigüedad y asalariados
  "30156 dirce_persona_fisica_sexo_estrato"       # DIRCE. Empresas de persona física por sexo
)

for t in "${TABLAS[@]}"; do
  read -r id nombre <<< "$t"
  if curl -sfL -m 300 -o "$DESTINO/${nombre}_${id}.csv" "https://www.ine.es/jaxiT3/files/t/csv_bdsc/$id.csv"; then
    echo "OK  ${nombre}_${id}.csv  $(wc -l < "$DESTINO/${nombre}_${id}.csv") filas"
  else
    echo "ERR $id"
  fi
done
