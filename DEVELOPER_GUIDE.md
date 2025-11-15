# 👨‍💻 Developer's Quick Reference

## Before Starting Work

### Environment Setup Checklist
- [ ] Python 3.9+ installed
  ```bash
  python --version
  ```

- [ ] Node.js 16+ installed
  ```bash
  node --version
  npm --version
  ```

- [ ] MongoDB running locally or connection string configured
  ```bash
  # Local: mongosh
  ```

- [ ] Backend dependencies installed
  ```bash
  cd backend
  pip install -r requirements.txt
  ```

- [ ] Dataset in place
  ```bash
  # Verify
  ls backend/dataset/tomato_dataset.json
  ```

## Common Development Tasks

### Start Development Servers

**Terminal 1 - Backend:**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

**Terminal 3 - Optional - View logs:**
```bash
# Can monitor API calls, database queries, etc.
```

### Add a New Language

1. **Create translation file:**
   ```bash
   cp frontend/src/i18n/en.json frontend/src/i18n/xx.json
   # Replace xx with language code (es for Spanish, fr for French, etc.)
   ```

2. **Edit translations:**
   - Open `frontend/src/i18n/xx.json`
   - Keep JSON structure, change values only
   - Make sure all keys are present

3. **Update UI:**
   - In `frontend/src/App.jsx`, language button array:
   ```jsx
   {['en', 'kn', 'hi', 'xx'].map((option) => (
     <button onClick={() => setLang(option)}>
       {option === 'en' ? 'English' : 
        option === 'kn' ? 'ಕನ್ನಡ' : 
        option === 'hi' ? 'हिन्दी' : 
        'NEW_LANGUAGE'}  // Add here
     </button>
   ))}
   ```

4. **Update backend config (optional):**
   - In `backend/app/schemas/prediction.py`, update pattern:
   ```python
   pattern="^(en|kn|hi|xx)$"  # Add new code
   ```

### Modify Translation Keys

1. **Find usage:**
   ```bash
   # Search for specific key in code
   grep -r "translate(lang, 'key_name')" frontend/src/
   ```

2. **Update translation files:**
   - Edit `frontend/src/i18n/en.json`
   - Edit `frontend/src/i18n/kn.json`
   - Edit `frontend/src/i18n/hi.json`
   - Keep exact same keys in all files

3. **Test:**
   - Toggle between languages
   - Verify new/changed text appears

### Add New UI Text

1. **Add to i18n files:**
   ```json
   {
     ...existing keys...,
     "new_button_text": "Click me"
   }
   ```

2. **Use in component:**
   ```jsx
   <button>{translate(lang, 'new_button_text')}</button>
   ```

3. **Update all language files:**
   - Copy new key to `en.json`, `kn.json`, `hi.json`

### Modify Backend API Response

1. **Update schema** (`backend/app/schemas/prediction.py`):
   ```python
   class PredictResponse(BaseModel):
       label: str
       confidence: float
       explanation: str
       new_field: str = ""  # Add new field
   ```

2. **Update endpoint** (`backend/app/routers/predict.py`):
   ```python
   return PredictResponse(
       label=label,
       confidence=confidence,
       explanation=explanation,
       new_field="value",  # Populate new field
   )
   ```

3. **Update frontend** (`frontend/src/App.jsx`):
   ```jsx
   {prediction && (
     <>
       <p>{prediction.label}</p>
       <p>{prediction.new_field}</p>  {/* Use new field */}
     </>
   )}
   ```

### Run Tests

**Manual Testing:**
```bash
# See TESTING_CHECKLIST.md for comprehensive tests
python backend/verify_setup.py
curl http://localhost:8000/api/predict/status
```

**API Testing:**
```bash
# Test prediction endpoint
curl -X POST http://localhost:8000/api/predict?lang=en \
  -F "file=@test_image.jpg" \
  -F "crop=Tomato"
```

### View Database

**Using mongosh:**
```bash
mongosh
> use cropgenius
> db.scans.find().pretty()
> db.scans.findOne()
```

**Using MongoDB Compass:**
- URI: `mongodb://localhost:27017`
- Database: `cropgenius`
- Collection: `scans`

### Debug Issues

**Backend Debug Mode:**
```python
# Add print statements in routers/predict.py
logger.info(f"Debug info: {variable}")

# Check logs in terminal running uvicorn
```

**Frontend Debug Mode:**
- Open browser DevTools (F12)
- Console tab: check for errors
- Network tab: inspect API calls
- Elements tab: check DOM structure

**Database Debug:**
```bash
# Check data was stored
mongosh
> db.scans.countDocuments()  # Count records
> db.scans.find({language: 'en'}).count()  # Filter by language
```

## Code Style Guidelines

### Python (Backend)

```python
# Imports: stdlib, third-party, local
import os
import json
from typing import Optional, List

from fastapi import APIRouter
from PIL import Image

from ..schemas.prediction import PredictResponse

# Function naming: snake_case
def compute_hash_from_image_path(path: str) -> Optional[str]:
    """Clear docstring explaining what it does."""
    pass

# Type hints: always include
def predict(file: UploadFile, lang: str = 'en') -> PredictResponse:
    pass

# Error handling: be specific
try:
    img = Image.open(path)
except FileNotFoundError:
    logger.error(f"Image not found: {path}")
    return None
except Exception as e:
    logger.exception(f"Unexpected error: {e}")
    raise
```

### JavaScript (Frontend)

```javascript
// Imports: grouped, alphabetical
import { useCallback, useContext, useState } from 'react';
import axios from 'axios';

import { LanguageContext } from './contexts/LanguageContext';
import { translate } from './i18n';

// Component naming: PascalCase
function MyComponent() {
  // State: declare together
  const { lang, setLang } = useContext(LanguageContext);
  const [prediction, setPrediction] = useState(null);
  
  // Handlers: use useCallback for performance
  const handlePredict = useCallback(async () => {
    try {
      // ...
    } catch (error) {
      console.error('Error:', error);
      // Show user feedback
    }
  }, [lang, prediction]);
  
  return <div>...</div>;
}

export default MyComponent;
```

## Useful Commands

### Backend

```bash
# Install new package
pip install package_name
pip freeze > requirements.txt

# Run tests
pytest tests/

# Check code quality
flake8 app/
pylint app/

# Database migration (if using Alembic)
alembic upgrade head
```

### Frontend

```bash
# Install new package
npm install package_name

# Check code quality
npm run lint

# Build for production
npm run build

# Preview production build
npm run preview
```

### Both

```bash
# Git workflow
git status
git add .
git commit -m "Feature: description"
git push origin main

# Check git history
git log --oneline
git diff
git blame filename
```

## File Locations Reference

| File/Folder | Purpose | Edit? |
|------------|---------|-------|
| `frontend/src/App.jsx` | Main UI component | ✅ Yes |
| `frontend/src/i18n/` | Translations | ✅ Yes |
| `backend/app/routers/predict.py` | API endpoint | ✅ Yes |
| `backend/app/ml/dataset_loader.py` | Dataset loading | ✅ Yes |
| `backend/dataset/` | Dataset files | ✅ Yes |
| `backend/app/main.py` | App initialization | ⚠️ Careful |
| `backend/requirements.txt` | Dependencies | ✅ Yes |
| `frontend/package.json` | Dependencies | ✅ Yes |

## Performance Profiling

**Frontend:**
```javascript
// In browser console
performance.mark('start')
// ... run operation ...
performance.mark('end')
performance.measure('operation', 'start', 'end')
console.log(performance.getEntriesByName('operation'))
```

**Backend:**
```python
import time

@router.post("/predict")
async def predict_disease(...):
    start = time.time()
    # ... operation ...
    elapsed = time.time() - start
    logger.info(f"Prediction took {elapsed:.3f}s")
```

## Debugging Checklist

When something doesn't work:

- [ ] **Check error messages**
  - Browser console (F12)
  - Backend terminal logs
  - MongoDB logs

- [ ] **Verify basics**
  - Backend running? (`curl localhost:8000/api/predict/status`)
  - Frontend running? (Browser loads page)
  - Database running? (MongoDB connection works)
  - Dataset present? (`verify_setup.py`)

- [ ] **Check network**
  - Network tab (F12) → see request/response
  - CORS errors? Check browser console
  - Wrong URL? Check API_BASE_URL

- [ ] **Check code**
  - Syntax errors? Run linters
  - Missing imports? Check import statements
  - Type errors? Check function signatures
  - Variable names? Exact match?

- [ ] **Check data**
  - Database has data? (`mongosh`)
  - Images exist? Check file paths
  - JSON valid? Use online JSON validator

## Monitoring & Logging

**Backend Logging:**
```python
import logging
logger = logging.getLogger(__name__)

logger.debug("Detailed info for debugging")
logger.info("Important operation completed")
logger.warning("Something unexpected but handled")
logger.error("Operation failed but app continues")
logger.exception("Exception with traceback")
```

**Frontend Logging:**
```javascript
console.log("Normal message");
console.info("Info message");
console.warn("Warning - pay attention");
console.error("Error occurred");
console.trace("Full stack trace");
```

## Production Checklist

Before deploying to production:

- [ ] **Security**
  - [ ] Remove debug statements
  - [ ] HTTPS enabled
  - [ ] Database password set
  - [ ] API keys not in code
  - [ ] CORS properly configured
  - [ ] Input validation in place

- [ ] **Performance**
  - [ ] Load testing done
  - [ ] Database indexes added
  - [ ] Caching implemented
  - [ ] Multiple workers configured (uvicorn --workers 4)

- [ ] **Monitoring**
  - [ ] Logging configured
  - [ ] Error tracking (Sentry, etc.)
  - [ ] Performance monitoring
  - [ ] Database backups scheduled

- [ ] **Testing**
  - [ ] All critical paths tested
  - [ ] Error scenarios tested
  - [ ] Load testing passed
  - [ ] Rollback plan ready

## Support Resources

- **FastAPI Docs**: https://fastapi.tiangolo.com
- **React Docs**: https://react.dev
- **MongoDB Docs**: https://docs.mongodb.com
- **Pydantic Docs**: https://docs.pydantic.dev
- **Tailwind Docs**: https://tailwindcss.com/docs

---

**Happy Coding! 🚀**

For more detailed information, see:
- `IMPLEMENTATION_COMPLETE.md` - Full technical docs
- `QUICK_START.md` - Getting started guide
- `TESTING_CHECKLIST.md` - Test procedures
- `ARCHITECTURE.md` - System architecture
