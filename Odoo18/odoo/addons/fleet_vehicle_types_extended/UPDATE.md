# UPDATE - Module Kompatibilität Fix

## Problem
Das Modul konnte nicht installiert werden, da ein Fehler auftrat:
```
TypeError: Model 'fleet.report' does not exist in registry.
```

## Ursache
Die Datei `models/fleet_report.py` versuchte, das Modell `fleet.report` zu erweitern, welches in Odoo 18 nicht existiert.

## Lösung
1. **Entfernt**: `models/fleet_report.py` - Da das Modell `fleet.report` nicht existiert
2. **Korrigiert**: `models/__init__.py` - Import für fleet_report entfernt
3. **Verifiziert**: Alle anderen Modelle verwenden korrekte Modellnamen:
   - ✅ `fleet.vehicle.model` (existiert)
   - ✅ `fleet.vehicle` (existiert) 
   - ✅ `res.partner` (existiert)

## Verfügbare Fleet Modelle in Odoo 18
- `fleet.vehicle`
- `fleet.vehicle.model`
- `fleet.vehicle.cost.report` (Read-only SQL View)
- `fleet.vehicle.log.contract`
- `fleet.vehicle.log.services`
- `fleet.vehicle.odometer`
- `fleet.vehicle.state`
- `fleet.vehicle.tag`
- `fleet.vehicle.model.brand`
- `fleet.vehicle.model.category`
- `fleet.service.type`
- `fleet.vehicle.assignation.log`

## Test Status
✅ Alle Python-Dateien kompilieren erfolgreich
✅ Modul sollte jetzt installierbar sein

## Funktionalität
Das Modul erweitert jetzt nur die Kernmodelle:
- **Vehicle Model**: Fügt Truck/Trailer Typen hinzu
- **Vehicle**: Erweitert Geschäftslogik für neue Typen
- **Partner**: Fügt Change-Plan Felder hinzu
