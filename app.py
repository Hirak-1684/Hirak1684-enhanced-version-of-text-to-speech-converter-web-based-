from flask import Flask, render_template, request, url_for
from gtts import gTTS
from deep_translator import GoogleTranslator
import os
import uuid

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'static/audio'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

from gtts.lang import tts_langs
gtts_langs = tts_langs()

translator = GoogleTranslator()
translator_langs = translator.get_supported_languages(as_dict=True)

LANGUAGES = {
    code: name for code, name in gtts_langs.items()
    if code in translator_langs.values()
}

@app.route("/", methods=["GET", "POST"])
def index():
    translated_text = None
    audio_url = None
    voice_gender = "female"
    speed = "1"
    pitch = "1"

    if request.method == "POST":
        text = request.form.get("text")
        language_code = request.form.get("language")
        voice_gender = request.form.get("voice_gender", "female")
        speed = request.form.get("speed", "1")
        pitch = request.form.get("pitch", "1")

        try:
            translated = GoogleTranslator(target=language_code).translate(text)
        except Exception as e:
            return render_template("index.html", languages=LANGUAGES,
                                   translated_text=f"Translation Error: {e}",
                                   voice_gender=voice_gender, speed=speed, pitch=pitch)

        try:
            tts = gTTS(text=translated, lang=language_code)
            filename = f"{uuid.uuid4().hex}.mp3"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            tts.save(filepath)
            audio_url = url_for("static", filename=f"audio/{filename}")
            translated_text = translated
        except Exception as e:
            audio_url = None
            translated_text = f"Speech Conversion Error: {e}"

    return render_template("index.html", languages=LANGUAGES,
                           translated_text=translated_text, audio_url=audio_url,
                           voice_gender=voice_gender, speed=speed, pitch=pitch)

if __name__ == "__main__":
    app.run(debug=True)
