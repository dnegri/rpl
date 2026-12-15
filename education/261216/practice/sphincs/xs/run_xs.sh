#!/usr/bin/env bash
# Practice B1: build every tableset the core decks read.
#   ./run_xs.sh             cycle-1 assemblies, the reflectors, then the cycle-2 assemblies
#   ./run_xs.sh A00 A01     only these assemblies
#   ./run_xs.sh refl        only the reflectors
set -euo pipefail
cd "$(dirname "$0")"
CYCLE1="A00 A01 A21 A45 A55 A65 B81 B82 BL1"
CYCLE2="BL2 E18 H42 I42 M18"
ids=${*:-$CYCLE1 refl $CYCLE2}   # cycle-1 cores can start before cycle-2 fuel is done

for id in $ids; do
  if [ "$id" = refl ]; then
    croma radial.yaml > radial.log
    hybrid.refl  --type CROMA --df auto --out radial.hbd radial.croma > radial.hybrid.log
    hybrid.refl  --type CROMA --df auto --hom on --out radial.hbd radial.croma > radial.hom.log
    croma axial.yaml > axial.log
    hybrid.axrefl --type CROMA --df auto --out axial.hbd axial.croma > axial.hybrid.log
    hybrid.axrefl --type CROMA --df auto --hom on --out axial.hbd axial.croma > axial.hom.log
  else
    croma $id.yaml > $id.log                                       # -> $id.croma
    hybrid $id.croma --out $id.hbd > $id.hybrid.log                # pin-wise tables
    hybrid $id.croma --hom on --adf on --out $id.hbd > $id.hom.log # nodal tables -> $id.hom.hbd
  fi
  echo "$id done ($SECONDS s)"
done
