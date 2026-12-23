<div align="center">

<img src="docs/assets/readme-hero.jpg" alt="KI-generierte Illustration: Pakete auf einer Sortieranlage, ein Lieferwagen und ein Zug in einem Schweizer Alpental" width="100%">

# Azure AI Demo Hub für das Schweizer Postwesen

[English](README.md) · **Deutsch**

**Von der Zolldeklaration bis zur letzten Zustelltour: Wo kann Azure AI Fachleute im Schweizer Postwesen bei ihren Entscheiden unterstützen?**

![Azure AI und maschinelles Lernen](https://img.shields.io/badge/Azure-AI%20%26%20ML-12658D)
![Phase: Grundlage umgesetzt](https://img.shields.io/badge/Phase-Grundlage%20umgesetzt-28435E)
![Workshopsprachen](https://img.shields.io/badge/Workshops-DE%20%7C%20EN-087473)
![Ausschliesslich synthetische Demodaten](https://img.shields.io/badge/Demodaten-100%25%20synthetisch-32634F)

**[20 Ideen auf Deutsch](workshops/2026-12-22-postal-envisioning/README.de.md) · [20 ideas in English](workshops/2026-12-22-postal-envisioning/README.md)**

[Anwendungsfälle](use-cases/README.md) · [Anforderungen](docs/hub-requirements.md) · [Dokumentation](docs/README.md) · [Alle Workshops](workshops/README.de.md) · [Issues](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues)

</div>

> [!IMPORTANT]
> Dieses unabhängige Projekt stützt sich auf öffentliche Quellen zur **Schweizerischen Post** und zum Schweizer Postmarkt. Es ist kein offizielles Angebot der Post. Die Demos verwenden **ausschliesslich synthetische Daten**. Eine Fachperson prüft die Vorschläge der KI. Die Demos sind weder für den produktiven Einsatz noch für betriebliche Entscheide bestimmt.

## 📦 Ein Paket, drei Entscheidungen

Kurz vor Weihnachten kommt eine Onlinebestellung aus dem Ausland in die Schweiz. Auf dem Weg zum Empfänger stellen sich drei ganz unterschiedliche Fragen. Sie gehören zu den zehn Ideen aus dem ersten Workshop. **Es gibt noch keine lauffähigen Demos.**

| Station | Frage aus der Praxis | Was wir zeigen könnten |
| --- | --- | --- |
| [Importverzollung](workshops/2026-12-22-swiss-postal-ai/opportunities.de.md#2-importverzollung) | Gelten die CHF 40 pro Artikel oder für beide zusammen? | Die KI markiert die widersprüchlichen Angaben auf Rechnung und Deklaration. Die Fachperson entscheidet, ob eine Rückfrage nötig ist. |
| [Paketzentrum](workshops/2026-12-22-swiss-postal-ai/opportunities.de.md#1-paketspitzen) | Ein Lastwagen hat Verspätung. Welche Sendungen können heute noch weiterreisen? | Ein neuer Scan verändert die Mengenprognose. Die Disposition vergleicht ihre Optionen und sieht, warum eine Verlagerung in ein anderes Zentrum nicht mehr möglich ist. |
| [Kundendienst](workshops/2026-12-22-swiss-postal-ai/opportunities.de.md#3-nachforschung) | Die Sendungsverfolgung meldet «zugestellt». Der Empfänger hat nichts erhalten. Was nun? | Die Fachperson sieht beide Aussagen neben den geltenden Vorgaben und prüft den Antwortentwurf, bevor sie den nächsten Schritt festlegt. |

**Warum diese Fragen?** Die Post hat bereits über Mengenprognosen, Automatisierung und einen Sprachassistenten berichtet. Das [Quellenverzeichnis](workshops/2026-12-22-swiss-postal-ai/evidence.de.md) zeigt, was belegt ist. Die [Prioritäten aus dem Workshop](workshops/2026-12-22-swiss-postal-ai/README.de.md) helfen uns zu prüfen, wo ein Modell mehr leisten könnte als ein Formular, eine Regel oder eine Checkliste.

**Projektstand:** [Workshop 02](workshops/2026-12-22-postal-envisioning/README.de.md) erweitert die ersten zehn Fragen auf 20 Ideen. [Fünf Spezifikationen](use-cases/README.md) zeigen zwei Perspektiven: Der **Betrieb** untersucht Auffälligkeiten, plant für Paketspitzen und koordiniert Störungen. Der **Kundenservice** klärt Importfragen und bearbeitet bestrittene Zustellungen im Sprachdialog. Der Umfang der ersten Demo zur [Importverzollung](use-cases/uc-004-import-clarification.md) ist festgelegt. Die vier anderen sind Entwürfe. Noch ist keine Demo in Betrieb.

Die [gemeinsame Grundlage](docs/implementation/hub-foundation.md) ist umgesetzt. Die Startseite ist auf Deutsch, Französisch, Italienisch und Englisch verfügbar. Die Recherche ist öffentlich. Die Anwendung und ihre Schnittstellen sind Personen mit der Rolle «Presenter» vorbehalten. Siehe [Anleitung zum lokalen Start](src/backends/README.md#local-sign-in).

## 🗂️ Aufbau des Repositorys

Die Workshop-Unterlagen liegen auf Deutsch und Englisch vor. Die weiterführende technische Dokumentation ist auf Englisch.

| Ort | Inhalt |
| --- | --- |
| 📋 [use-cases/](use-cases/README.md) | Eine aktuelle Spezifikation pro Anwendungsfall mit fachlichem Ablauf und Umfang der Demo. |
| 🗃️ [backlog/](backlog/README.md) | Ideen für später, die wir erst nach einer bewussten Auswahl weiterverfolgen. |
| 🖥️ [src/frontends/](src/frontends/README.md) | Gemeinsame Benutzeroberfläche und separat lauffähige Demo-Oberflächen. |
| ⚙️ [src/backends/](src/backends/README.md) | Schnittstellen, Abläufe und Anbindung an Azure AI. |
| ☁️ [infra/](infra/README.md) | Azure-Infrastruktur als Code in Bicep, bereitgestellt mit `azd`. |
| 🧪 [data/synthetic/](data/synthetic/README.md) | Synthetische Beispieldaten und Eingaben für Demos und Tests. |
| 💡 [workshops/](workshops/README.de.md) | Recherche, priorisierte Ideen und Arbeitsunterlagen auf [Deutsch](workshops/README.de.md) und [Englisch](workshops/README.md). |
| 📚 [docs/](docs/README.md) | Übergreifende Dokumentation mit [Hub-Profil](docs/hub-profile.md), Architektur und Diagrammen. |
| 🧭 [docs/hub-requirements.md](docs/hub-requirements.md) | Anforderungen an alle Demos, etwa zu Sprachen, Anmeldung und Gestaltung, mit festen Kennungen wie `HUB-NNN`. |
| ⚖️ [docs/decisions/](docs/decisions/README.md) | Begründung von Entscheiden, die mehrere Demos betreffen, etwa zur Technologie oder zur Anmeldung. |
| 🗺️ [docs/implementation/](docs/implementation/README.md) | Ein Umsetzungsplan je Anwendungsfall mit Architektur, Azure-Diensten, KI-Konzept und Arbeitspaketen. |
| 🎫 [GitHub Issues](https://github.com/MSFT-CH-CAI-Dev-Projects/azure-ai-hub-swiss-postal-services/issues) | Ein übergeordnetes Issue pro Anwendungsfall mit Aufgaben je Arbeitspaket sowie Änderungsanträge und Fehlerberichte. Die Labels `uc-NNN` oder `hub` zeigen, was betroffen ist. |

## 🔁 So arbeiten wir

**Die Dateien beschreiben den vereinbarten Stand. In GitHub Issues organisieren wir die Arbeit.** Spezifikationen, Anforderungen, Entscheide und Umsetzungspläne liegen im Repository. Für Aufgaben, Änderungen und Fehler verlinken wir auf die entsprechenden Dokumente, statt sie zu kopieren ([Entscheid 0002](docs/decisions/0002-specs-in-repo-work-in-github-issues.md)).

```mermaid
flowchart LR
    A["💡 Workshop-Idee"] --> B["📋 Spezifikation<br/>Draft"]
    A -. später .-> F["🗃️ Ideenspeicher"]
    F -. aufnehmen .-> B
    B --> R["✋ Umfang bestätigen<br/>Scoped"]
    R --> P["✋ Umsetzungsplan"]
    P --> I["🎫 Issues und Aufgaben"]
    I --> D["🛠️ Umsetzung<br/>ein Pull Request pro Aufgabe"]
    D --> V["✋ Abnahme<br/>Implemented"]
    V -. spätere Änderung .-> C["🔄 Änderungsantrag"]
    C --> D
    H["🧭 Anforderungen und Entscheide"] --> P
```

1. **Idee festhalten.** Erste Notizen kommen in die [Workshops](workshops/README.de.md). Copilot prüft, ob die Idee schon abgedeckt ist. Für neue Anwendungsfälle erstellen wir eine [Spezifikation nach Vorlage](use-cases/_template.md) und ergänzen den [Katalog](use-cases/README.md). Ideen für später kommen in den [Ideenspeicher](backlog/README.md).
2. **Umfang festlegen.** Wir klären offene Fragen und prüfen, ob die Abnahmekriterien und synthetischen Fälle vollständig sind. Nach der Freigabe durch den Product Owner erhält die Spezifikation den Status `Scoped`. Bis zum Status `Implemented` ändern wir sie direkt, auch während der Umsetzung.
3. **Planen.** Der [Umsetzungsplan](docs/implementation/README.md) beschreibt Architektur, KI-Konzept, Auswertung und Arbeitspakete. Wir prüfen die Azure-Dienste anhand der aktuellen Dokumentation. Der Product Owner genehmigt den Plan. Übergreifende [Entscheide](docs/decisions/README.md) halten wir separat fest.
4. **Umsetzen.** Unter dem Issue «Implement UC-NNN» legen wir pro Arbeitspaket eine Aufgabe an. Jede Aufgabe erhält einen eigenen Branch und einen Pull Request, der die Aufgabe abschliesst.
5. **Prüfen und abschliessen.** Wir prüfen jedes Abnahmekriterium in der Standardsprache und einer weiteren Sprache aus jeder vorgesehenen Perspektive. Die Nachweise kommen ins übergeordnete Issue. Nach der Abnahme setzen wir den Status auf `Implemented`.
6. **Später ändern.** Für neues Verhalten nach der Umsetzung braucht es einen Änderungsantrag, etwa für ein zweites Demoszenario, bei dem das erste unverändert bleibt. Weicht die Demo von der Spezifikation ab, melden wir einen Fehler.

[Hub-weite Anforderungen](docs/hub-requirements.md) wie die Sprachauswahl oder die Beschränkung des Zugangs gehören nicht in einzelne Spezifikationen. Vor der ersten Demo schaffen wir die gemeinsame Grundlage für die Oberfläche, die Anmeldung und die Infrastruktur.

Wir verwenden dieselbe Kennung `uc-NNN` für Spezifikationen, Pläne, Issues, Labels und Testdaten. Übergreifende Arbeiten kennzeichnen wir mit `hub`. Kundennamen, interne Informationen und echte Daten gehören weder in Issues noch in Pull Requests.

## 🤖 Arbeiten mit GitHub Copilot

- [.github/copilot-instructions.md](.github/copilot-instructions.md) gilt für alle Aufgaben und verweist auf das Hub-Profil.
- [.github/instructions/](.github/instructions/) ergänzt je nach Ordner Regeln, etwa für Workshops, Benutzeroberflächen und Bicep.
- [.github/skills/](.github/skills/) beschreibt die Einrichtung des Hubs, die Auswertung von Workshops, die Prüfung auf doppelte Ideen, die Spezifikation und Umsetzung von Anwendungsfällen, Anforderungen, Änderungsanträge und die Gestaltung der Oberfläche.
- [.github/ISSUE_TEMPLATE/](.github/ISSUE_TEMPLATE/) und die [Vorlage für Pull Requests](.github/pull_request_template.md) sorgen für einheitliche Angaben.

Wenn sich die Arbeitsweise ändert, passen wir diese Dateien an.

**Empfohlene Einrichtung:**

- **VS Code:** Die empfohlenen Erweiterungen installieren. Die Azure-MCP-Erweiterung installiert auch das [Azure-Skills-Plugin](https://github.com/microsoft/azure-skills) mit Azure- und Foundry-Skills sowie den zugehörigen MCP-Servern. Die Server für Microsoft Learn und Playwright über [.vscode/mcp.json](.vscode/mcp.json) starten, damit Copilot die aktuelle Azure-Dokumentation prüfen und Demos im Browser testen kann.
- **Copilot CLI:** Das Azure-Skills-Plugin mit `/plugin marketplace add microsoft/azure-skills` und `/plugin install azure@azure-skills` installieren. Microsoft Learn und Playwright mit `/mcp add` anhand der Einstellungen in [.vscode/mcp.json](.vscode/mcp.json) hinzufügen.
- **Azure-Zugang:** Mit `az login` und `azd auth login` anmelden. Für die Azure-MCP-Server ist mindestens Node.js 18 erforderlich.

## 📄 Lizenz und Sicherheit

Das Projekt steht unter der [MIT-Lizenz](LICENSE). Sicherheitslücken bitte gemäss den [Sicherheitshinweisen](SECURITY.md) melden, nicht in einem öffentlichen Issue.
