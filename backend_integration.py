
# ================================================
# BACKEND INTEGRATION CODE
# Add this to your Django backend's ml_engine/inference.py
# ================================================

import json
import numpy as np
import xgboost as xgb
from pathlib import Path

class NutriFitMLModel:
    """
    XGBoost-based meal recommendation model.
    """

    def __init__(self, model_path, features_path):
        """
        Load trained XGBoost model.

        Args:
            model_path: Path to nutrifit_xgboost_model.json
            features_path: Path to feature_names.json
        """
        self.model = xgb.XGBRegressor()
        self.model.load_model(model_path)

        with open(features_path, 'r') as f:
            self.feature_names = json.load(f)

        self.activity_multipliers = {
            'sedentary': 1.2,
            'lightly_active': 1.375,
            'moderately_active': 1.55,
            'very_active': 1.725,
            'extremely_active': 1.9
        }

        self.meal_allocation = {
            'breakfast': 0.25,
            'lunch': 0.50,
            'dinner': 0.25
        }

    def compute_health_metrics(self, weight_kg, height_cm, age, sex, activity_level):
        """Compute BMI, BMR, TDEE."""
        height_m = height_cm / 100
        bmi = weight_kg / (height_m ** 2)

        if bmi < 18.5:
            bmi_category = 'underweight'
        elif bmi < 25:
            bmi_category = 'normal'
        elif bmi < 30:
            bmi_category = 'overweight'
        else:
            bmi_category = 'obese'

        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age
        bmr += 5 if sex == 'male' else -161

        tdee = bmr * self.activity_multipliers.get(activity_level, 1.2)

        return bmi, bmi_category, bmr, tdee

    def predict_suitability(self, user_profile, recipe, disease_influences, meal_type='lunch'):
        """
        Predict suitability score for a user-recipe pair.

        Args:
            user_profile: dict with age, sex, height_cm, weight_kg, activity_level, n_diseases
            recipe: dict with calories, fat, saturated_fat, carbohydrates, fiber, sugar, protein, sodium
            disease_influences: dict with aggregated disease nutrient influences
            meal_type: 'breakfast', 'lunch', or 'dinner'

        Returns:
            float: Suitability score between 0 and 1
        """
        bmi, bmi_category, bmr, tdee = self.compute_health_metrics(
            user_profile['weight_kg'],
            user_profile['height_cm'],
            user_profile['age'],
            user_profile['sex'],
            user_profile['activity_level']
        )

        total_macros = recipe['protein'] + recipe['carbohydrates'] + recipe['fat']

        feature = {
            'age': user_profile['age'],
            'sex_male': 1 if user_profile['sex'] == 'male' else 0,
            'height_cm': user_profile['height_cm'],
            'weight_kg': user_profile['weight_kg'],
            'bmi': bmi,
            'bmr': bmr,
            'tdee': tdee,
            'n_diseases': user_profile.get('n_diseases', 0),

            'activity_sedentary': 1 if user_profile['activity_level'] == 'sedentary' else 0,
            'activity_light': 1 if user_profile['activity_level'] == 'lightly_active' else 0,
            'activity_moderate': 1 if user_profile['activity_level'] == 'moderately_active' else 0,
            'activity_very': 1 if user_profile['activity_level'] == 'very_active' else 0,
            'activity_extreme': 1 if user_profile['activity_level'] == 'extremely_active' else 0,

            'bmi_underweight': 1 if bmi_category == 'underweight' else 0,
            'bmi_normal': 1 if bmi_category == 'normal' else 0,
            'bmi_overweight': 1 if bmi_category == 'overweight' else 0,
            'bmi_obese': 1 if bmi_category == 'obese' else 0,

            'recipe_calories': recipe['calories'],
            'recipe_fat': recipe['fat'],
            'recipe_saturated_fat': recipe['saturated_fat'],
            'recipe_carbohydrates': recipe['carbohydrates'],
            'recipe_fiber': recipe['fiber'],
            'recipe_sugar': recipe['sugar'],
            'recipe_protein': recipe['protein'],
            'recipe_sodium': recipe['sodium'],

            'meal_breakfast': 1 if meal_type == 'breakfast' else 0,
            'meal_lunch': 1 if meal_type == 'lunch' else 0,
            'meal_dinner': 1 if meal_type == 'dinner' else 0,

            'disease_cal_influence': disease_influences.get('calories_influence', 0),
            'disease_fat_influence': disease_influences.get('fat_influence', 0),
            'disease_satfat_influence': disease_influences.get('sat_fat_influence', 0),
            'disease_sodium_influence': disease_influences.get('sodium_influence', 0),
            'disease_carbs_influence': disease_influences.get('carbs_influence', 0),
            'disease_fiber_influence': disease_influences.get('fiber_influence', 0),
            'disease_sugar_influence': disease_influences.get('sugar_influence', 0),
            'disease_protein_influence': disease_influences.get('protein_influence', 0),

            'calories_per_tdee': recipe['calories'] / max(tdee, 1),
            'protein_per_kg': recipe['protein'] / max(user_profile['weight_kg'], 1),
            'calorie_deficit': tdee * self.meal_allocation.get(meal_type, 0.33) - recipe['calories'],

            'protein_ratio': recipe['protein'] / max(total_macros, 1),
            'carb_ratio': recipe['carbohydrates'] / max(total_macros, 1),
            'fat_ratio': recipe['fat'] / max(total_macros, 1),
        }

        # Create feature array
        feature_array = np.array([[feature[col] for col in self.feature_names]])

        # Predict
        prediction = self.model.predict(feature_array)[0]
        return max(0.0, min(1.0, float(prediction)))


# Usage Example:
# model = NutriFitMLModel('path/to/nutrifit_xgboost_model.json', 'path/to/feature_names.json')
# score = model.predict_suitability(user_profile, recipe, disease_influences, 'lunch')
