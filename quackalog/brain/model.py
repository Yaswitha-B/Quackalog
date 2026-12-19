from quackalog.brain.server import ensure_server
from quackalog.core.settings import (
    AWS_REGION, BEDROCK_MODEL, BRAIN, MAX_REPLY_TOKENS, OLLAMA_CONTEXT, OLLAMA_HOST, OLLAMA_KEEP_ALIVE, OLLAMA_MODEL,
)

OLLAMA_OPTIONS = {"num_ctx": OLLAMA_CONTEXT}


def ollama_model(max_tokens=MAX_REPLY_TOKENS, **options):
    from strands.models.ollama import OllamaModel
    ensure_server()
    return OllamaModel(OLLAMA_HOST, model_id=OLLAMA_MODEL, max_tokens=max_tokens,
                       keep_alive=OLLAMA_KEEP_ALIVE, options=OLLAMA_OPTIONS, **options)


# Uses the AWS_BEARER_TOKEN_BEDROCK key from .env.
def bedrock_model(max_tokens=MAX_REPLY_TOKENS, **options):
    from strands.models import BedrockModel
    return BedrockModel(region_name=AWS_REGION, model_id=BEDROCK_MODEL, max_tokens=max_tokens, **options)


# Switch with BRAIN in core/settings.py; the rest of the app doesn't change.
MODELS = {"ollama": ollama_model, "bedrock": bedrock_model}


def make_model(**options):
    return MODELS[BRAIN](**options)


def ollama_client():
    from ollama import Client
    ensure_server()
    return Client(OLLAMA_HOST)


# Loads the model before the first question. Bedrock has nothing to load.
def warm_up():
    if BRAIN == "ollama":
        ollama_client().generate(OLLAMA_MODEL, keep_alive=OLLAMA_KEEP_ALIVE, options=OLLAMA_OPTIONS)


def setup_brain():
    print(f"Downloading {OLLAMA_MODEL}. This can take a few minutes.")
    ollama_client().pull(OLLAMA_MODEL)
    print("The brain is ready.")
