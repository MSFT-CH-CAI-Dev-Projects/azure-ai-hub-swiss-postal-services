# Zehn Entscheidungen, bei denen wir KI prüfen wollen

[English](opportunities.md) · **Deutsch** · [Prioritäten](README.de.md) · [Quellen](evidence.de.md) · [Übertragbare Ansätze](reuse.de.md)

Alle Beispiele sind hypothetisch. Wir verwenden ausschliesslich erfundene Standorte, Ereignisse, Dokumente, Bilder und Stimmen. Jedes Ergebnis soll die zugrunde liegenden Eingaben zeigen, Unsicherheit offenlegen und sich von der prüfenden Fachperson verwerfen lassen. Keine Live-Abfragen, kein Nachrichtenversand, keine Anlagensteuerung und keine Transaktionen. Die folgenden Vergleiche sollen Schwächen einer Idee aufdecken. Sie sind noch keine vereinbarten Abnahmekriterien.

## 1. Paketspitzen

**Bedarf.** Die Post setzt bereits Mengenprognosen ein. Schwieriger ist möglicherweise die Frage, welche Reaktion *nach* einem unerwarteten Ereignis noch machbar ist. Saisonale Spitzen, vernetzte Sortierzentren und Modernisierungsarbeiten machen die Kapazitätsplanung zu einem naheliegenden Thema (P1–P3). Die verspätete Anlieferung ist ein erfundenes Szenario, kein gemeldeter Vorfall.

**Demo.** In einem fiktiven Paketzentrum warten 900 Sendungen. Bis zur Abfahrt kann das Zentrum 1’200 verarbeiten. Erwartet werden weitere 200 bis 600. Somit bleiben zwischen 0 und 300 Sendungen übrig. Eine Verspätung steht also noch nicht fest. Ein neuer Scan verändert die Ausgangslage. Die Disposition vergleicht drei Optionen: abwarten, ein zusätzliches Zeitfenster für die Verarbeitung nutzen oder einen Teil der Sendungen in ein anderes Zentrum verlagern. Nun fällt dort die freie Kapazität weg. Die Verlagerung muss als Option verschwinden, selbst wenn das Modell sie zuvor empfohlen hat.

**KI und Grenzen.** Azure Machine Learning könnte die Eingangsmenge anhand von Kalenderdaten, früheren Mengen und neuen Ereignissen prognostizieren (T1). Eine separate Kapazitätsberechnung oder ein Optimierungsverfahren prüft Fahrzeiten, späteste Abfahrten und freie Kapazitäten am Zielort. Ein Foundry-Modell kann die Optionen erklären, erstellt aber nicht den Plan. Die Disposition entscheidet. Die Demo teilt weder Schichten ein noch schickt sie Fahrzeuge los.

**Gegenprobe.** Synthetische Spitzentage durchspielen, die nicht zum Training dienten. Zu jedem Zeitpunkt sind nur die bis dahin verfügbaren Informationen zugelassen. Zunächst mit Schätzungen für denselben Wochentag und demselben Optimierungsverfahren vergleichen, danach mit dem unveränderten Plan. Prognosefehler, Anteil der Werte innerhalb des Prognoseintervalls, verpasste Abfahrten und zusätzliche Transporte getrennt erfassen. Wenn beim Eintreffen des Hinweises keine Handlung mehr möglich ist, nützt die bessere Prognose nichts. Was kann die Disposition zu diesem Zeitpunkt tatsächlich noch ändern?

## 2. Importverzollung

**Bedarf.** Im Schweizer Markt nehmen die Importe zu. Unvollständige Deklarationen führen zu Rückfragen, obwohl es bereits automatisierte Verfahren gibt (M1, P4–P5). Hier geht es um Widersprüche in Ausnahmefällen, nicht um die Berechnung von Zollabgaben.

**Demo.** Auf einer fiktiven Deklaration steht «zwei Artikel, CHF 40». Die Rechnung weist zwei Artikel zu **je** CHF 40 aus. Die Verzollungsfachperson sieht beide markierten Stellen und den Entwurf einer Rückfrage: «Beziehen sich die CHF 40 auf einen Artikel oder auf beide zusammen?» Im zweiten Fall stimmen die Summen überein. Es gibt keine Rückfrage. Bei einer Teilsendung ohne Packliste bleibt die Zuordnung offen.

**KI und Grenzen.** Azure Document Intelligence soll Mengen, Währungen und Summen aus unterschiedlich gestalteten, mehrsprachigen Belegen auslesen und die Fundstellen auf den Seiten zeigen. Feste Regeln prüfen die Rechnung und die Vergleichbarkeit der Währungen. Wir vergleichen eine Textvorlage mit einem optionalen Foundry-Entwurf in der gewählten Sprache. Die Fachperson prüft die Belege und entscheidet über das weitere Vorgehen. Die KI legt weder Zollwert, Zolltarifnummer noch Abgaben fest. Sie stellt keinen Betrug fest und gibt keine Sendung frei.

**Gegenprobe.** Mit einem Formular mit Pflichtfeldern und Rechenprüfung vergleichen. Übersehene Widersprüche, unnötige Rückfragen und unbelegte Feldwerte nach Sprache und Scanqualität zählen. Fehlen Angaben des Absenders, statt dass die Auslegung des Dokuments Schwierigkeiten bereitet, ist eine bessere Datenerfassung sinnvoller. Welche Abweichungen führen zu wiederholten Kontakten? Welche erkennen vorgelagerte Systeme oder das neue Warenverkehrssystem Passar schon heute (P11)? Liegt überhaupt eine separate Rechnung zum Abgleich vor?

## 3. Nachforschung

**Bedarf.** Bei der Zustellung gibt es Ausnahmefälle. Weder die landesweite Pünktlichkeit noch die Eingaben bei der Aufsicht zeigen, wie viel Zeit der Kundendienst dafür benötigt (M1, P6).

**Demo.** Eine Fachperson vergleicht den Verlauf der Sendung mit einer Nachricht des Empfängers. Die KI markiert den Satz, in dem der Empfänger bestätigt, die Sendung nicht erhalten zu haben. Feste Regeln prüfen, ob das Zustellereignis fehlt, die publizierte Zustellfrist um mehr als zwei Tage überschritten ist und eine Bestätigung des Nichterhalts vorliegt. Steht in der Sendungsverfolgung «zugestellt», obwohl der Empfänger widerspricht, zeigt die Demo den Widerspruch und gibt den Fall zur Abklärung weiter. Sie meldet nicht «Paket verloren». Die Fachperson prüft den Antwortentwurf.

**KI und Grenzen.** Azure AI Search sucht die zutreffenden Vorgaben. Ein Foundry-Modell fasst den Fall zusammen. Zeitstempel und Regeln bestimmen, welche Voraussetzungen fehlen, nicht der generierte Text. Die Demo eröffnet keine Nachforschung und verspricht keine Entschädigung.

**Gegenprobe.** Mit Sendungsverfolgung und Checkliste vergleichen. Unbelegte Aussagen, übersehene Widersprüche und die Zeit bis zum richtigen nächsten Schritt messen. Geht es meist nur um den Sendungsstatus, genügt die Selbstbedienung. Welche Angaben müssen Mitarbeitende heute noch selbst zusammentragen?

## 4. Zugang zu Postdiensten

**Bedarf.** Die Nachfrage am Schalter verändert sich, die Grundversorgung bleibt kostspielig. Die Post erfüllte die Vorgaben zur Erreichbarkeit und kündigte einen Netzumbau an. Uns interessieren lokale Folgen, die im Durchschnitt untergehen könnten. Wir unterstellen keinen Verstoss und empfehlen keine Schliessungen (M1–M4).

**Demo.** Die Netzplanung vergleicht in einer fiktiven ländlichen Region kürzere Öffnungszeiten mit zusätzlichen Kapazitäten bei Partnerfilialen. Sie untersucht Nachfrage, Wegzeiten und Wartezeiten pro Gebiet und berücksichtigt Haushalte, die auf Angebote vor Ort angewiesen sind. In einem Dorf verlängert sich der Weg, obwohl sich der regionale Durchschnitt verbessert.

**KI und Grenzen.** Azure Machine Learning schätzt die Nachfrage je Kanal. Feste Berechnungen zeigen, wie sich Wegzeiten und die Verfügbarkeit der Dienste verändern. Wir vergleichen mehrere Annahmen zum Kanalwechsel, darunter auch den Fall, dass niemand auf digitale Angebote umsteigt. Die Netzplanung beurteilt die Varianten. Die Demo entscheidet weder über Schliessungen noch über Ansprüche oder die Einhaltung gesetzlicher Vorschriften.

**Gegenprobe.** Mit einer statischen Karte der Einzugsgebiete und unveränderter Nachfrage vergleichen. Neben den Kosten prüfen wir die am schlechtesten versorgten Gebiete und den Einfluss der Annahmen. Hängt das Ergebnis ausschliesslich von erfundenen Annahmen zum Kanalwechsel ab, zeigen wir die Unsicherheit statt einer Rangliste der Standorte. Welche Dienste müssen erreichbar bleiben?

## 5. Versand bei Systemausfall

**Bedarf.** Je nach Produkt und Kundengruppe gelten andere Ersatzverfahren (P7). Ob deren Anwendung unter Zeitdruck Schwierigkeiten bereitet, ist offen.

**Demo.** Ein simulierter Ausfall des Etikettendienstes betrifft zwei dringende Geschäftssendungen. Für die erste ist ein Reservebarcode zulässig. Die zweite muss warten, weil eine elektronische Datenübermittlung vorgeschrieben ist. Während die Mitteilung entsteht, ändert sich der Störungsstatus. Die verantwortliche Person sieht die betroffenen Aufträge und prüft die aktualisierten Hinweise in mehreren Sprachen.

**KI und Grenzen.** Azure AI Search ruft die passende Version der Verfahrensanweisung ab. Feste Produktregeln grenzen die zulässigen Alternativen ein. Ein Foundry-Modell formuliert einheitliche Hinweise mit Quellenangaben. Veraltete oder widersprüchliche Anweisungen verhindern einen Entwurf. Die Demo verändert keine Versandsysteme und veröffentlicht nichts automatisch.

**Gegenprobe.** Die Richtigkeit der Hinweise und die Zeit bis zur Aktualisierung mit einer Entscheidungstabelle und Textvorlagen vergleichen. Bei wenigen, stabilen Ausnahmen reicht die Tabelle allein. Wer hält die Anweisung aktuell?

## 6. Fahrzeugbeschaffung

**Bedarf.** Intensive Nutzung, Sonderausstattung und ein begrenztes Angebot erschweren die Beschaffung. Der Flottendienstleister gibt jedoch an, den Bedarf zu decken (P8).

**Demo.** Die Flottenplanung vergleicht die erwarteten Liefertermine der Fahrzeuge mit dem saisonalen Bedarf. Azure Machine Learning schätzt anhand erfundener Bestellverläufe, in welchem Zeitraum die Lieferwagen eintreffen. Regeln schliessen Fahrzeuge aus, denen die erforderliche Ausstattung fehlt. Eine verzögerte Teillieferung verschiebt den möglichen Engpass. Die Fachperson vergleicht den Einsatz von Reservefahrzeugen mit einem angepassten Lieferplan. Sie entscheidet selbst. Die Demo löst weder Bestellungen aus noch beurteilt sie die Verkehrstauglichkeit.

**Gegenprobe.** Engpasswarnungen und Fehlalarme mit einer Planung anhand zugesagter Liefertermine plus Zeitreserve vergleichen. Bei neuen Fahrzeugmodellen oder wenigen Bestellungen können historische Schätzungen unbrauchbar sein. Würde eine frühere Warnung die Beschaffungsmöglichkeiten ändern?

## 7. Sortieranlage

**Bedarf.** In automatisierten Zentren greifen viele Komponenten ineinander (P1, P3). Die Quellen belegen keine häufigen Ausfälle.

**Demo.** Eine Fachperson der Instandhaltung sieht, dass die Wartezeiten an einer fiktiven Sortierlinie steigen. Azure Machine Learning vergleicht die Verteilung der Taktzeiten bei ähnlicher Auslastung und Paketzusammensetzung. Ein Foundry-Modell verknüpft Auffälligkeiten mit dem betreffenden Zeitraum und den Wartungsnotizen. In einer Variante erklärt ein veränderter Paketmix die Verlangsamung. In einer anderen fehlen Sensordaten für eine belastbare Aussage. Die Fachperson entscheidet, ob sie der Sache nachgeht. Die Demo stellt keine Diagnose, startet die Anlage nicht neu und gibt sie nicht frei.

**Gegenprobe.** Bei simulierten Störungen und normalen Spitzen mit festen Schwellenwerten vergleichen. Wie viel früher fällt die Abweichung auf? Wie viele Fehlalarme gibt es pro Schicht? Erklärt die vorhandene Überwachung die Abweichung bereits, entfällt die Idee. Welche Messdaten stehen unabhängig von den Alarmen des Herstellers zur Verfügung?

## 8. Schadenmeldung

**Bedarf.** Meldekanäle bestehen bereits (P6). Offen ist, ob die Mitarbeitenden beim ersten Kontakt genügend verwertbare Belege erhalten.

**Demo.** Azure Content Understanding könnte einer fiktiven Schadenmeldung die Aufnahmen von Verpackung, Polsterung und Inhalt zuordnen. Fehlt eine Ansicht oder ist sie unscharf, weist die Demo darauf hin, statt daraus einen Schaden abzuleiten. Eine Schadenfachperson prüft den Entwurf einer Rückfrage. Keine Beurteilung von Haftung, möglichem Fehlverhalten oder Entschädigung. Auch die Forschung zum Vergleich mit Referenzbildern (T2) rechtfertigt solche Schlüsse nicht.

**Gegenprobe.** Mit einer schrittweisen Fotoanleitung ohne KI vergleichen. Unnötige Wiederholungen und übersehene Bildlücken zählen. Liegt es wirklich an der Bildqualität, dass Rückfragen nötig sind, oder fehlt etwas anderes? Diesen Ablauf von der Nachforschung nach einer verlorenen Sendung ohne Fotos trennen.

## 9. Gesprächsübergabe

**Bedarf.** Ein Sprachassistent ist bereits im Einsatz (P9). Dass Anrufende bei der Weiterleitung Angaben wiederholen müssen, ist eine Vermutung, kein Befund.

**Demo.** In einem erfundenen, vorbereiteten Gespräch mit Voice Live korrigiert die anrufende Person mitten im Satz eine Referenznummer. Der Assistent liest die Nummer zur Bestätigung vor. Die Fachperson sieht bestätigte und offene Punkte mit Verweisen auf die jeweiligen Gesprächsstellen. Bei unklaren Ziffern unterbleibt die Abfrage. Die Demo speichert keine Aufnahme und leitet den Anruf nicht tatsächlich weiter. Die Fachperson entscheidet über das weitere Vorgehen.

**Gegenprobe.** Für jede Sprache mit der manuellen Eingabe in ein Formular vergleichen. Korrekturen der Transkription, wiederholte Fragen und Abfragen mit falscher Referenz zählen. Dialekte separat testen, bevor eine Unterstützung zugesagt wird. Gibt es kein eigenständiges Übergabeproblem, genügt Sprache als optionale Eingabe für Idee 3.

## 10. Training in Partnerfilialen

**Bedarf.** Das grosse Partnernetz und bestehende Schulungen machen Übungssituationen plausibel, belegen aber keine Wissenslücke (M1, P10).

**Demo.** Die Schulungsleitung wählt ein fiktives Kundengespräch in einer Filiale während einer Versandstörung (P7). Voice Live oder ein Textdialog übernimmt die Kundenrolle. Azure AI Search liefert die aktuelle Verfahrensanweisung. Die Schulungsleitung sieht Gesprächszitate neben der jeweiligen Regel und kann die Rückmeldung verwerfen. Keine Benotung von Mitarbeitenden, keine Persönlichkeitsprofile und keine Personalentscheide.

**Gegenprobe.** Die Schulungsleitung vergleicht ausgelassene Verfahrensschritte mit einem Rollenspiel nach Drehbuch. Ist ein Avatar die einzige Neuerung, entfällt die Idee. Das Szenario aus Idee 5 wiederverwenden, statt ein zweites Regelwerk aufzubauen.
