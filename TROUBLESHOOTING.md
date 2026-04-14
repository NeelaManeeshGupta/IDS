# 🔧 Troubleshooting Guide

## Common Issues & Solutions

### Issue 1: AttributeError - 'update_count' not found

**Problem:**
```
AttributeError: 'AdaptiveIDS' object has no attribute 'update_count'
```

**Cause:** Streamlit cached an old version of the model before the update_count attribute was added.

**Solution:**

```bash
# Clear Streamlit cache
streamlit cache clear

# Delete old model file
del ids_model.pkl

# Run fresh
streamlit run app.py
```

---


### Issue 3: Module Not Found Errors

**Problem:**
```
ModuleNotFoundError: No module named 'streamlit'
```

**Solution:**

```bash
# Reinstall dependencies
pip install -r requirements.txt
```

---

### Issue 4: Port Already in Use

**Problem:**
```
Address already in use: ('0.0.0.0', 5000)
```

**Solution:**

```bash
# Find what's using the port
lsof -i :5000

# Kill the process
kill -9 <PID>

# Or use a different port
python api_server.py --port 5001
```

---

### Issue 5: Streamlit Hangs or Won't Connect

**Problem:** App loads but nothing appears, or "Connection error"

**Solution:**

```bash
# Clear all caches
streamlit cache clear
del .streamlit/cache  # If exists

# Start fresh with verbose logging
streamlit run app.py --logger.level=debug
```

---

### Issue 6: Model Prediction Errors

**Problem:**
```
ValueError: missing required features
```

**Cause:** Feature mismatch between training and prediction.

**Solution:**

```bash
# Delete model and retrain
del ids_model.pkl

# Restart the app to retrain fresh
python api_server.py
```

---

## Complete Fresh Start Checklist

If you have multiple issues, do a complete reset:

```bash
# 1. Stop any running processes
# Ctrl+C in all terminals

# 2. Clear everything
streamlit cache clear
del ids_model.pkl
del .venv  # If you want to reset Python environment

# 3. Create fresh environment
python -m venv .venv
.venv\Scripts\activate  # Windows
# source .venv/bin/activate  # Mac/Linux

# 4. Reinstall dependencies
pip install -r requirements.txt

# 5. Start fresh
streamlit run app.py
```

---

## Testing the System

### Test Dashboard Only
```bash
streamlit run app.py
```
Open: http://localhost:8501

### Test API Only
```bash
python api_server.py
```
Test with:
```bash
curl http://localhost:5000/health
```

### Test Both
```bash
# Terminal 1
python api_server.py

# Terminal 2
streamlit run app.py
```

### Test Demo Script
```bash
python demo.py
```

---

## Debugging Tips

### View detailed logs
```bash
# Streamlit
streamlit run app.py --logger.level=debug

# API (Flask)
export FLASK_ENV=development  # Or: $env:FLASK_ENV="development" on Windows
python api_server.py
```

### Check Python version
```bash
python --version
# Should be 3.9+
```

### Check installed packages
```bash
pip list | grep -E "streamlit|scikit-learn|flask"
```

### Test model directly
```python
from model import AdaptiveIDS
from data_generator import build_synthetic_dataset

dataset = build_synthetic_dataset(100)
ids = AdaptiveIDS()
ids.fit(dataset)
print(f"✅ Model initialized. Update count: {ids.update_count}")
```

---

## Performance Issues

### Dashboard is slow
- Reduce sample size in Overview tab
- Clear browser cache
- Use a faster machine

### API is slow
- Reduce batch size (max 50 events at once)
- Check CPU usage: `top` or Task Manager
- Reduce number of workers in Gunicorn

---

## Getting Help

1. **Check documentation**: [QUICKSTART.md](QUICKSTART.md)
2. **API Reference**: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
3. **Run demo**: `python demo.py`

---

## Quick Commands Reference

```bash
# Clear cache
streamlit cache clear

# Test syntax
python -m py_compile *.py

# Install dependencies
pip install -r requirements.txt

# Run dashboard
streamlit run app.py

# Run API
python api_server.py

# Run demo
python demo.py

# Test API health
curl http://localhost:5000/health

# View running processes
ps aux | grep python

# Kill process by port
lsof -i :5000
kill -9 <PID>
```

---

**If you still have issues, try the complete fresh start checklist above first! 🚀**
