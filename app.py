"""
Azure AI Language Sentiment Chatbot
Author: Himanshu Jadaun
Course project: Connecting a Traditional Chatbot to an AI-as-a-Service

This application combines a small rule-based chatbot with Azure AI Language
sentiment analysis and key phrase extraction. It stores Azure credentials in
local environment variables instead of source code.
"""

import os
from typing import Dict, Any, Tuple, Optional

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

try:
    from azure.ai.textanalytics import TextAnalyticsClient
    from azure.core.credentials import AzureKeyCredential
except ImportError:  # Allows the app to show a clear setup error if packages are missing.
    TextAnalyticsClient = None
    AzureKeyCredential = None


load_dotenv()

app = Flask(__name__)


HELP_TEXT = (
    "I can help with these commands:\n"
    "• help - show my capabilities\n"
    "• about - explain how this project works\n"
    "• examples - show sample messages to test\n"
    "• sentiment: <your sentence> - analyze sentiment with Azure AI Language\n"
    "• keyphrases: <your sentence> - extract key phrases with Azure AI Language\n"
    "You can also type a normal sentence and I will analyze the sentiment automatically."
)


EXAMPLES_TEXT = (
    "Try these examples:\n"
    "1. sentiment: I loved the chatbot demo because it was simple and useful.\n"
    "2. sentiment: I am frustrated because the Azure endpoint was hard to configure.\n"
    "3. keyphrases: Azure AI Language can analyze sentiment and extract key phrases from text.\n"
    "4. What can you do?\n"
    "5. about"
)


ABOUT_TEXT = (
    "This chatbot uses traditional rule-based logic for commands such as help, about, "
    "and examples. For natural-language text, it calls Azure AI Language through the "
    "azure-ai-textanalytics Python SDK. Credentials are loaded from environment variables "
    "so the API key is not committed to GitHub."
)


def get_azure_client() -> Tuple[Optional[Any], Optional[str]]:
    """Create the Azure Text Analytics client from environment variables."""
    if TextAnalyticsClient is None or AzureKeyCredential is None:
        return None, (
            "The Azure SDK is not installed. Run: pip install -r requirements.txt"
        )

    endpoint = os.getenv("AZURE_LANGUAGE_ENDPOINT", "").strip()
    key = os.getenv("AZURE_LANGUAGE_KEY", "").strip()

    if not endpoint or not key:
        return None, (
            "Azure configuration is missing. Create a .env file with "
            "AZURE_LANGUAGE_ENDPOINT and AZURE_LANGUAGE_KEY."
        )

    try:
        credential = AzureKeyCredential(key)
        client = TextAnalyticsClient(endpoint=endpoint, credential=credential)
        return client, None
    except Exception as exc:  # defensive: keeps chatbot from crashing on configuration issues
        return None, f"Unable to create Azure client: {exc}"


def analyze_sentiment(text: str) -> Dict[str, Any]:
    """Call Azure AI Language sentiment analysis and format the result."""
    client, error = get_azure_client()
    if error:
        return {"ok": False, "message": error}

    try:
        results = client.analyze_sentiment([text], show_opinion_mining=True)
        result = results[0]

        if result.is_error:
            return {"ok": False, "message": f"Azure returned an error: {result.error}"}

        scores = result.confidence_scores
        response = (
            f"Azure AI Language sentiment result: {result.sentiment}.\n"
            f"Confidence scores: positive={scores.positive:.2f}, "
            f"neutral={scores.neutral:.2f}, negative={scores.negative:.2f}."
        )

        sentence_lines = []
        for idx, sentence in enumerate(result.sentences, start=1):
            sentence_scores = sentence.confidence_scores
            sentence_lines.append(
                f"Sentence {idx}: {sentence.sentiment} "
                f"(positive={sentence_scores.positive:.2f}, "
                f"neutral={sentence_scores.neutral:.2f}, negative={sentence_scores.negative:.2f})"
            )

        if sentence_lines:
            response += "\n" + "\n".join(sentence_lines)

        return {"ok": True, "message": response}
    except Exception as exc:
        return {"ok": False, "message": f"Sentiment analysis failed: {exc}"}


def extract_key_phrases(text: str) -> Dict[str, Any]:
    """Call Azure AI Language key phrase extraction and format the result."""
    client, error = get_azure_client()
    if error:
        return {"ok": False, "message": error}

    try:
        results = client.extract_key_phrases([text])
        result = results[0]
        if result.is_error:
            return {"ok": False, "message": f"Azure returned an error: {result.error}"}

        if not result.key_phrases:
            return {"ok": True, "message": "Azure did not detect strong key phrases in that text."}

        phrases = ", ".join(result.key_phrases)
        return {"ok": True, "message": f"Azure AI Language key phrases: {phrases}"}
    except Exception as exc:
        return {"ok": False, "message": f"Key phrase extraction failed: {exc}"}


def build_bot_response(user_message: str) -> str:
    """Rule-based chatbot routing plus Azure AI service integration."""
    text = (user_message or "").strip()
    lower = text.lower()

    if not text:
        return "I did not receive a message. Please type a full sentence or type help."

    if lower in {"help", "capabilities", "what can you do", "what can you do?"}:
        return HELP_TEXT

    if lower in {"about", "info", "project"}:
        return ABOUT_TEXT

    if lower in {"examples", "sample", "samples", "test"}:
        return EXAMPLES_TEXT

    if lower in {"hello", "hi", "hey"}:
        return "Hello! Type help to see my capabilities, or send a sentence for sentiment analysis."

    if lower.startswith("sentiment:"):
        content = text.split(":", 1)[1].strip()
        if len(content) < 5:
            return "Please provide a complete sentence after 'sentiment:' so I can analyze it."
        return analyze_sentiment(content)["message"]

    if lower.startswith("analyze:"):
        content = text.split(":", 1)[1].strip()
        if len(content) < 5:
            return "Please provide a complete sentence after 'analyze:' so I can analyze it."
        return analyze_sentiment(content)["message"]

    if lower.startswith("keyphrases:") or lower.startswith("key phrases:"):
        content = text.split(":", 1)[1].strip()
        if len(content) < 5:
            return "Please provide a complete sentence after the keyphrases command."
        return extract_key_phrases(content)["message"]

    if len(text) < 5:
        return "That input is too short for meaningful analysis. Please type a full sentence or type help."

    # Default behavior: analyze normal text as sentiment.
    return analyze_sentiment(text)["message"]


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = data.get("message", "")
    reply = build_bot_response(user_message)
    return jsonify({"reply": reply})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5001"))
    app.run(host="127.0.0.1", port=port, debug=True)
