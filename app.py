import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse


ROOT = Path(__file__).parent
NUTRIENTS = {
	"fiber": {"label": "Fiber", "unit": "g"},
	"calcium": {"label": "Calcium", "unit": "mg"},
	"iron": {"label": "Iron", "unit": "mg"},
	"omega3": {"label": "Omega-3 ALA", "unit": "g"},
	"zinc": {"label": "Zinc", "unit": "mg"},
	"iodine": {"label": "Iodine", "unit": "mcg"},
	"b12": {"label": "Vitamin B12", "unit": "mcg"},
	"vitamin_d": {"label": "Vitamin D", "unit": "mcg"},
	"folate": {"label": "Folate", "unit": "mcg"},
	"vitamin_c": {"label": "Vitamin C", "unit": "mg"},
}


MEALS = {
	"breakfast": [
		{"name": "Blueberry chia oats", "detail": "Rolled oats, soy milk, chia, blueberries, pumpkin seeds", "ingredients": ["rolled oats", "fortified soy milk", "chia seeds", "blueberries", "pumpkin seeds"], "kcal": 440, "protein": 22, "carbs": 62, "fat": 13, "fiber": 13, "calcium": 330, "iron": 4.8, "omega3": 3.2, "zinc": 3.1, "iodine": 32, "b12": 0.8, "vitamin_d": 1.5, "folate": 78, "vitamin_c": 10},
		{"name": "Tofu scramble toast", "detail": "Tofu, spinach, mushrooms, sourdough, nutritional yeast", "ingredients": ["firm tofu", "spinach", "mushrooms", "sourdough bread", "nutritional yeast"], "kcal": 470, "protein": 31, "carbs": 48, "fat": 18, "fiber": 9, "calcium": 410, "iron": 6.2, "omega3": 0.4, "zinc": 3.4, "iodine": 18, "b12": 1.2, "vitamin_d": 0.8, "folate": 190, "vitamin_c": 24},
		{"name": "Peanut butter banana bowl", "detail": "Soy yogurt, banana, peanut butter, hemp, wholegrain granola", "ingredients": ["fortified soy yogurt", "banana", "peanut butter", "hemp seeds", "wholegrain granola"], "kcal": 455, "protein": 24, "carbs": 55, "fat": 17, "fiber": 10, "calcium": 300, "iron": 3.7, "omega3": 1.1, "zinc": 3.0, "iodine": 28, "b12": 0.7, "vitamin_d": 1.0, "folate": 92, "vitamin_c": 12},
		{"name": "Savory chickpea pancakes", "detail": "Chickpea flour, tomato, avocado, lemon, parsley", "ingredients": ["chickpea flour", "tomatoes", "avocado", "lemon", "parsley"], "kcal": 430, "protein": 21, "carbs": 53, "fat": 15, "fiber": 12, "calcium": 130, "iron": 5.4, "omega3": 0.3, "zinc": 2.5, "iodine": 12, "b12": 0, "vitamin_d": 0, "folate": 185, "vitamin_c": 38},
	],
	"lunch": [
		{"name": "Lemony lentil quinoa bowl", "detail": "Green lentils, quinoa, kale, tahini, lemon", "ingredients": ["green lentils", "quinoa", "kale", "tahini", "lemon"], "kcal": 590, "protein": 27, "carbs": 82, "fat": 18, "fiber": 19, "calcium": 190, "iron": 7.1, "omega3": 0.3, "zinc": 3.8, "iodine": 22, "b12": 0, "vitamin_d": 0, "folate": 310, "vitamin_c": 72},
		{"name": "Crispy tofu grain bowl", "detail": "Baked tofu, brown rice, edamame, broccoli, sesame", "ingredients": ["firm tofu", "brown rice", "edamame", "broccoli", "sesame seeds"], "kcal": 610, "protein": 35, "carbs": 73, "fat": 20, "fiber": 14, "calcium": 350, "iron": 6.3, "omega3": 0.5, "zinc": 4.1, "iodine": 20, "b12": 0, "vitamin_d": 0, "folate": 240, "vitamin_c": 82},
		{"name": "Smoky black bean tacos", "detail": "Black beans, corn tortillas, cabbage slaw, avocado", "ingredients": ["black beans", "corn tortillas", "red cabbage", "avocado", "lime"], "kcal": 575, "protein": 24, "carbs": 88, "fat": 16, "fiber": 21, "calcium": 180, "iron": 6.0, "omega3": 0.4, "zinc": 2.8, "iodine": 16, "b12": 0, "vitamin_d": 0, "folate": 285, "vitamin_c": 58},
		{"name": "Tempeh soba salad", "detail": "Tempeh, buckwheat noodles, cucumber, edamame, ginger", "ingredients": ["tempeh", "soba noodles", "cucumber", "edamame", "ginger"], "kcal": 600, "protein": 32, "carbs": 76, "fat": 19, "fiber": 13, "calcium": 230, "iron": 5.2, "omega3": 0.6, "zinc": 3.7, "iodine": 18, "b12": 0, "vitamin_d": 0, "folate": 220, "vitamin_c": 20},
		{"name": "Mediterranean chickpea plate", "detail": "Chickpeas, whole wheat pita, cucumber, tomato, hummus", "ingredients": ["chickpeas", "whole wheat pita", "cucumber", "tomatoes", "hummus"], "kcal": 565, "protein": 23, "carbs": 86, "fat": 15, "fiber": 17, "calcium": 150, "iron": 5.1, "omega3": 0.3, "zinc": 2.7, "iodine": 14, "b12": 0, "vitamin_d": 0, "folate": 260, "vitamin_c": 33},
	],
	"dinner": [
		{"name": "Red lentil coconut dal", "detail": "Red lentils, light coconut, spinach, brown rice", "ingredients": ["red lentils", "light coconut milk", "spinach", "brown rice", "tomato passata"], "kcal": 650, "protein": 27, "carbs": 94, "fat": 17, "fiber": 20, "calcium": 210, "iron": 7.4, "omega3": 0.3, "zinc": 3.6, "iodine": 20, "b12": 0, "vitamin_d": 0, "folate": 330, "vitamin_c": 32},
		{"name": "Miso-glazed tofu tray bake", "detail": "Tofu, sweet potato, broccoli, brown rice, miso", "ingredients": ["firm tofu", "sweet potato", "broccoli", "brown rice", "white miso"], "kcal": 625, "protein": 34, "carbs": 82, "fat": 17, "fiber": 15, "calcium": 390, "iron": 6.4, "omega3": 0.4, "zinc": 3.9, "iodine": 65, "b12": 0, "vitamin_d": 0, "folate": 250, "vitamin_c": 96},
		{"name": "Walnut mushroom bolognese", "detail": "Lentils, mushrooms, walnuts, whole wheat pasta", "ingredients": ["green lentils", "mushrooms", "walnuts", "whole wheat pasta", "tomato passata"], "kcal": 640, "protein": 29, "carbs": 88, "fat": 19, "fiber": 18, "calcium": 125, "iron": 6.9, "omega3": 2.2, "zinc": 3.8, "iodine": 18, "b12": 0, "vitamin_d": 0, "folate": 240, "vitamin_c": 28},
		{"name": "Harissa chickpea couscous", "detail": "Chickpeas, whole wheat couscous, peppers, kale", "ingredients": ["chickpeas", "whole wheat couscous", "red peppers", "kale", "harissa"], "kcal": 615, "protein": 24, "carbs": 96, "fat": 15, "fiber": 18, "calcium": 220, "iron": 6.2, "omega3": 0.3, "zinc": 3.0, "iodine": 16, "b12": 0, "vitamin_d": 0, "folate": 295, "vitamin_c": 112},
		{"name": "Peanut tempeh stir-fry", "detail": "Tempeh, soba, bok choy, carrots, peanut-lime sauce", "ingredients": ["tempeh", "soba noodles", "bok choy", "carrots", "peanut butter"], "kcal": 660, "protein": 32, "carbs": 84, "fat": 22, "fiber": 14, "calcium": 280, "iron": 5.8, "omega3": 0.5, "zinc": 4.0, "iodine": 26, "b12": 0, "vitamin_d": 0, "folate": 255, "vitamin_c": 46},
	],
	"snack": [
		{"name": "Apple, almonds & fortified soy latte", "detail": "Fresh apple, almonds, unsweetened fortified soy milk", "ingredients": ["apple", "almonds", "fortified soy milk"], "kcal": 285, "protein": 12, "carbs": 34, "fat": 13, "fiber": 7, "calcium": 300, "iron": 1.5, "omega3": 0.1, "zinc": 1.4, "iodine": 25, "b12": 0.8, "vitamin_d": 1.0, "folate": 26, "vitamin_c": 8},
		{"name": "Edamame & orange", "detail": "Shelled edamame, orange, flaky sea salt", "ingredients": ["edamame", "orange"], "kcal": 250, "protein": 17, "carbs": 31, "fat": 8, "fiber": 10, "calcium": 100, "iron": 2.6, "omega3": 0.3, "zinc": 1.7, "iodine": 10, "b12": 0, "vitamin_d": 0, "folate": 175, "vitamin_c": 72},
		{"name": "Hummus, carrots & pumpkin seeds", "detail": "Hummus, crunchy carrots, wholegrain crackers, seeds", "ingredients": ["hummus", "carrots", "wholegrain crackers", "pumpkin seeds"], "kcal": 310, "protein": 12, "carbs": 38, "fat": 14, "fiber": 9, "calcium": 105, "iron": 3.1, "omega3": 0.2, "zinc": 2.4, "iodine": 8, "b12": 0, "vitamin_d": 0, "folate": 110, "vitamin_c": 9},
		{"name": "Berry soy yogurt & flax", "detail": "Fortified soy yogurt, mixed berries, ground flaxseed", "ingredients": ["fortified soy yogurt", "mixed berries", "ground flaxseed"], "kcal": 275, "protein": 15, "carbs": 34, "fat": 9, "fiber": 8, "calcium": 280, "iron": 1.6, "omega3": 2.0, "zinc": 1.3, "iodine": 22, "b12": 0.6, "vitamin_d": 0.8, "folate": 42, "vitamin_c": 36},
	],
}

SCHEDULE = [
	(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2), (3, 3, 3, 3),
	(0, 4, 4, 0), (1, 0, 0, 1), (2, 1, 2, 2),
]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
LOG_NUTRIENT_KEYS = ["kcal", "protein", "carbs", "fat", *NUTRIENTS]

RECIPE_DATA = {
	"Blueberry chia oats": ({"rolled oats": 50, "fortified soy milk": 200, "chia seeds": 12, "blueberries": 75, "pumpkin seeds": 10}, "Simmer oats in soy milk until creamy. Stir in chia, top with blueberries and pumpkin seeds."),
	"Tofu scramble toast": ({"firm tofu": 140, "spinach": 40, "mushrooms": 70, "sourdough bread": 70, "nutritional yeast": 5}, "Crumble and pan-sear tofu. Add sliced mushrooms and spinach; finish with nutritional yeast and serve on toasted sourdough."),
	"Peanut butter banana bowl": ({"fortified soy yogurt": 170, "banana": 100, "peanut butter": 16, "hemp seeds": 10, "wholegrain granola": 35}, "Spoon soy yogurt into a bowl. Add sliced banana, granola, peanut butter and hemp seeds."),
	"Savory chickpea pancakes": ({"chickpea flour": 70, "tomatoes": 80, "avocado": 50, "lemon": 15, "parsley": 5}, "Whisk chickpea flour with water and seasoning, then cook small pancakes in a non-stick pan. Serve with tomato, avocado, lemon and parsley."),
	"Lemony lentil quinoa bowl": ({"green lentils": 150, "quinoa": 100, "kale": 50, "tahini": 15, "lemon": 15}, "Cook lentils and quinoa separately. Massage chopped kale with lemon; serve with tahini thinned with water."),
	"Crispy tofu grain bowl": ({"firm tofu": 140, "brown rice": 150, "edamame": 70, "broccoli": 100, "sesame seeds": 8}, "Bake or pan-crisp cubed tofu. Steam broccoli and edamame; serve with rice and sesame."),
	"Smoky black bean tacos": ({"black beans": 150, "corn tortillas": 75, "red cabbage": 60, "avocado": 45, "lime": 15}, "Warm seasoned black beans. Fill warm tortillas and top with shredded cabbage, avocado and lime."),
	"Tempeh soba salad": ({"tempeh": 100, "soba noodles": 140, "cucumber": 80, "edamame": 60, "ginger": 5}, "Cook soba and rinse cool. Sear tempeh; toss with cucumber, edamame and a ginger-soy dressing."),
	"Mediterranean chickpea plate": ({"chickpeas": 140, "whole wheat pita": 60, "cucumber": 80, "tomatoes": 100, "hummus": 45}, "Warm chickpeas with paprika and cumin. Serve with pita, chopped cucumber and tomato, and hummus."),
	"Red lentil coconut dal": ({"red lentils": 85, "light coconut milk": 80, "spinach": 40, "brown rice": 130, "tomato passata": 100}, "Simmer lentils with passata, coconut milk, spices and water until soft. Fold in spinach and serve with cooked rice."),
	"Miso-glazed tofu tray bake": ({"firm tofu": 140, "sweet potato": 160, "broccoli": 100, "brown rice": 100, "white miso": 12}, "Roast cubed sweet potato and tofu until golden. Add broccoli for the final 12 minutes; brush tofu with thinned miso and serve with rice."),
	"Walnut mushroom bolognese": ({"green lentils": 100, "mushrooms": 100, "walnuts": 15, "whole wheat pasta": 75, "tomato passata": 150}, "Cook pasta. Simmer chopped mushrooms, lentils and passata; stir through chopped walnuts and serve over pasta."),
	"Harissa chickpea couscous": ({"chickpeas": 130, "whole wheat couscous": 75, "red peppers": 80, "kale": 45, "harissa": 10}, "Cover couscous with boiling water and rest. Roast or pan-cook pepper and chickpeas with harissa; fold through kale and serve over couscous."),
	"Peanut tempeh stir-fry": ({"tempeh": 100, "soba noodles": 130, "bok choy": 100, "carrots": 70, "peanut butter": 16}, "Cook noodles. Sear tempeh, add sliced vegetables, then toss with peanut butter, lime and a splash of water."),
	"Apple, almonds & fortified soy latte": ({"apple": 180, "almonds": 20, "fortified soy milk": 200}, "Slice the apple and serve with almonds. Warm or steam soy milk for a latte; use coffee if desired."),
	"Edamame & orange": ({"edamame": 100, "orange": 130, "flaky sea salt": 1}, "Steam edamame until tender and season lightly. Serve with a peeled orange."),
	"Hummus, carrots & pumpkin seeds": ({"hummus": 50, "carrots": 100, "wholegrain crackers": 30, "pumpkin seeds": 10}, "Slice carrots into batons. Plate with hummus, crackers and pumpkin seeds."),
	"Berry soy yogurt & flax": ({"fortified soy yogurt": 170, "mixed berries": 100, "ground flaxseed": 10}, "Spoon soy yogurt into a bowl and top with berries and ground flaxseed."),
}

MEAL_STYLES = {
	"Blueberry chia oats": "any", "Tofu scramble toast": "any", "Peanut butter banana bowl": "any", "Savory chickpea pancakes": "mediterranean",
	"Lemony lentil quinoa bowl": "mediterranean", "Crispy tofu grain bowl": "asian", "Smoky black bean tacos": "mexican", "Tempeh soba salad": "asian", "Mediterranean chickpea plate": "mediterranean",
	"Red lentil coconut dal": "indian", "Miso-glazed tofu tray bake": "asian", "Walnut mushroom bolognese": "mediterranean", "Harissa chickpea couscous": "mediterranean", "Peanut tempeh stir-fry": "asian",
	"Apple, almonds & fortified soy latte": "any", "Edamame & orange": "any", "Hummus, carrots & pumpkin seeds": "any", "Berry soy yogurt & flax": "any",
}

# Typical portions, approximate cooked/raw weights in grams, and nutrition per portion.
FOOD_REFERENCE = [
	("oats", ["rolled oats", "oatmeal", "oats"], 40, 80, [152, 5.3, 27, 2.7, 4.1, 21, 1.7, 0.1, 1.3, 2, 0, 0, 22, 0]),
	("soy milk", ["fortified soy milk", "soy milk"], 240, 240, [100, 8, 4, 4, 1, 300, 1.1, 0.3, 0.6, 40, 1.2, 2.5, 28, 0]),
	("soy yogurt", ["fortified soy yogurt", "soy yogurt"], 170, 170, [110, 7, 9, 5, 1, 220, 1.2, 0.3, 0.7, 25, 0.8, 1.5, 30, 0]),
	("chia seeds", ["chia seeds", "chia"], 12, 170, [58, 2, 5, 3.7, 4.1, 76, 0.9, 2.1, 0.6, 1, 0, 0, 5, 0]),
	("flaxseed", ["ground flaxseed", "flaxseed", "flax seeds", "flax"], 10, 150, [53, 1.8, 2.9, 4.2, 2.7, 26, 0.6, 2.3, 0.4, 2, 0, 0, 9, 0]),
	("hemp seeds", ["hemp seeds", "hemp hearts", "hemp"], 10, 160, [55, 3.2, 0.9, 4.8, 0.4, 7, 0.8, 0.9, 1, 1, 0, 0, 11, 0]),
	("pumpkin seeds", ["pumpkin seeds", "pepitas"], 15, 130, [84, 4.5, 2.2, 7.4, 1.1, 7, 1.3, 0.1, 1.1, 1, 0, 0, 8, 1]),
	("almonds", ["almonds", "almond"], 28, 140, [164, 6, 6.1, 14.2, 3.5, 76, 1.1, 0, 0.9, 0, 0, 0, 14, 0]),
	("walnuts", ["walnuts", "walnut"], 28, 120, [185, 4.3, 3.9, 18.5, 1.9, 28, 0.8, 2.5, 0.9, 1, 0, 0, 28, 0]),
	("peanut butter", ["peanut butter"], 16, 260, [94, 3.6, 3.2, 8, 1, 7, 0.3, 0, 0.5, 0, 0, 0, 24, 0]),
	("banana", ["bananas", "banana"], 118, 150, [105, 1.3, 27, 0.4, 3.1, 6, 0.3, 0.1, 0.2, 3, 0, 0, 24, 10]),
	("apple", ["apples", "apple"], 180, 180, [95, 0.5, 25, 0.3, 4.4, 11, 0.2, 0, 0.1, 0, 0, 0, 5, 8]),
	("blueberries", ["blueberries", "blueberry"], 75, 145, [43, 0.6, 10.9, 0.2, 1.8, 4, 0.2, 0.1, 0.1, 1, 0, 0, 9, 7]),
	("orange", ["oranges", "orange"], 130, 185, [62, 1.2, 15.4, 0.2, 3.1, 52, 0.1, 0, 0.1, 0, 0, 0, 39, 70]),
	("lentils", ["green lentils", "red lentils", "cooked lentils", "lentils", "lentil"], 198, 198, [230, 18, 40, 0.8, 15.6, 38, 6.6, 0.1, 2.5, 3, 0, 0, 358, 3]),
	("chickpeas", ["chickpeas", "chickpea", "garbanzo beans", "garbanzo"], 164, 164, [269, 14.5, 45, 4.2, 12.5, 80, 4.7, 0.1, 2.5, 3, 0, 0, 282, 2]),
	("black beans", ["black beans", "black bean"], 172, 172, [227, 15.2, 40.8, 0.9, 15, 46, 3.6, 0.2, 1.9, 2, 0, 0, 256, 2]),
	("edamame", ["edamame", "shelled soybeans"], 155, 155, [188, 18.5, 13.8, 8, 8.1, 98, 3.5, 0.3, 2.1, 2, 0, 0, 482, 9]),
	("tofu", ["firm tofu", "tofu"], 126, 130, [181, 21.8, 3.5, 11, 2.9, 350, 3.4, 0.3, 2, 4, 0, 0, 60, 0]),
	("tempeh", ["tempeh"], 100, 160, [192, 20.3, 7.6, 10.8, 1.4, 111, 2.7, 0.2, 1.1, 2, 0, 0, 24, 0]),
	("quinoa", ["quinoa"], 185, 185, [222, 8.1, 39.4, 3.6, 5.2, 31, 2.8, 0.1, 2, 3, 0, 0, 78, 0]),
	("brown rice", ["brown rice"], 195, 195, [216, 5, 44.8, 1.8, 3.5, 20, 0.8, 0.1, 1.2, 2, 0, 0, 8, 0]),
	("spinach", ["spinach"], 30, 30, [7, 0.9, 1.1, 0.1, 0.7, 30, 0.8, 0.1, 0.2, 2, 0, 0, 58, 9]),
	("kale", ["kale"], 67, 67, [33, 2.2, 6.7, 0.5, 2.6, 177, 1, 0.1, 0.4, 2, 0, 0, 62, 80]),
	("broccoli", ["broccoli"], 91, 90, [31, 2.5, 6, 0.4, 2.4, 43, 0.7, 0.1, 0.4, 2, 0, 0, 57, 81]),
	("tomato", ["tomatoes", "tomato"], 123, 180, [22, 1.1, 4.8, 0.2, 1.5, 12, 0.3, 0, 0.2, 1, 0, 0, 18, 17]),
	("avocado", ["avocado"], 75, 120, [120, 1.5, 6.4, 11, 5, 9, 0.6, 0.1, 0.6, 1, 0, 0, 61, 8]),
	("sweet potato", ["sweet potato", "sweet potatoes"], 130, 200, [112, 2, 26, 0.1, 3.9, 39, 0.8, 0, 0.3, 3, 0, 0, 10, 4]),
	("mushrooms", ["mushrooms", "mushroom"], 70, 70, [15, 2.2, 2.3, 0.2, 0.7, 2, 0.3, 0, 0.5, 1, 0, 0.1, 12, 1]),
	("bread", ["whole wheat bread", "wholegrain bread", "sourdough bread", "bread", "toast"], 40, 40, [100, 4, 18, 1.3, 2.5, 30, 1.1, 0.1, 0.7, 2, 0, 0, 25, 0]),
	("pasta", ["whole wheat pasta", "pasta"], 140, 140, [174, 7.5, 36, 1.1, 5.2, 20, 1.8, 0.1, 1.1, 1, 0, 0, 120, 0]),
	("hummus", ["hummus"], 60, 60, [100, 4.8, 8.6, 5.8, 3.6, 26, 1.4, 0.1, 0.9, 2, 0, 0, 50, 3]),
	("tahini", ["tahini"], 15, 15, [89, 2.6, 3.2, 8, 1.4, 64, 1.3, 0, 0.7, 1, 0, 0, 15, 0]),
	("nutritional yeast", ["nutritional yeast"], 5, 5, [20, 2.5, 1.5, 0.3, 1, 2, 0.3, 0, 0.2, 0, 2.2, 0, 50, 0]),
]


def estimate_food_log(description):
	if not isinstance(description, str) or not description.strip():
		raise ValueError("Describe what you ate first.")
	if len(description) > 1200:
		raise ValueError("Please keep the meal description under 1,200 characters.")

	aliases = [(term, food) for food, terms, _, _, _ in FOOD_REFERENCE for term in terms]
	pattern = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(term).replace(r"\ ", r"\s+") for term, _ in sorted(aliases, key=lambda pair: len(pair[0]), reverse=True)) + r")(?!\w)", re.IGNORECASE)
	candidates = []
	for match in pattern.finditer(description):
		matched = match.group(0).lower()
		food = next(food for term, food in aliases if term.lower() == matched)
		candidates.append((match.start(), match.end(), food, match.group(0)))

	selected = []
	occupied_until = -1
	for candidate in sorted(candidates, key=lambda item: (item[0], -(item[1] - item[0]))):
		if candidate[0] >= occupied_until:
			selected.append(candidate)
			occupied_until = candidate[1]

	totals = {key: 0.0 for key in LOG_NUTRIENT_KEYS}
	items = []
	for start, end, food_name, matched_text in selected:
		food = next(row for row in FOOD_REFERENCE if row[0] == food_name)
		name, terms, serving_g, cup_g, values = food
		prefix = description[max(0, start - 24):start]
		quantity_match = re.search(r"(\d+(?:\.\d+)?|\d+/\d+)\s*(cups?|c|tablespoons?|tbsp|teaspoons?|tsp|grams?|g|ounces?|oz|slices?|pieces?|servings?)?\s*$", prefix, re.IGNORECASE)
		quantity = 1.0
		unit = "serving"
		if quantity_match:
			raw_quantity = quantity_match.group(1)
			quantity = float(raw_quantity.split("/")[0]) / float(raw_quantity.split("/")[1]) if "/" in raw_quantity else float(raw_quantity)
			unit = (quantity_match.group(2) or "serving").lower()
		if unit in ("g", "gram", "grams"):
			servings = quantity / serving_g
		elif unit in ("oz", "ounce", "ounces"):
			servings = quantity * 28.35 / serving_g
		elif unit in ("cup", "cups", "c"):
			servings = quantity * cup_g / serving_g
		elif unit in ("tbsp", "tablespoon", "tablespoons"):
			servings = quantity * 15 / serving_g
		elif unit in ("tsp", "teaspoon", "teaspoons"):
			servings = quantity * 5 / serving_g
		else:
			servings = quantity
		servings = min(servings, 20)
		item_values = {key: round(value * servings, 1) for key, value in zip(LOG_NUTRIENT_KEYS, values)}
		for key, value in item_values.items():
			totals[key] += value
		items.append({"name": name, "portion": f"{quantity:g} {unit}", "nutrition": item_values})

	clauses = re.split(r"[,;\n]+|\s+and\s+|\s+plus\s+", description, flags=re.IGNORECASE)
	unrecognized = [clause.strip() for clause in clauses if clause.strip() and not pattern.search(clause)]
	return {
		"items": items,
		"totals": {key: round(value, 1) for key, value in totals.items()},
		"unrecognized": unrecognized,
		"serving_note": "Estimates use typical portions and a small built-in food reference. Brands, fortification, preparation, and actual portion sizes can change these values.",
	}


def build_plan(profile):
	preferences = profile.get("preferences", {})
	if not isinstance(preferences, dict):
		preferences = {}
	likes = [item.strip().lower() for item in str(preferences.get("likes", "")).split(",") if item.strip()]
	pantry = [item.strip().lower() for item in str(preferences.get("pantry", "")).split(",") if item.strip()]
	avoid = [item.strip().lower() for item in str(preferences.get("avoid", "")).split(",") if item.strip()]
	style = str(preferences.get("style", "any")).lower()
	age = max(18, min(80, int(profile.get("age", 30))))
	height = max(140, min(210, float(profile.get("height", 170))))
	weight = max(40, min(180, float(profile.get("weight", 68))))
	sex = profile.get("sex", "female")
	activity = float(profile.get("activity", 1.45))
	goal = profile.get("goal", "maintain")
	offset = {"lose": -300, "maintain": 0, "gain": 250}.get(goal, 0)
	basal = 10 * weight + 6.25 * height - 5 * age + (5 if sex == "male" else -161)
	calorie_target = max(1400, round((basal * activity + offset) / 10) * 10)
	targets = {
		"fiber": (30 if age > 50 else 38) if sex == "male" else (21 if age > 50 else 25),
		"calcium": 1200 if age > 50 else 1000,
		"iron": 8 if sex == "male" or age > 50 else 18,
		"omega3": 1.6 if sex == "male" else 1.1,
		"zinc": 11 if sex == "male" else 8,
		"iodine": 150,
		"b12": 2.4,
		"vitamin_d": 20 if age > 70 else 15,
		"folate": 400,
		"vitamin_c": 90 if sex == "male" else 75,
	}
	targets["protein"] = round(weight * 0.8)

	days = []
	shopping_totals = {}
	selected_counts = {}
	preference_warnings = []
	for day_name, selection in zip(DAYS, SCHEDULE):
		meals = []
		for category, preferred_index in zip(MEALS, selection):
			candidates = []
			for index, option in enumerate(MEALS[category]):
				recipe = RECIPE_DATA[option["name"]][0]
				ingredients = list(recipe)
				if any(term in ingredient.lower() for term in avoid for ingredient in ingredients):
					continue
				like_score = sum(1 for term in likes for ingredient in ingredients if term in ingredient.lower())
				pantry_score = sum(1 for term in pantry for ingredient in ingredients if term in ingredient.lower())
				style_score = 3 if style != "any" and MEAL_STYLES[option["name"]] == style else 0
				variety_penalty = selected_counts.get(option["name"], 0) * 2
				preferred_bonus = 1 if index == preferred_index else 0
				candidates.append((like_score * 8 + pantry_score * 2 + style_score + preferred_bonus - variety_penalty, index))
			if not candidates:
				preference_warnings.append(f"{category.title()} had no options left after exclusions; one excluded ingredient may still appear.")
				candidates = [(0, index) for index in range(len(MEALS[category]))]
			selected_index = max(candidates)[1]
			selected = dict(MEALS[category][selected_index], category=category)
			recipe_ingredients, directions = RECIPE_DATA[selected["name"]]
			selected["ingredients"] = list(recipe_ingredients)
			selected["steps"] = directions
			selected["recipe_ingredients"] = []
			meals.append(selected)
			selected_counts[selected["name"]] = selected_counts.get(selected["name"], 0) + 1
		raw_calories = sum(meal["kcal"] for meal in meals)
		scale = calorie_target / raw_calories
		totals = {key: 0.0 for key in ["kcal", "protein", "carbs", "fat", *NUTRIENTS]}
		for meal in meals:
			for key in totals:
				meal[key] = round(meal[key] * scale, 1)
				totals[key] += meal[key]
			recipe_ingredients, directions = RECIPE_DATA[meal["name"]]
			for ingredient, grams in recipe_ingredients.items():
				adjusted_grams = max(1, round(grams * scale))
				meal["recipe_ingredients"].append({"name": ingredient, "grams": adjusted_grams})
				if ingredient not in shopping_totals:
					shopping_totals[ingredient] = {"name": ingredient, "grams": 0, "meals": 0}
				shopping_totals[ingredient]["grams"] += adjusted_grams
				shopping_totals[ingredient]["meals"] += 1
		totals["kcal"] = round(totals["kcal"])
		days.append({"name": day_name, "meals": meals, "totals": totals})

	weekly = {key: round(sum(day["totals"][key] for day in days) / len(days), 1) for key in days[0]["totals"]}
	shopping = []
	for ingredient in sorted(shopping_totals):
		item = shopping_totals[ingredient]
		in_pantry = any(term in ingredient.lower() for term in pantry)
		item["in_pantry"] = in_pantry
		item["grams_needed"] = 0 if in_pantry else item["grams"]
		shopping.append(item)

	return {
		"days": days,
		"targets": targets,
		"weekly_average": weekly,
		"shopping": shopping,
		"calorie_target": calorie_target,
		"nutrients": NUTRIENTS,
		"preferences": {"likes": likes, "pantry": pantry, "avoid": avoid, "style": style},
		"preference_warnings": preference_warnings,
	}


class PlannerHandler(BaseHTTPRequestHandler):
	def do_GET(self):
		if urlparse(self.path).path == "/api/plan":
			self.send_json(build_plan({}))
			return
		if urlparse(self.path).path not in ("/", "/index.html"):
			self.send_error(404)
			return
		page = ROOT / "index.html"
		if not page.exists():
			self.send_error(404, "index.html is not in the project directory")
			return
		body = page.read_bytes()
		self.send_response(200)
		self.send_header("Content-Type", "text/html; charset=utf-8")
		self.send_header("Content-Length", str(len(body)))
		self.end_headers()
		self.wfile.write(body)

	def do_POST(self):
		path = urlparse(self.path).path
		if path not in ("/api/plan", "/api/estimate"):
			self.send_error(404)
			return
		try:
			size = int(self.headers.get("Content-Length", "0"))
			payload = json.loads(self.rfile.read(size) or b"{}")
			if not isinstance(payload, dict):
				raise ValueError("Request body must be an object.")
			if path == "/api/estimate":
				self.send_json(estimate_food_log(payload.get("description", "")))
			else:
				self.send_json(build_plan(payload))
		except ValueError as error:
			self.send_json({"error": str(error)}, status=400)
		except (ValueError, TypeError, json.JSONDecodeError):
			self.send_json({"error": "Invalid request."}, status=400)

	def send_json(self, data, status=200):
		body = json.dumps(data).encode("utf-8")
		self.send_response(status)
		self.send_header("Content-Type", "application/json; charset=utf-8")
		self.send_header("Content-Length", str(len(body)))
		self.send_header("Cache-Control", "no-store")
		self.end_headers()
		self.wfile.write(body)

	def log_message(self, format, *args):
		print(f"{self.address_string()} - {format % args}")


if __name__ == "__main__":
	server = ThreadingHTTPServer(("127.0.0.1", 8000), PlannerHandler)
	print("Plant Plate is running at http://127.0.0.1:8000")
	try:
		server.serve_forever()
	except KeyboardInterrupt:
		print("\nStopping Plant Plate.")
		server.server_close()
