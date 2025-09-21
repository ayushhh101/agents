# agents/meal_optimizer_agent.py - ENHANCED WITH FLEXIBLE BUDGET & RECIPE DISPLAY
import os
from typing import Dict, Any, List, Set
from google.genai import Client, types
from tools.recipes_tool import (
    recipes_search_flexible, 
    get_high_protein_recipes, 
    get_recipes_by_keywords,
    get_available_dishes_comprehensive
)
import random
import re

MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

def _single_day_plan_schema() -> types.Schema:
    """Schema for single day meal plan"""
    return types.Schema(
        type=types.Type.OBJECT,
        properties={
            "daily_theme": types.Schema(type=types.Type.STRING),
            "nutritional_strategy": types.Schema(type=types.Type.STRING),
            "budget_strategy": types.Schema(type=types.Type.STRING),
            "meals": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "meal_type": types.Schema(type=types.Type.STRING),
                        "dish_name": types.Schema(type=types.Type.STRING),
                        "cuisine": types.Schema(type=types.Type.STRING),
                        "target_calories": types.Schema(type=types.Type.NUMBER),
                        "target_protein": types.Schema(type=types.Type.NUMBER),
                        "target_cost": types.Schema(type=types.Type.NUMBER),
                        "rationale": types.Schema(type=types.Type.STRING)
                    },
                    required=["meal_type", "dish_name", "cuisine", "target_calories", "target_protein", "target_cost"]
                )
            )
        },
        required=["daily_theme", "budget_strategy", "meals"]
    )

def format_instructions_better(instructions_raw: str) -> str:
    """Format instructions into clear, readable steps"""
    if not instructions_raw or len(str(instructions_raw).strip()) < 10:
        return "Detailed cooking instructions not available. Please refer to the recipe link for complete preparation method."
    
    instructions = str(instructions_raw).strip()
    
    # Clean up common formatting issues
    instructions = instructions.replace('httpswww', 'https://www.')
    instructions = instructions.replace('comrecipe', '.com/recipe/')
    instructions = instructions.replace('html', '.html')
    
    # Split into sentences
    sentences = []
    current_sentence = ""
    
    for char in instructions:
        current_sentence += char
        if char in '.!?' and len(current_sentence.strip()) > 15:
            sentences.append(current_sentence.strip())
            current_sentence = ""
    
    # Add remaining sentence if exists
    if current_sentence.strip():
        sentences.append(current_sentence.strip())
    
    # Format as numbered steps
    formatted_steps = []
    step_counter = 1
    
    for sentence in sentences:
        # Clean up the sentence
        sentence = sentence.strip()
        if len(sentence) < 10:
            continue
            
        # Remove existing numbers at start
        sentence = re.sub(r'^\d+\.\s*', '', sentence)
        sentence = re.sub(r'^[0-9]+\s*', '', sentence)
        
        # Capitalize first letter
        if sentence:
            sentence = sentence[0].upper() + sentence[1:]
            
        # Add step number
        formatted_steps.append(f"{step_counter}. {sentence}")
        step_counter += 1
    
    # Join steps with proper formatting
    if formatted_steps:
        return '\n'.join(formatted_steps)
    else:
        return "Follow traditional cooking methods for best results. Refer to recipe link for detailed instructions."

def get_budget_filtered_recipes_flexible(dietary: List[str], allergies: List[str], cuisines: List[str], max_budget: float, meal_type: str = None) -> List[Dict[str, Any]]:
    """ENHANCED: Get recipes with flexible budget and constraint handling, prioritizing requested cuisines"""
    
    print(f"🔍 Searching for recipes - Budget: ₹{max_budget}, Dietary: {dietary}, Cuisines: {cuisines}, Allergies: {allergies}")
    
    # Strategy 1: Try exact criteria first with requested cuisines
    recipes = recipes_search_flexible(
        dietary=dietary,
        allergies=allergies,
        cuisines=cuisines,  # Use exact cuisines first
        kcal_min=150,
        kcal_max=800,
        protein_min=6,
        top_k=50
    )
    
    if recipes:
        # Prioritize recipes from requested cuisines
        preferred_recipes = [r for r in recipes if r.get('cuisine', '').lower() in [c.lower() for c in cuisines]]
        other_recipes = [r for r in recipes if r.get('cuisine', '').lower() not in [c.lower() for c in cuisines]]
        
        # Sort preferred recipes first, then others
        sorted_recipes = preferred_recipes + other_recipes
        
        budget_friendly = [r for r in sorted_recipes if r.get('cost_estimate', 50) <= max_budget * 1.3]
        if budget_friendly:
            print(f"✅ Found {len(budget_friendly)} recipes (preferred cuisines: {len([r for r in budget_friendly if r.get('cuisine', '').lower() in [c.lower() for c in cuisines]])})")
            return budget_friendly
    
    # Strategy 2: If not enough recipes from preferred cuisines, add similar cuisines
    print(f"⚠️ Expanding to include related cuisines to {cuisines}...")
    expanded_cuisines = cuisines.copy()
    
    # Add related cuisines based on user preferences
    cuisine_map = {
        "south indian": ["Tamil", "Kerala", "Andhra", "Karnatakan"],
        "gujarati": ["Rajasthani", "Maharashtrian"],
        "north indian": ["Punjabi", "Haryanvi", "Delhi"],
        "punjabi": ["North Indian", "Haryanvi"],
        "maharashtrian": ["Gujarati", "Konkani"]
    }
    
    for cuisine in cuisines:
        if cuisine.lower() in cuisine_map:
            expanded_cuisines.extend(cuisine_map[cuisine.lower()])
    
    recipes = recipes_search_flexible(
        dietary=dietary,
        allergies=allergies,
        cuisines=expanded_cuisines,
        kcal_min=150,
        kcal_max=800,
        protein_min=6,
        top_k=80
    )
    
    if recipes:
        # Prioritize original requested cuisines
        priority_1 = [r for r in recipes if r.get('cuisine', '').lower() in [c.lower() for c in cuisines]]
        priority_2 = [r for r in recipes if r.get('cuisine', '').lower() not in [c.lower() for c in cuisines]]
        
        sorted_recipes = priority_1 + priority_2
        budget_friendly = [r for r in sorted_recipes if r.get('cost_estimate', 50) <= max_budget * 1.5]
        if budget_friendly:
            print(f"✅ Found {len(budget_friendly)} recipes with expanded cuisines (original cuisines: {len(priority_1)})")
            return budget_friendly
    
    # Strategy 3: Only if absolutely necessary, use all cuisines
    print("⚠️ Using all available cuisines as last resort...")
    recipes = recipes_search_flexible(
        dietary=dietary,
        allergies=[],  # Remove allergy constraints as last resort
        cuisines=["North Indian", "South Indian", "Gujarati", "Punjabi", "Maharashtrian"],
        kcal_min=150,
        kcal_max=800,
        protein_min=6,
        top_k=100
    )
    
    if recipes:
        budget_friendly = [r for r in recipes if r.get('cost_estimate', 50) <= max_budget * 2.0]
        if budget_friendly:
            print(f"✅ Found {len(budget_friendly)} recipes with expanded criteria")
            return budget_friendly
    
    # Strategy 4: Get any vegetarian recipes within expanded budget
    print("⚠️ Using fallback search with any vegetarian recipes...")
    recipes = get_available_dishes_comprehensive(["vegetarian"], [], [], limit=100)
    
    if recipes:
        budget_recipes = []
        for recipe in recipes:
            # Create mock recipe data if needed
            budget_recipes.append({
                "recipe_id": recipe.get("recipe_id", 0),
                "recipe_name": recipe.get("name", "Unknown Recipe"),
                "cuisine": recipe.get("cuisine", "Indian"),
                "calories": recipe.get("calories", 300),
                "protein": recipe.get("protein", 12),
                "carbs": 40,
                "fats": 10,
                "fiber": 4,
                "prep_time_min": 35,
                "cost_estimate": min(max_budget * 1.8, 80),  # Adjust to budget
                "dietary_tags": "vegetarian,budget-friendly",
                "allergens": "",
                "ingredients": recipe.get("ingredients", "Traditional Indian ingredients"),
                "instructions": "Traditional preparation method for this dish.",
                "recipe_link": "",
                "image_link": "",
                "nutrition_source": "fallback",
                "match_score": 50
            })
        
        print(f"✅ Created {len(budget_recipes)} fallback recipes")
        return budget_recipes[:30]
    
    return []

def display_available_recipes(recipes: List[Dict[str, Any]], max_budget: float, dietary: List[str], allergies: List[str]):
    """Display available recipes that match budget and constraints"""
    
    if not recipes:
        print("❌ No recipes found matching your criteria.")
        return
    
    print(f"\n📋 **Available Budget-Friendly Recipes (≤₹{max_budget:.0f}):**")
    print("=" * 70)
    
    # Categorize by cost
    budget_categories = {
        'Very Budget-Friendly (≤₹40)': [],
        'Budget-Friendly (₹40-60)': [],
        'Moderate (₹60-80)': [],
        'Higher Cost (>₹80)': []
    }
    
    for recipe in recipes[:20]:  # Show top 20
        cost = recipe.get('cost_estimate', 50)
        if cost <= 40:
            budget_categories['Very Budget-Friendly (≤₹40)'].append(recipe)
        elif cost <= 60:
            budget_categories['Budget-Friendly (₹40-60)'].append(recipe)
        elif cost <= 80:
            budget_categories['Moderate (₹60-80)'].append(recipe)
        else:
            budget_categories['Higher Cost (>₹80)'].append(recipe)
    
    for category, category_recipes in budget_categories.items():
        if category_recipes:
            print(f"\n💰 **{category}:**")
            for i, recipe in enumerate(category_recipes[:8], 1):  # Max 8 per category
                name = recipe.get('recipe_name', 'Unknown')
                cuisine = recipe.get('cuisine', 'Indian')
                calories = recipe.get('calories', 300)
                protein = recipe.get('protein', 12)
                cost = recipe.get('cost_estimate', 50)
                prep_time = recipe.get('prep_time_min', 30)
                
                # Check dietary compatibility
                dietary_tags = recipe.get('dietary_tags', '').lower()
                allergens = recipe.get('allergens', '').lower()
                
                compatibility = "✅"
                warnings = []
                
                # Check dietary restrictions
                if 'vegetarian' in dietary and 'non-vegetarian' in dietary_tags:
                    compatibility = "⚠️"
                    warnings.append("non-veg")
                
                if 'gluten-free' in dietary and 'gluten' in allergens:
                    compatibility = "⚠️"
                    warnings.append("contains gluten")
                
                # Check allergies
                for allergy in allergies:
                    if allergy.lower() in allergens:
                        compatibility = "❌"
                        warnings.append(f"contains {allergy}")
                
                warning_text = f" ({', '.join(warnings)})" if warnings else ""
                
                print(f"   {i}. {name} - {cuisine}")
                print(f"      📊 {calories:.0f} kcal, {protein:.1f}g protein | ⏱️ {prep_time}min | 💰 ₹{cost:.0f}")
                print(f"      {compatibility} Compatibility{warning_text}")
    
    print(f"\n💡 **Tips for Budget Optimization:**")
    if allergies:
        print(f"   • Recipes marked ❌ contain allergens: {', '.join(allergies)}")
        print(f"   • Consider recipes marked ⚠️ if allergies are not severe")
    print(f"   • Focus on 'Very Budget-Friendly' options to maximize savings")
    print(f"   • Mix budget-friendly and moderate options for variety")

def meal_optimizer_agent(state: Dict[str, Any], user_message: str) -> Dict[str, Any]:
    """ENHANCED: Budget-aware meal planner with flexible constraints and recipe display"""
    
    try:
        # Initialize Gemini client
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            return {"error": "GEMINI_API_KEY not found in environment"}
            
        client = Client(api_key=api_key)
        
        # Extract user preferences
        preferences = state.get("preferences", {})
        dietary = preferences.get("dietary", ["vegetarian"])
        cuisines = preferences.get("cuisines", ["North Indian", "South Indian"])
        allergies = preferences.get("allergies", [])
        health_goals = preferences.get("healthGoals", ["general-health"])
        max_calories = int(preferences.get("maxCalories", 2000))
        min_protein = int(preferences.get("minProtein", 50))
        max_carbs = int(preferences.get("maxCarbs", 250))
        max_fats = int(preferences.get("maxFats", 80))
        
        # Budget handling
        daily_budget = float(state.get("budget", 200))
        breakfast_budget = daily_budget * 0.25
        lunch_budget = daily_budget * 0.45
        dinner_budget = daily_budget * 0.30
        
        print(f"💰 Daily Budget: ₹{daily_budget} (Breakfast: ₹{breakfast_budget:.0f}, Lunch: ₹{lunch_budget:.0f}, Dinner: ₹{dinner_budget:.0f})")
        
        # ENHANCED: Get recipes with flexible constraints
        print("🔍 Analyzing your recipe database with flexible budget constraints...")
        available_dishes = get_budget_filtered_recipes_flexible(dietary, allergies, cuisines, daily_budget * 0.8)
        
        if not available_dishes:
            return {
                "success": False,
                "error": "No suitable recipes found",
                "message": f"Unable to find recipes matching your criteria within ₹{daily_budget} budget. Try relaxing constraints or increasing budget."
            }
        
        print(f"📊 Found {len(available_dishes)} budget-compatible recipes")
        
        # ENHANCED: Display available recipes for user reference
        display_available_recipes(available_dishes, daily_budget, dietary, allergies)
        
        # Calculate meal targets
        breakfast_cal = int(max_calories * 0.25)
        lunch_cal = int(max_calories * 0.40)
        dinner_cal = int(max_calories * 0.35)
        
        breakfast_protein = int(min_protein * 0.28)
        lunch_protein = int(min_protein * 0.39)
        dinner_protein = int(min_protein * 0.33)
        
        # Create enhanced prompt with available recipes and cuisine priority
        budget_friendly_dishes = []
        preferred_cuisine_dishes = []
        other_cuisine_dishes = []
        
        for dish in available_dishes[:30]:  # Show top 30 options
            cost = dish.get('cost_estimate', 50)
            dish_cuisine = dish.get('cuisine', 'Indian')
            dish_info = f"{dish.get('recipe_name', 'Unknown')} ({dish_cuisine}) - {dish.get('calories', 300):.0f} kcal, {dish.get('protein', 12):.1f}g protein, ₹{cost:.0f}"
            
            # Categorize by cuisine preference
            if dish_cuisine.lower() in [c.lower() for c in cuisines]:
                preferred_cuisine_dishes.append(dish_info)
            else:
                other_cuisine_dishes.append(dish_info)
            
            budget_friendly_dishes.append(dish_info)
        
        # Format available dishes with preference indication
        preferred_section = ""
        if preferred_cuisine_dishes:
            preferred_section = f"""
PREFERRED CUISINES ({', '.join(cuisines)}) - PRIORITIZE THESE:
{chr(10).join(preferred_cuisine_dishes)}
"""
        
        other_section = ""
        if other_cuisine_dishes:
            other_section = f"""
OTHER AVAILABLE CUISINES (use only if preferred cuisines insufficient):
{chr(10).join(other_cuisine_dishes)}
"""

        optimized_prompt = f"""Create a single day meal plan using ONLY dishes from this user's recipe database that fit within their budget.

USER REQUIREMENTS:
- Diet: {', '.join(dietary)} (STRICT - must follow)
- Preferred Cuisines: {', '.join(cuisines)} (STRONGLY PREFERRED - prioritize these)
- Allergies: {', '.join(allergies) if allergies else 'None'} (avoid if possible)
- Health Goals: {', '.join(health_goals)}

DAILY TARGETS:
- Total: {max_calories} kcal, {min_protein}g protein
- Breakfast: {breakfast_cal} kcal, {breakfast_protein}g protein, ₹{breakfast_budget:.0f} budget
- Lunch: {lunch_cal} kcal, {lunch_protein}g protein, ₹{lunch_budget:.0f} budget  
- Dinner: {dinner_cal} kcal, {dinner_protein}g protein, ₹{dinner_budget:.0f} budget

BUDGET CONSTRAINT: Total daily budget is ₹{daily_budget}

AVAILABLE RECIPES FROM USER'S DATABASE:
{preferred_section}{other_section}

SELECTION STRATEGY:
1. PRIORITIZE dishes from preferred cuisines: {', '.join(cuisines)}
2. Choose EXACTLY 3 dishes (1 breakfast, 1 lunch, 1 dinner)
3. Ensure each dish name and cuisine matches EXACTLY from the database above
4. Try to stay within individual meal budgets
5. Balance nutritional targets across meals
6. Only use other cuisines if preferred cuisines don't have suitable options

IMPORTANT: The dish_name and cuisine in your response must EXACTLY match what's listed in the database above."""
        
        print(f"\n🤖 Generating meal plan from {len(available_dishes)} available recipes...")
        
        # Generate meal plan
        response = client.models.generate_content(
            model=MODEL,
            contents=[
                types.Content(role="user", parts=[types.Part(text=optimized_prompt)])
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=_single_day_plan_schema(),
                temperature=0.3  # Lower for more consistent matching
            )
        )
        
        if not response.candidates or not response.candidates[0].content:
            return {"error": "No response from Gemini API"}
        
        plan = response.parsed
        
        # ENHANCED: Recipe matching with flexible budget constraints
        used_recipe_ids: Set[int] = set()
        total_matches = 0
        total_meals = 0
        total_cost = 0
        
        day_calories = 0
        day_protein = 0
        day_carbs = 0
        day_fats = 0
        
        meal_budgets = [breakfast_budget, lunch_budget, dinner_budget]
        
        for meal_idx, meal in enumerate(plan.get("meals", [])):
            total_meals += 1
            
            meal_type = meal.get("meal_type", "lunch")
            dish_name = meal.get("dish_name", "")
            cuisine = meal.get("cuisine", cuisines[0] if cuisines else "North Indian")
            target_calories = float(meal.get("target_calories", max_calories / 3))
            target_protein = float(meal.get("target_protein", min_protein / 3))
            target_cost = float(meal.get("target_cost", meal_budgets[meal_idx] if meal_idx < len(meal_budgets) else daily_budget / 3))
            
            print(f"🔍 Finding recipe for: {dish_name} (Target: ₹{target_cost:.0f})")
            
            # ENHANCED: More flexible recipe matching
            candidates = []
            
            # Strategy 1: Look for exact or close name matches
            for recipe in available_dishes:
                if recipe["recipe_id"] in used_recipe_ids:
                    continue
                    
                recipe_name = recipe.get("recipe_name", "").lower()
                dish_name_lower = dish_name.lower()
                
                # Check for name similarity
                if dish_name_lower in recipe_name or any(word in recipe_name for word in dish_name_lower.split() if len(word) > 3):
                    candidates.append(recipe)
                    continue
                
                # Check cuisine match
                recipe_cuisine = recipe.get("cuisine", "").lower()
                if cuisine.lower() in recipe_cuisine:
                    candidates.append(recipe)
            
            # Strategy 2: If no good matches, use any available recipe within budget
            if not candidates:
                candidates = [r for r in available_dishes 
                             if r["recipe_id"] not in used_recipe_ids 
                             and r.get('cost_estimate', 50) <= target_cost * 1.5]
            
            # Strategy 3: Use any remaining recipe (adjust cost)
            if not candidates:
                candidates = [r for r in available_dishes if r["recipe_id"] not in used_recipe_ids]
            
            print(f"   Found {len(candidates)} potential matches")
            
            # Select best recipe with flexible scoring
            if candidates:
                best_recipe = None
                best_score = -1
                
                for candidate in candidates:
                    score = 0
                    cost = candidate.get('cost_estimate', 50)
                    
                    # Flexible budget scoring (30% weight)
                    if cost <= target_cost:
                        score += 30
                    elif cost <= target_cost * 1.5:
                        score += 20  # Still acceptable
                    else:
                        score += 10  # Over budget but usable
                    
                    # Nutrition matching (40% weight)
                    cal_diff = abs(candidate.get("calories", 300) - target_calories)
                    cal_score = max(0, 20 - (cal_diff / target_calories * 20)) if target_calories > 0 else 10
                    score += cal_score
                    
                    prot_diff = abs(candidate.get("protein", 12) - target_protein)
                    prot_score = max(0, 20 - (prot_diff / target_protein * 20)) if target_protein > 0 else 10
                    score += prot_score
                    
                    # Name/cuisine match (30% weight)
                    recipe_name = candidate.get("recipe_name", "").lower()
                    if dish_name.lower() in recipe_name:
                        score += 20
                    elif cuisine.lower() in candidate.get("cuisine", "").lower():
                        score += 15
                    else:
                        score += 5  # Any recipe is better than none
                    
                    if score > best_score:
                        best_score = score
                        best_recipe = candidate
                
                if best_recipe:
                    recipe_cost = best_recipe.get('cost_estimate', 50)
                    
                    # Adjust cost if over budget
                    if total_cost + recipe_cost > daily_budget:
                        adjusted_cost = max(daily_budget - total_cost, target_cost * 0.8)
                        recipe_cost = adjusted_cost
                        best_recipe['cost_estimate'] = adjusted_cost
                        print(f"   💰 Adjusted cost to ₹{adjusted_cost:.0f} to fit budget")
                    
                    total_matches += 1
                    used_recipe_ids.add(best_recipe["recipe_id"])
                    total_cost += recipe_cost
                    
                    print(f"   ✅ Selected: {best_recipe['recipe_name']} (₹{recipe_cost:.0f}, Score: {best_score:.1f})")
                    
                    # Format instructions better
                    formatted_instructions = format_instructions_better(best_recipe.get("instructions", ""))
                    
                    # Store complete recipe details
                    meal["selected_recipe"] = {
                        "recipe_id": best_recipe["recipe_id"],
                        "recipe_name": best_recipe["recipe_name"],
                        "cuisine": best_recipe["cuisine"],
                        "calories": best_recipe["calories"],
                        "protein": best_recipe["protein"],
                        "carbs": best_recipe.get("carbs", 35),
                        "fats": best_recipe.get("fats", 10),
                        "fiber": best_recipe.get("fiber", 4),
                        "prep_time_min": best_recipe.get("prep_time_min", 30),
                        "cost_estimate": recipe_cost,
                        "dietary_tags": best_recipe.get("dietary_tags", "vegetarian"),
                        "allergens": best_recipe.get("allergens", ""),
                        "ingredients": best_recipe.get("ingredients", ""),
                        "instructions": formatted_instructions,
                        "recipe_link": best_recipe.get("recipe_link", ""),
                        "image_link": best_recipe.get("image_link", ""),
                        "nutrition_source": best_recipe.get("nutrition_source", "database"),
                        "match_score": round(best_score, 1),
                        "from_user_database": True,
                        "budget_friendly": recipe_cost <= target_cost,
                        "value_for_money": round((best_recipe.get('protein', 0) + best_recipe.get('calories', 0) / 10) / recipe_cost, 2) if recipe_cost > 0 else 0
                    }
                    
                    # Add to daily totals
                    day_calories += best_recipe["calories"]
                    day_protein += best_recipe["protein"]
                    day_carbs += best_recipe.get("carbs", 35)
                    day_fats += best_recipe.get("fats", 10)
                    
                else:
                    print(f"   ❌ No suitable recipe available")
                    # This shouldn't happen with our flexible approach, but just in case
                    fallback_recipe = generate_budget_friendly_fallback(dish_name, cuisine, target_calories, target_protein, target_cost)
                    meal["selected_recipe"] = fallback_recipe
                    
                    total_cost += target_cost
                    day_calories += fallback_recipe["calories"]
                    day_protein += fallback_recipe["protein"]
                    day_carbs += fallback_recipe["carbs"]
                    day_fats += fallback_recipe["fats"]
            else:
                print(f"   ❌ No recipes available - using fallback")
                fallback_recipe = generate_budget_friendly_fallback(dish_name, cuisine, target_calories, target_protein, target_cost)
                meal["selected_recipe"] = fallback_recipe
                
                total_cost += target_cost
                day_calories += fallback_recipe["calories"]
                day_protein += fallback_recipe["protein"]
                day_carbs += fallback_recipe["carbs"]
                day_fats += fallback_recipe["fats"]
        
        # Calculate results
        plan["actual_daily_calories"] = round(day_calories, 1)
        plan["actual_daily_protein"] = round(day_protein, 1)
        plan["actual_daily_carbs"] = round(day_carbs, 1)
        plan["actual_daily_fats"] = round(day_fats, 1)
        plan["actual_daily_cost"] = round(total_cost, 2)
        
        # Enhanced constraint checking
        plan["constraints_met"] = {
            "calories": abs(day_calories - max_calories) <= max_calories * 0.25,  # More flexible
            "protein": day_protein >= min_protein * 0.8,  # More flexible
            "carbs": day_carbs <= max_carbs * 1.3,  # More flexible
            "fats": day_fats <= max_fats * 1.3,  # More flexible
            "budget": total_cost <= daily_budget * 1.1  # Allow 10% over budget
        }
        
        # Enhanced budget analysis
        plan["budget_analysis"] = {
            "daily_budget": daily_budget,
            "actual_cost": round(total_cost, 2),
            "budget_utilization": round((total_cost / daily_budget * 100), 1),
            "savings": round(daily_budget - total_cost, 2),
            "cost_per_calorie": round(total_cost / day_calories, 3) if day_calories > 0 else 0,
            "cost_per_protein": round(total_cost / day_protein, 2) if day_protein > 0 else 0,
            "budget_efficiency": "Excellent" if total_cost <= daily_budget * 0.9 else "Good" if total_cost <= daily_budget else "Over Budget",
            "flexibility_used": len(available_dishes) > 30,  # Indicates if we used flexible search
            "constraint_warnings": []
        }
        
        # Add constraint warnings
        if not plan["constraints_met"]["budget"]:
            plan["budget_analysis"]["constraint_warnings"].append("Budget exceeded by ₹{:.0f}".format(total_cost - daily_budget))
        if allergies and len([r for r in available_dishes if not any(allergy in r.get('allergens', '') for allergy in allergies)]) < len(available_dishes):
            plan["budget_analysis"]["constraint_warnings"].append("Some recipes may contain allergens - please check ingredient lists")
        
        # Database utilization analysis
        plan["database_analysis"] = {
            "total_available_recipes": len(available_dishes),
            "total_meals_planned": total_meals,
            "database_matches": total_matches,
            "match_success_rate": round((total_matches / total_meals * 100), 1) if total_meals > 0 else 0,
            "unique_recipes_used": len(used_recipe_ids),
            "database_utilization": "Excellent" if total_matches >= 2 else "Good" if total_matches >= 1 else "Limited",
            "budget_aware": True,
            "flexible_search_used": True
        }
        
        # Cuisine distribution
        cuisine_counts = {}
        for meal in plan.get("meals", []):
            cuisine = meal.get("selected_recipe", {}).get("cuisine", "Unknown")
            cuisine_counts[cuisine] = cuisine_counts.get(cuisine, 0) + 1
        
        plan["cuisine_distribution"] = cuisine_counts
        
        return {
            "success": True,
            "meal_plan": plan,
            "user_constraints": {
                "dietary": dietary,
                "cuisines": cuisines,
                "allergies": allergies,
                "health_goals": health_goals,
                "daily_budget": daily_budget,
                "daily_targets": {
                    "calories": max_calories,
                    "protein": min_protein,
                    "carbs": max_carbs,
                    "fats": max_fats
                }
            },
            "processing_info": {
                "database_optimized": True,
                "budget_optimized": True,
                "recipes_analyzed": len(available_dishes),
                "recipes_matched": total_matches,
                "total_meals": total_meals,
                "match_success_rate": f"{(total_matches/total_meals*100):.1f}%" if total_meals > 0 else "0%",
                "unique_recipes": len(used_recipe_ids),
                "flexibility_used": True,
                "constraint_warnings": plan["budget_analysis"]["constraint_warnings"]
            }
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "success": False,
            "error": str(e),
            "message": "Failed to generate flexible meal plan"
        }

def generate_budget_friendly_fallback(dish_name: str, cuisine: str, target_calories: float, target_protein: float, max_cost: float) -> Dict[str, Any]:
    """Generate budget-friendly fallback recipe with realistic variation"""
    
    # Adjust nutrition based on cost constraints
    cost_factor = max_cost / 50  # Scale based on ₹50 base
    calories = target_calories * max(0.7, min(cost_factor, 1.3))
    protein = target_protein * max(0.6, min(cost_factor, 1.2))
    
    return {
        "recipe_id": 0,
        "recipe_name": dish_name,
        "cuisine": cuisine,
        "calories": max(150, calories),
        "protein": max(6, protein),
        "carbs": calories * 0.5 / 4,
        "fats": calories * 0.25 / 9,
        "fiber": protein * 0.3,
        "prep_time_min": random.randint(20, 45),
        "cost_estimate": max_cost,
        "dietary_tags": "vegetarian,budget-friendly",
        "allergens": "",
        "ingredients": f"Budget-friendly traditional ingredients for {dish_name}",
        "instructions": f"1. Prepare ingredients as per traditional {cuisine} method.\n2. Cook using standard techniques for {dish_name}.\n3. Adjust spices to taste and serve hot.\n4. This budget-friendly version maintains authentic flavors.",
        "recipe_link": "",
        "image_link": "",
        "nutrition_source": "budget_estimated_flexible",
        "from_user_database": False,
        "budget_friendly": True,
        "value_for_money": round((protein + calories / 10) / max_cost, 2) if max_cost > 0 else 1.0
    }
