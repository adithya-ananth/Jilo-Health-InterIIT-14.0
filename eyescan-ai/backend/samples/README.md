# Sample Images for Validation

## Purpose

This folder is for storing anonymized sample images used to validate the screening pipeline.

## Adding Sample Images

1. **Anonymization Required**: All images must be fully anonymized before adding
2. **File Format**: JPEG or PNG recommended
3. **Naming Convention**:
   - Face images: `face_example.jpg`, `face_pallid_01.jpg`, etc.
   - Eye images: `eye_example.jpg`, `eye_jaundice_01.jpg`, etc.

## Expected Images

For validation testing, include:

| File | Description |
|------|-------------|
| `face_example.jpg` | Normal face image (frontal, good lighting) |
| `eye_example.jpg` | Normal eye close-up (lower eyelid visible) |
| `face_asymmetric_01.jpg` | Face with visible asymmetry |
| `eye_pallid_01.jpg` | Eye showing conjunctival pallor |
| `eye_icteric_01.jpg` | Eye showing scleral icterus |

## Running Validation

```bash
# Smoke test with sample images
curl -X POST "http://localhost:8002/infer" \
  -F "face_image=@samples/face_example.jpg" \
  -F "eye_image=@samples/eye_example.jpg" | jq .
```

## Privacy Notice

⚠️ **Do NOT commit real patient images to this repository.**

All images in this folder are:
- Anonymized synthetic images, OR
- Consented research images with proper IRB approval, OR
- Stock photos for demonstration only

This folder is included in `.gitignore` except for this README.
