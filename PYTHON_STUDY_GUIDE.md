# Python Study Guide: AI Chatbot

This guide follows the code in `app.py`, `chatbot.py`, and `config.py`. It introduces the Python features that make the app work and suggests small exercises for practicing them.

## 1. Follow the request flow

When a user submits a prompt:

1. `app.py` reads the existing conversation from `st.session_state.messages`.
2. It builds a candidate history by adding the new user message.
3. `get_bot()` loads configuration and creates a `ChatBot`.
4. `ChatBot.stream_reply()` prepares the API payload and yields response text in chunks.
5. Streamlit displays the chunks and, when the request succeeds, the app appends the user and assistant messages to session state.

The separation is useful: the UI manages interaction and display, `ChatBot` manages API behavior, and `config.py` manages settings.

## 2. Imports and modules

Python modules let code be split into files and reused:

```python
from chatbot import ChatBot
from config import load_settings
```

`app.py` imports the class that talks to the model and the function that loads configuration. The third-party imports, such as `streamlit` and `openai`, come from installed packages.

**Try it:** Find which file owns each part of the request flow. For each import in `app.py`, describe what would be harder if that code lived directly in the UI file.

## 3. Functions, classes, and instances

`load_settings()` is a function that gathers configuration and returns a `Settings` value. `ChatBot` is a class: its `__init__` method creates an API client and stores the selected model on the instance.

```python
bot = ChatBot(settings)
```

`bot` is an instance. Its methods, such as `stream_reply()`, can use the instance data stored as `self._client` and `self._model`.

The Streamlit function `get_bot()` is decorated with `@st.cache_resource`. The decorator tells Streamlit to reuse the created client resource instead of creating it on every rerun.

**Try it:** Trace where `settings` is created and how it reaches `ChatBot.__init__`.

## 4. Type hints and data shapes

The project uses annotations to document expected inputs and outputs:

```python
class ChatMessage(TypedDict):
    role: str
    content: str
```

`TypedDict` describes a dictionary shape. A chat message has a `role` and `content`, both strings. It does not create a runtime validation system; it helps make the expected structure clear to readers and type checkers.

Other useful annotations in the project:

- `Sequence[ChatMessage]`: an ordered collection of chat messages.
- `Iterator[str]`: a value that produces strings one at a time.
- `-> None`: the function does not return a useful value.
- `Settings`: a named type used to pass related configuration values together.

**Try it:** Write down the shape of one valid user message and one valid assistant message. Why does the app store them in a list?

## 5. Dataclasses and environment configuration

`Settings` is a frozen dataclass:

```python
@dataclass(frozen=True)
class Settings:
    api_key: str
    model: str
    base_url: str
    timeout_seconds: float = 30.0
```

A dataclass generates common methods for a class that primarily holds data. `frozen=True` makes instances immutable after creation. The timeout has a default value, while the other fields must be supplied.

`load_settings()` reads environment variables using `os.getenv()`. Calling `.strip()` removes surrounding whitespace. The API key is required; if it is missing, the function raises `ValueError` rather than silently proceeding.

`python-dotenv` loads values from a `.env` file into the process environment. Keep secrets such as API keys out of source control.

**Try it:** What value does `os.getenv("OPENAI_BASE_URL", "")` return when the variable is missing? Why is an empty default useful for an optional setting?

## 6. Collections, slicing, and history trimming

In `app.py`, the expression below creates a new list containing the previous messages and the current prompt:

```python
candidate_history = [
    *st.session_state.messages,
    {"role": "user", "content": prompt},
]
```

The `*` unpacks the existing list into the new list. The original session-state list is not changed by this expression. The app appends to the stored history only after it receives a successful response.

In `ChatBot._build_payload()`, slicing selects the recent messages:

```python
recent = list(messages)[-max_history:] if max_history > 0 else list(messages)
```

For a positive limit, `[-max_history:]` means “take the last `max_history` items.” A non-positive value means “use all messages.” The system prompt is added separately, and only user and assistant messages are copied into the conversation payload.

**Try it:** Given six messages and `max_history=4`, which messages remain? Does the system prompt use one of those four slots?

## 7. Generators and streaming

`stream_reply()` is a generator because it contains `yield`:

```python
if delta:
    yield delta
```

Instead of returning one completed string, it produces each non-empty text chunk as it arrives. `st.write_stream()` consumes those chunks and displays them incrementally. This can make the interface feel responsive before the full answer is ready.

**Try it:** In your own words, compare `return delta` with `yield delta` inside a loop. Which one lets the caller process multiple chunks?

## 8. Branching and exception handling

The app uses an `if` statement to handle a submitted prompt and `try`/`except` to show request errors:

```python
try:
    # Create the bot and stream a reply.
    ...
except Exception as exc:
    st.error(f"Request failed: {exc}")
else:
    # Save the messages after a successful response.
    ...
```

The `else` block runs only when the `try` block completes without an exception. This keeps failed requests from being recorded as completed exchanges. The exception is shown in the UI, which makes the failure visible instead of hiding it.

**Try it:** Why is it safer to append the conversation only after the response succeeds?

## 9. Streamlit reruns and session state

Streamlit reruns the script when users interact with widgets. Ordinary local variables are recalculated on a rerun, so the app stores the conversation in `st.session_state` to retain it for the user's active session.

The initialization check:

```python
if "messages" not in st.session_state:
    st.session_state.messages = []
```

ensures the key exists before the UI reads it. Use the same key consistently: `messages` is different from `message`.

**Try it:** Locate the initialization, display, append, and clear operations for `messages`. What would happen if one of them used a different key?

## 10. Practice exercises

1. Change the default system prompt and observe how the assistant's behavior changes.
2. Add a short message preview showing how many messages are in the current session.
3. Add a helper function that returns the recent conversation payload, then describe its input and output types.
4. Experiment with different history limits and explain the trade-off between context and request size.
5. Add focused tests for history trimming and for excluding roles other than `user` and `assistant`.

## Quick review

- Use a **dataclass** to group related settings.
- Use **type hints** to explain expected values and interfaces.
- Use **slicing** to select a recent portion of a sequence.
- Use **`yield`** to produce streamed values over time.
- Use **exception handling** to report failures explicitly.
- Use **session state** when data must survive Streamlit reruns.
