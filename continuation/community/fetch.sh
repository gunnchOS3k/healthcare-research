#!/bin/sh
# Explicit, optional network path. Store national raw sources outside the private repository.
set -eu
dir="${1:?Supply a new directory for public downloads}"
mkdir -m 700 "$dir"
cd "$dir"
root=https://www2.census.gov/programs-surveys/acs
summary=$root/summary_file/2024/table-based-SF
for src in "$root/replicate_estimates/2024/data/5-year/140/B28001_18.csv.zip" "$root/replicate_estimates/2024/data/5-year/140/B28002_18.csv.zip" "$summary/data/5YRData/acsdt5y2024-b28001.dat" "$summary/data/5YRData/acsdt5y2024-b28002.dat" "$summary/documentation/Geos20245YR.txt" https://www2.census.gov/geo/docs/maps-data/data/gazetteer/2024_Gazetteer/2024_gaz_tracts_18.txt "$summary/data/5YRData/acsdt5y2024-b08201.dat" ; do
  echo "$src"
  curl --fail --silent --show-error --location --retry 2 --max-time 150 -O "$src" || echo "Failure $src"
done
shasum -a 256 ./*
