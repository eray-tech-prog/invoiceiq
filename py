import streamlit as st
from PIL import Image
import pytesseract
import re
import pandas as pd
from io import BytesIO

# Hilfsfunktion: Text aus PDF oder Bild extrahieren
def extract_text(file):
    if file.type == "application/pdf":
        # PDF → Text: mit pdfplumber (einfacher als PyPDF2 für Text)
        import pdfplumber
        text = ""
        with pdfplumber.open(file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() + "\n"
        return text
    else:
        # Bild → Text mit OCR
        image = Image.open(file)
        text = pytesseract.image_to_string(image, lang='deu')
        return text

# Hilfsfunktion: Daten aus Text extrahieren
def parse_invoice(text):
    # Suchmuster (regex) für einfache Felder
    re_nummer = re.search(r'Rechnung\s*Nr[:.]?\s*(\S+)', text, re.IGNORECASE)
    re_datum = re.search(r'Datum[:.]?\s*(\d{1,2}[./-]\d{1,2}[./-]\d{2,4})', text, re.IGNORECASE)
    re_betrag = re.search(r'(?:Gesamtbetrag|Betrag|Summe)[:.]?\s*([\d.,]+)\s*€', text, re.IGNORECASE)

    # Extrahierte Werte oder "nicht gefunden"
    rechnung_nummer = re_nummer.group(1) if re_nummer else "nicht gefunden"
    datum = re_datum.group(1) if re_datum else "nicht gefunden"
    betrag = re_betrag.group(1) if re_betrag else "nicht gefunden"

    return {
        "Rechnungsnummer": rechnung_nummer,
        "Datum": datum,
        "Betrag (€)": betrag
    }

# Streamlit App
st.title("InvoiceIQ - Automatische Rechnungserkennung")

uploaded_file = st.file_uploader("Rechnung hochladen (PDF, JPG, PNG)", type=["pdf", "jpg", "jpeg", "png"])

if uploaded_file is not None:
    st.info("Datei hochgeladen, verarbeite...")

    # Text extrahieren
    text = extract_text(uploaded_file)
    st.text_area("Erkannter Text", text, height=200)

    # Daten extrahieren
    data = parse_invoice(text)

    # Ergebnis anzeigen
    df = pd.DataFrame([data])
    st.subheader("Erkannte Rechnungsdaten")
    st.table(df)

    # CSV-Download
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(label="Als CSV herunterladen", data=csv, file_name="rechnung.csv", mime="text/csv")

    # Excel-Download
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='Rechnung')
    excel_data = output.getvalue()
    st.download_button(label="Als Excel herunterladen", data=excel_data, file_name="rechnung.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
