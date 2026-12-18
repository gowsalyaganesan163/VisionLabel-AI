import os

class ImageCaptioner:
    """Optional BLIP captioner. Set ENABLE_CAPTIONING=1 to load the large model."""
    def __init__(self):
        self.enabled = os.environ.get("ENABLE_CAPTIONING", "0") == "1"
        self.caption_model = None
        if self.enabled:
            import torch
            from transformers import BlipProcessor, BlipForConditionalGeneration
            model_name = os.environ.get("BLIP_MODEL", "Salesforce/blip-image-captioning-base")
            self.processor = BlipProcessor.from_pretrained(model_name)
            self.caption_model = BlipForConditionalGeneration.from_pretrained(model_name)
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.caption_model.to(self.device)

    def caption(self, image_path):
        if not self.enabled:
            return "Image captioning is disabled. Set ENABLE_CAPTIONING=1 to enable BLIP."
        from PIL import Image
        import torch
        image = Image.open(image_path).convert("RGB")
        inputs = self.processor(image, return_tensors="pt").to(self.device)
        with torch.no_grad():
            output = self.caption_model.generate(**inputs, max_new_tokens=60)
        return self.processor.decode(output[0], skip_special_tokens=True)
