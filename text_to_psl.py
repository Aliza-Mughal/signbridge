import sign_language_translator as slt

# Download the Pakistan Sign Language dataset
slt.utils.download("pakistan_sign_language")
model = slt.models.ConcatenativeSynthesis(
    text_language="English",
    sign_language="PakistanSignLanguage",  # must match the downloaded dataset
    sign_format="video"
)

sentence = "hello how are you"

# Translate to PSL
sign_output = model.translate(sentence)

# Optional: play video
sign_output.show()

# Save video to file
sign_output.save("hellohowareyou.mp4")
