# Practice B1 on Windows: build every tableset the core decks read.
#   .\run_xs.ps1             cycle-1 assemblies, the reflectors, then the cycle-2 assemblies
#   .\run_xs.ps1 A00 A01     only these assemblies
#   .\run_xs.ps1 refl        only the reflectors
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
$cycle1 = "A00","A01","A21","A45","A55","A65","B81","B82","BL1"
$cycle2 = "BL2","E18","H42","I42","M18"
$ids = if ($args.Count) { $args } else { $cycle1 + "refl" + $cycle2 }
$clock = [Diagnostics.Stopwatch]::StartNew()

function Invoke-Step($log, $exe) {
    & $exe @args *> $log
    if ($LASTEXITCODE -ne 0) { throw "$exe failed: see $log" }
}

foreach ($id in $ids) {
    if ($id -eq "refl") {
        Invoke-Step radial.log        croma radial.yaml
        Invoke-Step radial.hybrid.log hybrid.refl --type CROMA --df auto --out radial.hbd radial.croma
        Invoke-Step radial.hom.log    hybrid.refl --type CROMA --df auto --hom on --out radial.hbd radial.croma
        Invoke-Step axial.log         croma axial.yaml
        Invoke-Step axial.hybrid.log  hybrid.axrefl --type CROMA --df auto --out axial.hbd axial.croma
        Invoke-Step axial.hom.log     hybrid.axrefl --type CROMA --df auto --hom on --out axial.hbd axial.croma
    } else {
        Invoke-Step "$id.log"        croma "$id.yaml"
        Invoke-Step "$id.hybrid.log" hybrid "$id.croma" --out "$id.hbd"
        Invoke-Step "$id.hom.log"    hybrid "$id.croma" --hom on --adf on --out "$id.hbd"
    }
    "{0} done ({1:N0} s)" -f $id, $clock.Elapsed.TotalSeconds
}
