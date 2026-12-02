"""AI Act, article 50 (2/12/2026; web-nuevo herramientas/ai_act, docs/analisi-ai-act-art50.md point 4C): the text
written by artificial intelligence is marked. A visible line in the app's languages («result.ai»), the block of that
text with an attribute and the page with a meta tag; in the PDFs (where the app makes them) /Subject and /Keywords
«AI-generated» and an XMP packet with the IPTC digital source type «trainedAlgorithmicMedia». The same file in every
app that uses it."""
import base64
import json
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

PUBLIC = Path(__file__).resolve().parent.parent / "public"
APP_JS = (PUBLIC / "app.js").read_text(encoding="utf-8")
PAROLE = {"it": "intelligenza artificiale", "es": "inteligencia artificial", "en": "artificial intelligence",
          "fr": "intelligence artificielle", "de": "künstliche", "ru": "искусственн"}
IPTC = "http://cv.iptc.org/newscodes/digitalsourcetype/trainedAlgorithmicMedia"
DC = "{http://purl.org/dc/elements/1.1/}"
RDF = "{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
CON_PDF = "function pdfFromJpegs(" in APP_JS


def test_la_riga_in_ogni_lingua_dell_app():
    for f in sorted((PUBLIC / "locales").glob("*.json")):
        testo = json.loads(f.read_text(encoding="utf-8"))["result.ai"]
        assert PAROLE[f.stem] in testo.lower() and "Claude" in testo and "Anthropic" in testo, f.stem


def test_la_pagina_lo_dice_a_persone_e_programmi():
    html = (PUBLIC / "index.html").read_text(encoding="utf-8")
    # The line people read: with the app's own translation attribute (Busta Giusta: data-t; the others: data-i18n),
    # or written by the code that draws the result (Before You Send).
    attributo = "data-t" if html.count('data-t="') > html.count('data-i18n="') else "data-i18n"
    assert f'{attributo}="result.ai"' in html or "${escapeHTML(t('result.ai'))}" in APP_JS
    assert '<meta name="ai-generated-content"' in html
    assert 'data-ai-generated="true"' in html and f'data-digital-source-type="{IPTC}"' in html


def _pdf(pagine, titolo, ia=None):
    """The app's own PDF writer (public/app.js), run by node on fake JPEG pages."""
    costanti = "\n".join(re.search(rf"^const {c} = [^\n]*;", APP_JS, flags=re.M).group(0)
                         for c in ("PDF_W", "PDF_H", "PDF_IA_KEYWORDS", "IPTC_IA"))
    funzioni = []
    for nome in ("pdfText", "xmlText", "xmpIa", "pdfFromJpegs"):
        i = APP_JS.index(f"function {nome}(")
        funzioni.append(APP_JS[i:APP_JS.index("\n}\n", i) + 2])
    argomenti = [json.dumps(titolo)] + ([json.dumps(ia)] if ia is not None else [])
    script = (costanti + "\n" + "\n".join(funzioni)
              + "\n(async () => { const p = { width: 8, height: 8, bytes: new Uint8Array([255, 216, 255, 217]) };"
              + f" const b = pdfFromJpegs(Array({pagine}).fill(p), {', '.join(argomenti)});"
              + " process.stdout.write(Buffer.from(await b.arrayBuffer()).toString('base64')); })();")
    uscita = subprocess.run(["node", "-e", script], capture_output=True, text=True, timeout=60, check=True)
    return base64.b64decode(uscita.stdout)


def _oggetti(pdf):
    """Every object through the xref table: each offset must point at «N 0 obj»."""
    xref = int(re.search(rb"startxref\n(\d+)\n%%EOF\n$", pdf).group(1))
    m = re.match(rb"xref\n0 (\d+)\n", pdf[xref:])
    righe = pdf[xref + m.end():].split(b"\n")[: int(m.group(1))]
    oggetti = {}
    for numero, riga in enumerate(righe[1:], 1):
        inizio = int(riga[:10])
        assert pdf[inizio:].startswith(f"{numero} 0 obj\n".encode()), numero
        oggetti[numero] = pdf[inizio:pdf.index(b"\nendobj\n", inizio)]
    assert re.search(rb"/Size (\d+)", pdf[xref:]).group(1) == str(len(oggetti) + 1).encode()
    return oggetti


def _testo(esadecimale):
    return bytes.fromhex(esadecimale.decode()[1:-1][4:]).decode("utf-16-be")


@pytest.mark.skipif(not CON_PDF or shutil.which("node") is None, reason="l'app non fa PDF, o manca node")
def test_il_pdf_con_il_testo_dell_ia_lo_dice_ai_programmi():
    ia = "Testo scritto dall'intelligenza artificiale & «Claude» <Anthropic>"
    oggetti = _oggetti(_pdf(2, "Rapporto · prova", ia))
    meta = int(re.search(rb"/Metadata (\d+) 0 R", oggetti[1]).group(1))
    assert meta == max(oggetti) and b"/Type /Metadata /Subtype /XML" in oggetti[meta]
    lunghezza = int(re.search(rb"/Length (\d+)", oggetti[meta]).group(1))
    inizio = oggetti[meta].index(b"stream\n") + len(b"stream\n")
    xmp = oggetti[meta][inizio:inizio + lunghezza].decode("utf-8")
    assert xmp.startswith('<?xpacket begin="﻿"') and xmp.endswith('<?xpacket end="r"?>')
    radice = ET.fromstring(xmp[xmp.index("<x:xmpmeta"):xmp.index("</x:xmpmeta>") + len("</x:xmpmeta>")])
    tipo = radice.find(".//{http://iptc.org/std/Iptc4xmpExt/2008-02-29/}DigitalSourceType").text
    assert tipo == IPTC and "AI-generated" in xmp
    assert radice.find(f".//{DC}description//{RDF}li").text == ia
    assert radice.find(f".//{DC}title//{RDF}li").text == "Rapporto · prova"
    assert _testo(re.search(rb"/Subject (<[0-9A-Fa-f]+>)", oggetti[3]).group(1)) == ia
    assert "AI-generated" in _testo(re.search(rb"/Keywords (<[0-9A-Fa-f]+>)", oggetti[3]).group(1))


@pytest.mark.skipif(not CON_PDF or shutil.which("node") is None, reason="l'app non fa PDF, o manca node")
def test_senza_testo_dell_ia_il_pdf_resta_com_era():
    oggetti = _oggetti(_pdf(1, "Lettera"))
    assert b"/Metadata" not in oggetti[1] and b"/Subject" not in oggetti[3] and len(oggetti) == 6
