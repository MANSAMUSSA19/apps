import json
import os
import re
import anthropic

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


def handler(event, context):
    # Handle CORS preflight
    if event.get("httpMethod") == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type",
                "Access-Control-Allow-Methods": "POST, OPTIONS",
            },
            "body": "",
        }

    try:
        body = json.loads(event.get("body") or "{}")
        theme = body.get("theme", "two hearts begin a story")
        language = body.get("language", "english")

        lang_instruction = "in French" if language == "french" else "in English"

        client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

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

        json_match = re.search(r"\{.*\}", text, re.DOTALL)
        post_data = json.loads(json_match.group() if json_match else text)

        if "views" not in post_data:
            post_data["views"] = "2.1K views"
        if "likes" not in post_data:
            post_data["likes"] = "84"
        if "comments" not in post_data:
            post_data["comments"] = "21"

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps(post_data),
        }

    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": json.dumps({"error": str(e)}),
        }
