# Workshop 01 | Wo kann KI im Schweizer Postwesen helfen?

[English](README.md) · **Deutsch** · [Alle Workshops](../README.de.md)

**Fortsetzung:** [Workshop 02](../2026-12-22-postal-envisioning/README.de.md) ordnet alle zehn Ideen zu. Ausgewählt: 1 → [UC-003](../../use-cases/uc-003-peak-planning.md), 2 → [UC-004](../../use-cases/uc-004-import-clarification.md), 3 + 9 → [UC-005](../../use-cases/uc-005-delivery-dispute.md), 7 → [UC-002](../../use-cases/uc-002-sorter-investigation.md). Die Ideen 1 und 5 inspirierten auch [UC-001](../../use-cases/uc-001-incident-coordination.md). Der Ausfall des Etikettendienstes bleibt ein eigener Fall.

**22. Dezember 2026 · Recherche anhand öffentlicher Quellen, keine Kundeninterviews.** Diese Hypothesen sollen die Diskussion mit Fachleuten aus Betrieb, Produktmanagement, Softwareentwicklung und Data Science anregen. Sie sind weder ein vereinbarter Projektplan noch Aussagen über interne Systeme oder mögliche Einsparungen. Aus den öffentlichen Beispielen lässt sich keine Zustimmung der erwähnten Organisationen ableiten.

**Einstieg: Rückfragen bei der Importverzollung.** Eine unvollständige Deklaration kann die Verzollung blockieren. Wie erkennt eine Fachperson Widersprüche zwischen Dokumenten in verschiedenen Sprachen, ohne dieselbe Information zweimal anzufordern? Danach geht es um **Paketspitzen**. Am 2. Dezember 2025 verarbeitete die Schweizerische Post 1,3 Millionen Pakete. Sie hat bereits beschrieben, wie sie Mengenprognosen nutzt. Was kann die Disposition noch ändern, wenn eine verspätete Anlieferung die letzte Abfahrt gefährdet? Wir vergleichen zwei Alternativen mit dem unveränderten Plan und ändern dann während der Demo eine Annahme.

**Kurzfassung.** Die Briefmenge sinkt, während das Paketgeschäft wächst und die Margen knapp bleiben. Die Zustellqualität ist hoch. Wir schlagen deshalb vor, zuerst zwei Fragen zu prüfen: Welche Handlungsmöglichkeiten bleiben bei einer unerwarteten Paketspitze? Und wie lassen sich widersprüchliche Angaben bei der Importverzollung früh erkennen? Die Fachperson entscheidet. Die Prioritäten beruhen auf öffentlichen Quellen, nicht auf einem bestätigten Bedarf.

## Was die Quellen für die Auswahl bedeuten

- **Die Qualität sichern, wenn sich die Mengen verschieben.** Die Post meldete für das erste Halbjahr 2026 5,6 % mehr Pakete, 5 % weniger Briefe und 11 % weniger Einzahlungen am Schalter. Das Wachstum gleicht den Rückgang nicht aus. Für den Schweizer Markt sind Importe besonders wichtig. [Markt und Geschäftsentwicklung](evidence.de.md#markt-und-grundversorgung)
- **Keine allgemeine Zustellkrise unterstellen.** 2025 übertraf die Post bei beiden gemessenen Paketkategorien der inländischen Grundversorgung die Vorgaben. Eingaben bei der Aufsicht zeigen, welche Ausnahmen vorkommen, nicht wie häufig. Entscheidend ist der Aufwand pro schwierigem Fall. [Zustellqualität](evidence.de.md#markt-und-grundversorgung)
- **Bestehende Lösungen berücksichtigen.** Die Post berichtet über Prognosen, automatisierte Verzollung, Sortierroboter und einen Sprachassistenten. Jede Idee muss sich mit einer glaubwürdigen Alternative messen lassen, auch mit einer einfachen Regel oder einem Formular. [Bestehende Lösungen](evidence.de.md#betrieb-und-bestehende-lösungen)

## Welche Fragen wir zuerst klären sollten

Die [zehn Ideen im Detail](opportunities.de.md) beschreiben jeweils den Ablauf, mögliche Azure-Dienste, Gegenargumente und einen Vergleich. Das [Quellenverzeichnis](evidence.de.md) unterscheidet zwischen Angaben der Post, unabhängigen Befunden und technischer Machbarkeit. Der [Vergleich mit früheren Demos](reuse.de.md) betrachtet übertragbare Ansätze, keine Kundenlösungen.

| Idee | Frage und zuständige Fachperson | Priorität für die Abklärung /10 | E + I + R + G | Quellen |
| --- | --- | ---: | --- | --- |
| 2 | [Bei welchem Importbeleg braucht es eine Rückfrage?](opportunities.de.md#2-importverzollung) · Verzollungsfachperson | 8 | 3 + 2 + 2 + 1 | M1, P4, P5, P11 |
| 1 | [Was lässt sich vor der letzten Abfahrt noch umplanen?](opportunities.de.md#1-paketspitzen) · Paketdisposition | 8 | 2 + 3 + 2 + 1 | P1, P2, P3, T1 |
| 4 | [Wo könnte sich der Zugang zu Postdiensten verschlechtern?](opportunities.de.md#4-zugang-zu-postdiensten) · Netzplanung | 7 | 2 + 3 + 2 + 0 | M1–M4 |
| 3 | [Was tun, wenn die Sendungsverfolgung der Empfangsmeldung widerspricht?](opportunities.de.md#3-nachforschung) · Kundendienst | 6 | 2 + 2 + 1 + 1 | M1, P6 |
| 5 | [Was kann bei einem Ausfall des Etikettendienstes noch verschickt werden?](opportunities.de.md#5-versand-bei-systemausfall) · Störungsleitung | 6 | 2 + 2 + 1 + 1 | P7 |
| 8 | [Reichen die Unterlagen für die Schadenprüfung?](opportunities.de.md#8-schadenmeldung) · Schadenfachperson | 5 | 2 + 1 + 1 + 1 | P6, T2 |
| 6 | [Welche Lieferwagen könnten für die Hochsaison zu spät eintreffen?](opportunities.de.md#6-fahrzeugbeschaffung) · Flottenplanung | 5 | 2 + 2 + 1 + 0 | P8 |
| 7 | [Was hat sich an der Sortierlinie verändert?](opportunities.de.md#7-sortieranlage) · Instandhaltung | 5 | 1 + 2 + 1 + 1 | P1, P3 |
| 9 | [Lässt sich ein Anruf ohne wiederholte Angaben weitergeben?](opportunities.de.md#9-gesprächsübergabe) · Kontaktcenter | 4 | 1 + 2 + 1 + 0 | P6, P9 |
| 10 | [Wie können Partnerfilialen schwierige Fälle üben?](opportunities.de.md#10-training-in-partnerfilialen) · Schulungsleitung | 3 | 1 + 1 + 1 + 0 | M1, P7, P10 |

**So entsteht die Reihenfolge.** Wir addieren vier Einschätzungen. Weder der Entwicklungsaufwand noch der Schauwert der Demo fliessen ein. Die Kürzel entsprechen der englischen Fassung.

- **E – Beleglage (0–3):** keine Belege, verwandte Fähigkeit, dokumentierter Ablauf oder Wandel, nachgewiesenes Hindernis beim konkreten Entscheid. Eine Vorschrift allein oder Lieferverzögerungen ohne gemeldeten Engpass ergeben keine 3 Punkte.
- **I – Auswirkungen (0–3):** keine, lokale Nacharbeit, Verzögerung oder Kapazitätsengpass, Zielkonflikt im gesamten Netz bei einem Fehlentscheid.
- **R – Reichweite (0–2):** unbekannter Personenkreis, begrenztes Segment, zahlenmässig belegte breite Nutzung des zugrunde liegenden Prozesses. Die Reichweite sagt **nichts über die Häufigkeit von Ausnahmen** aus.
- **G – offene Lücke (0–2):** kein konkreter ungedeckter Bedarf, plausible zusätzliche Entscheidungshilfe, von Fachleuten bestätigter Bedarf. Keine Idee erhält hier 2 Punkte.

Bei gleicher Summe zählen zuerst die Beleglage, dann die offene Lücke. Sind beide gleich, teilen sich die Ideen den Rang. Die Nummern bezeichnen Ideen, keine Rangplätze oder Katalogprioritäten. Ein Punkt Unterschied ist wenig belastbar. Deckt eine bestehende Lösung **genau diesen Entscheid** bereits ab, entfällt die Idee unabhängig von der Punktzahl. Wir setzen weder Budget noch Zugang zu Betriebsdaten oder Standorten voraus.

## Was sich nach der kritischen Zweitprüfung geändert hat

| Ideen | Empfehlung nach der Gegenprüfung durch den Rubber-Duck-Agenten |
| --- | --- |
| 2, 1 | **Zuerst Fachleute befragen.** Bei Paketspitzen sinkt die Beleglage von 3 auf 2: Gemessen wurde die Menge, nicht die verpasste Abfahrt. Bei gleicher Punktzahl hat die Importverzollung wegen der belegten Blockade Vorrang. Prüfen, was Passar abdeckt und ob ein besseres Formular genügt. Bei der Planung den Nutzen der Prognose getrennt vom Nutzen der Optimierung beurteilen. |
| 4 | **Nicht als Einstieg wählen.** Die Reichweite erhält 2 Punkte. Ein Zusatznutzen gegenüber Kartenwerkzeugen ist aber nicht belegt. Der Netzumbau wurde bereits angekündigt. Nur auf Wunsch über die Erreichbarkeit sprechen, nicht über Standortschliessungen. |
| 3, 8, 9 | **Bei Bedarf ein drittes Gespräch führen.** Im Zentrum steht die bestrittene Zustellung, nicht ein Bot für die Sendungsverfolgung. Sprache kann als Eingabekanal dienen. Schäden sind ein eigener Prozess. Die Belegansicht liesse sich teilen, die Prüfkriterien nicht. |
| 5, 10 | **Dasselbe Störungsszenario nutzen.** Eine Entscheidungstabelle könnte besser abschneiden als KI. Ein eigenständiger Schulungsbedarf ist nicht belegt. |
| 6, 7 | **Bessere Belege verlangen.** Weder ein Fahrzeugmangel noch die Ausfallhäufigkeit der Sortieranlagen sind hier belegt. Eine eindrucksvolle Demo mit Messdaten allein reicht nicht. |

Synthetische Szenarien können Rechenfehler, unbelegte Aussagen und riskante Vorschläge sichtbar machen. Sie belegen weder die Prognosegüte im Betrieb noch Einsparungen oder Bedarf. Wir suchen Rückmeldungen aus der Praxis und öffentlich teilbare, aggregierte Vergleichswerte, niemals echte Betriebsdaten.

## Nächstes Gespräch, noch keine Umsetzung

1. Je eine Fachperson aus der Paketdisposition und der Importverzollung nach der letzten *Art* von Ausnahme fragen, ohne einen echten Fall zu teilen. Was lässt sich noch ändern, bis wann und mit wessen Zustimmung?
2. Welche bestehende Lösung, welche Zielvorgabe und welcher Ausgangswert eignen sich zum Vergleich? Würde ein besseres Formular oder eine bessere Übersicht genügen? Welcher Fehlalarm wäre am teuersten?
3. Jede Idee neu bewerten oder verwerfen. Zuerst die Abläufe auswählen, dann Perspektiven und Prüfrollen vereinbaren. Erst danach ausgewählte Ideen in den [Katalog](../../use-cases/README.md) aufnehmen.
