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
    "client_profile": "1. जातक एवं जन्म विवरण (CLIENT & NATAL PROFILE)",
    "d1_planets": "2. लग्न कुंडली ग्रह स्पष्ट एवं के.पी. स्वामी (D1 & KP LORDS)",
    "sav_grid": "3. सर्वाष्टकवर्ग (SAV) राशि अनुसार शुभ बिंदु (1 - 12)",
    "medical_diag": "4. ज्योतिष-चिकित्सा एवं आयुर्वेदिक निदान (ASTROMEDICAL DIAGNOSTICS)",
    "ishta_kashta": "5. इष्ट एवं कष्ट फल (0 - 60 पैमाना)",
    "kp_cusps": "6. के.पी. (KP) 12 भाव स्पष्ट एवं उप-स्वामी",
    "dasha_varsha": "7. सक्रिय विंशोत्तरी एवं शूल दशा समय-सारणी",
    "gochara_remedy": "8. लाइव गोचर, उपाय एवं प्रश्न विचार",
    "bphs_houses": "9. बृहत् पाराशर होरा शास्त्र (BPHS) भाव विश्लेषण",
    "muhurta": "10. मुहूर्त एवं दैनिक पंचांग शुद्धि",
    "compatibility": "11. अष्टकूट गुण मिलान एवं मंगल दोष",
    "jaimini": "12. जैमिनी अरूढ़ पद, उपग्रह एवं नारायण दशा",
    "varshaphal": "13. ताजिक वर्षफल (वार्षिक सूर्य प्रवेश)",
}

COVER_HI: Dict[str, str] = {
    "top_tagline": "ज्योतिष  |  आयुर्वेद  |  अंतःस्रावी एवं नाड़ी निदान विज्ञान",
    "report_title": "नैदानिक ज्योतिष-चिकित्सा एवं आयुर्वेदिक निदान प्रतिवेदन",
    "prepared_for": "विशेष रूप से तैयार किया गया:",
    "consultant_title": "एस. राजा  |  चिकित्सा ज्योतिषी एवं नैदानिक सलाहकार",
    "consultant_sub": "संस्थापक, अर्धनारीश्वर एस्ट्रोमेडिकल सॉल्यूशंस  |  विशेषज्ञ सलाहकार, Ask.Ayurveda",
    "contact_line": "वेबसाइट: www.ardhnarishwar.in   |   व्हाट्सएप एवं परामर्श: +91-9111855115",
    "engine_line": "पाराशरी  *  के.पी. उप-स्वामी  *  भृगु नंदी नाड़ी  *  त्रिदोष-अंतःस्रावी विश्लेषण प्रणाली",
    "ad_sub": "सटीक चिकित्सा ज्योतिष  |  अंतःस्रावी एवं त्रिदोष निदान  |  कफ-पित्त-वात संतुलन",
    "ad_banner": "जब सामान्य रक्त जांच मूल कारण न पकड़ पाए, तब आपकी कुंडली सत्य प्रकट करती है।",
    "ad_intro": "अर्धनारीश्वर एस्ट्रोमेडिकल सॉल्यूशंस (AMA) शास्त्रीय पाराशरी, के.पी. उप-स्वामी, भृगु नंदी नाड़ी और आयुर्वेदिक त्रिदोष-अंतःस्रावी विज्ञान को एक सटीक नैदानिक प्रतिवेदन में समाहित करता है।",
    "pillars_heading": "हमारी प्रमुख नैदानिक एवं ज्योतिष-चिकित्सा परामर्श सेवाएं",
    "p1_t": "1. अंतःस्रावी एवं हार्मोनल मूल-कारण परीक्षण",
    "p1_d": "D1-D9 एवं वर्गोत्तम विश्लेषण द्वारा थायरॉइड, एड्रेनल, LH/FSH, पिट्यूटरी व चयापचय का सटीक आकलन।",
    "p2_t": "2. आयुर्वेदिक प्रकृति एवं ऋतुचर्या प्रोटोकॉल",
    "p2_d": "व्यक्तिगत वात-पित्त-कफ संतुलन, ऋतु अनुसार आहार-विहार एवं सौम्य बायोकेमिक मार्गदर्शन।",
    "p3_t": "3. कुंडली, चक्र एवं नाड़ी संरेखण (Alignment)",
    "p3_d": "दीर्घकालिक तनाव, अनिद्रा एवं भावनात्मक असंतुलन हेतु लक्षित ग्रह व सूक्ष्म-ऊर्जा संतुलन।",
    "p4_t": "4. करियर, वित्त एवं उपयुक्त नगर चयन",
    "p4_d": "महत्वपूर्ण व्यवसाय, स्थानांतरण और जीवन निर्णयों हेतु दशा एवं स्थान अनुकूलता विश्लेषण।",
    "dossier_heading": "गोपनीय जातक नैदानिक विवरण (CONFIDENTIAL CLIENT DOSSIER)",
    "desk_heading": "परामर्श एवं व्यक्तिगत बुकिंग डेस्क",
    "desk_note": "100% पूर्णतः गोपनीय नैदानिक-ज्योतिष विश्लेषण। उपाय व प्रोटोकॉल व्यक्तिगत परामर्श के उपरांत निर्धारित किए जाते हैं।",
}

CLINICAL_LABELS_HI: Dict[str, str] = {
    "vargottama": "वर्गोत्तम ग्रह एवं निदान आवरण",
    "clinical_yogas": "प्रमुख चिकित्सा योग एवं पाराशरी दृष्टि निष्कर्ष:",
    "endocrine_audit": "अंतःस्रावी ग्रंथि एवं अंग-भाव विश्लेषण:",
    "ritu_alert": "ऋतु एवं त्रिदोष संवेदनशीलता",
    "dasha_timeline": "सक्रिय नैदानिक दशा",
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
