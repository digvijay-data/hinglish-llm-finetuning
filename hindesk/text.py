"""Small text helpers: order IDs, language, and the numbers a reply mentions."""

from __future__ import annotations

import re

_HINDI = set("""hai h he hain ho hua hui tha thi ka ki ke ko se mein mai main mera meri mere mujhe mujhse aap aapka
aapke aapki kya kab kaha kahan kaise kyu kyun kitna kitne nahi nhi nai mat bhi aur par lekin ye yeh wo woh iska iske isko
kar karo karna karni krna kardo do de dijiye kijiye gaya gya gayi gaye raha rahi rahe rha aaya aya aaye aayega milega mila
chahiye chaiye abhi tak bhai bhaiya ji paise paisa wapas wapis bhej bhejo badal bada chhota galat kharab tuta namaste
shukriya dhanyawad dhanyavaad theek accha achha haan yaar jaldi baat karao kisi zaroor bataiye maaf maafi liye andar
batao dedo dikhao kr krna krwana ek din jayega jayegi sakta sakte rahe lijiye rakhiye hum hu kal aaj sunao zara pakka""".split())
_ENGLISH = set("""the my is are was i you your it this that to of for and not has have been will can we our on be by in with please
where when how what do does did any there""".split())
_ID = re.compile(r"\bOD\d{5}\b", re.IGNORECASE)


def order_ids(text: str) -> list[str]:
    return [x.upper() for x in _ID.findall(text)]


def language(text: str) -> str:
    """'hi' for Hinglish in Roman script, 'en' for English. A rough word-list check."""
    if re.search(r"[\u0900-\u097f]", text):
        return "deva"
    tokens = re.findall(r"[a-z]+", text.lower())
    hindi, english = sum(t in _HINDI for t in tokens), sum(t in _ENGLISH for t in tokens)
    return "hi" if hindi and hindi >= english else "en"


def numbers(text: str) -> set[str]:
    return set(re.findall(r"\d+", text.replace(",", "")))
