# run_meal_optimizer.py - COMPLETE BUDGET-AWARE VERSION
import uuid
import os
import json
from dotenv import load_dotenv
from agents.meal_optimizer_agent import meal_optimizer_agent
from tools.recipes_tool import get_dataset_stats
import re

# Load environment variables
load_dotenv()

def check_environment():
    """Verify all required environment variables and files"""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not found in .env file")
        print("   Get your free API key from https://aistudio.google.com")
        return False
    
    if not os.path.exists("data/indian_recipes_enhanced.parquet"):
        print("❌ Enhanced recipe dataset not found")
        print("   Run: python setup_data.py")
        return False
        
    print("✅ Environment check passed")
    return True

def get_user_budget() -> float:
    """Get daily budget from user with smart defaults and guidance"""
    print("\n💰 **Daily Budget Configuration:**")
    print("   💡 **Indian Meal Cost Guidelines:**")
    print("   • 🥉 Budget-friendly: ₹80-120 per day (simple dal-rice meals)")
    print("   • 🥈 Moderate: ₹120-200 per day (variety with some special dishes)")
    print("   • 🥇 Premium: ₹200-350 per day (rich curries, paneer dishes)")
    print("   • 💎 Luxury: ₹350+ per day (restaurant-style elaborate meals)")
    print()
    
    while True:
        try:
            budget_input = input("💳 Enter your daily food budget in ₹ (or press Enter for ₹180): ").strip()
            
            if not budget_input:
                print("✅ Using default budget: ₹180 (moderate category)")
                return 180.0  # Reasonable default for Indian meals
            
            budget = float(budget_input)
            
            if budget < 50:
                print("⚠️ Budget too low (minimum ₹50). Even basic Indian meals need at least this much.")
                continue
            elif budget > 500:
                print("⚠️ Budget very high (maximum ₹500). That's quite luxurious! Please confirm.")
                confirm = input("   Continue with ₹{:.0f}? (y/n): ".format(budget)).lower()
                if confirm not in ['y', 'yes']:
                    continue
            
            # Provide feedback on budget category
            if budget <= 120:
                category = "🥉 Budget-friendly"
                tips = "Focus on dal, rice, and simple vegetable dishes"
            elif budget <= 200:
                category = "🥈 Moderate" 
                tips = "Good balance of nutrition and variety with occasional special dishes"
            elif budget <= 350:
                category = "🥇 Premium"
                tips = "Rich curries, paneer dishes, and elaborate preparations"
            else:
                category = "💎 Luxury"
                tips = "Restaurant-quality meals with premium ingredients"
            
            print(f"✅ Daily budget set to ₹{budget:.0f} ({category})")
            print(f"   💡 {tips}")
            return budget
                
        except ValueError:
            print("❌ Please enter a valid number.")

def get_sample_preferences():
    """Get sample user preferences with budget-aware defaults"""
    
    return {
        "basic_vegetarian": {
            "user": {
                "preferences": {
                    "dietary": ["vegetarian"],
                    "cuisines": ["Gujarati", "North Indian"],
                    "allergies": [],
                    "healthGoals": ["general-health"],
                    "maxCalories": 1800,
                    "minProtein": 45,
                    "maxCarbs": 230,
                    "maxFats": 70,
                    "dailyBudget": 120  # Budget-friendly
                }
            }
        },
        
        "fitness_focused": {
            "user": {
                "preferences": {
                    "dietary": ["vegetarian"],
                    "cuisines": ["North Indian", "South Indian", "Punjabi"],
                    "allergies": ["dairy"],
                    "healthGoals": ["muscle-building"],
                    "maxCalories": 2500,
                    "minProtein": 120,
                    "maxCarbs": 300,
                    "maxFats": 85,
                    "dailyBudget": 250  # Premium for high protein
                }
            }
        },
        
        "weight_loss": {
            "user": {
                "preferences": {
                    "dietary": ["vegetarian", "gluten-free"],
                    "cuisines": ["South Indian", "Gujarati"],
                    "allergies": ["nuts"],
                    "healthGoals": ["weight-loss"],
                    "maxCalories": 1400,
                    "minProtein": 70,
                    "maxCarbs": 150,
                    "maxFats": 45,
                    "dailyBudget": 140  # Moderate budget for weight loss
                }
            }
        }
    }

def process_user_preferences(user_json: dict, daily_budget: float = None) -> dict:
    """Convert user JSON to session state format with budget integration"""
    
    user_prefs = user_json.get("user", {}).get("preferences", {})
    
    # Get budget from user input, JSON, or default
    if daily_budget is None:
        daily_budget = user_prefs.get("dailyBudget", 180)
    
    session_state = {
        "preferences": {
            "dietary": user_prefs.get("dietary", ["vegetarian"]),
            "cuisines": user_prefs.get("cuisines", ["North Indian", "South Indian"]),
            "allergies": user_prefs.get("allergies", []),
            "healthGoals": user_prefs.get("healthGoals", ["general-health"]),
            "maxCalories": user_prefs.get("maxCalories", 2000),
            "minProtein": user_prefs.get("minProtein", 50),
            "maxCarbs": user_prefs.get("maxCarbs", 250),
            "maxFats": user_prefs.get("maxFats", 80)
        },
        "budget": daily_budget,  # Dynamic budget
        "name": "User"
    }
    
    return session_state

def format_url_properly(url: str) -> str:
    """Fix common URL formatting issues"""
    if not url:
        return ""
    
    url = str(url).strip()
    # Fix common URL issues
    url = url.replace('httpswww', 'https://www.')
    url = url.replace('comrecipe', '.com/recipe/')
    url = url.replace('html', '.html')
    
    # Add https if missing
    if url and not url.startswith('http'):
        url = 'https://' + url
        
    return url

def print_complete_single_day_meals(result_data):
    """Enhanced meal display with budget analysis and better instructions"""
    
    if not result_data or not result_data.get("success"):
        print("   No valid meal plan found.")
        return
    
    plan = result_data["meal_plan"]
    budget_analysis = plan.get('budget_analysis', {})
    
    print(f"\n🍽️  **Complete Single Day Meal Plan**")
    print(f"🎯 Theme: {plan.get('daily_theme', 'Budget-Smart Indian Cuisine Day')}")
    print(f"📋 Strategy: {plan.get('nutritional_strategy', 'Balanced nutrition within budget')}")
    
    if budget_analysis:
        budget_strategy = plan.get('budget_strategy', f"Cost-effective meal selection within ₹{budget_analysis.get('daily_budget', 180)}")
        print(f"💰 Budget Strategy: {budget_strategy}")
    
    print("=" * 80)
    
    meal_count = 0
    total_prep_time = 0
    
    for meal in plan.get('meals', []):
        meal_count += 1
        recipe = meal.get('selected_recipe', {})
        meal_type = meal.get('meal_type', 'Meal').title()
        rationale = meal.get('rationale', '')
        
        print(f"\n🥘 **{meal_type}: {recipe.get('recipe_name', 'Unknown')}**")
        
        # Enhanced basic info with budget context
        cost = recipe.get('cost_estimate', 0)
        prep_time = recipe.get('prep_time_min', 30)
        total_prep_time += prep_time
        cuisine = recipe.get('cuisine', 'Indian')
        
        # Budget-aware cost display
        if cost <= 60:
            cost_indicator = "💚 Budget-friendly"
        elif cost <= 100:
            cost_indicator = "💛 Moderate cost"
        else:
            cost_indicator = "💰 Premium dish"
        
        print(f"   🌶️  Cuisine: {cuisine} | ⏱️  Prep Time: {prep_time} min | 💰 Cost: ₹{cost:.0f} ({cost_indicator})")
        
        # Value indicators
        if recipe.get('value_for_money'):
            value_score = recipe['value_for_money']
            if value_score >= 2.0:
                value_indicator = "📈 Excellent value"
            elif value_score >= 1.5:
                value_indicator = "📊 Good value"
            else:
                value_indicator = "📉 Standard value"
            print(f"   {value_indicator} (nutrition per ₹: {value_score})")
        
        # Nutrition information
        calories = recipe.get('calories', 0)
        protein = recipe.get('protein', 0)
        carbs = recipe.get('carbs', 0)
        fats = recipe.get('fats', 0)
        fiber = recipe.get('fiber', 0)
        
        print(f"   📊 Nutrition: {calories:.0f} kcal | {protein:.1f}g protein | {carbs:.1f}g carbs | {fats:.1f}g fats")
        
        # Budget efficiency metrics
        if protein > 0 and cost > 0:
            cost_per_protein = cost / protein
            if cost_per_protein <= 2:
                protein_efficiency = "💪 Great protein value"
            elif cost_per_protein <= 3:
                protein_efficiency = "💪 Good protein value"
            else:
                protein_efficiency = "💪 Standard protein value"
            
            print(f"            Fiber: {fiber:.1f}g | {protein_efficiency} (₹{cost_per_protein:.1f}/g protein)")
        elif fiber > 0:
            print(f"            Fiber: {fiber:.1f}g")
        
        # Database source info with budget context
        if recipe.get('from_user_database'):
            print(f"   ✅ From your recipe database (Match Score: {recipe.get('match_score', 0):.1f}/100)")
            if recipe.get('budget_friendly'):
                print(f"   💝 Budget-optimized selection")
        elif recipe.get('nutrition_source') == 'budget_estimated':
            print(f"   💰 Budget-optimized estimate")
        else:
            print(f"   📚 Nutrition source: {recipe.get('nutrition_source', 'database')}")
        
        # Dietary tags and allergens
        dietary_tags = recipe.get('dietary_tags', '')
        allergens = recipe.get('allergens', '')
        if dietary_tags:
            print(f"   🏷️  Tags: {dietary_tags}")
        if allergens:
            print(f"   ⚠️  Contains: {allergens}")
        
        # Enhanced ingredients display
        ingredients = recipe.get('ingredients', '')
        if ingredients:
            ingredients_clean = ingredients.replace('\n', ' ').strip()
            # Show more ingredients for better cost understanding
            ingredients_display = ingredients_clean[:300] + "..." if len(ingredients_clean) > 300 else ingredients_clean
            print(f"   🥬 Ingredients: {ingredients_display}")
        
        # Enhanced rationale with budget context
        if rationale:
            print(f"   💡 Selection rationale: {rationale}")
        
        # ENHANCED Instructions display
        instructions = recipe.get('instructions', '')
        if instructions and len(instructions.strip()) > 20:
            print(f"   👨‍🍳 **Cooking Instructions:**")
            
            # Clean and format instructions properly
            if '\n' in instructions:
                # Already formatted with steps
                instruction_lines = [line.strip() for line in instructions.split('\n') if line.strip()]
                for i, line in enumerate(instruction_lines[:6]):  # Show first 6 steps
                    if line:
                        # Ensure step numbering
                        if not re.match(r'^\d+\.', line):
                            line = f"{i+1}. {line}"
                        print(f"        {line}")
                
                if len(instruction_lines) > 6:
                    print(f"        ... and {len(instruction_lines) - 6} more steps (see recipe link)")
            else:
                # Single paragraph - show preview
                clean_instructions = instructions.replace('httpswww', 'https://www.')
                preview = clean_instructions[:200] + "..." if len(clean_instructions) > 200 else clean_instructions
                print(f"        {preview}")
                if len(clean_instructions) > 200:
                    print(f"        (See recipe link for complete instructions)")
        
        # Enhanced links
        recipe_link = recipe.get('recipe_link', '')
        if recipe_link:
            formatted_link = format_url_properly(recipe_link)
            print(f"   🔗 Full Recipe: {formatted_link}")
        
        image_link = recipe.get('image_link', '')
        if image_link:
            formatted_image = format_url_properly(image_link)
            print(f"   📸 Image: {formatted_image}")
    
    # Enhanced daily summary with budget analysis
    print(f"\n📈 **Daily Nutrition & Budget Summary:**")
    print(f"   🔥 Total Calories: {plan.get('actual_daily_calories', 0):.0f} kcal")
    print(f"   💪 Total Protein: {plan.get('actual_daily_protein', 0):.1f}g")
    print(f"   🍞 Total Carbs: {plan.get('actual_daily_carbs', 0):.1f}g")
    print(f"   🥑 Total Fats: {plan.get('actual_daily_fats', 0):.1f}g")
    print(f"   ⏱️  Total Prep Time: {total_prep_time} minutes ({total_prep_time//60}h {total_prep_time%60}m)")
    
    # Comprehensive budget analysis
    if budget_analysis:
        daily_budget = budget_analysis.get('daily_budget', 180)
        actual_cost = budget_analysis.get('actual_cost', 0)
        savings = budget_analysis.get('savings', 0)
        efficiency = budget_analysis.get('budget_efficiency', 'Good')
        
        print(f"\n💰 **Budget Analysis:**")
        print(f"   🎯 Planned Budget: ₹{daily_budget:.0f}")
        print(f"   💳 Actual Cost: ₹{actual_cost:.0f}")
        
        if savings > 0:
            print(f"   💚 Savings: ₹{savings:.0f} ({100-budget_analysis.get('budget_utilization', 100):.1f}% under budget)")
        else:
            overspend = abs(savings)
            print(f"   🔴 Over budget: ₹{overspend:.0f} ({budget_analysis.get('budget_utilization', 100)-100:.1f}% over)")
        
        print(f"   📊 Budget Efficiency: {efficiency}")
        print(f"   💵 Cost per 100 kcal: ₹{budget_analysis.get('cost_per_calorie', 0)*100:.2f}")
        print(f"   🥩 Cost per 10g protein: ₹{budget_analysis.get('cost_per_protein', 0)*10:.2f}")
        
        # Budget recommendations
        if efficiency == "Over Budget":
            print(f"   💡 Tip: Consider simpler dishes or smaller portions to stay within budget")
        elif savings > daily_budget * 0.3:
            print(f"   💡 Tip: You have room for premium ingredients or larger portions")
        else:
            print(f"   💡 Tip: Well-balanced budget utilization!")
    
    # Enhanced constraint compliance
    constraints = plan.get('constraints_met', {})
    print(f"\n🎯 **Target Compliance:**")
    print(f"   Calories: {'✅ Met' if constraints.get('calories') else '⚠️ Needs adjustment'}")
    print(f"   Protein: {'✅ Met' if constraints.get('protein') else '⚠️ Below target'}")
    print(f"   Carbs: {'✅ Within limit' if constraints.get('carbs') else '⚠️ Over limit'}")
    print(f"   Fats: {'✅ Within limit' if constraints.get('fats') else '⚠️ Over limit'}")
    print(f"   Budget: {'✅ Within budget' if constraints.get('budget', True) else '🔴 Over budget'}")
    
    # Database utilization stats with budget context
    db_analysis = plan.get('database_analysis', {})
    if db_analysis:
        print(f"\n📚 **Database & Budget Utilization:**")
        print(f"   Available Recipes Analyzed: {db_analysis.get('total_available_recipes', 0)}")
        print(f"   Recipes Successfully Matched: {db_analysis.get('database_matches', 0)}/{db_analysis.get('total_meals_planned', 3)}")
        print(f"   Match Success Rate: {db_analysis.get('match_success_rate', 0):.1f}%")
        print(f"   Database Utilization: {db_analysis.get('database_utilization', 'Unknown')}")
        if db_analysis.get('budget_aware'):
            print(f"   Budget-Aware Planning: ✅ Enabled")
    
    # Cuisine distribution
    cuisine_dist = plan.get('cuisine_distribution', {})
    if cuisine_dist:
        print(f"\n🌶️  **Cuisine Variety:**")
        for cuisine, count in cuisine_dist.items():
            print(f"   {cuisine}: {count} meal{'s' if count > 1 else ''}")

def run_single_day_planner(user_preferences_json: dict, scenario_name: str = "Custom", custom_budget: float = None):
    """Enhanced single day meal planner with budget integration"""
    
    print(f"\n🎯 **Generating Budget-Aware Single Day Meal Plan for: {scenario_name}**")
    print("=" * 80)
    
    # Handle budget input
    if scenario_name == "Your Custom Preferences" and custom_budget is None:
        daily_budget = get_user_budget()
    elif custom_budget is not None:
        daily_budget = custom_budget
    else:
        # Use budget from preferences or reasonable defaults
        user_prefs = user_preferences_json.get("user", {}).get("preferences", {})
        daily_budget = user_prefs.get("dailyBudget")
        
        if daily_budget is None:
            # Smart defaults based on scenario
            budget_defaults = {
                "Basic Vegetarian": 120,
                "Fitness Focused": 250, 
                "Weight Loss": 140
            }
            daily_budget = budget_defaults.get(scenario_name, 180)
        
        print(f"💰 Using budget for {scenario_name}: ₹{daily_budget}")
    
    # Process user preferences with budget
    session_state = process_user_preferences(user_preferences_json, daily_budget)
    user_prefs = session_state["preferences"]
    
    # Enhanced preferences display
    print(f"\n📋 **Your Meal Planning Configuration:**")
    print(f"   🥗 Dietary: {', '.join(user_prefs['dietary'])}")
    print(f"   🌶️  Cuisines: {', '.join(user_prefs['cuisines'])}")
    print(f"   ⚠️  Allergies: {', '.join(user_prefs['allergies']) if user_prefs['allergies'] else 'None'}")
    print(f"   🎯 Health Goals: {', '.join(user_prefs['healthGoals'])}")
    print(f"   📊 Nutrition Targets: {user_prefs['maxCalories']} kcal | {user_prefs['minProtein']}g protein")
    print(f"   💰 Daily Budget: ₹{daily_budget} | Per meal avg: ₹{daily_budget/3:.0f}")
    
    # Budget category indication
    if daily_budget <= 120:
        print(f"   💡 Budget Category: Budget-friendly (focus on dal, rice, simple dishes)")
    elif daily_budget <= 200:
        print(f"   💡 Budget Category: Moderate (balanced variety with some special dishes)")
    elif daily_budget <= 350:
        print(f"   💡 Budget Category: Premium (rich curries and elaborate preparations)")
    else:
        print(f"   💡 Budget Category: Luxury (restaurant-quality meals)")
    print()
    
    # Enhanced prompt with budget context
    dietary_desc = " and ".join(user_prefs['dietary'])
    cuisines_desc = ", ".join(user_prefs['cuisines'])
    goals_desc = " and ".join(user_prefs['healthGoals']).replace('-', ' ')
    
    prompt = f"""Create a budget-smart single day meal plan (breakfast, lunch, dinner) based on my preferences:

🎯 **Requirements:**
- Diet: {dietary_desc} only
- Cuisines: {cuisines_desc} regional cuisines  
- Health goals: {goals_desc}
- Allergies to avoid: {', '.join(user_prefs['allergies']) if user_prefs['allergies'] else 'None'}

📊 **Daily Targets:**
- Nutrition: {user_prefs['maxCalories']} kcal | {user_prefs['minProtein']}g protein
- Budget: ₹{daily_budget} total (₹{daily_budget*0.25:.0f} breakfast, ₹{daily_budget*0.45:.0f} lunch, ₹{daily_budget*0.30:.0f} dinner)

💰 **Budget Priority:** 
Please suggest cost-effective authentic Indian dishes from my recipe database that provide excellent nutrition per rupee while staying within budget constraints."""
    
    print("🤖 **Processing with budget-aware recipe database...**")
    
    try:
        # Call the enhanced budget-aware agent
        result = meal_optimizer_agent(session_state, prompt)
        
        if result.get("success"):
            plan = result["meal_plan"]
            constraints = plan.get("constraints_met", {})
            
            print("🎉 **Budget-Aware Meal Plan Generated Successfully!**")
            
            # Enhanced quick summary with budget metrics
            db_analysis = plan.get('database_analysis', {})
            budget_analysis = plan.get('budget_analysis', {})
            
            print(f"📊 **Quick Summary:**")
            print(f"   🍽️  Daily Nutrition: {plan.get('actual_daily_calories', 0):.0f} kcal, {plan.get('actual_daily_protein', 0):.1f}g protein")
            
            if budget_analysis:
                actual_cost = budget_analysis.get('actual_cost', 0)
                budget_util = budget_analysis.get('budget_utilization', 0)
                efficiency = budget_analysis.get('budget_efficiency', 'Good')
                
                print(f"   💰 Daily Cost: ₹{actual_cost:.0f}/₹{daily_budget:.0f} ({budget_util:.1f}% used, {efficiency})")
            
            print(f"   📚 Recipe Matching: {db_analysis.get('match_success_rate', 0):.1f}% from your database")
            
            compliance_indicators = []
            compliance_indicators.append('✅ Cal' if constraints.get('calories') else '⚠️ Cal')
            compliance_indicators.append('✅ Prot' if constraints.get('protein') else '⚠️ Prot') 
            compliance_indicators.append('✅ Budget' if constraints.get('budget', True) else '🔴 Budget')
            
            print(f"   🎯 Compliance: {' | '.join(compliance_indicators)}")
            
            # Print complete enhanced meal details
            print_complete_single_day_meals(result)
            
            print(f"\n✅ **Budget-aware meal planning completed successfully!**")
            return True
        else:
            print(f"❌ Error: {result.get('error', 'Unknown error')}")
            return False
        
    except Exception as e:
        print(f"❌ Error generating meal plan: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Enhanced main function with budget-aware meal planning"""
    
    print("🍽️  AI Meal Planner - Budget-Smart Indian Cuisine")
    print("=" * 55)
    
    # Check environment
    if not check_environment():
        return
    
    # Show enhanced dataset info
    try:
        stats = get_dataset_stats()
        if stats:
            print("📊 **Your Recipe Database Status:**")
            print(f"   📚 Total Recipes: {stats.get('total_recipes', 0)}")
            print(f"   🥬 Vegetarian Recipes: {stats.get('vegetarian_recipes', 0)}")
            print(f"   💪 High-Protein Recipes (20g+): {stats.get('high_protein_recipes', 0)}")
            
            nutrition_ranges = stats.get('nutrition_ranges', {})
            if nutrition_ranges:
                print(f"   📊 Nutrition Ranges: {nutrition_ranges.get('calorie_range', 'N/A')} kcal | {nutrition_ranges.get('protein_range', 'N/A')}g protein")
                print(f"   ⏱️  Average Prep Time: {nutrition_ranges.get('avg_prep_time', 0):.0f} minutes")
            
            cuisines = stats.get('cuisines', {})
            if cuisines:
                top_cuisines = list(cuisines.keys())[:4]
                print(f"   🌶️  Top Cuisines: {', '.join(top_cuisines)}")
            print()
    except Exception as e:
        print(f"⚠️  Could not load database stats: {e}")
        print()
    
    # Get sample preferences with budget info
    sample_prefs = get_sample_preferences()
    
    print("🧪 **Available Test Scenarios:**")
    scenarios = list(sample_prefs.keys())
    for idx, scenario in enumerate(scenarios, 1):
        user_data = sample_prefs[scenario]["user"]["preferences"]
        dietary_str = ", ".join(user_data["dietary"])
        cuisines_str = ", ".join(user_data["cuisines"][:2])
        calories = user_data["maxCalories"]
        protein = user_data["minProtein"]
        budget = user_data.get("dailyBudget", 180)
        
        print(f"   {idx}. {scenario.replace('_', ' ').title()} - {dietary_str} | {cuisines_str}")
        print(f"      📊 {calories} kcal, {protein}g protein | 💰 ₹{budget} budget")
    
    print(f"   {len(scenarios)+1}. Custom JSON input (with budget selection)")
    print()
    
    try:
        choice = input("Choose an option (1-4): ").strip()
        choice_num = int(choice)
        
        if choice_num == len(scenarios) + 1:
            # Custom JSON input with budget
            print("\n📝 **Enter your user preferences JSON:**")
            print("Format (with optional budget):")
            example_json = {
                "user": {
                    "preferences": {
                        "dietary": ["vegetarian"],
                        "cuisines": ["North Indian", "Gujarati"],
                        "allergies": ["dairy"],
                        "healthGoals": ["muscle-building"],
                        "maxCalories": 2200,
                        "minProtein": 90,
                        "maxCarbs": 200,
                        "maxFats": 75,
                        "dailyBudget": 220
                    }
                }
            }
            print(json.dumps(example_json, indent=2))
            print("\n📥 Paste your JSON (or press Enter for the example above):")
            
            json_input = input().strip()
            if not json_input:
                custom_prefs = example_json
                print("Using example preferences...")
            else:
                try:
                    custom_prefs = json.loads(json_input)
                except json.JSONDecodeError as e:
                    print(f"❌ Invalid JSON format: {e}")
                    return
            
            run_single_day_planner(custom_prefs, "Your Custom Preferences")
            
        elif 1 <= choice_num <= len(scenarios):
            # Run specific scenario
            scenario_name = scenarios[choice_num - 1]
            prefs_data = sample_prefs[scenario_name]
            run_single_day_planner(prefs_data, scenario_name.replace('_', ' ').title())
            
        else:
            print("❌ Invalid choice")
            
    except (ValueError, KeyboardInterrupt):
        print("\n👋 Cancelled by user")
        return
    
    print(f"\n✅ **Budget-Aware Meal Planning Complete!**")
    print("💡 **Enhanced Features:**")
    print("   🎯 Uses your actual recipe database with cost analysis")
    print("   💰 Budget-aware meal selection and optimization")
    print("   📊 Complete nutritional analysis with value metrics")
    print("   👨‍🍳 Step-by-step cooking instructions")
    print("   🌶️ Respects dietary restrictions and allergies")
    print("   🔗 Includes working recipe links and images")
    print("   📱 Production-ready for API integration")
    print("\n🚀 **Perfect for budget-conscious meal planning!**")

if __name__ == "__main__":
    main()
