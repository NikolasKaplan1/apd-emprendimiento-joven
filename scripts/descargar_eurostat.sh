#!/usr/bin/env bash
# Descarga de Eurostat los datasets del proyecto en SDMX-CSV, tal cual los publica la API.
# Uso: bash scripts/descargar_eurostat.sh   (desde la raíz del repositorio)
set -euo pipefail

DESTINO="datos/originales/eurostat"
DESDE=2015
API="https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data"
mkdir -p "$DESTINO"

DATASETS=(
  lfsa_egaps      # Ocupados por situación profesional, sexo y edad
  yth_empl_040    # Autoempleo joven por sexo y estudios
  lfso_17sereas   # Módulo 2017. Motivo principal para hacerse autónomo
  lfso_17sediff   # Módulo 2017. Principal dificultad como autónomo
  lfso_17psobst   # Módulo 2017. Por qué no es autónomo quien querría serlo
  lfso_17sephir   # Módulo 2017. Si piensa contratar
  isoc_eb_ai      # Empresas que usan inteligencia artificial
  ilc_iw01        # Pobreza de quien trabaja, por edad y sexo
  une_rt_a        # Paro por edad
  edat_lfse_20    # Jóvenes que ni estudian ni trabajan (NEET)
  demo_pjangroup  # Población por grupo de edad, para calcular tasas
  earn_mw_cur     # Salario mínimo mensual
)

# Estas son demasiado grandes para la API filtrada. Se bajan completas y se recortan
# a Europa desde 2015 con filtrar_eurostat.py
GRANDES=(
  lfsa_esgan2     # Autónomos por sector (NACE), sexo y edad
  lfsa_esgaed     # Autónomos con y sin asalariados por edad y estudios
  bd_size         # Demografía empresarial por tamaño y sector
  bd_l_form       # Demografía empresarial por forma jurídica y sector
  ilc_di05        # Renta de asalariados y no asalariados, por edad
  ilc_li04        # Riesgo de pobreza por situación de actividad y edad
)

for ds in "${GRANDES[@]}"; do
  curl -sfL -m 600 -o "$DESTINO/$ds.csv.gz" "$API/$ds?format=SDMX-CSV&compressed=true"
  python3 -I scripts/filtrar_eurostat.py "$DESTINO/$ds.csv.gz" && rm "$DESTINO/$ds.csv.gz"
done

for ds in "${DATASETS[@]}"; do
  url="$API/$ds?format=SDMX-CSV&compressed=false&startPeriod=$DESDE"
  if curl -sfL -m 300 -o "$DESTINO/$ds.csv" "$url"; then
    echo "OK  $ds  $(wc -l < "$DESTINO/$ds.csv") filas"
  else
    echo "ERR $ds"; rm -f "$DESTINO/$ds.csv"
  fi
done
