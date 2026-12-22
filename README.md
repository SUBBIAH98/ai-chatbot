# AI Chatbot

A small Streamlit chat app that sends a conversation to an OpenAI-compatible chat completions API and streams the response into the page.

## Features

- Keeps the current conversation in Streamlit session state.
- Streams assistant responses as they arrive.
- Lets you customize the system prompt and the number of recent messages sent.
- Provides a control to clear the conversation.
- Allows an optional custom API base URL.

## Requirements

- Python compatible with the pinned packages in `requirements.txt`
- An API key for the configured chat completions service

## Setup

From the project directory, create and activate a virtual environment, then install the pinned dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file in the project directory with the settings below. Replace the example model and key with values for your API provider:

```dotenv
OPENAI_API_KEY=your-api-key
OPENAI_MODEL=your-model-name
OPENAI_BASE_URL=
```

`OPENAI_BASE_URL` is optional. Leave it empty to use the OpenAI client default, or set it to an `http://` or `https://` endpoint for a compatible service. Keep real API keys private and do not commit them.

## Run

```powershell
streamlit run app.py
```

Streamlit opens the app in your browser. Enter a message in the chat box. The sidebar lets you edit the system prompt, set the recent-message limit, or clear the conversation.

## Project files

- `app.py` — Streamlit page, session-state conversation history, controls, and response display.
- `chatbot.py` — API client wrapper, message-history preparation, and response streaming.
- `config.py` — settings model and environment-variable loading.
- `requirements.txt` — pinned Python dependencies.
- `PYTHON_STUDY_GUIDE.md` — guide to the Python concepts used in this project, with study exercises.

## Conversation and history behavior

The conversation is held in Streamlit session state under `messages`; it is not saved to a database. The history limit applies to recent user and assistant messages passed to the API. The system prompt is sent separately and does not count toward that limit. Clearing the conversation removes the messages from the current session.

## Troubleshooting

- **Missing API key:** confirm `OPENAI_API_KEY` is set in the environment or `.env` file.
- **Invalid model or API endpoint:** check `OPENAI_MODEL` and, if configured, ensure `OPENAI_BASE_URL` starts with `http://` or `https://`.
- **Request failed:** the app displays the exception returned while creating or streaming the API response. Check the key, model availability, endpoint, and network connection.
- **Missing session-state key:** the app initializes `st.session_state.messages` before reading or appending conversation history. Keep uses of the history key spelled consistently as `messages`.
