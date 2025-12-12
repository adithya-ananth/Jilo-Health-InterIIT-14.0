# Quick Start Guide

Get up and running with the multimodal health screening pipeline in 5 minutes.

## 🚀 Installation

```bash
# 1. Install dependencies
pip install torch torchvision timm numpy opencv-python pillow scikit-learn scipy matplotlib grad-cam fastapi uvicorn python-multipart pydantic

# 2. Verify installation
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
```

## 🎯 Running the Demo

```bash
# Run complete demo with visualizations
python demo.py

# Output will be saved to demo_output/

## 📝 Basic Usage

### Option 1: Direct Python API

```python
from inference.pipeline import create_pipeline
import cv2

# Initialize pipeline
pipeline = create_pipeline(device='cpu')

# Load your images
face = cv2.imread('path/to/face.jpg')
face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)

pallor = cv2.imread('path/to/palm.jpg')
pallor = cv2.cvtColor(pallor, cv2.COLOR_BGR2RGB)

eye = cv2.imread('path/to/eye.jpg')
eye = cv2.cvtColor(eye, cv2.COLOR_BGR2RGB)

# Run inference
results = pipeline.predict(face, pallor, eye)

# Get formatted output
output = pipeline.format_output_json(results)

# Print results
print(f"Risk Scores: {output['scores']}")
print(f"Confidence: {output['confidence']}")
print(f"High Risk: {output['high_risk_conditions']}")
```

### Option 2: REST API

```bash
# 1. Start the server
python api_server.py

# 2. In another terminal, test the API
curl -X POST "http://localhost:8002/predict" \
  -F "face=@face.jpg" \
  -F "pallor=@palm.jpg" \
  -F "eye=@eye.jpg"
```

Or with Python:

```python
import requests

files = {
    'face': open('face.jpg', 'rb'),
    'pallor': open('palm.jpg', 'rb'),
    'eye': open('eye.jpg', 'rb')
}

response = requests.post('http://localhost:8002/predict', files=files)
results = response.json()

print(results['summary'])
```

## 🔍 Understanding the Output

### Risk Scores
Values from 0 to 1 indicating probability of condition:
- `0.0 - 0.3`: Low risk
- `0.3 - 0.7`: Medium risk  
- `0.7 - 1.0`: High risk

### Confidence Scores
Indicates model's confidence in prediction:
- `0.0 - 0.5`: Low confidence (uncertain)
- `0.5 - 0.8`: Medium confidence
- `0.8 - 1.0`: High confidence (certain)

### Attention Weights
Shows which modality was most important:
```python
{
    'face': 0.35,   # 35% attention
    'pallor': 0.45, # 45% attention (most important)
    'eye': 0.20     # 20% attention
}
```

## 📊 Example Output

```json
{
  "status": "success",
  "summary": {
    "total_conditions_screened": 6,
    "high_risk_conditions": 1,
    "overall_confidence": 0.823
  },
  "scores": {
    "anemia": 0.782,
    "jaundice": 0.123,
    "copd": 0.234,
    "heart_failure": 0.156,
    "stroke": 0.089,
    "hydration": 0.312
  },
  "high_risk_conditions": [
    {
      "condition": "anemia",
      "risk_score": 0.782,
      "confidence": 0.891,
      "recommendation": "Consider complete blood count (CBC) test..."
    }
  ],
  "regression_predictions": {
    "hemoglobin": 11.2,
    "bilirubin": 0.8
  }
}
```

## 🎨 Generating Visualizations

```python
from inference.pipeline import create_pipeline
import matplotlib.pyplot as plt

pipeline = create_pipeline()
results = pipeline.predict(face, pallor, eye)

# Generate Grad-CAM heatmaps
heatmaps = pipeline.generate_heatmap_overlays(
    results,
    output_dir='my_heatmaps'
)

# Visualize attention weights
attention = results['attention']
plt.bar(attention.keys(), attention.values())
plt.title('Modality Importance')
plt.show()
```

## 🔧 Common Issues & Solutions

### Issue: Module not found errors
```bash
# Make sure you're in the correct directory
cd ml_pipeline

# Or add to Python path
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

### Issue: Out of memory
```python
# Use CPU instead of GPU
pipeline = create_pipeline(device='cpu')

# Or reduce batch size for batch processing
```

### Issue: Slow inference
```python
# Use GPU if available
pipeline = create_pipeline(device='cuda')

# Disable explanations for faster inference
results = pipeline.predict(face, pallor, eye, return_explanations=False)
```

## 📚 Next Steps

1. **Read the full README**: `README.md` for detailed documentation
2. **Check the architecture**: `Proposed Multimodal AI Architecture.pdf`
3. **Explore datasets**: `jilo_health_datasets.md`
4. **Customize config**: Edit `config/model_config.py`
5. **Train your model**: Prepare datasets and fine-tune

## 🆘 Getting Help

- Run demo: `python demo.py`
- Check API docs: http://localhost:8002/docs (after starting server)
- Test individual modules: `python models/multimodal_model.py`

## ⚡ Performance Tips

1. **Use GPU** for faster inference:
   ```python
   pipeline = create_pipeline(device='cuda')
   ```

2. **Batch processing** for multiple patients:
   ```python
   # Use /predict/batch endpoint
   ```

3. **Skip heatmaps** if not needed:
   ```python
   results = pipeline.predict(..., return_explanations=False)
   ```

4. **Cache pipeline** instance (don't recreate):
   ```python
   # Good: Create once
   pipeline = create_pipeline()
   for image in images:
       results = pipeline.predict(...)
   
   # Bad: Create multiple times
   for image in images:
       pipeline = create_pipeline()  # Slow!
       results = pipeline.predict(...)
   ```

## ✅ Checklist

- [ ] Dependencies installed
- [ ] Demo runs successfully
- [ ] Can load custom images
- [ ] API server starts
- [ ] Visualizations generated
- [ ] Understand output format
- [ ] Ready to integrate!