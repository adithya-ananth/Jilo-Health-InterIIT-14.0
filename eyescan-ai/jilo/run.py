"""
Complete inference pipeline with Grad-CAM explainability.
Runs predictions, generates heatmaps, and saves results to JSON.
"""

import cv2
import json
import os
from pathlib import Path
from inference.pipeline import create_pipeline
import requests
import typing

def main():
    print("="*70)
    print(" "*15 + "HEALTH SCREENING WITH GRAD-CAM EXPLAINABILITY")
    print("="*70)
    
    # Create output directory for heatmaps
    heatmap_output_dir = './sample/heatmaps'
    Path(heatmap_output_dir).mkdir(parents=True, exist_ok=True)
    
    # Initialize pipeline
    print("\n1. Initializing inference pipeline...")
    pipeline = create_pipeline(device='cpu')
    print("   ✓ Pipeline initialized")
    
    # Load your images
    print("\n2. Loading input images...")
    face = cv2.imread('./sample/face.png')
    if face is None:
        print("   ✗ Error: face.png not found in ./sample/")
        return
    face = cv2.cvtColor(face, cv2.COLOR_BGR2RGB)
    
    pallor = cv2.imread('./sample/palm.png')
    if pallor is None:
        print("   ✗ Error: palm.png not found in ./sample/")
        return
    pallor = cv2.cvtColor(pallor, cv2.COLOR_BGR2RGB)
    
    eye = cv2.imread('./sample/eye.png')
    if eye is None:
        print("   ✗ Error: eye.png not found in ./sample/")
        return
    eye = cv2.cvtColor(eye, cv2.COLOR_BGR2RGB)
    print("   ✓ Images loaded successfully")
    
    # Run inference with explanations
    print("\n3. Running inference with Grad-CAM...")
    results = pipeline.predict(face, pallor, eye, return_explanations=True)
    print("   ✓ Inference completed")
    
    # Generate heatmap overlays and save
    print("\n4. Generating Grad-CAM heatmap overlays...")
    heatmap_paths = pipeline.generate_heatmap_overlays(
        results, 
        output_dir=heatmap_output_dir
    )
    
    if heatmap_paths:
        print(f"   ✓ Heatmaps saved to {heatmap_output_dir}/")
        for condition, modalities in heatmap_paths.items():
            print(f"      • {condition}: {len(modalities)} modalities")
            for modality, path in modalities.items():
                print(f"         - {modality}: {path}")
    else:
        print("   ⚠ No heatmaps generated (no high-risk conditions detected)")
    
    # Format output
    print("\n5. Formatting results...")
    output = pipeline.format_output_json(results)
    
    # Add heatmap file paths to output
    output['heatmap_files'] = {
        condition: {mod: path for mod, path in mods.items()}
        for condition, mods in heatmap_paths.items()
    }
    
    # Save to JSON (we attach external explanations below if available)
    json_output_path = './sample/results.json'
    print(f"\n6. Preparing results for JSON ({json_output_path})...")

    # --- Pixtral / Mistral explainability integration ---
    # Two strategies are supported:
    # 1) SDK-based: if the Pixtral/Mistral SDK is installed (provides LLM and SamplingParams)
    # 2) HTTP fallback: send image refs to a configured Pixtral HTTP API
    # API key is read from env `PIXTRAL_API_KEY` or `.env` (simple parsing)
    def load_pixtral_api_key() -> typing.Optional[str]:
        key = os.getenv('PIXTRAL_API_KEY') or os.getenv('PIXTRAL_API_TOKEN')
        if key:
            return key
        env_path = Path('.env')
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                if '=' not in line or line.strip().startswith('#'):
                    continue
                k, v = line.split('=', 1)
                if k.strip() in ('PIXTRAL_API_KEY', 'PIXTRAL_API_TOKEN'):
                    return v.strip().strip('"').strip("'")
        return None

    def request_explanation_via_sdk(image_refs: typing.List[str], predictions: dict, api_key: str, model_name: str = "mistralai/Pixtral-12B-2409") -> typing.Optional[dict]:
        try:
            # Try pixtral SDK first
            from pixtral import LLM, SamplingParams  # type: ignore
        except Exception:
            try:
                from mistral import LLM, SamplingParams  # type: ignore
            except Exception:
                return None

        try:
            sampling_params = SamplingParams(max_tokens=8192)
            llm = LLM(model=model_name, tokenizer_mode="mistral", api_key=api_key)

            # User-friendly prompt for non-medical experts
            condition_name = predictions.get('condition', 'health condition')
            score = predictions.get('score', 0.0)
            confidence = predictions.get('confidence', 0.0)
            
            prompt = (
                f"Explain in simple, everyday language what the AI detected about '{condition_name}' from these photos. "
                f"The system found a {confidence:.0%} chance of this condition being present. "
                "Write 2-3 sentences that a regular person (not a doctor) can understand. "
                "Use simple words like 'pale', 'yellow', 'red', 'asymmetric' instead of medical terms. "
                "Explain what the person might notice in the mirror, and what areas of the photos the AI focused on. "
                "Be reassuring but clear - this is a screening tool, not a diagnosis. "
                "Example format: 'The AI noticed that [simple observation] in your [face/eye] photo. "
                "This could suggest [condition in plain language]. The system looked most closely at [specific area]. "
                "Remember, this is just a screening - you should see a doctor for a proper check-up.'"
            )

            content = [{"type": "text", "text": prompt}]
            for url in image_refs:
                content.append({"type": "image_url", "image_url": {"url": url}})

            messages = [{"role": "user", "content": content}]

            outputs = llm.chat(messages, sampling_params=sampling_params)
            # Parse SDK response
            explanation_text = None
            try:
                explanation_text = outputs[0].outputs[0].text
            except Exception:
                try:
                    explanation_text = outputs[0].text
                except Exception:
                    explanation_text = str(outputs)

            return {"explanation": explanation_text, "raw_sdk_output": outputs}
        except Exception as e:
            print(f"Warning: Pixtral SDK explanation failed: {e}")
            return None

    pixtral_error_reported = False

    def upload_image_to_pixtral(filepath: str, api_key: str, api_url: str) -> typing.Optional[str]:
        nonlocal pixtral_error_reported
        upload_endpoint = f"{api_url.rstrip('/')}/upload"
        headers = {'Authorization': f'Bearer {api_key}'}
        try:
            with open(filepath, 'rb') as f:
                files = {'file': (os.path.basename(filepath), f, 'image/jpeg')}
                resp = requests.post(upload_endpoint, headers=headers, files=files, timeout=30)
            resp.raise_for_status()
            data = resp.json()
            return data.get('url') or data.get('image_url') or data.get('id')
        except Exception as e:
            if not pixtral_error_reported:
                print(f"Warning: Pixtral upload failed; skipping external explanations. ({e})")
                pixtral_error_reported = True
            return None

    def request_explanation_via_http(image_refs: typing.List[str], predictions: dict, api_key: str, api_url: str) -> typing.Optional[dict]:
        nonlocal pixtral_error_reported
        explain_endpoint = f"{api_url.rstrip('/')}/explain"
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        payload = {
            'images': image_refs,
            'predictions': predictions
        }
        try:
            resp = requests.post(explain_endpoint, headers=headers, json=payload, timeout=30)
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            if not pixtral_error_reported:
                print(f"Warning: Pixtral explanation request failed; skipping external explanations. ({e})")
                pixtral_error_reported = True
            return None

    pixtral_key = load_pixtral_api_key()
    pixtral_url = os.getenv('PIXTRAL_API_URL') or os.getenv('PIXTRAL_BASE_URL')
    external_explanations = {}

    # Check if Pixtral URL is valid (not a placeholder)
    is_pixtral_configured = (
        pixtral_key and 
        heatmap_paths and 
        pixtral_url and 
        'pixtral.example' not in pixtral_url.lower()
    )

    if is_pixtral_configured:
        print('\n7. Uploading heatmaps to Pixtral and requesting explanations...')
        for condition, mods in heatmap_paths.items():
            external_explanations[condition] = {}
            refs = []
            for modality, path in mods.items():
                # try to upload; if your Pixtral deployment accepts direct file upload
                ref = upload_image_to_pixtral(path, pixtral_key, pixtral_url)
                if pixtral_error_reported:
                    break
                if ref:
                    refs.append(ref)
                    external_explanations[condition][modality] = {'image_ref': ref}

            if pixtral_error_reported:
                break

            if refs:
                preds = {
                    'condition': condition,
                    'score': output['scores'].get(condition),
                    'confidence': output['confidence'].get(condition)
                }

                # Try SDK first
                sdk_resp = request_explanation_via_sdk(refs, preds, pixtral_key)
                if sdk_resp is not None:
                    external_explanations[condition]['pixtral_response'] = sdk_resp
                else:
                    # Fallback to HTTP explain endpoint
                    http_resp = request_explanation_via_http(refs, preds, pixtral_key, pixtral_url)
                    if http_resp is not None:
                        external_explanations[condition]['pixtral_response'] = http_resp

                if pixtral_error_reported:
                    break

        output['external_explanations'] = external_explanations
        print('   ✓ External explanations (Pixtral) attached to results')
    else:
        if not pixtral_key:
            print('\n7. Pixtral API key not found; skipping external explanations.')
        elif not pixtral_url:
            print('\n7. Pixtral API URL not configured; skipping external explanations.')
            print('   To enable: Set PIXTRAL_API_URL (or PIXTRAL_BASE_URL) with a valid Pixtral API endpoint.')
        elif 'pixtral.example' in pixtral_url.lower():
            print('\n7. Pixtral API URL not configured (using placeholder); skipping external explanations.')
            print('   To enable: Set PIXTRAL_API_URL (or PIXTRAL_BASE_URL) with a valid Pixtral API endpoint.')
        else:
            print('\n7. No heatmaps to upload to Pixtral.')
    
    # Define JSON converter for serialization
    def json_converter(obj):
        """Convert non-serializable types to JSON-compatible formats."""
        import numpy as np
        import torch
        
        if isinstance(obj, (np.ndarray, np.generic)):
            return obj.tolist() if hasattr(obj, 'tolist') else float(obj)
        if isinstance(obj, torch.Tensor):
            return obj.detach().cpu().tolist()
        if isinstance(obj, (bool, np.bool_)):
            return bool(obj)
        raise TypeError(f"Object of type {type(obj).__name__} is not JSON serializable")
    
    # Save results to JSON
    print(f"\n8. Saving results to JSON ({json_output_path})...")
    with open(json_output_path, 'w') as f:
        json.dump(output, f, indent=2, default=json_converter)
    print(f"   ✓ Results saved to {json_output_path}")
    
    # Print summary
    print("\n" + "="*70)
    print(" "*20 + "INFERENCE SUMMARY")
    print("="*70)
    
    print(f"\nTotal Conditions Screened: {output['summary']['total_conditions_screened']}")
    print(f"High Risk Conditions: {output['summary']['high_risk_conditions']}")
    print(f"Overall Confidence: {output['summary']['overall_confidence']:.1%}")
    
    print("\nCondition Scores:")
    for condition, score in output['scores'].items():
        conf = output['confidence'][condition]
        risk_icon = "🔴" if score > 0.5 else "🟢"
        print(f"  {risk_icon} {condition:15s}: {score:.3f} (confidence: {conf:.3f})")
    
    print("\nModality Attention Weights:")
    for modality, weight in output['attention'].items():
        bar = "█" * int(weight * 20)
        print(f"  {modality:10s}: {bar} {weight:.1%}")
    
    if output['high_risk_conditions']:
        print("\nHigh Risk Conditions:")
        for item in output['high_risk_conditions']:
            print(f"  • {item['condition'].upper()}: {item['risk_score']:.1%}")
            print(f"    Recommendation: {item['recommendation']}")
    
    print("\nExplanations:")
    for explanation in output['explanations']['text']:
        print(f"  • {explanation}")
    
    print("\n" + "="*70)
    print("✓ Pipeline execution complete!")
    print("="*70 + "\n")

if __name__ == "__main__":
    main()