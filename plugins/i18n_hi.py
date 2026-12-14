"""
plugins/i18n_hi.py
Hindi (Devanagari) consultation labels and Jyotish/Ayurvedic glossary
for Ardhnarishwar Astromedical Solutions (ardhnarishwar.in).
"""

from __future__ import annotations

from typing import Dict

RASHI_HI: Dict[str, str] = {
    "Aries": "मेष",
    "Taurus": "वृषभ",
    "Gemini": "मिथुन",
    "Cancer": "कर्क",
    "Leo": "सिंह",
    "Virgo": "कन्या",
    "Libra": "तुला",
    "Scorpio": "वृश्चिक",
    "Sagittarius": "धनु",
    "Capricorn": "मकर",
    "Aquarius": "कुम्भ",
    "Pisces": "मीन",
}

GRAHA_HI: Dict[str, str] = {
    "Lagna": "लग्न",
    "Sun": "सूर्य",
    "Moon": "चन्द्र",
    "Mars": "मंगल",
    "Mercury": "बुध",
    "Jupiter": "गुरु",
    "Venus": "शुक्र",
    "Saturn": "शनि",
    "Rahu": "राहु",
    "Ketu": "केतु",
}

DOSHA_HI: Dict[str, str] = {
    "Vata": "वात",
    "Pitta": "पित्त",
    "Kapha": "कफ",
}

AYU_CATEGORY_HI: Dict[str, str] = {
    "Alpayu (<32 yrs)": "अल्पायु (<32 वर्ष)",
    "Madhyayu (32-70 yrs)": "मध्यायु (32-70 वर्ष)",
    "Purnayu (>70 yrs)": "पूर्णायु (>70 वर्ष)",
}

SECTION_HEADERS_HI: Dict[str, str] = {
    "birth_profile": "1. जातक जन्म विवरण एवं जैमिनी सार",
    "d1_planets": "2. ग्रह स्पष्ट एवं के.पी. स्वामी (D1 लग्न कुण्डली)",
    "kp_cusps": "6. के.पी. (KP) 12 भाव स्पष्ट एवं उप-स्वामी",
    "sav_grid": "3. सर्वाष्टकवर्ग (SAV) राशि अनुसार शुभ बिंदु (1 - 12)",
    "medical_diag": "4. ज्योतिष-चिकित्सा एवं आयुर्वेदिक निदान",
    "trik_houses": "6. त्रिक भाव (षष्ठ, अष्टम, द्वादश) विश्लेषण",
    "ishta_kashta": "5. इष्ट फल एवं कष्ट फल (0 - 60 पैमाना)",
    "muhurta": "8. मुहूर्त एवं दैनिक पंचांग शुद्धि",
    "compatibility": "9. अष्टकूट गुण मिलान एवं मंगल दोष",
    "dasha_varsha": "7. सक्रिय विंशोत्तरी एवं शूला दशा समय-सारणी",
}


def tr_sign(sign_en: str, lang: str = "en") -> str:
    if lang != "hi" or not sign_en:
        return sign_en
    hi = RASHI_HI.get(sign_en)
    return f"{hi} ({sign_en})" if hi else sign_en


def tr_planet(planet_en: str, lang: str = "en") -> str:
    if lang != "hi" or not planet_en:
        return planet_en
    hi = GRAHA_HI.get(planet_en)
    return f"{hi} ({planet_en})" if hi else planet_en


def tr_dosha(dosha_en: str, lang: str = "en") -> str:
    if lang != "hi" or not dosha_en:
        return dosha_en
    hi = DOSHA_HI.get(dosha_en)
    return f"{hi} ({dosha_en})" if hi else dosha_en


CLINICAL_LABELS_HI: Dict[str, str] = {
    "vargottama": "वर्गोत्तम ग्रह एवं निदान आवरण (Vargottama & Diagnostic Masking)",
    "clinical_yogas": "प्रमुख चिकित्सा योग एवं नवमांश पुष्टि (Clinical Yogas & D9 Clusters)",
    "endocrine_audit": "अंतःस्रावी ग्रंथि विश्लेषण (Endocrine Gland Audit)",
    "ritu_alert": "ऋतु एवं त्रिदोष संवेदनशीलता (Seasonal Ritu Sensitivity)",
    "dasha_timeline": "दशा चिकित्सा समय-रेखा (Dasha Clinical Timeline)",
}
