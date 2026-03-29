import os
import anthropic
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

SYSTEM_PROMPT = """You are a content creator specialized in romantic animated posts for TikTok and social media.
You generate short, poetic, and inspiring phrases about love, destiny, and romantic stories.
Each post must have:
- A short punchy title (2-5 words max, style "two hearts begin a story")
- A short engaging description (1-2 sentences)
- Relevant hashtags
- A fictional romantic channel username

Reply ONLY with valid JSON in this exact format:
{
  "title": "...",
  "description": "...",
  "username": "@...",
  "hashtags": ["...", "..."],
  "views": "...",
  "likes": "...",
  "comments": "..."
}"""


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/generate", methods=["POST"])
def generate():
    data = request.get_json()
    theme = data.get("theme", "amour et destin")
    language = data.get("language", "french")

    lang_instruction = "in French" if language == "french" else "in English"

    with client.messages.stream(
        model="claude-opus-4-6",
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"Generate a romantic animated post on the theme: '{theme}'. Write {lang_instruction}. Be creative and poetic.",
            }
        ],
    ) as stream:
        full_response = stream.get_final_message()

    text = full_response.content[0].text.strip()

    # Extract JSON from response
    import json
    import re

    json_match = re.search(r"\{.*\}", text, re.DOTALL)
    if json_match:
        post_data = json.loads(json_match.group())
    else:
        post_data = json.loads(text)

    # Add default engagement numbers if not present
    if "views" not in post_data:
        post_data["views"] = "2.1K views"
    if "likes" not in post_data:
        post_data["likes"] = "84"
    if "comments" not in post_data:
        post_data["comments"] = "21"

    return jsonify(post_data)


if __name__ == "__main__":
    app.run(host="0.0.0.0", debug=True, port=5000)
