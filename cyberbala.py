"""CYBERBALA AI: қазақша хабарламаларға арналған түсіндірілетін ереже жүйесі."""

from __future__ import annotations

import re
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
        r"\b(қазір|дереу|шұғыл|бірден|тез арада|10 минут|соңғы мүмкіндік)\b",
    ),
    (
        "Қорқыту немесе қысым жасау",
        2,
        r"\b(жабылады|бұғатталады|блокталады|айыппұл|жауапқа тартыласыз|жойылады)\b",
    ),
    (
        "Шынайылығы күмәнді сыйлық немесе ұтыс",
        2,
        r"\b(ұтып алдыңыз|жеңімпаз|сыйлық|тегін|ұтыс|лотерея|жүлде)\b",
    ),
    (
        "Құпия немесе жеке мәлімет сұрау",
        5,
        r"\b(құпиясөз\w*|пароль\w*|sms[- ]?код\w*|растау код\w*|карта нөмір\w*|cvv\w*|жсн\w*|мекенжай\w*)",
    ),
    (
        "Ақша аударуды немесе төлемді талап ету",
        3,
        r"\b(ақша жібер|ақша аудар|төле|төлем жаса|комиссия|банк картасы|шотқа аудар)\b",
    ),
    (
        "Күмәнді сілтеме бар",
        2,
        r"(?:https?://|www\.|bit\.ly|tinyurl\.com|t\.me/|wa\.me/)",
    ),
    (
        "Бейтаныс адам немесе өзін басқа адам ретінде таныстыру белгісі",
        1,
        r"\b(әкімшіліктенмін|банк қызметкерімін|полицияданмын|оператормын|бейтаныс)\b",
    ),
]


def analyze_message(message: str) -> AnalysisResult:
    """Хабарламаны ережелер арқылы талдап, деңгей, себеп және кеңес қайтарады."""
    text = " ".join(message.lower().split())
    if not text:
        return AnalysisResult(
            level="Мәтін енгізілмеді",
            score=0,
            reasons=[],
            advice=["Талдау үшін хабарламаның мәтінін енгізіңіз."],
        )

    score = 0
    reasons: list[str] = []
    for title, weight, pattern in RULES:
        if re.search(pattern, text, flags=re.IGNORECASE):
            score += weight
            reasons.append(title)

    # Бірнеше леп белгісі мен бас әріп қысым белгісін күшейтеді.
    if message.count("!") >= 3:
        score += 1
        reasons.append("Көп леп белгісі арқылы қысым жасау")
    letters = [char for char in message if char.isalpha()]
    if len(letters) >= 12 and sum(char.isupper() for char in letters) / len(letters) >= 0.7:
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
