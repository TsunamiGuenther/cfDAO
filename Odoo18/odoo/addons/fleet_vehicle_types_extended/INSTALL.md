# Installation und Verwendung

## Schnellstart

1. **Installation**
   ```bash
   # Kopiere das Modul in deinen addons Ordner
   cp -r fleet_vehicle_types_extended /path/to/your/odoo/addons/
   
   # Starte Odoo neu
   sudo systemctl restart odoo
   ```

2. **Modul aktivieren**
   - Gehe zu Apps → Apps aktualisieren
   - Suche nach "Fleet Vehicle Types Extended"
   - Klicke "Installieren"

3. **Verwendung**
   - Gehe zu Fleet → Konfiguration → Fahrzeugmodelle
   - Bei der Erstellung eines neuen Modells stehen jetzt 4 Fahrzeugtypen zur Verfügung:
     - Car (Auto)
     - Bike (Fahrrad) 
     - Truck (LKW)
     - Trailer (Anhänger)

## Funktionen nach der Installation

### Neue Fahrzeugtypen
- **Truck**: Für Lastkraftwagen und LKWs
- **Trailer**: Für Anhänger und Auflieger

### Erweiterte Partner-Felder
Im Partner-Formular (Fahrer) sind neue Felder verfügbar:
- "Plan To Change Truck" - Plant Wechsel des LKWs
- "Plan To Change Trailer" - Plant Wechsel des Anhängers

### Automatische Integration
- Alle Fleet-Reports enthalten automatisch die neuen Fahrzeugtypen
- Fahrerwechsel-Funktionen arbeiten mit allen Fahrzeugtypen
- Business-Logik ist vollständig erweitert

## Deinstallation

Falls du das Modul entfernen möchtest:

1. Gehe zu Apps → Installierte Apps
2. Suche "Fleet Vehicle Types Extended"
3. Klicke "Deinstallieren"

**Achtung**: Vor der Deinstallation solltest du sicherstellen, dass keine Fahrzeuge mit den Typen "Truck" oder "Trailer" mehr im System sind.
