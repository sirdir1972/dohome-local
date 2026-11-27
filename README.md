# DoHome Local für Home Assistant

DoHome Local bindet DoHome-WLAN-Steckdosen vom Typ `_DT-PLUG` als Schalter in Home Assistant ein. Du kannst die Steckdose lokal ein- und ausschalten und in Automationen verwenden. Home Assistant liest den Zustand alle zehn Sekunden aus. Änderungen über die Taste an der Steckdose werden beim nächsten Abruf übernommen. Die Kommunikation läuft direkt über UDP und kommt ohne DoHome-App, Cloud-Konto und HomeKit aus.

## Installation

1. Kopiere den Ordner `custom_components/dohome_local` in das Konfigurationsverzeichnis von Home Assistant. Bei Home Assistant OS liegt die Datei anschließend unter `/config/custom_components/dohome_local/manifest.json`.
2. Starte Home Assistant neu.
3. Öffne **Einstellungen → Geräte & Dienste → Integration hinzufügen** und suche nach **DoHome Local**.
4. Gib die lokale IPv4-Adresse der Steckdose ein. Du findest sie in der Geräteliste deines Routers. Home Assistant ermittelt die Geräte-ID selbst und legt einen Schalter an.

Für ein Update kopierst du die neue Version in denselben Ordner und startest Home Assistant neu. Die vorhandene Einrichtung bleibt erhalten.

## Fehlerbehebung

- **DoHome Local fehlt in der Suche.** Prüfe, ob `manifest.json` direkt in `custom_components/dohome_local` liegt. Starte danach Home Assistant neu.
- **Die Einrichtung meldet keine Antwort.** Prüfe die IP-Adresse und ob die Steckdose Strom hat. Home Assistant muss die Steckdose auf UDP-Port 6091 erreichen können. Bei der Einrichtung muss auch der lokale UDP-Port 6091 auf dem Home-Assistant-System verfügbar sein.
- **Die Steckdose ist später nicht verfügbar.** Prüfe im Router, ob sie eine neue IP-Adresse bekommen hat. Eine DHCP-Reservierung im Router hält die Adresse stabil.

Das UDP-Protokoll ist in der ursprünglichen [DoHome-Komponente von SmartArduino](https://github.com/SmartArduino/DoHome/tree/master/DoHome_HassAssistant_Component) dokumentiert.
