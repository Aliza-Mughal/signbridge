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


def translate_to_english(text: str, src_lang: str = "ur") -> str:
    if not text:
        return ""

    tokenizer, model = _load_model()

    tokenizer.src_lang = src_lang

    encoded = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)

    # FORCE English output
    generated_tokens = model.generate(
        **encoded,
        forced_bos_token_id=tokenizer.get_lang_id("en"),
        max_length=512
    )

    return tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)[0]


if __name__ == "__main__":
    sample = "سلام، آپ کیسے ہیں؟"
    print("Original:", sample)
    print("English:", translate_to_english(sample, src_lang="ur"))
