import re

# (pattern to look for, points, reason)
RULES = [
    (
        r"\b(urgent|immediately|today|tonight|now|turant|abhi|ippude|ventane)\b|"
        r"तुरंत|अभी|ఇప్పుడే|వెంటనే",
        20,
        "Pressures you to act fast",
    ),
    (
        r"\b(blocked|suspended|disconnected|band|rok diya|band ho jayega|"
        r"kat jayega|kat denge|nilipivestaru)\b|"
        r"ब्लॉक|बंद|कटेगा|काट देंगे|నిలిపి|బ్లాక్|కట్ చేస్తాం|తొలగిస్తాం",
        25,
        "Threatens to cut off a service",
    ),
    (
        r"\b(kyc|pan card|aadhaar|aadhar|khata|bijli|bijlee|vidyut)\b|"
        r"के\s*वाई\s*सी|केवाईसी|आधार|पैन कार्ड|खाता|बिजली|వైకే?సీ|కేవైసీ|"
        r"ఆధార్|పాన్|ఖాతా|విద్యుత్|కరెంట్",
        20,
        "Asks about identity documents",
    ),
    (
        r"\b(parcel|delivery|courier)\b.{0,35}\b(fee|charge|payment)\b|"
        r"\b(fee|charge|payment)\b.{0,35}\b(parcel|delivery|courier)\b|"
        r"\b(parcel|parsel)\b.{0,35}\b(shulk|shulka|rusumu|fees?)\b|"
        r"\b(shulk|shulka|rusumu|fees?)\b.{0,35}\b(parcel|parsel)\b|"
        r"पार्सल.{0,25}(शुल्क|फीस)|"
        r"(शुल्क|फीस).{0,25}पार्सल|"
        r"పార్సెల్.{0,25}(రుసుము|ఫీజు)|(రుసుము|ఫీజు).{0,25}పార్సెల్",
        30,
        "Requests a delivery fee",
    ),
    (
        r"\b(share|send|tell|provide|enter|submit|bhejo|bheje|batao|"
        r"pampu|pampandi|cheppu)\b.{0,35}\b(otp|pin|cvv|password|"
        r"aadhaar|aadhar|kyc|details|vivaralu)\b|"
        r"\b(otp|pin|cvv|password)\b.{0,35}\b(needed|required|request|"
        r"share|send|tell|bhejo|bheje|pampu|pampandi)\b|"
        r"ओटीपी.{0,20}(भेजें|बताएं)|भेजें.{0,20}ओटीपी|"
        r"ఓటీపీ.{0,20}(పంపండి|చెప్పండి)|(పంపండి|చెప్పండి).{0,20}ఓటీపీ",
        50,
        "Asks for a secret code",
    ),
    (
        r"\b(lottery|prize|winner|cashback|reward|inaam|inaam|"
        r"puraskaram|bahumati)\b|लॉटरी|इनाम|पुरस्कार|బహుమతి|లాటరీ|బహుమానం",
        25,
        "Promises money or a prize",
    ),
    (
        r"\b(work from home|part[- ]time job|earn daily|ghar baithe "
        r"kaam|rojgar|intlo pani|rojuki sampadinchandi)\b|"
        r"घर बैठे काम|रोज़गार|ఇంటి నుంచే పని|రోజువారీ ఆదాయం",
        30,
        "Offers easy job income",
    ),
    (
        r"https?://|www\.|\b(?:bit\.ly|tinyurl\.com|t\.co|cutt\.ly)/|"
        r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
        20,
        "Contains a link",
    ),
]


def normalize(message):
    if not isinstance(message, str):
        raise TypeError("message must be a string")

    text = re.sub(r"\s+", " ", message.lower()).strip()
    text = re.sub(r"(?<![a-z0-9])(?:[a-z]\s+){1,}[a-z](?![a-z0-9])", lambda match: re.sub(r"\s+", "", match.group()), text)

    swaps = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a", "5": "s"})

    def fix_digit_swaps(match):
        word = match.group()
        if re.search(r"[a-z]", word) and re.search(r"\d", word):
            return word.translate(swaps)
        return word

    text = re.sub(r"(?<!\w)[a-z0-9]+(?!\w)", fix_digit_swaps, text)
    return re.sub(r"\s+", " ", text).strip()


def check(message):
    text = normalize(message)
    # "Do not share your OTP" is a warning, not a request
    text = re.sub(r"\b(do not|don't|never)\s+(share|send|tell)\b", "", text)
    text = re.sub(
        r"\bno\s+(?:delivery\s+)?(?:fee|charge|payment)\s+(?:is\s+)?"
        r"(?:due|required|needed)\b",
        "",
        text,
    )

    score = 0
    reasons = []
    for pattern, points, reason in RULES:
        if re.search(pattern, text):
            score += points
            reasons.append(reason)

    score = min(score, 100)

    if score >= 60:
        level = "High risk"
    elif score >= 30:
        level = "Be careful"
    else:
        level = "Few or no warning signs"

    return {"score": score, "level": level, "reasons": reasons}


if __name__ == "__main__":
    result = check(input("Paste a message: "))
    print(f"{result['level']} (score {result['score']}/100)")
    for reason in result["reasons"]:
        print("-", reason)