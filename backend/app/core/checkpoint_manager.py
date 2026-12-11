import hashlib
import json
import logging
import os
import time

from pathlib import Path
from uuid import uuid4

from pydantic import BaseModel


logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parents[2]

CACHE_DIR = BASE_DIR / "debug_cache" / "checkpoints_v33"

CACHE_VERSION = "3.3"

CACHE_TTL = 24 * 60 * 60


def serialize(value):

    if isinstance(value, BaseModel):
        return value.model_dump(mode="json")

    if isinstance(value, dict):
        return {
            key: serialize(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [serialize(item) for item in value]

    return value


def configuration_fingerprint():

    digest = hashlib.sha256()

    digest.update(CACHE_VERSION.encode())

    for folder in [
        "app/agents",
        "app/schemas",
        "app/core",
        "app/rag",
        "app/graph"
    ]:

        for path in sorted(
            (BASE_DIR / folder).rglob("*.py")
        ):

            digest.update(
                str(path.relative_to(BASE_DIR)).encode()
            )

            digest.update(path.read_bytes())

    for name in [
        "MODEL_NAME",
        "GROQ_MODEL",
        "LLM_MODEL"
    ]:

        digest.update(
            os.environ.get(name, "").encode()
        )

    return digest.hexdigest()


def checkpoint_key(agent_name, inputs):

    payload = {
        "version": CACHE_VERSION,
        "configuration": configuration_fingerprint(),
        "agent": agent_name,
        "inputs": serialize(inputs)
    }

    encoded = json.dumps(
        payload,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    ).encode("utf-8")

    return hashlib.sha256(encoded).hexdigest()


def run_checkpointed(
    agent_name,
    schema,
    inputs,
    generator
):

    key = checkpoint_key(agent_name, inputs)

    path = CACHE_DIR / agent_name / f"{key}.json"

    if path.is_file():

        try:

            cached = json.loads(path.read_text())

            age = time.time() - cached["created_at"]

            if (
                cached["key"] == key
                and 0 <= age < CACHE_TTL
            ):

                result = schema.model_validate(
                    cached["result"]
                )

                print(
                    f"[CHECKPOINT HIT] {agent_name}",
                    flush=True
                )

                return result

        except Exception:

            print(
                f"[CHECKPOINT INVALID] {agent_name}",
                flush=True
            )

    print(
        f"[CHECKPOINT MISS] {agent_name}",
        flush=True
    )

    # Failed generations are never cached.

    result = schema.model_validate(generator())

    temporary = None

    try:

        path.parent.mkdir(
            parents=True,
            exist_ok=True,
            mode=0o700
        )

        temporary = path.with_name(
            f"{key}.{uuid4().hex}.tmp"
        )

        payload = {
            "key": key,
            "created_at": time.time(),
            "result": result.model_dump(mode="json")
        }

        with temporary.open("w", encoding="utf-8") as file:
            os.chmod(temporary, 0o600)
            json.dump(payload, file, ensure_ascii=False)

        os.replace(temporary, path)

        print(
            f"[CHECKPOINT SAVED] {agent_name}",
            flush=True
        )

    except OSError:

        logger.warning(
            "Could not save checkpoint for %s",
            agent_name
        )

    finally:

        if temporary is not None:
            temporary.unlink(missing_ok=True)

    return result
