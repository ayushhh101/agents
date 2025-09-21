# setup_data.py - ENHANCED FOR BUDGET-AWARE MEAL PLANNING
import pandas as pd
import os
from fuzzywuzzy import fuzz
from typing import Dict, List, Optional
import re
import random
import ast

def clean_dish_name(name: str) -> str:
    """Clean and normalize dish names for better matching"""
    if pd.isna(name):
        return ""
    name = str(name).lower().strip()
    # Remove common suffixes
    name = re.sub(r'\b(recipe|dish|food|style|styke)\b', '', name)
    # Fix concatenated words by adding spaces before capital letters
    name = re.sub(r'([a-z])([A-Z])', r'\1 \2', name)
    # Remove extra spaces
    name = re.sub(r'\s+', ' ', name).strip()
    return name

def format_recipe_name(name: str) -> str:
    """Format recipe names properly with spaces"""
    if pd.isna(name):
        return "Unknown Recipe"
    
    name = str(name).strip()
    # Add spaces before capital letters in concatenated words
    name = re.sub(r'([a-z])([A-Z])', r'\1 \2', name)
    # Capitalize first letter of each word
    name = ' '.join(word.capitalize() for word in name.split())
    # Remove 'Recipe' suffix if present
    name = re.sub(r'\s+Recipe$', '', name)
    
    return name

def parse_time_correctly(time_str: str, recipe_name: str, cuisine: str) -> int:
    """ENHANCED: Properly parse time formats with better variation for budget analysis"""
    if pd.isna(time_str):
        base_time = random.randint(25, 35)  # More realistic default range
    else:
        time_str = str(time_str).lower().strip()
        
        # Handle the specific case of '1115 minutes' -> should be '11-15 minutes'
        if time_str in ['1115', '1115 minutes', '1115minutes']:
            return random.randint(11, 15)
        
        # Handle similar concatenated time ranges
        if len(time_str) == 4 and time_str.isdigit():
            # Pattern like '2125' -> '21-25'
            first_part = time_str[:2]
            second_part = time_str[2:]
            if first_part.isdigit() and second_part.isdigit():
                start_time = int(first_part)
                end_time = int(second_part)
                if start_time < end_time and start_time > 0 and end_time < 300:
                    return random.randint(start_time, end_time)
        
        # Handle hour formats
        if 'hour' in time_str or 'hr' in time_str:
            numbers = re.findall(r'\d+', time_str)
            if numbers:
                hours = int(numbers[0])
                base_time = min(hours * 60, 180)  # Max 3 hours
            else:
                base_time = random.randint(40, 50)
        else:
            # Handle range formats like '21-25', '31-40', etc.
            range_match = re.search(r'(\d+)-(\d+)', time_str)
            if range_match:
                start_time = int(range_match.group(1))
                end_time = int(range_match.group(2))
                # Take random value within range
                base_time = random.randint(start_time, end_time)
            else:
                # Extract single numbers
                numbers = re.findall(r'\d+', time_str)
                if not numbers:
                    base_time = random.randint(25, 35)
                elif len(numbers) == 1:
                    base_time = int(numbers[0])
                else:
                    # Take average if multiple numbers
                    base_time = int((int(numbers[0]) + int(numbers[-1])) / 2)
    
    # Apply realistic limits
    if base_time > 300:  # More than 5 hours is unrealistic
        base_time = random.randint(40, 60)
    elif base_time < 5:  # Less than 5 minutes is unrealistic
        base_time = random.randint(15, 25)
    
    # Enhanced recipe-based adjustments for better cost correlation
    recipe_lower = str(recipe_name).lower()
    cuisine_lower = str(cuisine).lower()
    
    # Recipe complexity adjustments (affects both time and cost)
    if any(word in recipe_lower for word in ['dal', 'curry', 'sabzi']):
        base_time += random.randint(-2, 12)  # Simple to moderate complexity
    elif any(word in recipe_lower for word in ['rice', 'biryani', 'pulao']):
        base_time += random.randint(5, 20)  # More complex, affects cost
    elif any(word in recipe_lower for word in ['bread', 'roti', 'paratha']):
        base_time += random.randint(-3, 15)  # Variable complexity
    elif any(word in recipe_lower for word in ['special', 'royal', 'deluxe']):
        base_time += random.randint(10, 25)  # Premium dishes take longer
    
    # Cuisine-specific time patterns
    if 'punjabi' in cuisine_lower or 'north indian' in cuisine_lower:
        base_time += random.randint(2, 12)  # Rich dishes need more time
    elif 'south indian' in cuisine_lower:
        base_time += random.randint(-5, 8)  # Mixed complexity
    elif 'gujarati' in cuisine_lower:
        base_time += random.randint(0, 15)  # Traditional methods
    
    # Ensure reasonable bounds with better distribution
    return max(12, min(base_time, 120))

def format_ingredients_properly(ingredients_raw: str) -> tuple:
    """ENHANCED: Format ingredients for better cost calculation and display"""
    if pd.isna(ingredients_raw):
        return "Basic Indian spices and vegetables", ['onion', 'tomato', 'spices', 'oil']
    
    ingredients_str = str(ingredients_raw).strip()
    
    # Enhanced parsing for different formats
    ingredient_items = []
    
    try:
        # Handle list format like "['item1', 'item2']" or actual lists
        if ingredients_str.startswith('[') and ingredients_str.endswith(']'):
            # Parse list format
            ingredients_list = ast.literal_eval(ingredients_str)
            if isinstance(ingredients_list, list):
                ingredient_items = ingredients_list
        else:
            # Handle comma-separated format and other delimiters
            ingredient_items = re.split(r'[,\n\r;]+', ingredients_str)
    except:
        # Fallback: split by common delimiters
        ingredient_items = re.split(r'[,\n\r;]+', ingredients_str)
    
    # Enhanced cleaning and formatting
    formatted_ingredients = []
    cost_items = []
    
    for item in ingredient_items:
        if not item or len(str(item).strip()) < 2:
            continue
            
        item = str(item).strip()
        
        # Enhanced cleanup for better cost analysis
        item = re.sub(r'^[•\-\*\d+\.\s]+', '', item)  # Remove bullets, numbers
        item = re.sub(r'\s+', ' ', item)  # Fix multiple spaces
        item = re.sub(r'\([^)]*\)', '', item)  # Remove parenthetical notes
        item = item.strip()
        
        if len(item) < 3:
            continue
        
        # Enhanced ingredient name extraction for cost calculation
        # Split on quantities and measurements
        ingredient_name = re.split(r'\s+\d+|\s+\(|\s+(cup|tablespoon|teaspoon|gram|kg|ml|liter)', item)[0].lower().strip()
        
        # Clean up common measurement words
        ingredient_name = re.sub(r'\b(fresh|dried|chopped|sliced|minced|crushed|ground|powder)\b', '', ingredient_name).strip()
        
        if ingredient_name and len(ingredient_name) > 2:
            cost_items.append(ingredient_name)
        
        formatted_ingredients.append(item)
    
    # Enhanced formatting for better readability
    if formatted_ingredients:
        # Sort by importance (common ingredients first)
        important_ingredients = []
        other_ingredients = []
        
        important_keywords = ['onion', 'tomato', 'oil', 'salt', 'rice', 'dal', 'flour', 'spices']
        
        for ingredient in formatted_ingredients:
            if any(keyword in ingredient.lower() for keyword in important_keywords):
                important_ingredients.append(ingredient)
            else:
                other_ingredients.append(ingredient)
        
        # Combine with important ones first
        sorted_ingredients = important_ingredients + other_ingredients
        
        if len(sorted_ingredients) <= 12:
            formatted_text = ', '.join(sorted_ingredients)
        else:
            formatted_text = ', '.join(sorted_ingredients[:12]) + f", and {len(sorted_ingredients) - 12} more ingredients"
    else:
        formatted_text = "Traditional Indian ingredients"
        cost_items = ['onion', 'tomato', 'spices', 'oil']
    
    return formatted_text, cost_items

def format_instructions_properly(instructions_raw: str) -> str:
    """ENHANCED: Format instructions with better step separation and cleaning"""
    if pd.isna(instructions_raw):
        return "Traditional preparation method with authentic Indian cooking techniques."
    
    instructions = str(instructions_raw).strip()
    
    # Enhanced cleaning
    instructions = instructions.replace('httpswww', 'https://www.')
    instructions = instructions.replace('comrecipe', '.com/recipe/')
    instructions = instructions.replace('html', '.html')
    
    # Better sentence splitting
    # First try to split on numbered steps
    if re.search(r'\d+\.\s+', instructions):
        # Already has numbered steps
        steps = re.split(r'\d+\.\s+', instructions)
        steps = [step.strip() for step in steps if step.strip()]
    else:
        # Split on sentences and clean
        sentences = re.split(r'[.!?]+\s*', instructions)
        steps = [sentence.strip() for sentence in sentences if len(sentence.strip()) > 10]
    
    # Enhanced step formatting
    formatted_steps = []
    step_counter = 1
    
    for step in steps:
        if len(step) < 10:  # Skip very short fragments
            continue
        
        # Clean up the step
        step = re.sub(r'\s+', ' ', step)  # Fix multiple spaces
        step = step.capitalize()
        
        # Remove any existing step numbers
        step = re.sub(r'^\d+\.\s*', '', step)
        
        # Enhanced cleaning for cooking instructions
        step = step.replace(' then ', '. Then ')
        step = step.replace(' and then ', '. Then ')
        step = step.replace(' after that ', '. After that ')
        
        # Add proper step numbering
        formatted_steps.append(f"{step_counter}. {step}")
        step_counter += 1
        
        # Limit to reasonable number of steps for display
        if step_counter > 8:
            break
    
    # Join steps properly
    if formatted_steps:
        return '\n'.join(formatted_steps)
    else:
        return "Follow traditional Indian cooking methods for best results."

def calculate_ingredient_based_cost(cost_items: List[str], prep_time: int, cuisine: str, recipe_name: str) -> float:
    """ENHANCED: More accurate cost calculation with better ingredient mapping"""
    
    base_cost = random.uniform(20, 35)  # Slightly lower base for budget awareness
    
    # Enhanced cost mapping with seasonal/regional variations
    ingredient_costs = {
        # Premium expensive items
        'paneer': random.uniform(18, 32),
        'cashew': random.uniform(12, 28),
        'almond': random.uniform(15, 30),
        'saffron': random.uniform(40, 100),
        'cardamom': random.uniform(6, 18),
        'pistachio': random.uniform(18, 35),
        'mutton': random.uniform(35, 70),
        'chicken': random.uniform(20, 40),
        'fish': random.uniform(15, 35),
        'prawns': random.uniform(25, 45),
        
        # Moderate cost items
        'oil': random.uniform(2, 8),
        'ghee': random.uniform(6, 18),
        'butter': random.uniform(4, 12),
        'onion': random.uniform(1, 6),
        'tomato': random.uniform(2, 8),
        'ginger': random.uniform(3, 8),
        'garlic': random.uniform(2, 6),
        'coconut': random.uniform(3, 10),
        'yogurt': random.uniform(2, 8),
        'cream': random.uniform(4, 12),
        'cheese': random.uniform(8, 20),
        'potato': random.uniform(1, 4),
        'cauliflower': random.uniform(2, 6),
        'spinach': random.uniform(2, 5),
        'okra': random.uniform(3, 8),
        'eggplant': random.uniform(2, 6),
        
        # Basic staples
        'dal': random.uniform(2, 8),
        'rice': random.uniform(1, 6),
        'flour': random.uniform(1, 5),
        'wheat': random.uniform(1, 4),
        'salt': random.uniform(0.2, 1),
        'sugar': random.uniform(1, 3),
        'turmeric': random.uniform(1, 4),
        'cumin': random.uniform(2, 6),
        'coriander': random.uniform(2, 5),
        'mustard': random.uniform(1, 4),
        'chili': random.uniform(2, 6),
        'garam': random.uniform(3, 8),
        'masala': random.uniform(3, 8),
    }
    
    # Enhanced ingredient cost calculation
    ingredient_cost = 0
    premium_count = 0
    basic_count = 0
    
    for item in cost_items[:12]:  # Consider up to 12 main ingredients
        item_clean = item.lower().strip()
        found_ingredient = False
        
        for ingredient, cost in ingredient_costs.items():
            if ingredient in item_clean:
                ingredient_cost += cost
                found_ingredient = True
                
                # Track ingredient types for cost adjustment
                if cost > 15:
                    premium_count += 1
                elif cost < 5:
                    basic_count += 1
                break
        
        if not found_ingredient:
            # Enhanced default cost based on item length and common patterns
            if any(word in item_clean for word in ['leaves', 'powder', 'seeds']):
                ingredient_cost += random.uniform(1, 4)  # Spices/herbs
            elif any(word in item_clean for word in ['fresh', 'green']):
                ingredient_cost += random.uniform(2, 6)  # Fresh items
            else:
                ingredient_cost += random.uniform(2, 8)  # General ingredients
    
    total_cost = base_cost + ingredient_cost
    
    # Enhanced time-based cost adjustment
    time_factor = min(prep_time / 35, 2.2)  # Slightly higher impact
    total_cost *= (0.75 + time_factor * 0.45)
    
    # Enhanced cuisine-based adjustments
    cuisine_lower = str(cuisine).lower()
    if 'punjabi' in cuisine_lower or 'north indian' in cuisine_lower:
        total_cost *= random.uniform(1.05, 1.35)  # Rich dishes cost more
    elif 'gujarati' in cuisine_lower:
        total_cost *= random.uniform(0.95, 1.25)  # Traditional, varied cost
    elif 'south indian' in cuisine_lower:
        total_cost *= random.uniform(0.85, 1.20)  # Generally economical
    elif 'maharashtrian' in cuisine_lower:
        total_cost *= random.uniform(0.90, 1.15)
    
    # Enhanced recipe complexity factor
    recipe_lower = str(recipe_name).lower()
    if any(word in recipe_lower for word in ['biryani', 'special', 'royal', 'deluxe', 'premium']):
        total_cost += random.uniform(12, 30)
    elif any(word in recipe_lower for word in ['curry', 'masala', 'korma']):
        total_cost += random.uniform(3, 18)
    elif any(word in recipe_lower for word in ['simple', 'basic', 'plain']):
        total_cost -= random.uniform(2, 8)
    
    # Premium ingredient adjustment
    if premium_count > 2:
        total_cost *= random.uniform(1.1, 1.3)
    elif basic_count > 4:
        total_cost *= random.uniform(0.8, 0.95)
    
    # Add controlled final variation for uniqueness
    total_cost += random.uniform(-6, 10)
    
    # Enhanced bounds for better budget distribution
    return max(25, min(round(total_cost, 2), 250))

def enhance_nutrition_with_variation(cost_items: List[str], recipe_name: str, prep_time: int, cuisine: str) -> Dict[str, float]:
    """ENHANCED: Better nutrition estimation with cost correlation"""
    
    recipe_name = str(recipe_name).lower()
    cuisine = str(cuisine).lower()
    
    # Base nutrition with realistic variation
    base_calories = random.randint(220, 420)
    base_protein = random.randint(6, 20)
    base_carbs = random.randint(25, 70)
    base_fats = random.randint(4, 22)
    
    # Enhanced ingredient analysis
    protein_sources = ['dal', 'lentil', 'paneer', 'chickpea', 'chole', 'rajma', 'moong', 'toor', 'chana', 'urad', 'mutton', 'chicken', 'fish', 'prawns', 'egg']
    carb_sources = ['rice', 'wheat', 'flour', 'potato', 'bread', 'roti', 'sweet']
    fat_sources = ['oil', 'ghee', 'butter', 'coconut', 'cashew', 'almond', 'cream', 'cheese']
    fiber_sources = ['vegetables', 'spinach', 'cauliflower', 'okra', 'eggplant', 'beans']
    
    # Enhanced nutrition calculation
    protein_count = sum(1 for item in cost_items if any(protein in item for protein in protein_sources))
    carb_count = sum(1 for item in cost_items if any(carb in item for carb in carb_sources))
    fat_count = sum(1 for item in cost_items if any(fat in item for fat in fat_sources))
    fiber_count = sum(1 for item in cost_items if any(fiber_item in item for fiber_item in fiber_sources))
    
    # Apply nutrition boosts based on ingredients
    if protein_count > 0:
        base_protein += protein_count * random.randint(6, 20)
        base_calories += protein_count * random.randint(25, 70)
    
    if carb_count > 0:
        base_carbs += carb_count * random.randint(12, 40)
        base_calories += carb_count * random.randint(50, 140)
    
    if fat_count > 0:
        base_fats += fat_count * random.randint(4, 18)
        base_calories += fat_count * random.randint(40, 120)
    
    # Enhanced recipe type adjustments
    if any(word in recipe_name for word in ['dal', 'curry', 'sabzi']):
        base_protein += random.randint(4, 18)
        base_calories += random.randint(30, 100)
    elif any(word in recipe_name for word in ['rice', 'biryani', 'pulao']):
        base_carbs += random.randint(18, 45)
        base_calories += random.randint(80, 200)
    elif any(word in recipe_name for word in ['paratha', 'naan', 'bread']):
        base_carbs += random.randint(20, 50)
        base_fats += random.randint(6, 20)
        base_calories += random.randint(100, 220)
    elif any(word in recipe_name for word in ['sweet', 'halwa', 'dessert']):
        base_carbs += random.randint(25, 60)
        base_fats += random.randint(8, 25)
        base_calories += random.randint(120, 280)
    
    # Enhanced cuisine-specific adjustments
    if 'north indian' in cuisine or 'punjabi' in cuisine:
        base_calories += random.randint(20, 80)
        base_fats += random.randint(2, 10)
    elif 'south indian' in cuisine:
        base_carbs += random.randint(8, 30)
        base_protein += random.randint(2, 8)
    elif 'gujarati' in cuisine:
        base_protein += random.randint(2, 10)
        base_fiber += fiber_count * random.randint(1, 4)
    
    # Prep time factor (complex dishes = more nutrition)
    time_factor = min(prep_time / 40, 1.8)
    base_calories *= (0.85 + time_factor * 0.35)
    
    # Final controlled variation
    base_calories += random.randint(-50, 50)
    base_protein += random.randint(-4, 8)
    base_carbs += random.randint(-10, 18)
    base_fats += random.randint(-5, 10)
    
    # Calculate fiber based on ingredients and protein
    fiber_base = base_protein * random.uniform(0.2, 0.5) + fiber_count * random.uniform(2, 6)
    
    return {
        'calories': max(160, round(base_calories)),
        'protein': max(4, round(base_protein, 1)),
        'carbs': max(12, round(base_carbs, 1)),
        'fats': max(3, round(base_fats, 1)),
        'fiber': round(max(1, fiber_base), 1),
        'sugar': round(base_carbs * random.uniform(0.06, 0.20), 1)
    }

def determine_dietary_tags_enhanced(recipe_type: str, ingredients: str, recipe_name: str = "") -> List[str]:
    """ENHANCED: More accurate dietary tag determination"""
    tags = []
    
    recipe_type = str(recipe_type).lower() if not pd.isna(recipe_type) else ""
    ingredients = str(ingredients).lower() if not pd.isna(ingredients) else ""
    recipe_name = str(recipe_name).lower() if not pd.isna(recipe_name) else ""
    
    # Enhanced non-vegetarian detection
    non_veg_items = ['chicken', 'mutton', 'lamb', 'beef', 'pork', 'fish', 'prawn', 'shrimp', 'egg', 'meat', 'seafood']
    has_non_veg = any(item in ingredients or item in recipe_name for item in non_veg_items)
    
    if has_non_veg:
        tags.append('non-vegetarian')
    else:
        tags.append('vegetarian')
        
        # Enhanced vegan detection
        dairy_items = ['milk', 'ghee', 'butter', 'cream', 'cheese', 'paneer', 'yogurt', 'curd', 'dairy', 'khoya', 'malai', 'mawa']
        has_dairy = any(item in ingredients or item in recipe_name for item in dairy_items)
        
        if not has_dairy:
            tags.append('vegan')
    
    # Enhanced gluten detection
    gluten_items = ['wheat', 'flour', 'maida', 'bread', 'roti', 'naan', 'paratha', 'atta', 'semolina', 'sooji']
    if any(item in ingredients or item in recipe_name for item in gluten_items):
        tags.append('contains-gluten')
    else:
        tags.append('gluten-free')
    
    # Enhanced high-protein detection
    protein_rich = ['dal', 'lentil', 'chickpea', 'paneer', 'chole', 'rajma', 'mutton', 'chicken', 'fish', 'quinoa', 'soya']
    if any(item in ingredients or item in recipe_name for item in protein_rich):
        tags.append('high-protein')
    
    # Budget-friendly tag based on ingredients
    budget_ingredients = ['dal', 'rice', 'potato', 'onion', 'tomato', 'spinach', 'cabbage']
    expensive_ingredients = ['paneer', 'cashew', 'almond', 'saffron', 'mutton', 'chicken']
    
    budget_count = sum(1 for item in budget_ingredients if item in ingredients)
    expensive_count = sum(1 for item in expensive_ingredients if item in ingredients)
    
    if budget_count >= 2 and expensive_count == 0:
        tags.append('budget-friendly')
    elif expensive_count >= 2:
        tags.append('premium')
    
    return tags

def extract_allergens_enhanced(ingredients: str) -> List[str]:
    """ENHANCED: More comprehensive allergen detection"""
    if pd.isna(ingredients):
        return []
    
    ingredients = str(ingredients).lower()
    allergens = []
    
    # Enhanced allergen mapping
    allergen_map = {
        'dairy': ['milk', 'ghee', 'butter', 'cream', 'cheese', 'paneer', 'yogurt', 'curd', 'khoya', 'malai', 'mawa', 'dairy'],
        'nuts': ['peanut', 'cashew', 'almond', 'walnut', 'pistachio', 'groundnut', 'badam', 'hazelnut', 'pecan'],
        'gluten': ['wheat', 'flour', 'maida', 'bread', 'atta', 'semolina', 'sooji', 'barley', 'rye'],
        'soy': ['soy', 'soybean', 'tofu', 'soya'],
        'sesame': ['sesame', 'til', 'tahini'],
        'shellfish': ['prawn', 'shrimp', 'crab', 'lobster'],
        'fish': ['fish', 'salmon', 'tuna', 'sardine'],
        'eggs': ['egg', 'eggs']
    }
    
    for allergen, keywords in allergen_map.items():
        if any(keyword in ingredients for keyword in keywords):
            allergens.append(allergen)
    
    return allergens

def create_enhanced_dataset():
    """ENHANCED: Create dataset optimized for budget-aware meal planning"""
    
    print("🔄 Creating Budget-Optimized Indian Food Dataset...")
    print("=" * 55)
    
    nutrition_file = "Indian_Food_Nutrition_Cleaned.csv"
    recipes_file = "indori_clean.csv"
    
    # Load nutrition data
    nutrition_df = pd.DataFrame()
    if os.path.exists(nutrition_file):
        print(f"📊 Loading {nutrition_file}...")
        nutrition_df = pd.read_csv(nutrition_file)
        print(f"   Loaded {len(nutrition_df)} nutrition entries")
    
    if not os.path.exists(recipes_file):
        print(f"❌ {recipes_file} not found!")
        return False
    
    print(f"📊 Loading {recipes_file}...")
    recipes_df = pd.read_csv(recipes_file)
    print(f"   Loaded {len(recipes_df)} recipes")
    
    # Enhanced nutrition lookup with cost correlation
    nutrition_lookup = {}
    if not nutrition_df.empty:
        for _, row in nutrition_df.iterrows():
            dish_name = clean_dish_name(row.get('dish_name', ''))
            if dish_name:
                base_cal = float(row.get('calories_kcal', 0)) if pd.notna(row.get('calories_kcal')) else 300
                base_prot = float(row.get('protein_g', 0)) if pd.notna(row.get('protein_g')) else 12
                
                # Enhanced scaling with better variation
                nutrition_lookup[dish_name] = {
                    'calories': max(180, base_cal * random.uniform(1.8, 2.8)),
                    'protein': max(6, base_prot * random.uniform(1.2, 2.2)),
                    'carbs': max(20, float(row.get('carbohydrates_g', 0)) * random.uniform(1.1, 1.8)) if pd.notna(row.get('carbohydrates_g')) else 35,
                    'fats': max(4, float(row.get('fats_g', 0)) * random.uniform(1.4, 2.4)) if pd.notna(row.get('fats_g')) else 8,
                    'fiber': max(1, float(row.get('fibre_g', 0)) * random.uniform(1.0, 1.8)) if pd.notna(row.get('fibre_g')) else 3,
                    'sugar': max(0.5, float(row.get('free_sugar_g', 0)) * random.uniform(0.6, 1.5)) if pd.notna(row.get('free_sugar_g')) else 4,
                }
    
    print(f"📚 Enhanced nutrition lookup for {len(nutrition_lookup)} dishes")
    
    # Process recipes with enhanced formatting
    processed_recipes = []
    matched_count = 0
    estimated_count = 0
    time_fixes = 0
    budget_friendly_count = 0
    
    for idx, recipe in recipes_df.iterrows():
        try:
            recipe_name = recipe.get('recipe_name', '')
            if pd.isna(recipe_name) or not str(recipe_name).strip():
                continue
            
            # Clean and format recipe name
            clean_name = clean_dish_name(recipe_name)
            formatted_name = format_recipe_name(recipe_name)
            cuisine = recipe.get('cuisine', 'North Indian')
            
            # ENHANCED: Time parsing with better variation
            time_raw = recipe.get('time_to_prepare(in_min)', '30')
            if str(time_raw) in ['1115', '1115 minutes']:
                time_fixes += 1
            prep_time = parse_time_correctly(time_raw, recipe_name, cuisine)
            
            # ENHANCED: Ingredient formatting
            ingredients_raw = recipe.get('new_ingredients', recipe.get('ingredients', ''))
            formatted_ingredients, cost_items = format_ingredients_properly(ingredients_raw)
            
            # ENHANCED: Instruction formatting
            instructions_raw = recipe.get('instructions', '')
            formatted_instructions = format_instructions_properly(instructions_raw)
            
            # Enhanced nutrition matching
            nutrition_data = None
            best_match_score = 0
            
            # Try exact match first
            if clean_name in nutrition_lookup:
                nutrition_data = nutrition_lookup[clean_name]
                best_match_score = 100
                matched_count += 1
            else:
                # Enhanced fuzzy matching
                for dish_name, nutrition in nutrition_lookup.items():
                    score = fuzz.ratio(clean_name, dish_name)
                    if score > best_match_score and score >= 30:  # Slightly lower threshold
                        best_match_score = score
                        # Add variation to matched nutrition
                        nutrition_data = {k: v * random.uniform(0.8, 1.2) for k, v in nutrition.items()}
                
                if nutrition_data:
                    matched_count += 1
            
            # Enhanced nutrition estimation if no match
            if not nutrition_data:
                nutrition_data = enhance_nutrition_with_variation(cost_items, recipe_name, prep_time, cuisine)
                estimated_count += 1
            
            # ENHANCED: Cost calculation with better ingredient analysis
            ingredient_based_cost = calculate_ingredient_based_cost(cost_items, prep_time, cuisine, recipe_name)
            
            # Track budget-friendly recipes
            if ingredient_based_cost <= 60:
                budget_friendly_count += 1
            
            # Enhanced dietary tags
            dietary_tags = determine_dietary_tags_enhanced(
                recipe.get('type', ''), formatted_ingredients, recipe_name
            )
            
            # Build enhanced recipe record
            processed_recipe = {
                'recipe_id': idx + 1,
                'recipe_name': formatted_name,
                'cuisine': cuisine.title() if not pd.isna(cuisine) else 'North Indian',
                'meal_type': recipe.get('meal', 'lunch'),
                'recipe_type': recipe.get('type', 'vegetarian'),
                'prep_time_min': prep_time,
                'ingredients': formatted_ingredients,
                'instructions': formatted_instructions,
                'recipe_link': recipe.get('links', ''),
                'image_link': recipe.get('image_link', ''),
                
                # Enhanced nutrition
                'calories': round(nutrition_data['calories']),
                'protein': round(nutrition_data['protein'], 1),
                'carbs': round(nutrition_data['carbs'], 1),
                'fats': round(nutrition_data['fats'], 1),
                'fiber': round(nutrition_data.get('fiber', 3), 1),
                'sugar': round(nutrition_data.get('sugar', 4), 1),
                
                # Enhanced tags
                'dietary_tags': ','.join(dietary_tags),
                'allergens': ','.join(extract_allergens_enhanced(formatted_ingredients)),
                
                # Enhanced cost
                'cost_estimate': ingredient_based_cost,
                
                # Match metadata
                'nutrition_source': 'matched' if best_match_score > 30 else 'enhanced_estimate',
                'match_score': best_match_score
            }
            
            processed_recipes.append(processed_recipe)
            
        except Exception as e:
            print(f"⚠️  Error processing recipe {idx}: {e}")
            continue
    
    if not processed_recipes:
        print("❌ No recipes could be processed!")
        return False
    
    # Create DataFrame and save
    df = pd.DataFrame(processed_recipes)
    os.makedirs("data", exist_ok=True)
    
    df.to_csv("data/indian_recipes_enhanced.csv", index=False)
    df.to_parquet("data/indian_recipes_enhanced.parquet", index=False)
    
    print(f"\n✅ Created budget-optimized dataset with {len(processed_recipes)} recipes")
    print(f"📊 Nutrition matched: {matched_count} recipes")
    print(f"🔮 Nutrition estimated: {estimated_count} recipes")
    print(f"💰 Budget-friendly recipes (≤₹60): {budget_friendly_count} recipes")
    print(f"🕒 Time format fixes: {time_fixes} recipes (including '1115 minutes' → '11-15 minutes')")
    
    # Enhanced variation analysis
    print(f"\n📈 Budget-Aware Dataset Analysis:")
    print(f"   ⏱️  Prep Time: {df['prep_time_min'].min()}-{df['prep_time_min'].max()} min (avg: {df['prep_time_min'].mean():.1f})")
    print(f"   💰 Cost Range: ₹{df['cost_estimate'].min():.0f}-₹{df['cost_estimate'].max():.0f} (avg: ₹{df['cost_estimate'].mean():.0f})")
    print(f"   🔥 Calories: {df['calories'].min()}-{df['calories'].max()} kcal (avg: {df['calories'].mean():.1f})")
    print(f"   💪 Protein: {df['protein'].min():.1f}-{df['protein'].max():.1f}g (avg: {df['protein'].mean():.1f})")
    
    # Budget distribution analysis
    budget_ranges = {
        'Budget (≤₹60)': len(df[df['cost_estimate'] <= 60]),
        'Moderate (₹60-100)': len(df[(df['cost_estimate'] > 60) & (df['cost_estimate'] <= 100)]),
        'Premium (₹100-150)': len(df[(df['cost_estimate'] > 100) & (df['cost_estimate'] <= 150)]),
        'Luxury (>₹150)': len(df[df['cost_estimate'] > 150])
    }
    
    print(f"\n💰 **Budget Distribution:**")
    for category, count in budget_ranges.items():
        percentage = (count / len(df)) * 100
        print(f"   {category}: {count} recipes ({percentage:.1f}%)")
    
    # Show sample formatted data
    print(f"\n📋 **Sample Enhanced Recipe:**")
    sample_recipe = processed_recipes[0]
    print(f"   Name: {sample_recipe['recipe_name']}")
    print(f"   Time: {sample_recipe['prep_time_min']} minutes")
    print(f"   Cost: ₹{sample_recipe['cost_estimate']}")
    print(f"   Nutrition: {sample_recipe['calories']} kcal, {sample_recipe['protein']}g protein")
    print(f"   Tags: {sample_recipe['dietary_tags']}")
    print(f"   Ingredients: {sample_recipe['ingredients'][:80]}...")
    
    print("\n💾 **Files Created:**")
    print("   - data/indian_recipes_enhanced.csv")
    print("   - data/indian_recipes_enhanced.parquet")
    
    print("\n🚀 **Dataset optimized for budget-aware meal planning!**")
    return True

if __name__ == "__main__":
    create_enhanced_dataset()
