# Azure AI Sentiment Chatbot

This project is a small traditional chatbot integrated with Azure AI Language. The bot uses rule-based commands for `help`, `about`, and `examples`, and it calls Azure AI Language for sentiment analysis and key phrase extraction.

## Source / Attribution

This project was built as a course assignment for connecting a traditional chatbot to an AI-as-a-Service. It was inspired by the Microsoft BotBuilder echo bot idea, but implemented as a simple Flask web chatbot to keep the project easy to run locally and document. Azure AI Language is used as the cloud-based AI service.

## Features

- Responds to multiple prompts and commands.
- Provides a list of chatbot capabilities.
- Uses Azure AI Language sentiment analysis.
- Uses Azure AI Language key phrase extraction.
- Handles blank, too-short, and malformed input.
- Keeps Azure endpoint and API key out of source code through environment variables.

## Setup Instructions

1. Create an Azure free account.
2. In the Azure Portal, create an Azure AI Language resource using the Free F0 tier if available.
3. Copy the endpoint and one key from the resource's **Keys and Endpoint** page.
4. Clone or download this repository.
5. Create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

6. Install dependencies:

```bash
pip install -r requirements.txt
```

7. Create a `.env` file by copying `.env.example`:

```bash
cp .env.example .env
```

8. Paste your Azure values in `.env`:

```text
AZURE_LANGUAGE_ENDPOINT=https://your-language-resource-name.cognitiveservices.azure.com/
AZURE_LANGUAGE_KEY=your-azure-language-key-here
PORT=5001
```

9. Run the chatbot:

```bash
python app.py
```

10. Open the app in your browser:

```text
http://127.0.0.1:5001
```

## Suggested Test Cases

Use these prompts to verify the assignment requirements:

1. `help`
2. `about`
3. `examples`
4. `sentiment: I loved the chatbot demo because it was simple and useful.`
5. `sentiment: I am frustrated because the Azure endpoint was hard to configure.`
6. `keyphrases: Azure AI Language can analyze sentiment and extract key phrases from text.`
7. Blank message or `hi`
8. `x`

## Security Note

Never commit the real `.env` file or Azure API key to GitHub. The `.gitignore` file excludes `.env`.

## AI Tools and Project Repository Disclosure

Add the following section to the report and update the project repository link:

I used ChatGPT to support project planning, code organization, debugging guidance, and drafting assistance for the report. I reviewed, verified, and revised all AI-assisted content and accept responsibility for the final submitted work.

Project repository: [Insert GitHub URL]
