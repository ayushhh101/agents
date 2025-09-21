# Recipe Dataset

This folder contains the sample Indian recipes dataset used by the Meal Optimizer Agent.

## Files:
- `sample_recipes.csv` - CSV format for easy viewing
- `sample_recipes.parquet` - Parquet format for fast DuckDB queries

## Schema:
- `recipe_id`: Unique identifier
- `name`: Recipe name
- `cuisine`: Cuisine type (North Indian, South Indian, etc.)
- `calories`: Calories per serving
- `protein`: Protein in grams
- `carbs`: Carbohydrates in grams  
- `fats`: Fats in grams
- `allergens`: Comma-separated allergens (dairy, gluten, etc.)
- `dietary_tags`: Comma-separated tags (vegetarian, vegan, etc.)
- `ingredients`: Main ingredients
- `prep_time`: Preparation time in minutes
- `cost_estimate`: Estimated cost in INR
