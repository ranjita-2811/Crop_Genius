import en from './en.json';
import kn from './kn.json';
import hi from './hi.json';

const LOCALES = { en, kn, hi };

export const translate = (lang, key) => {
  if (!LOCALES[lang]) lang = 'en';
  return LOCALES[lang][key] ?? key;
};
