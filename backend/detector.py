import re
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Rule:
    name: str
    pattern: str
    points: int
    description: str


RULES: tuple[Rule, ...] = (
    Rule(
        "urgency",
        r"\b(urgent|immediately|today|tonight|now|asap|deadline|"
        r"turant|abhi|immediately|atonce)\b|तुरंत|अभी|ఇప్పుడే",
        18,
        "Creates pressure to act immediately",
    ),
    Rule(
        "threat",
        r"\b(blocked|suspended|terminated|locked|disconnected|"
        r"arrest|police|legal action|account closed)\b|"
        r"ब्लॉक|बंद|काट देंगे|నిలిపి|తొలగిస్తాం",
        28,
        "Uses a threat or account cutoff",
    ),
    Rule(
        "identity",
        r"\b(kyc|aadhaar|aadhar|pan card|otp|pin|cvv|password)\b|"
        r"आधार|पैन|కేవైసీ|ఆధార్",
        24,
        "Requests identity or account details",
    ),
    Rule(
        "secrets",
        r"\b(share|send|tell|provide|enter|submit)\b.{0,40}"
        r"\b(otp|pin|cvv|password|passcode)\b|"
        r"\b(otp|pin|cvv|password|passcode)\b.{0,40}"
        r"\b(share|send|tell|needed|required)\b",
        46,
        "Requests a secret code or password",
    ),
    Rule(
        "prize",
        r"\b(lottery|prize|winner|won|reward|cashback|bonus|inheritance)\b|"
        r"लॉटरी|इनाम|पुरस्कार|బహుమతి",
        26,
        "Promises unexpected money or a prize",
    ),
    Rule(
        "payment",
        r"\b(parcel|delivery|courier|customs|tax|fee|charges?|deposit|processing)\b"
        r".{0,45}\b(pay|payment|transfer|deposit|fee|charge|refund)\b|"
        r"\b(pay|payment|transfer|deposit)\b.{0,45}"
        r"\b(parcel|delivery|courier|customs|tax|fee)\b",
        30,
        "Asks for a payment or advance fee",
    ),
    Rule(
        "job",
        r"\b(work from home|easy job|daily earning|earn (quickly|daily)|"
        r"part.?time|telegram job|commission task)\b",
        25,
        "Offers unusually easy income",
    ),
    Rule(
        "link",
        r"https?://|www\.|\b(?:bit\.ly|tinyurl\.com|t\.co|cutt\.ly)/|"
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        18,
        "Includes a link or web address",
    ),
)


def normalize(text: str) -> str:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    normalized = re.sub(r"\s+", " ", text).strip().lower()
    normalized = re.sub(
        r"\b(?:[a-z]\s+){2,}[a-z]\b",
        lambda match: re.sub(r"\s+", "", match.group()),
        normalized,
    )
    return normalized.translate(str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s"}))


def neutralize_safe_language(text: str) -> str:
    text = re.sub(
        r"\b(?:do not|don't|never|not|no|won't)\s+"
        r"(?:share|send|tell|provide|enter|submit)\s+(?:your\s+)?"
        r"(?:otp|pin|cvv|password|passcode)\b",
        "",
        text,
    )
    text = re.sub(
        r"\bno\s+(?:delivery\s+)?(?:fee|charge|payment)\s+(?:is\s+)?(?:due|required|needed)\b",
        "",
        text,
    )
    return text


def analyze(text: str) -> dict:
    if not isinstance(text, str):
        raise TypeError("text must be a string")

    clean = neutralize_safe_language(normalize(text))
    matched: list[dict] = []
    score = 0

    for rule in RULES:
        if re.search(rule.pattern, clean, flags=re.IGNORECASE):
            matched.append(
                {
                    "name": rule.name,
                    "description": rule.description,
                    "points": rule.points,
                }
            )
            score += rule.points

    score = min(score, 100)
    if score >= 70:
        level = "High risk"
        label = "Strong warning signs"
    elif score >= 35:
        level = "Be careful"
        label = "Some warning signs"
    else:
        level = "Low risk"
        label = "Few warning signs"

    return {
        "score": score,
        "level": level,
        "label": label,
        "matches": matched,
        "reasons": [item["description"] for item in matched],
    }
