from quackalog.core.settings import BEDROCK_MODEL, BRAIN, OLLAMA_HOST, OLLAMA_MODEL
from quackalog.store.db import session


def ollama_model():
    from strands.models.ollama import OllamaModel
    return OllamaModel(OLLAMA_HOST, model_id=OLLAMA_MODEL)


def bedrock_model():
    from strands.models import BedrockModel
    return BedrockModel(boto_session=session(), model_id=BEDROCK_MODEL)


# Switch with BRAIN in core/settings.py; the rest of the app doesn't change.
MODELS = {"ollama": ollama_model, "bedrock": bedrock_model}


def make_model():
    return MODELS[BRAIN]()
