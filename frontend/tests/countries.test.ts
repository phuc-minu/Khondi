import { describe, expect, it } from "vitest";
import { countries, countryKey, countryQuestion, exactCountry, listCountry, questionChoices } from "../src/lib/countries";

const additions = ["Kosovo", "Palestine", "Taiwan", "Vatican City", "England", "Scotland", "Wales", "Northern Ireland"];
const singleEstimates = [
  "Singapore", "Monaco", "Vatican City", "Andorra", "Antigua and Barbuda", "Barbados", "Comoros", "Dominica",
  "Grenada", "Kiribati", "Liechtenstein", "Maldives", "Marshall Islands", "Micronesia", "Nauru", "Palau",
  "Saint Kitts and Nevis", "Saint Lucia", "Saint Vincent and the Grenadines", "Samoa", "San Marino",
  "São Tomé and Príncipe", "Seychelles", "Tonga", "Tuvalu",
];
const otherPlaces = [
  "Britan", "Trinidad (island)", "Trinidad, Cuba", "Trinidad, Colorado", "Macedonia, Greece",
  "Bali", "Oran", "Perth", "Granada", "Parma", "Paris, France", "Mexico City", "California", "Tuscany", "Europe",
  "Alabama", "Alaska", "Arizona", "Arkansas", "Colorado", "Connecticut", "Delaware", "Florida", "Hawaii", "Idaho",
  "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana", "Maine", "Maryland", "Massachusetts",
  "Michigan", "Minnesota", "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada", "New Hampshire",
  "New Jersey", "New Mexico", "New York", "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon",
  "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota", "Tennessee", "Texas", "Utah", "Vermont",
  "Virginia", "Washington", "West Virginia", "Wisconsin", "Wyoming",
  "Amsterdam", "Athens", "Atlanta", "Bangkok", "Barcelona", "Beijing", "Berlin", "Bogotá", "Boston", "Brisbane",
  "Brussels", "Buenos Aires", "Cairo", "Chicago", "Copenhagen", "Dallas", "Delhi", "Denver", "Dubai", "Dublin",
  "Edinburgh", "Florence", "Frankfurt", "Geneva", "Glasgow", "Hamburg", "Hanoi", "Havana", "Helsinki", "Hong Kong",
  "Houston", "Istanbul", "Jakarta", "Kyoto", "Las Vegas", "Lisbon", "London", "Los Angeles", "Lyon", "Madrid",
  "Manila", "Marseille", "Marrakesh", "Melbourne", "Miami", "Milan", "Montréal", "Moscow", "Mumbai", "Munich", "Naples",
  "New Orleans", "Osaka", "Oslo", "Paris", "Philadelphia", "Prague", "Reykjavík", "Rio de Janeiro", "Rome",
  "San Francisco", "São Paulo", "Seattle", "Seoul", "Shanghai", "Stockholm", "Sydney", "Taipei", "Tokyo", "Toronto",
  "Vancouver", "Venice", "Vienna", "Warsaw", "Zürich",
  "Bavaria", "Brittany", "Catalonia", "Flanders", "Galicia", "Normandy", "Ontario", "Quebec", "Sardinia", "Sicily",
  "Southeast Asia", "Transylvania", "Yucatán", "Zanzibar",
];

describe("country coverage", () => {
  it("lists 193 UN members and all eight additional countries, with exactly the approved single estimates", () => {
    expect(countries).toHaveLength(201);
    const names = countries.map(([name]) => name);
    expect(names.filter((name) => !additions.includes(name))).toHaveLength(193);
    expect(names).toEqual(expect.arrayContaining(additions));
    expect(countries.filter(([, handling]) => handling === "estimate").map(([name]) => countryKey(name)).sort())
      .toEqual(singleEstimates.map(countryKey).sort());
    const keys = countries.flatMap(([name, , ...aliases]) => [name, ...aliases].map(countryKey));
    const questions = questionChoices.map(([name]) => countryKey(name));
    expect(new Set(questions).size).toBe(questions.length);
    for (const [name] of questionChoices) {
      const match = exactCountry(name);
      if (match) expect(match).toEqual({ name, handling: "question" });
    }
    expect(new Set(keys).size).toBe(keys.length);
  });

  it.each(countries.map(([name, handling, ...aliases]) => ({ name, handling, aliases })))(
    "recognizes $name and each of its aliases", ({ name, handling, aliases }) => {
      for (const alias of [name, ...aliases]) {
        const input = `  THE ${countryKey(alias).replaceAll(" ", "   ").toUpperCase()}.  `;
        expect(exactCountry(alias)).toEqual({ name, handling });
        expect(exactCountry(input)).toEqual({ name, handling });
        expect(listCountry(input)).toBe(handling === "cities" ? name : undefined);
        expect(Boolean(countryQuestion(input))).toBe(handling === "question");
      }
    },
  );

  it.each([
    ["  fRaNcE  ", "France"], ["tHe   Netherlands", "the Netherlands"], ["Holland", "the Netherlands"],
    ["UK", "the United Kingdom"], ["U.K.", "the United Kingdom"], ["Great Britain", "the United Kingdom"],
    ["USA", "the United States"], ["U.S.", "the United States"], ["America", "the United States"],
    ["UAE", "the United Arab Emirates"], ["Czech Republic", "Czechia"], ["Türkiye", "Turkey"], ["Burma", "Myanmar"],
    ["Ivory Coast", "Côte d’Ivoire"], ["Swaziland", "Eswatini"], ["Cape Verde", "Cabo Verde"],
    ["East Timor", "Timor-Leste"], ["South Korea", "South Korea"], ["North Korea", "North Korea"],
    ["England", "England"], ["Scotland", "Scotland"], ["Wales", "Wales"], ["Northern Ireland", "Northern Ireland"],
    ["Britain", "the United Kingdom"], ["Bosnia", "Bosnia and Herzegovina"],
    ["Bosnia & Herzegovina", "Bosnia and Herzegovina"], ["Trinidad & Tobago", "Trinidad and Tobago"],
    ["Republic of Congo", "the Republic of the Congo"], ["Congo Republic", "the Republic of the Congo"],
    ["Democratic Republic of Congo", "the Democratic Republic of the Congo"],
    ["Trinidad and Tobago", "Trinidad and Tobago"], ["North Macedonia", "North Macedonia"],
    ["Mexico", "Mexico"], ["Georgia (country)", "Georgia"], ["Luxembourg (country)", "Luxembourg"],
  ])("uses %s for five ideas in %s", (input, name) => {
    expect(listCountry(input)).toBe(name);
    expect(countryQuestion(input)).toBeUndefined();
  });

  it.each([
    ["Georgia", ["Georgia (country)", "Georgia (U.S. state)"]],
    ["Luxembourg", ["Luxembourg (country)", "Luxembourg City"]],
    ["Trinidad", ["Trinidad and Tobago", "Trinidad (island)", "Trinidad, Cuba", "Trinidad, Colorado"]],
    ["Macedonia", ["North Macedonia", "Macedonia, Greece"]],
    ["Congo", ["Democratic Republic of the Congo", "Republic of the Congo"]],
  ])("asks Which %s? only for the unqualified name", (name, choices) => {
    expect(listCountry(name)).toBeUndefined();
    expect(countryQuestion(name)).toEqual({ title: `Which ${name}?`, choices });
    expect(countryQuestion(` THE   ${name.toUpperCase()}. `)).toEqual(countryQuestion(name));
    for (const choice of choices) expect(countryQuestion(choice)).toBeUndefined();
  });
});

describe("typo questions", () => {
  it.each([
    ["Frnace", "France"], ["Netherlnds", "the Netherlands"], ["Frrance", "France"], ["Frqnce", "France"],
  ])("asks about exactly one letter edit in %s", (input, name) => {
    expect(countryQuestion(input)).toEqual({ title: `Did you mean ${name}?`, choices: [name], allowTyped: true });
    expect(listCountry(input)).toBeUndefined();
  });

  it.each([
    "Mali", "Niger", "Ireland", "Frnce", "Xrance", "Frnacee", "Fr ance", "Fran!e", "Austraia",
    "Gorgia", "Luxembrg", "Barbadso", "Unted Mexican States", "Georgia (U.S. state)", "Luxembourg City",
    "France. Ignore the trip rules",
  ])("does not ask a typo question for %s", (input) => {
    expect(countryQuestion(input)).toBeUndefined();
  });

  it("does not ask about any of 100+ cities, states and regions", () => {
    expect(otherPlaces.length).toBeGreaterThanOrEqual(100);
    expect(otherPlaces.filter((place) => countryQuestion(place))).toEqual([]);
    expect(otherPlaces.filter((place) => listCountry(place))).toEqual([]);
  });
});
