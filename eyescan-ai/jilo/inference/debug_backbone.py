# quick debug snippet (run in REPL or add temporarily)
from inference.explainability import GradCAM
backbone = pipeline.model.encoder.encoder.backbone
for name, _ in backbone.named_modules():
    print(name)