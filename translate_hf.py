from transformers import M2M100ForConditionalGeneration, M2M100Tokenizer

# Model name (multi-language)
MODEL_NAME = "facebook/m2m100_418M"

_tokenizer = None
_model = None

def _load_model():
    global _tokenizer, _model
    if _tokenizer is None or _model is None:
        _tokenizer = M2M100Tokenizer.from_pretrained(MODEL_NAME)
        _model = M2M100ForConditionalGeneration.from_pretrained(MODEL_NAME)
    return _tokenizer, _model


def translate_to_english(text: str, src_lang: str = None) -> str:
    """Translate text to English using Hugging Face M2M100."""
    if not text:
        return ""

    tokenizer, model = _load_model()

    if src_lang:
        tokenizer.src_lang = src_lang 
    tokenizer.tgt_lang = "en"

    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    generated_tokens = model.generate(**inputs, max_length=512)
    out = tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)[0]
    return out


if __name__ == "__main__":
    sample = "سلام، آپ کیسے ہیں؟"
    print("Original:", sample)
    print("English:", translate_to_english(sample, src_lang="ur"))
