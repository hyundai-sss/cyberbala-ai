"""CYBERBALA AI: қазақша және орысша хабарламаларға арналған түсіндірілетін ереже жүйесі."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class AnalysisResult:
    level: str
    score: int
    reasons: list[str]
    advice: list[str]

    def to_dict(self) -> dict:
        return asdict(self)


RULES = [
    (
        "Шұғыл әрекетке шақыру",
        2,
        r"\b(қазір|дереу|шұғыл|бірден|тез арада|10 минут|соңғы мүмкіндік|срочно|немедленно|прямо сейчас|последний шанс)\b",
    ),
    (
        "Қорқыту немесе қысым жасау",
        2,
        r"\b(жабылады|бұғатталады|блокталады|айыппұл|жауапқа тартыласыз|жойылады|заблокир\w*|штраф|удалят)\b",
    ),
    (
        "Шынайылығы күмәнді сыйлық немесе ұтыс",
        2,
        r"\b(ұтып алдыңыз|жеңімпаз|сыйлық|тегін|ұтыс|лотерея|жүлде\w*|выиграли|выигрыш|приз|подарок)\b",
    ),
    (
        "Ақша аударуды немесе төлемді талап ету",
        3,
        r"\b(ақша(?:ны)? (?:жібер|аудар)(?:іңіз|ыңыз|ші|шы)?|төле(?:ңіз)?|төлем жаса(?:ңыз)?|комиссия|шотқа аудар(?:ыңыз)?|(?:переведи(?:те)?|отправь(?:те)?) деньги|оплати(?:те)?)\b",
    ),
    (
        "Мәтінде сілтеме бар",
        2,
        r"(?:https?://|www\.|bit\.ly|tinyurl\.com|t\.me/|wa\.me/)",
    ),
    (
        "Бейтаныс адам немесе өзін басқа адам ретінде таныстыру белгісі",
        1,
        r"\b(әкімшіліктенмін|банк қызметкерімін|полицияданмын|оператормын|бейтаныс|сотрудник банка|служба безопасности)\b",
    ),
]



# A warning only applies within its own clause. A separate request still counts.
SECRET = re.compile(
    r"\b(?:құпия ?сөз\w*|парол[ьяею]\w*|(?:sms|смс)[ -]?код\w*|"
    r"код\w* (?:из |от )?(?:смс|sms|сообщения|подтверждения)|"
    r"(?:растау|бір реттік|одноразовый) код\w*|карта\w* нөмір\w*|"
    r"номер карт\w*|cvv\w*|cvc\w*|жсн\w*|иин|мекенжай\w*|"
    r"(?:алты|төрт|[46])[ -]?таңбалы (?:сан|код|нөмір)\w*|"
    r"(?:шести|четырех|[46][ -]?)значн\w* (?:код|число)\w*)\b"
)
CODE = re.compile(r"\b(?:код|коды|кодты|кодын|кодыңды|кодымды|цифры)\b")
ASK = re.compile(
    r"\b(?:жібер(?:іңіз|ші|сең|іңізші)?|айт(?:ып|ыңыз|шы)?|бер(?:іңіз|ші)?|"
    r"жаз(?:ыңыз|шы)?|жолда(?:ңыз|шы)?|енгіз(?:іңіз)?|атаңыз|көрсет(?:іңіз)?|"
    r"сообщи(?:те)?|назови(?:те)?|скажи(?:те)?|отправь(?:те)?|"
    r"пришли(?:те)?|введи(?:те)?|скинь(?:те)?|продиктуй(?:те)?|дай(?:те)?)\b"
)
WARNING = re.compile(
    r"\b(?:(?:жібер|айт|бер|көрсет|жаз|жолда|енгіз)(?:ме|ма|пе|па|бе|ба)(?:ңіз|ңыз|ңдер|ңдар|у)?|"
    r"не (?:присылай|сообщай|передавай|отправляй|называй|говори|показывай|делись|делите|вводи)\w*)\b"
)


def secret_score(text: str) -> int:
    text = re.sub(r"\bне (?:говори|скажи|сообщи|вводи|отправь|пришли)(?:те)?\b", "не сообщайте", text)
    score = 0
    for clause in re.split(r"[.!?;,:]+|\b(?:бірақ|алайда|но|а мне)\b", text):
        specific = SECRET.search(clause)
        if not specific and not CODE.search(clause):
            continue
        request = ASK.search(clause)
        if WARNING.search(clause) and not request:
            continue
        if request:
            return 5
        if specific:
            score = 2
    return score


def analyze_message(message: str) -> AnalysisResult:
    """Хабарламаны ережелер арқылы талдап, деңгей, себеп және кеңес қайтарады."""
    normalized = unicodedata.normalize("NFKC", message).casefold().replace("ё", "е")
    normalized = re.sub(r"[\u200b-\u200d\ufeff]", "", normalized)
    text = " ".join(re.sub(r"[‐‑–—]", "-", normalized).split())
    if not text:
        return AnalysisResult(
            level="Мәтін енгізілмеді",
            score=0,
            reasons=[],
            advice=["Талдау үшін хабарламаның мәтінін енгізіңіз."],
        )

    score = secret_score(text)
    reasons: list[str] = []
    if score == 5:
        reasons.append("Құпия кодты немесе жеке деректерді сұрау")
    elif score:
        reasons.append("Құпия немесе жеке деректер аталған")
    for title, weight, pattern in RULES:
        if re.search(pattern, text, flags=re.IGNORECASE):
            score += weight
            reasons.append(title)

    # Бірнеше леп белгісі мен бас әріп қысым белгісін күшейтеді.
    if score >= 2 and message.count("!") >= 3:
        score += 1
        reasons.append("Көп леп белгісі арқылы қысым жасау")
    letters = [char for char in message if char.isalpha()]
    if score >= 2 and len(letters) >= 12 and sum(char.isupper() for char in letters) / len(letters) >= 0.7:
        score += 1
        reasons.append("Бас әріптермен назар аударту")

    if score >= 5:
        level = "Қауіпті"
        advice = [
            "Сілтемені ашпаңыз және жауап бермеңіз.",
            "Құпиясөзді, SMS-кодты және банк деректерін жібермеңіз.",
            "Хабарламаны ата-анаңызға, мұғалімге немесе сенімді ересек адамға көрсетіңіз.",
            "Жіберушіні бұғаттап, қажет болса платформаға шағымданыңыз.",
        ]
    elif score >= 2:
        level = "Күмәнді"
        advice = [
            "Асықпай, жіберушінің кім екенін басқа байланыс жолымен тексеріңіз.",
            "Сілтемені ашпаңыз және жеке мәлімет енгізбеңіз.",
            "Күмән қалса, хабарламаны сенімді ересек адамға көрсетіңіз.",
        ]
    else:
        level = "Қауіпсіз болуы мүмкін"
        advice = [
            "Айқын қауіп белгісі табылмады, бірақ жіберушіні бәрібір тексеріңіз.",
            "Жүйе қателесуі мүмкін; күмән туса, ересек адамнан көмек сұраңыз.",
        ]

    return AnalysisResult(level=level, score=score, reasons=reasons, advice=advice)
