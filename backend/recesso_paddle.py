"""«Recedere dal contratto» in an app sold through Paddle (2/12/2026; web-nuevo docs/analisi-recesso-online.md, section 4
and point 8 of section 6). Paddle is the seller (merchant of record) and has its own withdrawal button in its customer
portal: «An online withdrawal button is available in the Paddle Customer Portal for eligible transactions during the
14-day withdrawal period» (Paddle Refund Policy, 3.1.1). This page, opened from «Recedere dal contratto qui» in the
app, says how to get there: «Manage transaction» in Paddle's e-mail, or paddle.net. Plain HTML in the person's
language, inline styles only (the page's rules allow them), no script.

The same file in Before You Send, Plantatam and Vistobueno (web-nuevo herramientas/recesso/recesso_paddle.py)."""
from __future__ import annotations

from html import escape
from typing import Optional
from urllib.parse import quote

CONTATTO = "hola@bb1studio.com"
PADDLE_NET = "https://paddle.net/"
POLITICA_PADDLE = "https://www.paddle.com/legal/refund-policy"

# {marchio}: the app; {paddle_net}, {politica} and {scrivici} become links.
T: dict[str, dict[str, str]] = {
    "it": {
        "titolo": "Recedere dal contratto",
        "venditore": "Gli acquisti di {marchio} li vende Paddle (Paddle.com), che incassa il pagamento. Per recedere si "
                     "usa il pulsante di Paddle:",
        "passo_email": "Apri l'email di Paddle con la ricevuta del tuo acquisto e tocca «Manage transaction».",
        "passo_sito": "Oppure vai su {paddle_net}, tocca «Look up my purchase» e scrivi l'email con cui hai pagato: "
                      "Paddle ritrova i tuoi acquisti.",
        "pulsante": "Lì trovi il pulsante per recedere (per esempio «Request withdrawal»), nei 14 giorni dall'acquisto, "
                    "per gli acquisti che lo prevedono. Le regole sono nella {politica} di Paddle.",
        "politica": "politica dei rimborsi",
        "aiuto": "Non trovi l'email o qualcosa non va? {scrivici}: ti aiutiamo.",
        "scrivici": "Scrivici",
        "torna": "Torna all'app",
    },
    "es": {
        "titolo": "Desistir del contrato",
        "venditore": "Las compras de {marchio} las vende Paddle (Paddle.com), que cobra el pago. Para desistir se usa el "
                     "botón de Paddle:",
        "passo_email": "Abre el correo de Paddle con el recibo de tu compra y toca «Manage transaction».",
        "passo_sito": "O entra en {paddle_net}, toca «Look up my purchase» y escribe el correo con el que pagaste: "
                      "Paddle encuentra tus compras.",
        "pulsante": "Ahí está el botón para desistir (por ejemplo, «Request withdrawal»), durante los 14 días desde la "
                    "compra, en las compras que lo permiten. Las reglas están en la {politica} de Paddle.",
        "politica": "política de reembolsos",
        "aiuto": "¿No encuentras el correo o algo no va? {scrivici}: te ayudamos.",
        "scrivici": "Escríbenos",
        "torna": "Volver a la aplicación",
    },
    "fr": {
        "titolo": "Renoncer au contrat",
        "venditore": "Les achats de {marchio} sont vendus par Paddle (Paddle.com), qui encaisse le paiement. Pour vous "
                     "rétracter, utilisez le bouton de Paddle :",
        "passo_email": "Ouvrez l'e-mail de Paddle contenant le reçu de votre achat et touchez « Manage transaction ».",
        "passo_sito": "Ou allez sur {paddle_net}, touchez « Look up my purchase » et saisissez l'adresse e-mail avec "
                      "laquelle vous avez payé : Paddle retrouve vos achats.",
        "pulsante": "Vous y trouvez le bouton pour vous rétracter (par exemple « Request withdrawal »), pendant les 14 "
                    "jours suivant l'achat, pour les achats qui ouvrent droit à la rétractation. Les règles figurent dans "
                    "la {politica} de Paddle.",
        "politica": "politique de remboursement",
        "aiuto": "Vous ne trouvez pas l'e-mail ou quelque chose ne va pas ? {scrivici} : nous vous aidons.",
        "scrivici": "Écrivez-nous",
        "torna": "Retour à l'application",
    },
    "en": {
        "titolo": "Withdraw from the contract",
        "venditore": "Purchases in {marchio} are sold by Paddle (Paddle.com), which takes the payment. To withdraw, you use "
                     "Paddle's button:",
        "passo_email": "Open Paddle's e-mail with the receipt of your purchase and tap “Manage transaction”.",
        "passo_sito": "Or go to {paddle_net}, tap “Look up my purchase” and enter the e-mail address you paid with: "
                      "Paddle finds your purchases.",
        "pulsante": "There you find the button to withdraw (for example “Request withdrawal”), for 14 days after the "
                    "purchase, for the purchases that allow it. The rules are in Paddle's {politica}. In the UK, use "
                    "“Request refund” on paddle.net.",
        "politica": "refund policy",
        "aiuto": "Can't find the e-mail, or something is wrong? {scrivici}: we will help.",
        "scrivici": "Write to us",
        "torna": "Back to the app",
    },
    "de": {
        "titolo": "Vertrag widerrufen",
        "venditore": "Käufe in {marchio} verkauft Paddle (Paddle.com), das die Zahlung einzieht. Für den Widerruf nutzen "
                     "Sie die Schaltfläche von Paddle:",
        "passo_email": "Öffnen Sie die E-Mail von Paddle mit der Quittung Ihres Kaufs und tippen Sie auf „Manage "
                       "transaction“.",
        "passo_sito": "Oder gehen Sie auf {paddle_net}, tippen Sie auf „Look up my purchase“ und geben Sie die "
                      "E-Mail-Adresse ein, mit der Sie bezahlt haben: Paddle findet Ihre Käufe.",
        "pulsante": "Dort finden Sie die Schaltfläche für den Widerruf (zum Beispiel „Request withdrawal“), 14 Tage lang "
                    "nach dem Kauf, bei den Käufen, für die er vorgesehen ist. Die Regeln stehen in der {politica} von "
                    "Paddle.",
        "politica": "Erstattungsrichtlinie",
        "aiuto": "Sie finden die E-Mail nicht oder etwas stimmt nicht? {scrivici}: Wir helfen Ihnen.",
        "scrivici": "Schreiben Sie uns",
        "torna": "Zurück zur App",
    },
    "ru": {
        "titolo": "Отказ от договора",
        "venditore": "Покупки в {marchio} продаёт Paddle (Paddle.com), который принимает оплату. Чтобы отказаться от "
                     "договора, используйте кнопку Paddle:",
        "passo_email": "Откройте письмо Paddle с чеком о покупке и нажмите «Manage transaction».",
        "passo_sito": "Или зайдите на {paddle_net}, нажмите «Look up my purchase» и введите адрес почты, с которого вы "
                      "платили: Paddle найдёт ваши покупки.",
        "pulsante": "Там есть кнопка отказа от договора (например, «Request withdrawal») — в течение 14 дней после "
                    "покупки, для покупок, где он предусмотрен. Правила — в {politica} Paddle.",
        "politica": "политике возвратов",
        "aiuto": "Не можете найти письмо или что-то не так? {scrivici}: мы поможем.",
        "scrivici": "Напишите нам",
        "torna": "Вернуться в приложение",
    },
}

_STILE = """
:root { color-scheme: light dark; --testo: #1f2937; --tenue: #4b5563; --fondo: #f8fafc; --carta: #ffffff;
  --bordo: #e2e8f0; --link: #1d4ed8; }
@media (prefers-color-scheme: dark) { :root { --testo: #e5e7eb; --tenue: #9ca3af; --fondo: #0f172a; --carta: #111827;
  --bordo: #1f2937; --link: #93c5fd; } }
* { box-sizing: border-box; }
body { margin: 0; background: var(--fondo); color: var(--testo); font: 16px/1.55 system-ui, -apple-system, "Segoe UI",
  Roboto, sans-serif; }
header { padding: 14px 16px; font-weight: 700; border-bottom: 1px solid var(--bordo); background: var(--carta); }
main { max-width: 38rem; margin: 0 auto; padding: 20px 16px 40px; }
section { background: var(--carta); border: 1px solid var(--bordo); border-radius: 14px; padding: 18px 18px 8px; }
h1 { font-size: 1.35rem; line-height: 1.3; margin: 0 0 12px; }
ol { padding-left: 1.3rem; margin: 0 0 12px; } li { margin: 0 0 8px; }
p { margin: 0 0 12px; } .tenue { color: var(--tenue); font-size: .95rem; }
a { color: var(--link); } .torna { margin-top: 18px; }
"""


def lingua(scelta: Optional[str], accept_language: Optional[str] = None, *, predefinita: str = "en") -> str:
    """The app's language when the link says it (?lang=), else the browser's, else the app's own default."""
    lang = (scelta or "").strip().lower()[:2]
    if lang in T:
        return lang
    for parte in (accept_language or "").split(","):
        lang = parte.strip()[:2].lower()
        if lang in T:
            return lang
    return predefinita if predefinita in T else "en"


def _link(href: str, testo: str) -> str:
    return f'<a href="{escape(href)}" target="_blank" rel="noopener">{escape(testo)}</a>'


def _con_link(testo: str, **link: str) -> str:
    """A text with {name} placeholders: the text escaped, the links put in."""
    pezzi = escape(testo)
    for nome, html in link.items():
        pezzi = pezzi.replace("{" + nome + "}", html)
    return pezzi


def pagina(lang: str, marchio: str) -> str:
    """The whole page, in `lang` (one of T's languages)."""
    t = T[lang if lang in T else "en"]
    paddle_net = _link(PADDLE_NET, "paddle.net")
    politica = _link(POLITICA_PADDLE, t["politica"])
    scrivici = f'<a href="mailto:{CONTATTO}?subject={quote(marchio)}">{escape(t["scrivici"])}</a>'
    corpo = (
        f"<h1>{escape(t['titolo'])}</h1>\n"
        f"<p>{escape(t['venditore'].format(marchio=marchio))}</p>\n"
        f"<ol>\n<li>{escape(t['passo_email'])}</li>\n<li>{_con_link(t['passo_sito'], paddle_net=paddle_net)}</li>\n</ol>\n"
        f"<p>{_con_link(t['pulsante'], politica=politica)}</p>\n"
        f'<p class="tenue">{_con_link(t["aiuto"], scrivici=scrivici)}</p>\n'
    )
    return (
        "<!doctype html>\n"
        f'<html lang="{escape(lang)}">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        '<meta name="robots" content="noindex">\n'
        f"<title>{escape(t['titolo'])} · {escape(marchio)}</title>\n"
        f"<style>{_STILE}</style>\n</head>\n<body>\n"
        f"<header>{escape(marchio)}</header>\n"
        f'<main>\n<section>\n{corpo}</section>\n<p class="torna"><a href="/">{escape(t["torna"])}</a></p>\n</main>\n'
        "</body>\n</html>\n"
    )
