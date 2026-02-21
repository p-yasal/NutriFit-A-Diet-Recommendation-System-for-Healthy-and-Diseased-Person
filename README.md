# NutriFit - ML-Powered Diet Recommendation System

A full-stack application that provides personalized meal recommendations based on user health metrics, activity levels, and medical conditions using machine learning.

## Features

- **Personalized Recommendations**: Get meal suggestions tailored to your BMI, TDEE, and health conditions
- **Disease-Aware Scoring**: Support for 120+ medical conditions with nutrient influence profiles
- **Privacy by Design**: Health data is computed per-request and never stored
- **Meal Planning**: Browse breakfast, lunch, and dinner recommendations
- **Cart System**: Save recipes for meal planning with nutrition totals
- **Calorie Allocation**: 25% breakfast, 50% lunch, 25% dinner distribution
- **Dark Theme UI**: Modern, accessible interface

## Tech Stack

### Backend
- Django 4.2 + Django REST Framework
- XGBoost (ML inference engine)
- SQLite (auth/cart only)
- JWT Authentication
- Google OAuth support

### Frontend
- React 18 + Vite
- Tailwind CSS
- Recharts (nutrition visualizations)
- Lucide Icons

### ML Pipeline
- XGBoost for recipe ranking
- Disease-aware suitability scoring
- BMI/BMR/TDEE feature engineering
- Training notebook for Google Colab

## Quick Start

### Using Docker (Recommended)

```bash
# Clone and navigate to project
cd nutrifit

# Start services
docker-compose up --build

# Access the app
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
```

### Manual Setup

#### Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Load disease data
python manage.py load_diseases

# Start server
python manage.py runserver
```

#### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (proxies to backend)
npm run dev
```

## ML Training Pipeline

The `ml_pipeline/` directory contains a Jupyter notebook for training the XGBoost model in Google Colab:

1. Upload `NutriFit_XGBoost_Training.ipynb` to Google Colab
2. Run all cells to:
   - Generate disease.csv with 120 diseases
   - Simulate user profiles
   - Compute suitability scores
   - Train XGBoost model
   - Export model artifact
3. Download the trained model for production use

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register new user
- `POST /api/auth/login/` - Login with email/password
- `POST /api/auth/google/` - Google OAuth login
- `POST /api/auth/refresh/` - Refresh JWT token
- `GET /api/auth/me/` - Get current user

### Recommendations
- `GET /api/diseases/` - List all supported diseases
- `POST /api/recommendations/` - Get personalized recommendations
- `GET /api/recipes/<id>/` - Get recipe details

### Cart
- `GET /api/cart/` - Get user's cart
- `POST /api/cart/items/` - Add item to cart
- `DELETE /api/cart/items/<id>/` - Remove item
- `DELETE /api/cart/clear/` - Clear cart

### Health
- `GET /api/health/` - Health check endpoint

## Recommendation Request Example

```json
POST /api/recommendations/
{
  "age": 30,
  "sex": "male",
  "height_cm": 175,
  "weight_kg": 70,
  "activity_level": "moderately_active",
  "disease_ids": [1, 13]
}
```

## Suitability Scoring Algorithm

The ML engine computes recipe suitability scores using:

1. **Calorie Score (35%)**: Peaks at TDEE-appropriate portions
   - Breakfast: 25% of TDEE
   - Lunch: 50% of TDEE
   - Dinner: 25% of TDEE
2. **Macro Balance Score (35%)**: Evaluates protein/fat/carb ratios
3. **Disease Modifier (30%)**: Applies nutrient influence profiles
4. **BMI Modifier**: Adjusts for underweight/obese conditions

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SECRET_KEY` | Django secret key | (required in production) |
| `DEBUG` | Debug mode | `0` |
| `ALLOWED_HOSTS` | Allowed hosts | `localhost,127.0.0.1` |
| `VITE_API_URL` | Backend API URL | `http://localhost:8000` |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID | (optional) |

## Project Structure

```
nutrifit/
├── backend/
│   ├── api/                 # DRF app (views, models, serializers)
│   ├── ml_engine/           # XGBoost inference engine
│   ├── nutrifit/            # Django project settings
│   ├── data/                # Disease CSV, SQLite DB
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── api/             # API client modules
│   │   ├── components/      # React components
│   │   ├── context/         # React context providers
│   │   ├── pages/           # Page components
│   │   └── styles/          # Tailwind CSS
│   └── Dockerfile
├── ml_pipeline/
│   └── NutriFit_XGBoost_Training.ipynb  # Colab training notebook
└── docker-compose.yml
```

## Disease Categories

The system supports 120 diseases across 14 categories:
- Metabolic (Diabetes, Obesity, PCOS, Thyroid disorders)
- Cardiovascular (Hypertension, Heart Disease, Stroke)
- Digestive (IBS, Celiac, Crohn's, GERD)
- Renal (CKD, Kidney Stones)
- Hepatic (Fatty Liver, Cirrhosis)
- Respiratory (Asthma, COPD)
- Neurological (Epilepsy, Parkinson's, Migraine)
- Autoimmune (Lupus, Rheumatoid Arthritis)
- Allergies (Lactose, Gluten, Nuts, Shellfish)
- Mental Health (Depression, Anxiety, ADHD)
- Cancer (Breast, Colon, Lung, etc.)
- Musculoskeletal (Osteoarthritis, Tendinitis)
- Dermatological (Eczema, Psoriasis, Acne)
- Nutritional (Anemia, Vitamin deficiencies)

## Evaluation Metrics

The model is evaluated using ranking-aware metrics:
- **Precision@K**: Relevant items in top-K
- **Recall@K**: Coverage of relevant items
- **NDCG@K**: Normalized Discounted Cumulative Gain
- **Cosine Similarity**: Ranking correlation

## License

MIT
