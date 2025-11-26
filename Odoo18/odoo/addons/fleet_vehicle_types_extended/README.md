# Fleet Vehicle Types Extended

## Beschreibung

Dieses Modul erweitert die Odoo Fleet-Anwendung um zusätzliche Fahrzeugtypen:
- **Truck** (LKW)
- **Trailer** (Anhänger)

## Features

### Neue Fahrzeugtypen
- Erweitert das `vehicle_type` Auswahlfeld um "Truck" und "Trailer"
- Unterstützt alle bestehenden Fleet-Funktionen für die neuen Fahrzeugtypen

### Erweiterte Partner-Funktionalität
- Neue Felder im Partner-Modell:
  - `plan_to_change_truck`: Plant Wechsel des LKWs
  - `plan_to_change_trailer`: Plant Wechsel des Anhängers

### Vollständige Integration
- Alle Business-Logik wurde erweitert um die neuen Fahrzeugtypen zu unterstützen
- Fahrerwechsel-Funktionen arbeiten korrekt mit allen Fahrzeugtypen
- Reports und Berichte enthalten die neuen Fahrzeugtypen

## Installation

1. Kopiere das Modul in den `addons` Ordner deiner Odoo-Installation
2. Starte Odoo neu oder aktualisiere die Modulliste
3. Gehe zu Apps und installiere "Fleet Vehicle Types Extended"

## Kompatibilität

- **Odoo Version**: 18.0
- **Abhängigkeiten**: fleet
- **Lizenz**: LGPL-3

## Verwendung

Nach der Installation stehen die neuen Fahrzeugtypen "Truck" und "Trailer" automatisch in folgenden Bereichen zur Verfügung:

1. **Fahrzeugmodelle**: Bei der Erstellung oder Bearbeitung von Fahrzeugmodellen
2. **Fahrzeuge**: Automatisch über das verknüpfte Modell
3. **Partner**: Neue Checkboxen für Wechselpläne
4. **Reports**: Alle Fleet-Reports unterstützen die neuen Typen

## Technische Details

Das Modul verwendet Odoos `selection_add` Mechanismus für eine saubere Erweiterung der bestehenden Auswahlfelder. Alle Änderungen sind abwärtskompatibel und beeinträchtigen nicht die bestehende Funktionalität.

## Support

Bei Fragen oder Problemen wende dich an den Modulentwickler.

## Changelog

### Version 18.0.1.0.0
- Initiale Version
- Hinzufügung von "Truck" und "Trailer" Fahrzeugtypen
- Erweiterte Partner-Felder für Wechselpläne
- Vollständige Integration in alle Fleet-Funktionen
