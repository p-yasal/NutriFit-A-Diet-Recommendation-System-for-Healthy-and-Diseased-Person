# NutriFit Bug Fixes

This folder contains fixes for the following errors:

## Errors Fixed

1. **404 on `/api/auth/me/`** - AuthContext now handles this gracefully
2. **401 on `/api/auth/login/`** - Better error handling and messaging
3. **TypeError: Cannot read properties of undefined (reading 'toFixed')** - RecipeCard now has proper null checks

---

## How to Apply Fixes

### Step 1: Copy Fixed Files to Frontend

Copy these files to your frontend `src` folder:

```bash
# From your project root
cd D:\FYP1\nutrifit\frontend

# Copy API files
copy "path\to\nutrifit-fixes\client.js" "src\api\client.js"
copy "path\to\nutrifit-fixes\auth.js" "src\api\auth.js"
copy "path\to\nutrifit-fixes\recommendations.js" "src\api\recommendations.js"

# Copy Context file
copy "path\to\nutrifit-fixes\AuthContext.jsx" "src\context\AuthContext.jsx"

# Copy Component file
copy "path\to\nutrifit-fixes\RecipeCard.jsx" "src\components\recommendations\RecipeCard.jsx"
```

### Step 2: Verify Your `.env` File

Make sure your frontend `.env` file has the correct API URL:

```env
VITE_API_URL=http://127.0.0.1:8000/api
```

### Step 3: Verify Backend URLs

Make sure your backend `api/urls.py` includes the `/auth/me/` endpoint:

```python
# In D:\FYP1\nutrifit\backend\api\urls.py
urlpatterns = [
    # Auth endpoints
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/google/', GoogleAuthView.as_view(), name='google-auth'),
    path('auth/refresh/', RefreshTokenView.as_view(), name='token-refresh'),
    path('auth/me/', MeView.as_view(), name='me'),  # <-- This MUST exist
    
    # ... other routes
]
```

### Step 4: Verify Backend Views

Make sure your backend `api/views.py` has the `MeView` class:

```python
class MeView(APIView):
    """Get current user information."""
    
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        return Response(UserSerializer(request.user).data)
```

### Step 5: Restart Both Servers

```bash
# Terminal 1 - Backend
cd D:\FYP1\nutrifit\backend
.venv\Scripts\activate
python manage.py runserver

# Terminal 2 - Frontend
cd D:\FYP1\nutrifit\frontend
npm run dev
```

---

## Understanding the Fixes

### RecipeCard Fix

The original code tried to access `recipe.nutrition.calories.toFixed()` but:
- `nutrition` might be undefined
- Or nutrition values might be at the recipe root level (flat structure)

The fix:
```javascript
const getNutritionValue = (key, defaultValue = 0) => {
  if (!recipe) return defaultValue;
  
  // Check nested nutrition object
  if (recipe.nutrition && typeof recipe.nutrition === 'object') {
    return recipe.nutrition[key] ?? defaultValue;
  }
  
  // Check flat structure
  return recipe[key] ?? defaultValue;
};
```

### AuthContext Fix

The original code crashed when `/api/auth/me/` returned 404. The fix:
```javascript
try {
  const user = await authApi.getCurrentUser();
  dispatch({ type: 'AUTH_SUCCESS', payload: user });
} catch (error) {
  // Instead of crashing, just mark as not authenticated
  dispatch({ type: 'AUTH_FAILURE', payload: null });
}
```

### API Client Fix

Added proper error handling and token refresh logic:
```javascript
if (response.status === 401 && token) {
  try {
    const newToken = await this.refreshAccessToken();
    // Retry request with new token
  } catch (refreshError) {
    this.clearTokens();
    // Redirect to login
  }
}
```

---

## Testing the Fixes

### Test 1: Login Flow

1. Go to http://localhost:5173
2. Try to login with valid credentials
3. Should succeed and redirect to home

### Test 2: Recommendations

1. Login successfully
2. Fill out health form
3. Submit and view recommendations
4. Recipe cards should display without errors

### Test 3: Direct Page Access

1. While logged in, refresh the recommendations page
2. Should not crash with 404 error
3. Should either show data or redirect to login

---

## Common Issues After Fix

### Issue: Still getting 401 on login

**Cause:** Wrong credentials or user doesn't exist

**Solution:** 
1. Create a new user via registration
2. Or check backend logs for specific error

### Issue: Empty recommendations

**Cause:** Backend ML engine not returning data

**Solution:**
1. Check backend terminal for errors
2. Verify XGBoost model is loaded
3. Check recipes.json exists in data folder

### Issue: CORS error

**Solution:** Add to backend `settings.py`:
```python
CORS_ALLOW_ALL_ORIGINS = True  # For development only
```

---

## File Structure After Fix

```
frontend/src/
├── api/
│   ├── client.js      ← REPLACED
│   ├── auth.js        ← REPLACED
│   ├── cart.js        (unchanged)
│   └── recommendations.js  ← REPLACED
├── components/
│   └── recommendations/
│       └── RecipeCard.jsx  ← REPLACED
├── context/
│   ├── AuthContext.jsx    ← REPLACED
│   ├── CartContext.jsx    (unchanged)
│   └── ToastContext.jsx   (unchanged)
└── ...
```
