"""One bounded Azure v1 wording request, only after the rules find an ambiguity."""

import json
import logging
import os
import re
from typing import Literal

from azure.core.exceptions import AzureError
from azure.identity import get_bearer_token_provider
from openai import (
    APITimeoutError,
    ContentFilterFinishReasonError,
    DefaultHttpxClient,
    LengthFinishReasonError,
    OpenAI,
    OpenAIError,
)
from pydantic import BaseModel, ConfigDict

from postal_hub.uc004.comparison import Calculation, Finding
from postal_hub.uc004.documents import Context, Language, credential
from postal_hub.uc004.evidence import Money

# The SDK's debug logs can include prompts, responses and resource URLs.
for logger in ("openai", "httpx", "httpcore"):
    logging.getLogger(logger).setLevel(logging.CRITICAL + 1)


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    question: str
    sources: list[Literal["D1.value", "D1.quantity", "F1.unitPrice", "F1.total"]]


class Draft(BaseModel):
    draftStatus: Literal[
        "not_requested", "ready", "refused", "invalid", "timeout", "unavailable"
    ]
    draft: str | None = None
    draftSources: list[str] = []


PROMPT_V2 = {
    "de": (
        "Du formulierst für den Kundenservice eine kurze, neutrale Rückfrage auf Schweizer Hochdeutsch. "
        "Frage nur, ob sich der deklarierte Betrag auf ein Heft oder auf alle Hefte zusammen bezieht. "
        "Verwende genau diese Form und ersetze [D1.value] durch den unveränderten Wert aus evidence: "
        "«Bezieht sich der deklarierte Betrag von [D1.value] auf ein Heft oder auf alle Hefte zusammen?» "
        "Keine weiteren Zahlen, keine Anrede, Erklärung, Entscheidung oder Handlung. "
        "Übernimm alle vier Schlüssel aus evidence einmal als sources."
    ),
    "fr": (
        "Pour le service à la clientèle, rédige une seule question courte et neutre en français. "
        "Demande uniquement si le montant déclaré concerne un cahier ou tous les cahiers ensemble. "
        "Utilise exactement cette forme et remplace [D1.value] par la valeur inchangée de evidence : "
        "« Le montant déclaré de [D1.value] concerne-t-il un seul cahier ou tous les cahiers ensemble ? » "
        "Aucun autre chiffre, aucune salutation, explication, décision ou action. "
        "Reprends les quatre clés de evidence une fois dans sources."
    ),
    "it": (
        "Per il servizio clienti, scrivi una sola domanda breve e neutra in italiano. "
        "Chiedi solo se l’importo dichiarato si riferisce a un quaderno o a tutti i quaderni insieme. "
        "Usa esattamente questa forma e sostituisci [D1.value] con il valore invariato di evidence: "
        "«L’importo dichiarato di [D1.value] si riferisce a un solo quaderno o a tutti i quaderni insieme?» "
        "Nessun’altra cifra, saluto, spiegazione, decisione o azione. "
        "Includi tutte le quattro chiavi di evidence una volta in sources."
    ),
    "en": (
        "For customer service, write one short, neutral question in English. "
        "Ask only whether the declared amount covers one notebook or all notebooks together. "
        "Use exactly this form, replacing [D1.value] with the unchanged value from evidence: "
        "“Does the declared amount of [D1.value] cover one notebook or all notebooks together?” "
        "No other figures, greetings, explanations, decisions or actions. "
        "Include all four keys from evidence once in sources."
    ),
}

ITEMS = {"de": "Hefte", "fr": "cahiers", "it": "quaderni", "en": "notebooks"}


def _amount(money: Money) -> str:
    whole, cents = divmod(money.minor, 100)
    return f"{money.currency} {whole}" + (f".{cents:02d}" if cents else "")


def _neutral(question: str, language: Language, amount: str, quantity: int) -> bool:
    # A small, positive grammar for these fictional forms. Reject other wording
    # rather than guessing the language or filtering a list of forbidden decisions.
    if len(question) > 160 or "\n" in question or "\r" in question:
        return False
    price = re.escape(amount)
    plural = {
        "de": "alle|beide" if quantity == 2 else "alle",
        "fr": "tous les|les deux|l[’']ensemble des"
        if quantity == 2
        else "tous les|l[’']ensemble des",
        "it": "tutti i|entrambi i|tutti e due i" if quantity == 2 else "tutti i",
        "en": "all|both" if quantity == 2 else "all",
    }[language]
    forms = {
        "de": (
            rf"(?:(?:Beziehen sich (?:die )?(?:(?:deklarierten|angegebenen) )?{price} auf|"
            rf"Gelten (?:die )?(?:(?:deklarierten|angegebenen) )?{price} für|"
            rf"(?:Gilt|Bezieht sich) der (?:deklarierte |angegebene )?Betrag von {price} (?:für|auf)) "
            rf"ein (?:einzelnes )?Heft oder (?:auf |für )?(?:{plural}) Hefte(?: zusammen| insgesamt)?)"
        ),
        "fr": (
            rf"(?:(?:Les {price}(?: déclarés| indiqués)? (?:concernent|couvrent)(?:-ils)?|"
            rf"Le montant (?:déclaré |indiqué )?de {price} (?:concerne-t-il|couvre-t-il)|"
            rf"Pouvez-vous (?:confirmer|préciser) si le montant (?:déclaré |indiqué )?de {price} "
            rf"(?:concerne|couvre)) "
            rf"un (?:seul )?cahier ou (?:{plural}) cahiers(?: ensemble| au total)?)"
        ),
        "it": (
            rf"(?:L[’']importo (?:dichiarato |indicato )?di {price}(?: dichiarato| indicato)? "
            rf"(?:si riferisce a|riguarda)|"
            rf"I {price}(?: dichiarati| indicati)? (?:si riferiscono a|riguardano)) "
            rf"un (?:solo |singolo )?quaderno (?:o|oppure) (?:a )?(?:{plural}) quaderni(?: insieme| in totale)?"
        ),
        "en": (
            rf"(?:Does (?:the (?:declared |stated )?(?:amount of )?)?{price}|"
            rf"Do the (?:declared |stated )?{price}) (?:cover|refer to|apply to) "
            rf"(?:one|a single) notebook or (?:to )?(?:{plural}) notebooks(?: together| in total)?"
        ),
    }
    return (
        re.fullmatch(forms[language] + r" ?\?", " ".join(question.split())) is not None
    )


def _generate(context: Context, calculation: Calculation) -> Draft:
    endpoint = os.getenv("UC004_DRAFT_ENDPOINT", "").removesuffix("/")
    deployment = os.getenv("UC004_DRAFT_DEPLOYMENT", "")
    if (
        not re.fullmatch(r"https://[a-z0-9-]+\.openai\.azure\.com", endpoint)
        or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}", deployment)
        or os.getenv("OPENAI_CUSTOM_HEADERS")
    ):
        return Draft(draftStatus="unavailable")
    # Eligibility proves that the declared amount equals the verified unit price.
    amount = _amount(calculation.unitPrice)
    sources = {
        "D1.value": amount,
        "D1.quantity": calculation.quantity,
        "F1.unitPrice": amount,
        "F1.total": _amount(calculation.printedTotal),
    }
    facts = {
        "language": context.language,
        "perspective": context.perspective,
        "item": ITEMS[context.language],
        "evidence": sources,
    }
    with (
        credential() as identity,
        OpenAI(
            base_url=f"{endpoint}/openai/v1/",
            api_key=get_bearer_token_provider(
                identity, "https://ai.azure.com/.default"
            ),
            http_client=DefaultHttpxClient(follow_redirects=False),
            timeout=25,
            max_retries=0,
        ) as client,
    ):
        response = client.chat.completions.parse(
            model=deployment,
            messages=[
                {"role": "developer", "content": PROMPT_V2[context.language]},
                {"role": "user", "content": json.dumps(facts, ensure_ascii=False)},
            ],
            response_format=Question,
            max_completion_tokens=512,
            store=False,
        )
    (choice,) = response.choices
    message = choice.message
    if message.refusal:
        return Draft(draftStatus="refused")
    answer = message.parsed
    if (
        choice.finish_reason != "stop"
        or message.role != "assistant"
        or message.tool_calls
        or message.function_call
        or not isinstance(answer, Question)
        or sorted(answer.sources) != sorted(sources)
        or not _neutral(answer.question, context.language, amount, calculation.quantity)
    ):
        return Draft(draftStatus="invalid")
    return Draft(draftStatus="ready", draft=answer.question, draftSources=list(sources))


def draft(context: Context, finding: Finding) -> Draft:
    if finding.outcome != "clarification" or not finding.calculation:
        return Draft(draftStatus="not_requested")
    try:
        return _generate(context, finding.calculation)
    except (APITimeoutError, TimeoutError):
        return Draft(draftStatus="timeout")
    except ContentFilterFinishReasonError:
        return Draft(draftStatus="refused")
    except (LengthFinishReasonError, ValueError, AttributeError, TypeError):
        return Draft(draftStatus="invalid")
    except (OpenAIError, AzureError, OSError, KeyError):
        return Draft(draftStatus="unavailable")
