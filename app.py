"""Kür (KI-gestützt): Oberfläche für die Sammelbestellung im Vereinsshop.

Start im obersten Projektordner:  streamlit run app.py
"""

from pathlib import Path

import streamlit as st

from bestelo.fehler import BesteloError
from bestelo.kunden import Verein
from bestelo.produkte import Produkt
from bestelo.kuer.sammelbestellung import Sammelbestellung
from bestelo.kuer.spende import spende_durch_aufrunden
from bestelo.zahlung import Kreditkarte, Rechnung, Zahlungsmittel

SORTIMENT_PFAD = Path(__file__).parent / "bestelo" / "daten" / "sortiment_verein.csv"
SPENDENZWECK = "Jugendabteilung"


def neue_sammelbestellung() -> Sammelbestellung:
    """Legt eine leere Sammelbestellung für den Demo-Verein an."""
    verein = Verein(1003, "SV Musterstadt", "info@sv-musterstadt.de", "VR 1234")
    return Sammelbestellung(verein)


def als_tabelle(kopf: list[str], zeilen: list[list[str]]) -> str:
    """Baut eine Markdown-Tabelle (ohne pyarrow, das Windows blockieren kann)."""
    linien = ["| " + " | ".join(kopf) + " |",
              "|" + " --- |" * len(kopf)]
    for zeile in zeilen:
        linien.append("| " + " | ".join(zeile) + " |")
    return "\n".join(linien)


# Streamlit startet das Skript bei jedem Klick neu.
# Was erhalten bleiben soll, liegt darum in st.session_state.
if "sammel" not in st.session_state:
    st.session_state.sammel = neue_sammelbestellung()
sammel: Sammelbestellung = st.session_state.sammel
sortiment = Produkt.aus_csv_datei(SORTIMENT_PFAD)

st.title("Vereinsshop – Sammelbestellung")
st.caption(f"Bestellt wird über {sammel.verein.name} "
           f"mit {sammel.verein.rabattsatz():.0%} Vereinsrabatt.")

# ---------- 1. Wünsche sammeln ----------
if not sammel.ist_bestellt:
    st.subheader("Wunsch hinzufügen")
    with st.form("wunsch", clear_on_submit=True):
        mitglied = st.text_input("Name des Mitglieds", key="mitglied")
        produkt = st.selectbox(
            "Artikel", sortiment,
            format_func=lambda p: f"{p.bezeichnung} – {p.bruttopreis:.2f} €")
        menge = st.number_input("Menge", min_value=1, value=1, step=1)
        if st.form_submit_button("Hinzufügen"):
            try:
                sammel.hinzufuegen(mitglied, produkt, int(menge))
            except (ValueError, BesteloError) as fehler:
                st.error(str(fehler))

# ---------- 2. Übersicht ----------
st.subheader("Wünsche")
if len(sammel) == 0:
    st.info("Noch keine Wünsche.")
else:
    st.markdown(als_tabelle(
        ["Mitglied", "Artikel", "Menge", "Brutto"],
        [[mitglied, produkt.bezeichnung, str(menge),
          f"{produkt.bruttopreis * menge:.2f} €"]
         for mitglied, produkt, menge in sammel.positionen()]))

# ---------- 3. Bestellen ----------
if not sammel.ist_bestellt and len(sammel) > 0:
    if st.button("Sammelbestellung abschicken", type="primary"):
        sammel.bestellen()
        st.rerun()

# ---------- 4. Ergebnis der Bestellung ----------
if sammel.bestellung is not None:
    bestellung = sammel.bestellung
    st.success(f"Bestellung {bestellung.bestellnummer} wurde angelegt.")
    spalten = st.columns(4)
    spalten[0].metric("Netto", f"{bestellung.netto_summe:.2f} €")
    spalten[1].metric("Rabatt", f"-{bestellung.rabatt_betrag:.2f} €")
    spalten[2].metric("MwSt.", f"{bestellung.mwst_betrag:.2f} €")
    spalten[3].metric("Brutto", f"{bestellung.brutto_summe:.2f} €")

# ---------- 5. Verein bezahlt ----------
if sammel.ist_bestellt and not sammel.ist_bezahlt:
    st.subheader("Verein bezahlt")
    art = st.radio("Zahlungsart", ["Rechnung", "Kreditkarte"],
                   horizontal=True, key="zahlungsart")
    if art == "Kreditkarte":
        inhaber = st.text_input("Karteninhaber", value=sammel.verein.name,
                                key="inhaber")
        nummer = st.text_input("Kartennummer (16 Ziffern)", key="nummer")
        st.caption("Die Kartengebühr von 1,5 % tragen die Mitglieder anteilig.")
    if st.button("Bezahlen", type="primary"):
        try:
            zahlungsmittel: Zahlungsmittel
            if art == "Kreditkarte":
                zahlungsmittel = Kreditkarte(inhaber, nummer)
            else:
                zahlungsmittel = Rechnung()
            sammel.bezahlen(zahlungsmittel)
            st.rerun()
        except (ValueError, BesteloError) as fehler:
            st.error(str(fehler))

# ---------- 6. Wer zahlt wie viel? ----------
if sammel.ist_bezahlt:
    st.info(sammel.beleg)
    if sammel.gebuehr > 0:
        st.caption(f"Zahlungsgebühr {sammel.gebuehr:.2f} € – "
                   f"wird auf die Mitglieder verteilt.")

    st.subheader("Wer zahlt wie viel?")
    anteile = sammel.anteile()
    spender = st.multiselect(
        f"Freiwillig: Wer rundet auf den vollen Euro auf und spendet "
        f"die Differenz an die {SPENDENZWECK}?",
        list(anteile), key="spender")
    zeilen = []
    for mitglied, betrag in anteile.items():
        spende = spende_durch_aufrunden(betrag) if mitglied in spender else 0.0
        zeilen.append([mitglied, f"{betrag:.2f} €", f"{spende:.2f} €",
                       f"{betrag + spende:.2f} €"])
    st.markdown(als_tabelle(["Mitglied", "Anteil", "Spende", "zu zahlen"],
                            zeilen))
    spenden = sum(spende_durch_aufrunden(anteile[m]) for m in spender)
    if spenden > 0:
        st.write(f"Danke! {spenden:.2f} € gehen an die {SPENDENZWECK}.")

    if st.button("Neue Sammelbestellung"):
        st.session_state.sammel = neue_sammelbestellung()
        st.rerun()
