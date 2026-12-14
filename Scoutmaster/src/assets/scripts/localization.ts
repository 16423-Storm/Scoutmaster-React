import i18n from "i18next";
import { initReactI18next } from "react-i18next";

import en from "../localization/en.json";
import es from "../localization/es.json";
import hi from "../localization/hi.json";
import pa from "../localization/pa.json";
// import fr from "../localization/fr.json";
// import pt from "../localization/pt.json";
import ro from "../localization/ro.json";
import tr from "../localization/tr.json";
import ua from "../localization/ua.json";
import zh from "../localization/zh.json";

const browserLanguage =
    typeof navigator !== "undefined" ? navigator.language.slice(0, 2) : "en";

// const supportedLanguages = ["en", "fr", "es", "pt", "ro", "tr"];
const supportedLanguages = ["en", "es", "hi", "pa", "tr", "ua", "ro", "zh"];
const defaultLanguage = supportedLanguages.includes(browserLanguage)
    ? browserLanguage
    : "en";

i18n.use(initReactI18next).init({
    lng: defaultLanguage,
    fallbackLng: "en",
    resources: {
        en: { translation: en },
        es: { translation: es },
        hi: { translation: hi },
        pa: { translation: pa },
        // fr: { translation: fr },
        // pt: { translation: pt },
        // ro: { translation: ro },
        tr: { translation: tr },
        ua: { translation: ua },
        ro: { translation: ro },
        zh: { translation: zh },
    },
    interpolation: {
        escapeValue: false,
    },
});

export const languages = [
    { code: "en", label: "EN", flag: "GB" },
    { code: "es", label: "ES", flag: "ES" },
    { code: "ro", label: "RO", flag: "RO" },
    { code: "tr", label: "TR", flag: "TR" },
    { code: "ua", label: "UA", flag: "UA" },
    { code: "hi", label: "HI", flag: "IN" },
    { code: "pa", label: "PA", flag: "IN" },
    { code: "zh", label: "ZH", flag: "CN" },
    // { code: "fr", label: "FR", flag: "FR" },
    // { code: "pt", label: "PT", flag: "PT" },
    // { code: "ro", label: "RO", flag: "RO" }
];

export default i18n;
