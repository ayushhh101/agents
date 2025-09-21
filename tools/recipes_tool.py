# tools/recipes_tool.py - OPTIMIZED FOR YOUR DATASET
import duckdb
import os
from typing import List, Dict, Any, Optional, Set
import random

DATA_FILE = "data/indian_recipes_enhanced.parquet"

def _normalize_dietary_preferences(preferences: List[str]) -> List[str]:
    """More flexible dietary preference normalization"""
    if not preferences:
        return []
    
    normalized = []
    for pref in preferences:
        pref_lower = str(pref).lower()
        if pref_lower in ['vegetarian', 'veg']:
            normalized.extend(['vegetarian', 'veg'])
        elif pref_lower in ['vegan']:
            normalized.extend(['vegan', 'vegetarian'])
        elif pref_lower in ['non-vegetarian', 'nonveg', 'non-veg']:
            normalized.extend(['non-vegetarian', 'nonveg'])
        elif pref_lower in ['jain']:
            normalized.extend(['jain-friendly', 'jain', 'vegetarian'])
        elif pref_lower in ['gluten-free', 'gluten_free']:
            normalized.extend(['gluten-free', 'gluten_free'])
        else:
            normalized.append(pref_lower)
    
    return normalized

def _flexible_dietary_check(dietary_tags: str, search_values: List[str]) -> bool:
    """More flexible dietary checking"""
    if not search_values:
        return True
    if not dietary_tags:
        return True  # Assume safe if no tags specified
    
    tags_lower = str(dietary_tags).lower()
    
    # For vegetarian, check multiple patterns
    if any(sv in ['vegetarian', 'veg'] for sv in search_values):
        return any(keyword in tags_lower for keyword in ['vegetarian', 'veg']) or 'non-vegetarian' not in tags_lower
    
    # For other preferences, check if any match
    return any(sv.lower() in tags_lower for sv in search_values)

def _flexible_allergy_check(allergens: str, exclude_values: List[str]) -> bool:
    """More flexible allergy checking"""
    if not exclude_values:
        return True
    if not allergens:
        return True  # Safe if no allergens listed
        
    allergens_lower = str(allergens).lower()
    # Only exclude if allergen is explicitly listed
    return not any(ex.lower() in allergens_lower for ex in exclude_values)

def get_available_dishes_comprehensive(dietary: List[str], allergies: List[str], cuisines: List[str], limit: int = 50) -> List[Dict[str, Any]]:
    """Get comprehensive list of available dishes with flexible filtering"""
    
    if not os.path.exists(DATA_FILE):
        return []
    
    dietary = _normalize_dietary_preferences(dietary or [])
    allergies = allergies or []
    cuisines = cuisines or []
    
    try:
        con = duckdb.connect(":memory:")
        con.execute(f"CREATE VIEW recipes AS SELECT * FROM read_parquet('{DATA_FILE}')")
        
        # Build flexible query
        where_conditions = []
        params = []
        
        # Add cuisine filter if specified (flexible matching)
        if cuisines:
            cuisine_conditions = []
            for cuisine in cuisines:
                cuisine_conditions.append("LOWER(cuisine) LIKE ?")
                params.append(f"%{cuisine.lower()}%")
            where_conditions.append(f"({' OR '.join(cuisine_conditions)})")
        
        # Build base query
        base_query = "SELECT recipe_id, recipe_name, cuisine, protein, calories, dietary_tags, allergens, ingredients FROM recipes"
        if where_conditions:
            base_query += f" WHERE {' AND '.join(where_conditions)}"
        
        base_query += " ORDER BY protein DESC, calories DESC LIMIT ?"
        params.append(limit * 3)  # Get more for flexible filtering
        
        rows = con.execute(base_query, params).fetchall()
        con.close()
        
        # Apply flexible filtering
        results = []
        for row in rows:
            recipe_id, recipe_name, cuisine, protein, calories, dietary_tags, allergens_list, ingredients = row
            
            # Flexible dietary filter
            if dietary and not _flexible_dietary_check(dietary_tags, dietary):
                continue
            
            # Flexible allergy filter
            if not _flexible_allergy_check(allergens_list, allergies):
                continue
            
            results.append({
                "recipe_id": recipe_id or 0,
                "name": recipe_name or "Unknown Recipe",
                "cuisine": cuisine or "Indian",
                "protein": float(protein) if protein else 12,
                "calories": float(calories) if calories else 300,
                "ingredients": ingredients or ""
            })
            
            if len(results) >= limit:
                break
        
        return results
        
    except Exception as e:
        print(f"❌ Error getting comprehensive dishes: {e}")
        return []

def recipes_search_flexible(
    dietary: List[str] = None,
    allergies: List[str] = None,
    cuisines: List[str] = None,
    meal_type: str = None,
    kcal_min: float = 200,
    kcal_max: float = 800,
    protein_min: float = 8,
    exclude_recipe_ids: Set[int] = None,
    search_keywords: List[str] = None,
    prioritize_protein: bool = False,
    top_k: int = 20,
) -> List[Dict[str, Any]]:
    """Flexible recipe search with broader matching"""
    
    if not os.path.exists(DATA_FILE):
        print(f"❌ {DATA_FILE} not found.")
        return []
    
    dietary = _normalize_dietary_preferences(dietary or [])
    allergies = allergies or []
    cuisines = cuisines or []
    exclude_recipe_ids = exclude_recipe_ids or set()
    search_keywords = [kw.lower().strip() for kw in (search_keywords or [])]
    
    try:
        con = duckdb.connect(":memory:")
        con.execute(f"CREATE VIEW recipes AS SELECT * FROM read_parquet('{DATA_FILE}')")
        
        # Build flexible query with broader constraints
        where_conditions = [
            "calories >= ?",
            "calories <= ?",
            "protein >= ?"
        ]
        params = [max(kcal_min * 0.7, 150), kcal_max * 1.5, max(protein_min * 0.5, 5)]
        
        # Flexible cuisine filter
        if cuisines:
            cuisine_conditions = []
            for cuisine in cuisines:
                cuisine_conditions.append("LOWER(cuisine) LIKE ?")
                params.append(f"%{cuisine.lower()}%")
            where_conditions.append(f"({' OR '.join(cuisine_conditions)})")
        
        # Exclude used recipes
        if exclude_recipe_ids:
            exclude_ids_str = ','.join(map(str, exclude_recipe_ids))
            where_conditions.append(f"recipe_id NOT IN ({exclude_ids_str})")
        
        # Flexible keyword search
        if search_keywords:
            keyword_conditions = []
            for keyword in search_keywords:
                if len(keyword) > 2:
                    keyword_conditions.append(
                        "(LOWER(recipe_name) LIKE ? OR LOWER(ingredients) LIKE ?)"
                    )
                    params.extend([f"%{keyword}%", f"%{keyword}%"])
            
            if keyword_conditions:
                where_conditions.append(f"({' OR '.join(keyword_conditions)})")
        
        # Build query with smart ordering
        if prioritize_protein:
            order_clause = "protein DESC, calories ASC"
        else:
            order_clause = "calories ASC, protein DESC"
        
        query = f"""
            SELECT recipe_id, recipe_name, cuisine, meal_type, recipe_type,
                   calories, protein, carbs, fats, fiber, sugar,
                   prep_time_min, cost_estimate, dietary_tags, allergens,
                   ingredients, instructions, recipe_link, image_link, 
                   nutrition_source, match_score
            FROM recipes
            WHERE {' AND '.join(where_conditions)}
            ORDER BY {order_clause}
            LIMIT ?
        """
        
        params.append(top_k * 4)  # Get many more for flexible filtering
        rows = con.execute(query, params).fetchall()
        con.close()
        
        # Process with flexible filtering
        results = []
        for row in rows:
            recipe = {
                "recipe_id": row[0] or 0,
                "recipe_name": row[1] or "Unknown Recipe",
                "cuisine": row[2] or "Indian",
                "meal_type": row[3] or "lunch",
                "recipe_type": row[4] or "vegetarian",
                "calories": float(row[5]) if row[5] else 300,
                "protein": float(row[6]) if row[6] else 12,
                "carbs": float(row[7]) if row[7] else 35,
                "fats": float(row[8]) if row[8] else 10,
                "fiber": float(row[9]) if row[9] else 4,
                "sugar": float(row[10]) if row[10] else 6,
                "prep_time_min": int(row[11]) if row[11] else 30,
                "cost_estimate": float(row[12]) if row[12] else 50,
                "dietary_tags": row[13] or "",
                "allergens": row[14] or "",
                "ingredients": row[15] or "",
                "instructions": row[16] or "",
                "recipe_link": row[17] or "",
                "image_link": row[18] or "",
                "nutrition_source": row[19] or "enhanced",
                "match_score": float(row[20]) if row[20] else 0
            }
            
            # Apply flexible filters
            if dietary and not _flexible_dietary_check(recipe["dietary_tags"], dietary):
                continue
            
            if not _flexible_allergy_check(recipe["allergens"], allergies):
                continue
            
            results.append(recipe)
            
            if len(results) >= top_k:
                break
        
        return results
        
    except Exception as e:
        print(f"❌ Error in flexible recipe search: {e}")
        return []

# Update all other functions to use flexible search
def recipes_search_enhanced(*args, **kwargs):
    return recipes_search_flexible(*args, **kwargs)

def get_recipes_by_keywords(keywords: List[str], cuisines: List[str], dietary: List[str], allergies: List[str], exclude_ids: Set[int] = None) -> List[Dict[str, Any]]:
    """Flexible keyword-based recipe search"""
    return recipes_search_flexible(
        dietary=dietary,
        allergies=allergies,
        cuisines=cuisines,
        search_keywords=keywords,
        exclude_recipe_ids=exclude_ids or set(),
        kcal_min=200,
        kcal_max=700,
        protein_min=8,
        top_k=15
    )

def get_high_protein_recipes(cuisines: List[str], dietary: List[str], allergies: List[str], limit: int = 30) -> List[Dict[str, Any]]:
    """Get high-protein recipes with flexible filtering"""
    return recipes_search_flexible(
        dietary=dietary,
        allergies=allergies,
        cuisines=cuisines,
        kcal_min=250,
        kcal_max=800,
        protein_min=15,
        prioritize_protein=True,
        top_k=limit
    )

def get_dataset_stats() -> Dict[str, Any]:
    """Get dataset statistics with flexible analysis"""
    try:
        con = duckdb.connect(":memory:")
        con.execute(f"CREATE VIEW recipes AS SELECT * FROM read_parquet('{DATA_FILE}')")
        
        stats = {}
        
        # Basic counts
        total = con.execute("SELECT COUNT(*) FROM recipes").fetchone()[0]
        stats['total_recipes'] = total
        
        # Flexible vegetarian count (includes recipes without explicit tags)
        veg_count = con.execute("""
            SELECT COUNT(*) FROM recipes 
            WHERE dietary_tags LIKE '%vegetarian%' 
               OR dietary_tags LIKE '%veg%' 
               OR dietary_tags NOT LIKE '%non-vegetarian%'
        """).fetchone()[0]
        stats['vegetarian_recipes'] = veg_count
        
        high_protein_count = con.execute("SELECT COUNT(*) FROM recipes WHERE protein >= 20").fetchone()[0]
        stats['high_protein_recipes'] = high_protein_count
        
        # Top cuisines
        cuisines = con.execute("""
            SELECT cuisine, COUNT(*) FROM recipes 
            GROUP BY cuisine 
            ORDER BY COUNT(*) DESC 
            LIMIT 10
        """).fetchall()
        stats['cuisines'] = dict(cuisines)
        
        # Nutrition statistics
        nutrition = con.execute("""
            SELECT AVG(calories), AVG(protein), AVG(prep_time_min),
                   MIN(calories), MAX(calories), MIN(protein), MAX(protein)
            FROM recipes
        """).fetchone()
        
        stats['nutrition_ranges'] = {
            'avg_calories': round(nutrition[0], 1) if nutrition[0] else 0,
            'avg_protein': round(nutrition[1], 1) if nutrition[1] else 0,
            'avg_prep_time': round(nutrition[2], 1) if nutrition[2] else 0,
            'calorie_range': f"{nutrition[3]:.0f}-{nutrition[4]:.0f}" if nutrition[3] and nutrition[4] else "200-800",
            'protein_range': f"{nutrition[5]:.1f}-{nutrition[6]:.1f}" if nutrition[5] and nutrition[6] else "8-50"
        }
        
        con.close()
        return stats
        
    except Exception as e:
        print(f"❌ Error getting dataset stats: {e}")
        return {}

# Legacy compatibility
def recipes_search(*args, **kwargs):
    return recipes_search_flexible(*args, **kwargs)

def recipes_search_diverse(*args, **kwargs):
    return recipes_search_flexible(*args, **kwargs)
