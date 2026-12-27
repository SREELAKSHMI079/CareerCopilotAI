"""Shared Gemini settings, error handling and parallel execution."""
import os
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as FutureTimeoutError
from functools import lru_cache

from dotenv import load_dotenv
from google import genai

load_dotenv()

DEFAULT_MODEL = "gemini-3.5-flash-lite"
DEFAULT_TIMEOUT_SECONDS = 30

_executor = ThreadPoolExecutor(max_workers=16, thread_name_prefix="ai")


class AIServiceError(Exception):
    """An AI failure whose message is safe to show to users."""

    def __init__(self, message, status_code=503):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def timeout_error():
    return AIServiceError(
        "The AI service took too long to respond. Please try again.", 504
    )


def get_model():
    return os.getenv("GEMINI_MODEL") or DEFAULT_MODEL


def get_timeout():
    return float(os.getenv("GEMINI_TIMEOUT_SECONDS") or DEFAULT_TIMEOUT_SECONDS)


@lru_cache(maxsize=1)
def get_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise AIServiceError("The AI service is not configured.")
    return genai.Client(
        api_key=api_key,
        http_options={"timeout": int(get_timeout() * 1000)}
    )


def generate_text(prompt, schema=None):
    """Return Gemini's text, or raise AIServiceError. Never returns filler."""
    options = {}
    if schema is not None:
        options["response_format"] = {
            "type": "text",
            "mime_type": "application/json",
            "schema": schema.model_json_schema()
        }

    client = get_client()

    try:
        response = client.interactions.create(
            model=get_model(),
            input=prompt,
            **options
        )
    except Exception as error:
        raise _to_service_error(error) from error

    if not response.output_text or not response.output_text.strip():
        raise AIServiceError("The AI service returned an empty response.", 502)

    return response.output_text


def generate_structured(prompt, schema):
    text = generate_text(prompt, schema)
    try:
        return schema.model_validate_json(text)
    except ValueError as error:
        raise AIServiceError(
            "The AI service returned an unexpected response. Please try again.",
            502
        ) from error


def _to_service_error(error):
    status = getattr(error, "status_code", None)
    # Log the type and status only: provider messages can hold request details
    print(f"[Gemini] {type(error).__name__} status={status}")

    if "Timeout" in type(error).__name__:
        return timeout_error()
    if status == 429:
        return AIServiceError(
            "The AI usage limit has been reached. Please try again later."
        )
    if status in (400, 401, 403, 404):
        return AIServiceError(
            "The AI service rejected the request. Check the Gemini API key and model."
        )
    return AIServiceError(
        "The AI service is temporarily unavailable. Please try again later."
    )


def run_parallel(tasks):
    """Run {name: function} together under one overall deadline.

    Returns (results, errors), so one failure does not discard the others.
    """
    deadline = time.monotonic() + get_timeout()
    futures = {name: _executor.submit(task) for name, task in tasks.items()}
    results, errors = {}, {}

    for name, future in futures.items():
        try:
            results[name] = future.result(
                timeout=max(0, deadline - time.monotonic())
            )
        except AIServiceError as error:
            errors[name] = error
        except FutureTimeoutError:
            future.cancel()
            errors[name] = timeout_error()
        except Exception as error:
            print(f"[AI] {type(error).__name__} while running a task")
            errors[name] = AIServiceError(
                "The AI service is temporarily unavailable. Please try again later."
            )

    return results, errors
