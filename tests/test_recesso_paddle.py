"""«Recedere dal contratto qui» in an app sold through Paddle (2/12/2026; web-nuevo herramientas/recesso): the page that
says how to reach Paddle's withdrawal button, in the app's six languages, and the link to it in the app. The same file
in Before You Send, Plantatam and Vistobueno."""
import json
from html import unescape
from pathlib import Path

from backend import recesso_paddle
from backend.i18n import DEFAULT_LANG, SUPPORTED_LANGS

PUBLIC = Path(__file__).resolve().parent.parent / "public"
# The words of the law (directive 2011/83 art. 11a; Codice del consumo art. 54-bis; TRLGDCU art. 106 bis).
LEGGE = {"it": "Recedere dal contratto qui", "es": "Desistir del contrato aquí", "fr": "Renoncer au contrat ici",
         "en": "Withdraw from contract here"}
ESEMPIO = {"it": "per esempio «Request withdrawal»", "es": "por ejemplo, «Request withdrawal»",
           "fr": "par exemple « Request withdrawal »", "en": "for example “Request withdrawal”",
           "de": "zum Beispiel „Request withdrawal“", "ru": "например, «Request withdrawal»"}


def test_la_pagina_in_ogni_lingua(make_client):
    client = make_client()
    for lang in SUPPORTED_LANGS:
        r = client.get(f"/recesso?lang={lang}")
        html = unescape(r.text)
        t = recesso_paddle.T[lang]
        assert r.status_code == 200 and r.headers["cache-control"] == "no-store", lang
        assert r.headers["content-type"].startswith("text/html")
        assert f'<html lang="{lang}">' in r.text and t["titolo"] in html and "Paddle" in html
        assert t["passo_email"] in html and "Manage transaction" in html
        # Paddle's own buttons, in English in every language (Refund Policy 3.1.1; paddle.net, read on 2/12/2026). The
        # portal's button is named only as an example, as the policy does («e.g., "Request withdrawal"»).
        assert "Look up my purchase" in html and f"{ESEMPIO[lang]}" in html and "Request withdrawal" in html
        assert ("Request refund" in html) == (lang == "en")  # the UK: no withdrawal button, «Request refund» (3.1.2)
        assert 'href="https://paddle.net/"' in r.text and f'href="{recesso_paddle.POLITICA_PADDLE}"' in r.text
        assert "mailto:hola@bb1studio.com?subject=" in r.text and '<a href="/">' in r.text
        corpo = r.text.split("</style>", 1)[1]
        assert "<script" not in r.text and "{" not in corpo and "}" not in corpo  # every placeholder filled


def test_la_lingua_del_browser_poi_quella_dell_app(make_client):
    client = make_client()
    assert '<html lang="fr">' in client.get("/recesso", headers={"Accept-Language": "fr-FR,fr;q=0.9"}).text
    assert f'<html lang="{DEFAULT_LANG}">' in client.get("/recesso?lang=xx", headers={"Accept-Language": "ja"}).text


def test_il_link_nell_app():
    html = (PUBLIC / "index.html").read_text(encoding="utf-8")
    assert html.count("data-recesso") == 1 and 'data-i18n="withdraw.link"' in html
    assert "recesso?lang=" in (PUBLIC / "app.js").read_text(encoding="utf-8")
    for lang in SUPPORTED_LANGS:
        testi = json.loads((PUBLIC / "locales" / f"{lang}.json").read_text(encoding="utf-8"))
        assert testi["withdraw.link"] == LEGGE.get(lang, testi["withdraw.link"]) and testi["withdraw.link"], lang
        assert testi["legal.terms"] and testi["legal.privacy"], lang
