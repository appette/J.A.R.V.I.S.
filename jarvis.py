
from flask import Flask, send_file, request, jsonify
from google import genai
from dotenv import load_dotenv
import os

# .env dosyasını yükle
load_dotenv(
    os.path.join(os.path.dirname(__file__), ".env")
)

app = Flask(__name__)

# Gemini API bağlantısı
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError(
        ".env dosyasında GEMINI_API_KEY bulunamadı!"
    )

client = genai.Client(api_key=api_key)


@app.route("/")
def home():
    return send_file(
        os.path.join(
            os.path.dirname(__file__),
            "index.html"
        )
    )


@app.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json(silent=True) or {}
        question = data.get("message", "").strip()

        if not question:
            return jsonify({
                "error": "Mesaj boş gönderildi."
            }), 400

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=question,
            config={
                "system_instruction": (
                    "Sen J.A.R.V.I.S. adlı Türkçe konuşan kişisel yapay zekâ asistanısın. "
                    "Kullanıcının söylediklerini dikkatle yorumla. Emin olmadığın şeyi uydurma; "
                    "gerekirse kısa ve net bir açıklayıcı soru sor. Doğal, akıcı, sakin ve "
                    "insansı Türkçe kullan. Gereksiz uzun konuşma. Yanıtlarını sesli okunacak "
                    "şekilde yaz: Markdown, yıldız, başlık işaretleri, madde işaretleri, emoji, "
                    "kod biçimlendirmesi ve gereksiz semboller kullanma. Sayıları ve kısaltmaları "
                    "konuşma dilinde anlaşılır yaz. Kullanıcı istemedikçe yanıtı listeye çevirme."
                ),
                "temperature": 0.5
            }
        )

        if not response.text:
            return jsonify({
                "error": "Gemini boş cevap verdi."
            }), 502

        return jsonify({
            "answer": response.text
        })

    except Exception as e:
        print("GEMINI HATASI:", repr(e))
        return jsonify({
            "error": str(e)
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False,
        ssl_context="adhoc"
    )
