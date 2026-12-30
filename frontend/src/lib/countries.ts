type Country = readonly [name: string, handling: "cities" | "estimate" | "question", ...aliases: string[]];

export const countries: readonly Country[] = [
  ["Afghanistan", "cities"],
  ["Albania", "cities"],
  ["Algeria", "cities"],
  ["Andorra", "estimate"],
  ["Angola", "cities"],
  ["Antigua and Barbuda", "estimate"],
  ["Argentina", "cities"],
  ["Armenia", "cities"],
  ["Australia", "cities"],
  ["Austria", "cities"],
  ["Azerbaijan", "cities"],
  ["the Bahamas", "cities", "Commonwealth of the Bahamas"],
  ["Bahrain", "cities"],
  ["Bangladesh", "cities"],
  ["Barbados", "estimate"],
  ["Belarus", "cities"],
  ["Belgium", "cities"],
  ["Belize", "cities"],
  ["Benin", "cities"],
  ["Bhutan", "cities"],
  ["Bolivia", "cities", "Plurinational State of Bolivia"],
  ["Bosnia and Herzegovina", "cities", "Bosnia-Herzegovina", "Bosnia", "Bosnia & Herzegovina"],
  ["Botswana", "cities"],
  ["Brazil", "cities"],
  ["Brunei", "cities", "Brunei Darussalam"],
  ["Bulgaria", "cities"],
  ["Burkina Faso", "cities"],
  ["Burundi", "cities"],
  ["Cabo Verde", "cities", "Cape Verde"],
  ["Cambodia", "cities"],
  ["Cameroon", "cities"],
  ["Canada", "cities"],
  ["the Central African Republic", "cities"],
  ["Chad", "cities"],
  ["Chile", "cities"],
  ["China", "cities", "People's Republic of China", "PRC"],
  ["Colombia", "cities"],
  ["the Comoros", "estimate"],
  ["Costa Rica", "cities"],
  ["Côte d’Ivoire", "cities", "Côte d'Ivoire", "Ivory Coast"],
  ["Croatia", "cities"],
  ["Cuba", "cities"],
  ["Cyprus", "cities"],
  ["Czechia", "cities", "Czech Republic"],
  ["the Democratic Republic of the Congo", "cities", "DR Congo", "DRC", "Congo-Kinshasa", "Democratic Republic of Congo"],
  ["Denmark", "cities"],
  ["Djibouti", "cities"],
  ["Dominica", "estimate"],
  ["the Dominican Republic", "cities"],
  ["Ecuador", "cities"],
  ["Egypt", "cities"],
  ["El Salvador", "cities"],
  ["England", "cities"],
  ["Equatorial Guinea", "cities"],
  ["Eritrea", "cities"],
  ["Estonia", "cities"],
  ["Eswatini", "cities", "Swaziland"],
  ["Ethiopia", "cities"],
  ["Fiji", "cities"],
  ["Finland", "cities"],
  ["France", "cities", "French Republic"],
  ["Gabon", "cities"],
  ["the Gambia", "cities"],
  ["Georgia", "question"],
  ["Germany", "cities", "Federal Republic of Germany"],
  ["Ghana", "cities"],
  ["Greece", "cities", "Hellenic Republic"],
  ["Grenada", "estimate"],
  ["Guatemala", "cities"],
  ["Guinea", "cities", "Guinea-Conakry"],
  ["Guinea-Bissau", "cities", "Guinea Bissau"],
  ["Guyana", "cities"],
  ["Haiti", "cities"],
  ["Honduras", "cities"],
  ["Hungary", "cities"],
  ["Iceland", "cities"],
  ["India", "cities", "Republic of India"],
  ["Indonesia", "cities"],
  ["Iran", "cities", "Islamic Republic of Iran"],
  ["Iraq", "cities"],
  ["Ireland", "cities", "Republic of Ireland", "Éire"],
  ["Israel", "cities"],
  ["Italy", "cities", "Italian Republic"],
  ["Jamaica", "cities"],
  ["Japan", "cities"],
  ["Jordan", "cities", "Hashemite Kingdom of Jordan"],
  ["Kazakhstan", "cities"],
  ["Kenya", "cities"],
  ["Kiribati", "estimate"],
  ["Kosovo", "cities"],
  ["Kuwait", "cities", "State of Kuwait"],
  ["Kyrgyzstan", "cities", "Kyrgyz Republic"],
  ["Laos", "cities", "Lao PDR", "Lao People's Democratic Republic"],
  ["Latvia", "cities"],
  ["Lebanon", "cities"],
  ["Lesotho", "cities"],
  ["Liberia", "cities"],
  ["Libya", "cities"],
  ["Liechtenstein", "estimate"],
  ["Lithuania", "cities"],
  ["Luxembourg", "question"],
  ["Madagascar", "cities"],
  ["Malawi", "cities"],
  ["Malaysia", "cities"],
  ["the Maldives", "estimate"],
  ["Mali", "cities"],
  ["Malta", "cities"],
  ["the Marshall Islands", "estimate"],
  ["Mauritania", "cities"],
  ["Mauritius", "cities"],
  ["Mexico", "cities", "United Mexican States"],
  ["Micronesia", "estimate", "Federated States of Micronesia"],
  ["Moldova", "cities", "Republic of Moldova"],
  ["Monaco", "estimate"],
  ["Mongolia", "cities"],
  ["Montenegro", "cities"],
  ["Morocco", "cities"],
  ["Mozambique", "cities"],
  ["Myanmar", "cities", "Burma"],
  ["Namibia", "cities"],
  ["Nauru", "estimate"],
  ["Nepal", "cities"],
  ["the Netherlands", "cities", "Holland"],
  ["New Zealand", "cities", "Aotearoa"],
  ["Nicaragua", "cities"],
  ["Niger", "cities"],
  ["Nigeria", "cities"],
  ["North Korea", "cities", "DPRK", "Democratic People's Republic of Korea"],
  ["North Macedonia", "cities", "Republic of North Macedonia"],
  ["Northern Ireland", "cities"],
  ["Norway", "cities"],
  ["Oman", "cities"],
  ["Pakistan", "cities"],
  ["Palau", "estimate"],
  ["Palestine", "cities", "State of Palestine"],
  ["Panama", "cities"],
  ["Papua New Guinea", "cities", "PNG"],
  ["Paraguay", "cities"],
  ["Peru", "cities"],
  ["the Philippines", "cities", "Republic of the Philippines"],
  ["Poland", "cities"],
  ["Portugal", "cities"],
  ["Qatar", "cities"],
  ["the Republic of the Congo", "cities", "Congo-Brazzaville", "Republic of Congo", "Congo Republic"],
  ["Romania", "cities"],
  ["Russia", "cities", "Russian Federation"],
  ["Rwanda", "cities"],
  ["Saint Kitts and Nevis", "estimate", "St. Kitts and Nevis"],
  ["Saint Lucia", "estimate", "St. Lucia"],
  ["Saint Vincent and the Grenadines", "estimate", "St. Vincent and the Grenadines"],
  ["Samoa", "estimate", "Independent State of Samoa"],
  ["San Marino", "estimate"],
  ["São Tomé and Príncipe", "estimate"],
  ["Saudi Arabia", "cities"],
  ["Scotland", "cities"],
  ["Senegal", "cities"],
  ["Serbia", "cities"],
  ["the Seychelles", "estimate"],
  ["Sierra Leone", "cities"],
  ["Singapore", "estimate"],
  ["Slovakia", "cities", "Slovak Republic"],
  ["Slovenia", "cities"],
  ["the Solomon Islands", "cities"],
  ["Somalia", "cities"],
  ["South Africa", "cities"],
  ["South Korea", "cities", "Republic of Korea", "ROK"],
  ["South Sudan", "cities"],
  ["Spain", "cities"],
  ["Sri Lanka", "cities"],
  ["Sudan", "cities"],
  ["Suriname", "cities"],
  ["Sweden", "cities"],
  ["Switzerland", "cities", "Swiss Confederation"],
  ["Syria", "cities", "Syrian Arab Republic"],
  ["Taiwan", "cities", "Republic of China"],
  ["Tajikistan", "cities"],
  ["Tanzania", "cities", "United Republic of Tanzania"],
  ["Thailand", "cities", "Kingdom of Thailand"],
  ["Timor-Leste", "cities", "Timor Leste", "East Timor"],
  ["Togo", "cities"],
  ["Tonga", "estimate"],
  ["Trinidad and Tobago", "cities", "Trinidad & Tobago"],
  ["Tunisia", "cities"],
  ["Turkey", "cities", "Türkiye"],
  ["Turkmenistan", "cities"],
  ["Tuvalu", "estimate"],
  ["Uganda", "cities"],
  ["Ukraine", "cities"],
  ["the United Arab Emirates", "cities", "UAE"],
  ["the United Kingdom", "cities", "UK", "Great Britain", "Britain", "United Kingdom of Great Britain and Northern Ireland"],
  ["the United States", "cities", "United States of America", "USA", "US", "America"],
  ["Uruguay", "cities"],
  ["Uzbekistan", "cities"],
  ["Vanuatu", "cities"],
  ["Vatican City", "estimate", "Holy See", "Vatican City State"],
  ["Venezuela", "cities", "Bolivarian Republic of Venezuela"],
  ["Vietnam", "cities", "Viet Nam"],
  ["Wales", "cities"],
  ["Yemen", "cities"],
  ["Zambia", "cities"],
  ["Zimbabwe", "cities"],
];

export function countryKey(value: string) {
  return value.normalize("NFD").replace(/\p{M}|\./gu, "").toLowerCase()
    .trim().replace(/\s+/gu, " ").replace(/^the /u, "");
}

const exact = new Map(countries.flatMap(([name, handling, ...aliases]) =>
  [name, ...aliases].map((alias) => [countryKey(alias), { name, handling }] as const)));
for (const name of ["Georgia", "Luxembourg"]) {
  exact.set(countryKey(`${name} (country)`), { name, handling: "cities" });
}

export function exactCountry(destination: string) {
  return exact.get(countryKey(destination));
}

export function listCountry(destination: string) {
  const country = exactCountry(destination);
  return country?.handling === "cities" ? country.name : undefined;
}

export type CountryQuestion = { title: string; choices: readonly string[]; allowTyped?: boolean };

export const questionChoices: readonly [string, readonly string[]][] = [
  ["Georgia", ["Georgia (country)", "Georgia (U.S. state)"]],
  ["Luxembourg", ["Luxembourg (country)", "Luxembourg City"]],
  ["Congo", ["Democratic Republic of the Congo", "Republic of the Congo"]],
  ["Trinidad", ["Trinidad and Tobago", "Trinidad (island)", "Trinidad, Cuba", "Trinidad, Colorado"]],
  ["Macedonia", ["North Macedonia", "Macedonia, Greece"]],
];
const questions = new Map(questionChoices.map(([name, choices]) =>
  [countryKey(name), { title: `Which ${name}?`, choices }] as const));

const letter = /^\p{L}$/u;
const letters = (value: string) => value.match(/\p{L}/gu)?.length ?? 0;

function oneEdit(left: string, right: string) {
  const first = [...left];
  const second = [...right];
  const [short, long] = first.length <= second.length ? [first, second] : [second, first];
  let index = 0;
  while (index < short.length && short[index] === long[index]) index++;
  const a = short[index];
  const b = long[index];
  if (!b || !letter.test(b)) return false;
  const tail = (start: number) => short.slice(start).join("");
  if (long.length === short.length + 1) return tail(index) === long.slice(index + 1).join("");
  if (long.length !== short.length || !a || !letter.test(a)) return false;
  return tail(index + 1) === long.slice(index + 1).join("") ||
    (a === long[index + 1] && b === short[index + 1] && tail(index + 2) === long.slice(index + 2).join(""));
}

export function countryQuestion(destination: string): CountryQuestion | undefined {
  const key = countryKey(destination);
  const question = questions.get(key);
  if (question) return question;
  if (exact.has(key) || letters(key) < 6) return undefined;

  const candidates = countries.filter(([name]) => {
    const candidate = countryKey(name);
    return candidate[0] === key[0] && letters(candidate) >= 6 && oneEdit(key, candidate);
  });
  const [match] = candidates;
  if (candidates.length === 1 && match?.[1] === "cities") {
    const [name] = match;
    return { title: `Did you mean ${name}?`, choices: [name], allowTyped: true };
  }
}
