import type { FoodItem } from '../types';

/**
 * Approximate household-serving values. Ranges reflect brand, size and
 * preparation differences — they are educational estimates, not precise
 * measurements. Typical values are rounded from standard food-composition
 * references (USDA FoodData Central typical entries) and labelled 'rough'
 * where variation is large.
 */
const SRC = 'Approximate, rounded from USDA FoodData Central typical entries';

export const FOODS: FoodItem[] = [
  { id: 'milk', name: 'Milk (full-fat)', group: 'dairy', serving: '1 glass (250 ml)', servingGrams: 250, proteinG: [7.5, 8.5], energyKcal: [140, 160], state: 'as sold', confidence: 'typical', note: 'Split across the day if you drink more. Low-fat milk has similar protein with less energy. Skip if it does not agree with you.', source: SRC, buyUnit: 'L', servingsPerBuyUnit: 4 },
  { id: 'laban', name: 'Laban / plain yoghurt drink', group: 'dairy', serving: '1 cup (240 ml)', servingGrams: 240, proteinG: [6, 9], energyKcal: [90, 150], state: 'as sold', confidence: 'rough', note: 'Varies widely by brand — check the label.', source: SRC, buyUnit: 'L', servingsPerBuyUnit: 4 },
  { id: 'egg', name: 'Egg, boiled', group: 'eggs', serving: '1 large egg', servingGrams: 50, proteinG: [5.5, 6.5], energyKcal: [70, 80], state: 'cooked', confidence: 'typical', source: SRC, buyUnit: 'dozen', servingsPerBuyUnit: 12 },
  { id: 'banana', name: 'Banana', group: 'fruit', serving: '1 medium', servingGrams: 118, proteinG: [1, 1.5], energyKcal: [95, 110], state: 'raw', confidence: 'typical', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 7 },
  { id: 'orange', name: 'Orange', group: 'fruit', serving: '1 medium', servingGrams: 130, proteinG: [1, 1.3], energyKcal: [60, 70], state: 'raw', confidence: 'typical', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 6 },
  { id: 'dates', name: 'Dates', group: 'fruit', serving: '3 dates (about 25–30 g)', servingGrams: 27, proteinG: [0.5, 0.8], energyKcal: [70, 85], state: 'as sold', confidence: 'rough', note: 'Good quick energy, but not a protein source. Large varieties (e.g. Medjool) are about double per date.', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 35 },
  { id: 'peanuts', name: 'Peanuts, roasted', group: 'nuts-seeds', serving: 'Small handful (30 g)', servingGrams: 30, proteinG: [7, 8], energyKcal: [165, 180], state: 'as sold', confidence: 'typical', note: 'Choose unsalted or lightly salted when possible.', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 33 },
  { id: 'rice-cooked', name: 'Rice, cooked', group: 'grains', serving: '1 cup cooked (about 160 g)', servingGrams: 160, proteinG: [3.5, 4.5], energyKcal: [190, 215], state: 'cooked', confidence: 'typical', note: 'Dry rice roughly triples in weight when cooked; 1 kg dry ≈ 16–18 cups cooked.', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 17 },
  { id: 'khubz', name: 'Arabic bread (khubz)', group: 'grains', serving: '1 medium round (about 60 g)', servingGrams: 60, proteinG: [5, 6], energyKcal: [155, 175], state: 'as sold', confidence: 'rough', source: SRC, buyUnit: 'pack', servingsPerBuyUnit: 5 },
  { id: 'chicken-breast', name: 'Chicken breast, cooked', group: 'meat-poultry', serving: 'Palm-sized piece (about 100 g cooked)', servingGrams: 100, proteinG: [28, 32], energyKcal: [150, 175], state: 'cooked', confidence: 'typical', note: '1 kg raw ≈ 7 cooked servings.', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 7 },
  { id: 'chicken-other', name: 'Chicken (thigh / mixed pieces), cooked', group: 'meat-poultry', serving: 'About 100 g cooked meat', servingGrams: 100, proteinG: [23, 27], energyKcal: [180, 230], state: 'cooked', confidence: 'rough', note: 'Often cheaper than breast. Values depend on skin and cut.', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 5 },
  { id: 'chicken-gizzard', name: 'Chicken gizzards, cooked', group: 'meat-poultry', serving: 'About 100 g cooked', servingGrams: 100, proteinG: [27, 31], energyKcal: [145, 160], state: 'cooked', confidence: 'rough', note: 'Affordable protein; cook until tender and to 74 °C.', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 7 },
  { id: 'chicken-liver', name: 'Chicken liver, cooked (occasional)', group: 'meat-poultry', serving: 'Small portion (about 50–75 g cooked)', servingGrams: 60, proteinG: [13, 18], energyKcal: [100, 130], state: 'cooked', confidence: 'rough', note: 'Very high in preformed vitamin A — a small portion can be close to the adult daily upper limit. Keep it occasional (no more than about once a week) and do not combine with vitamin A supplements.', source: SRC, buyUnit: 'pack', servingsPerBuyUnit: 7 },
  { id: 'sardines', name: 'Sardines, canned', group: 'fish', serving: '1 small can, drained (about 90 g)', servingGrams: 90, proteinG: [19, 23], energyKcal: [180, 210], state: 'as sold', confidence: 'rough', source: SRC, buyUnit: 'can', servingsPerBuyUnit: 1 },
  { id: 'tuna', name: 'Tuna, canned in water', group: 'fish', serving: '1 small can, drained (about 120 g)', servingGrams: 120, proteinG: [24, 28], energyKcal: [110, 140], state: 'as sold', confidence: 'rough', source: SRC, buyUnit: 'can', servingsPerBuyUnit: 1 },
  { id: 'dhal', name: 'Dhal (lentils), cooked', group: 'legumes', serving: '1 cup cooked (about 200 g)', servingGrams: 200, proteinG: [14, 18], energyKcal: [210, 240], state: 'cooked', confidence: 'typical', note: '1 kg dry lentils ≈ 12 cooked cups.', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 12 },
  { id: 'foul', name: 'Foul (fava beans), cooked/canned', group: 'legumes', serving: '1 cup (about 170–200 g)', servingGrams: 185, proteinG: [12, 15], energyKcal: [180, 230], state: 'cooked', confidence: 'rough', note: 'A 400 g can is about 2 servings. Rinse to reduce salt if you like.', source: SRC, buyUnit: 'can', servingsPerBuyUnit: 2 },
  { id: 'chickpeas', name: 'Chickpeas, cooked/canned', group: 'legumes', serving: '1 cup drained (about 160 g)', servingGrams: 160, proteinG: [12, 15], energyKcal: [240, 270], state: 'cooked', confidence: 'typical', note: 'A 400 g can (≈240 g drained) is about 1.5 servings.', source: SRC, buyUnit: 'can', servingsPerBuyUnit: 1.5 },
  { id: 'mixed-veg', name: 'Vegetables (mixed), cooked or salad', group: 'vegetables', serving: '1 cup (about 150 g)', servingGrams: 150, proteinG: [2, 4], energyKcal: [40, 80], state: 'cooked', confidence: 'rough', note: 'Tomato, cucumber, onion, carrot, cabbage, okra — whatever is cheap and fresh.', source: SRC, buyUnit: 'kg', servingsPerBuyUnit: 6 },
];

export function foodById(id: string): FoodItem | undefined {
  return FOODS.find((f) => f.id === id);
}

export interface PrepCard {
  id: string;
  title: string;
  minutes: string;
  steps: string[];
  safety: string[];
}

export const PREP_CARDS: PrepCard[] = [
  {
    id: 'prep-eggs',
    title: 'Boiled eggs (batch for 2–3 days)',
    minutes: '12–15 min',
    steps: [
      'Place eggs in a pot and cover with cold water by about 2 cm.',
      'Bring to a boil, then lower the heat and simmer 9–12 minutes for a firm yolk.',
      'Cool in cold water, then refrigerate in their shells.',
    ],
    safety: ['Cook until the white and yolk are firm.', 'Refrigerate within 2 hours and eat within about 7 days (peeled eggs: sooner).'],
  },
  {
    id: 'prep-chicken',
    title: 'Simple chicken pan-fry',
    minutes: '15–20 min',
    steps: [
      'Cut chicken into even strips so it cooks evenly. Season with salt, pepper and spices you like.',
      'Heat a little oil in a pan on medium-high heat.',
      'Cook 5–7 minutes per side (strips cook faster), turning, until no pink remains and juices run clear.',
      'Check the thickest piece reaches 74 °C (165 °F) with a food thermometer if you have one.',
    ],
    safety: [
      'Do not wash raw chicken — it spreads bacteria around the sink. Cooking kills them.',
      'Use a separate board and knife for raw chicken, or wash them with hot soapy water before other foods.',
      'Wash your hands after touching raw chicken.',
      'Refrigerate leftovers within 2 hours; eat within 3–4 days.',
    ],
  },
  {
    id: 'prep-rice',
    title: 'Rice + vegetables + protein plate',
    minutes: '10 min (with pre-cooked rice)',
    steps: [
      'Reheat a cup of cooked rice until steaming hot all the way through.',
      'Add a cup of vegetables (salad or quickly cooked).',
      'Add a palm-sized protein: chicken, eggs, dhal, beans, sardines or tuna.',
    ],
    safety: ['Cool cooked rice quickly and refrigerate within an hour or two; reheat only once, until piping hot.'],
  },
  {
    id: 'prep-dhal',
    title: 'Dhal or beans (batch)',
    minutes: '25–35 min (lentils) · 5 min (canned beans)',
    steps: [
      'Rinse red lentils, then simmer 1 cup lentils in about 3 cups water with turmeric and salt for 20–25 minutes, stirring.',
      'Fry onion, garlic and spices in a little oil, then mix in.',
      'For canned foul or chickpeas: drain, rinse, warm through, season with lemon, cumin and a little oil.',
    ],
    safety: ['Refrigerate within 2 hours; eat within 3–4 days or freeze portions.'],
  },
  {
    id: 'prep-milk-fruit',
    title: 'Milk and fruit (no cooking)',
    minutes: '2 min',
    steps: ['A glass of milk with a banana or orange, or a few dates with laban.'],
    safety: ['Keep milk refrigerated and check the date.'],
  },
  {
    id: 'prep-liver',
    title: 'Chicken liver (occasional small portion)',
    minutes: '10–15 min',
    steps: [
      'Trim any green or discoloured parts. Pat dry; do not rinse in the sink.',
      'Cook in a hot pan with onion and spices, turning, until browned outside and no longer pink inside.',
      'Cook to 74 °C (165 °F) in the centre — check with a food thermometer.',
      'Serve a small portion (about 50–75 g) with rice and vegetables.',
    ],
    safety: [
      'Liver is very high in vitamin A: keep it to an occasional small portion (no more than about once a week) and avoid vitamin A or fish-liver-oil supplements alongside it.',
      'If you have liver disease, are on medication, or have special dietary needs, ask a clinician or dietitian first.',
      'Freeze a large pack in small single portions (zip bags, flattened). Thaw in the fridge overnight, never on the counter, and cook within a day.',
    ],
  },
];
