# Workshop 02 | Was könnten Postteams mit Azure AI erreichen?

[English](README.md) · **Deutsch** · [Alle Workshops](../README.de.md) · [Quellen aus Workshop 01](../2026-12-22-swiss-postal-ai/evidence.de.md)

**22. Dezember 2026 · Ideen für die Diskussion, kein Projektplan der Post.** Die 20 Ideen schliessen die zehn früheren Forschungsfragen ein. Es sind nicht 20 zusätzliche Projekte. Die Nummern gelten nur in diesem Workshop. Die letzte Spalte verweist auf die Ideen aus Workshop 01 (W1) und die ersten fünf Entwürfe. Ein Strich bedeutet, dass es keine direkte Entsprechung gab. Die übrigen Ideen bleiben zur Diskussion offen.

**Bewertung.** Die Punktzahl von 0 bis 10 schätzt das Demopotenzial ein. Geschäftliche Relevanz (30 %), Neuheitswert (25 %), Vielfalt der Azure-Funktionen (20 %), Anschaulichkeit (15 %) und Wiederverwendbarkeit (10 %) dienen als Orientierung, nicht als Renditenachweis. Die [erste Bewertung](../2026-12-22-swiss-postal-ai/README.de.md) berücksichtigt die öffentliche Beleglage. Die [Katalogpriorität](../../use-cases/README.md) schätzt den Bedarf für den enger gefassten Ablauf ein. Eine hohe Demobewertung belegt keinen ungedeckten Bedarf.

**Beleglage:** **D** dokumentierter Kontext oder Schwierigkeit (Quellenkürzel aus W1), **A** Analogie zu einem [geprüften Ansatz](../2026-12-22-swiss-postal-ai/reuse.de.md), **V** Zukunftsidee. Alle Eingaben sind erfunden. Modelle unterstützen, Menschen entscheiden. Die Technologien sind Vorschläge.

| Idee | Demo /10 | Eingabe → Verarbeitung → Ergebnis zur Prüfung | Grundlage · frühere Idee · Entwurf |
| --- | ---: | --- | --- |
| 01 Störungsmanagement | 10 | Störungsmeldung, betroffene Abfahrten und freie Kapazitäten → Foundry-Agenten vergleichen Massnahmen anhand fester Regeln → die Einsatzleitung prüft den überarbeiteten Plan und die Mitteilung. | A · W1 1, 5 (verwandt) · [UC-001](../../use-cases/uc-001-incident-coordination.md) |
| 02 Digitaler Zwilling eines Paketzentrums | 10 | 3D-Modell, Paketströme und simulierte Messwerte → einen Ausfall bei 35 % mehr Anlieferungen simulieren → die Planung vergleicht Rückstaus. Kein validiertes Abbild einer echten Anlage. | V · — |
| 03 Vorausschauende Wartung und Fehlerdiagnose | 9 | Motordaten, Durchsatz und Wartungsnotizen → Referenzlauf vergleichen und Abweichungen untersuchen → die Instandhaltung prüft mögliche Erklärungen. Zuerst die Diagnose, keine Prognose der Restlebensdauer. | A · W1 7 · [UC-002](../../use-cases/uc-002-sorter-investigation.md) |
| 04 Importverzollung | 9 | Deklaration, Rechnung und Zahlungsbeleg → mehrsprachige Felder auslesen und Summen prüfen → eine Fachperson beurteilt Widersprüche und eine mögliche Rückfrage. | D (P4, P5, P11) · W1 2 · [UC-004](../../use-cases/uc-004-import-clarification.md) |
| 05 Mengen- und Kapazitätsplanung | 9 | Frühere Mengen, Kalender, Scans und freie Kapazitäten → mit Azure Machine Learning eine Bandbreite prognostizieren und Varianten prüfen → die Disposition beurteilt mögliche Rückstände und Optionen. | D (P1, P2) · W1 1 · [UC-003](../../use-cases/uc-003-peak-planning.md) |
| 06 Dynamische Zustelltouren | 9 | Stopps, Zeitfenster, Strassensperre und Fahrzeuggrenzen → Fahrzeiten schätzen und zulässige Touren optimieren → die Disposition vergleicht Karten, Distanzen und verspätete Stopps. | D (P2, nur Planung) · — |
| 07 Mehrsprachiger Sprachassistent | 9 | Vorbereitete Anrufe mit Unterbrechungen und Korrekturen → Voice Live liest Referenzen vor und bereitet die Übergabe vor → der Kundendienst prüft offene Angaben. Dialekte separat testen. | D (P9, Sprachassistent existiert) · W1 9 · [UC-005](../../use-cases/uc-005-delivery-dispute.md) |
| 08 Paketschäden | 9 | Bilder von Paket und Polsterung sowie Schadenmeldung → sichtbare Veränderungen und fehlende Ansichten erkennen → die Fachperson fordert bessere Belege an, ohne die Haftung abzuleiten. | D (P6, T2) · W1 8 |
| 09 Sprachassistent im Aussendienst | 9 | Die Zustellperson diktiert ein Zugangshindernis und ergänzt einen Scan → Vorgaben suchen und Angaben strukturieren → die Zustellperson korrigiert den Entwurf. Kein eingehender Kundenanruf. | A · — |
| 10 Sendungsnachforschung | 8 | Scanverlauf und Empfangsmeldung → zeitlichen Ablauf und Voraussetzungen prüfen → der Kundendienst prüft Widerspruch und Antwort. Derselbe Fall wie bei 07. | D (M1, P6) · W1 3 · [UC-005](../../use-cases/uc-005-delivery-dispute.md) |
| 11 Gesprächspartner für die Geschäftsleitung | 8 | Fiktive Investitionsunterlagen → Annahmen und Gegenargumente im Sprachdialog mit Seitenverweisen prüfen → die Führungskraft genehmigt eine persönliche Notiz, keine Anlageempfehlung. | A · — |
| 12 Laden der Elektroflotte | 8 | Ladestände, Tourenbedarf, ausgefallene Ladepunkte und Leistungsgrenzen → Bedarf prognostizieren und Ladepläne vergleichen → die Depotplanung prüft Einsatzbereitschaft und Lastspitzen. | V (P8 belegt nur die Flotte) · — |
| 13 Lagerbestände | 8 | Regalbilder, Bestände und Bestellungen → Soll und Ist vergleichen und Bedarf prognostizieren → das Lagerteam prüft Nachzählungen und alternative Lagerplätze. | V · — |
| 14 Rollenspiel in der Filiale | 8 | Vorgaben, Sprache und schwierige Anfrage → ein Avatar spielt die Kundenrolle, die KI ordnet Gesprächsstellen einem Leitfaden zu → die Schulungsleitung prüft Lernhinweise, keine Benotung. | A · W1 10 |
| 15 Simulation des Postnetzes | 8 | Erfundenes Bevölkerungsprofil, Standorte, Öffnungszeiten und Kosten → Nachfrage nach Kanal modellieren und Wegzeiten berechnen → die Netzplanung vergleicht die Erreichbarkeit in schwächer versorgten Gebieten, keine Schliessungsentscheide. | D (M1–M4) · W1 4 |
| 16 Infrastrukturinspektion | 8 | Wiederholte Aufnahmen von Paketautomaten, Rampen oder Gebäuden → vergleichbare Ansichten zuordnen und Änderungen markieren → eine Fachperson prüft Auffälligkeiten, keine Sicherheitsfreigabe. | A · — |
| 17 Softwaremodernisierung | 8 | Fiktive Tarifanwendung, Schnittstellen und Tests → Programmieragenten erklären Abhängigkeiten und schlagen einen Umbau vor → das Entwicklungsteam prüft Codeänderungen und Regressionstests. | V · — |
| 18 Kundenfeedback | 7 | Erfundenes mehrsprachiges Feedback aus Rezensionen, Umfragen und Chats → Themen gruppieren und Veränderungen erkennen → Produktteams prüfen Trends und Textstellen, keine unterstellten Ursachen. | V · — |
| 19 IT-Störungen | 7 | Ausfall des Etikettendienstes, Tickets und Anweisungen → Meldungen bündeln und produktspezifische Ersatzverfahren anwenden → der Support prüft betroffene Dienste und Mitteilungen. Anders als bei 01 geht es um eine digitale Abhängigkeit. | D (P7) · W1 5 |
| 20 Fahrzeugbeschaffung | 6 | Bestellungen, Liefertermine, Ausmusterungen und Bedarf → Lieferfenster schätzen → die Flottenplanung vergleicht Reserven und mögliche Engpässe, keine Ladepläne. | D (P8, kein belegter Mangel) · W1 6 |

## Auswahl und mögliche Azure-Komponenten

**Ausgewählt:** 01, 03, 04 und 05 sind eigenständige neue Abläufe. 07 ist der sprachliche Einstieg in 10, keine zweite Nachforschung. Bisher gab es dafür keine Spezifikationen. **Auswahl offen:** 02, 06, 08, 09 und 11–20 sind 14 weitere Kandidaten ohne Umsetzungszusage. Nach den ersten Prüfungen wieder aufgreifen, nicht als verworfen oder langfristig zurückgestellt betrachten.

| Ideen | Mögliche Technologie | Aussagekräftiger Vergleich |
| --- | --- | --- |
| 01, 11, 19 | Agenten in Microsoft Foundry und Azure AI Search | Lässt sich eine geänderte Annahme schneller nachvollziehen als mit Checkliste und Suche? |
| 02, 05, 06, 12, 15, 20 | Azure Machine Learning für Mengen- oder Zeitschätzungen, Azure Maps für geografische Szenarien | Dieselbe Simulation oder Optimierung mit einfachen historischen Schätzwerten durchspielen. Das Modell darf keine Vorgaben ausser Kraft setzen. |
| 03, 08, 13, 16 | Rechenwerkzeuge oder Bildanalysemodelle in Foundry mit vergleichbaren früheren Messwerten oder Ansichten | Kann die Fachperson eine Veränderung von einem Sensorfehler oder einem anderen Kamerawinkel unterscheiden? |
| 04, 10, 18 | Azure AI Document Intelligence für Scans, Azure AI Search und Sprachmodelle für Belege | Mit Pflichtfeldern, Ereignisfiltern oder Stichwortsuche vergleichen. Prüfen, was bei fehlenden Belegen passiert. |
| 07, 09, 14 | Azure AI Speech oder Voice Live, optional ein Schulungsavatar | Dasselbe Gespräch als Text wiedergeben. Bleibt eine Korrektur im Sprachdialog erhalten? |
| 17 | Programmieragent mit fiktiver Anwendung und isolierter Azure-Testumgebung | Vor der Annahme einer Änderung das Verhalten mit den Tests der unveränderten Anwendung vergleichen. |

## Ein Vorfall, verschiedene Blickwinkel

In einem fiktiven Zentrum prognostiziert **05** eine Paketspitze. **02** könnte den Rückstau zeigen. **03** untersucht eine Sensorabweichung. Nur eine Fachperson bestätigt einen Kapazitätsverlust. **01** koordiniert Transporte, Personal und Mitteilungsentwürfe. **06** könnte die neuen Touren zeigen, **11** einen Lagebericht für die Geschäftsleitung. Bei **07 + 10** prüft der Kundendienst eine separate bestrittene Zustellung. Die Störung beweist nicht, was mit einem einzelnen Paket passiert ist. **04** funktioniert unabhängig davon als Beispiel an der Grenze.

Für die erste Auswahl zählen **fünf unterschiedliche Entscheide**, nicht die fünf höchsten Punktzahlen. Eine 3D-Simulation braucht ein glaubwürdiges Modell, bevor die visuelle Wirkung eine eigene Demo rechtfertigt. Sprachdialog und Sendungsverfolgung teilen sich einen Fall. Wir übernehmen die Idee der Zeitachse, Belegansicht und Freigabe, keine Daten oder Materialien anderer Projekte. Jede Idee soll sich mit einer einfachen Alternative messen lassen und einen Fall zeigen, in dem das System anhalten muss.
