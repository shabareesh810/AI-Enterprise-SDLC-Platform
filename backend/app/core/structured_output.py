import json
import time

from pydantic import ValidationError

from app.core.llm import llm


def generate_structured(
    schema,
    system_prompt,
    user_prompt,
    agent_name,
    max_tokens=3000,
    max_attempts=3,
    model=None,
    sleep_fn=time.sleep
):
    model = llm if model is None else model

    schema_text = json.dumps(
        schema.model_json_schema(),
        separators=(",", ":")
    )

    base_prompt = (
        user_prompt
        + "\n\nREQUIRED JSON SCHEMA:\n"
        + schema_text
        + "\nReturn one complete JSON object."
        + "\nInclude every required field."
        + "\nKeep all descriptions concise."
    )

    client = model.bind(
        temperature=0.1,
        max_completion_tokens=max_tokens,
        response_format={"type": "json_object"}
    )

    feedback = ""
    last_error = None

    for attempt in range(1, max_attempts + 1):

        try:
            print(
                f"{agent_name}: attempt "
                f"{attempt}/{max_attempts}",
                flush=True
            )

            response = client.invoke([
                ("system", system_prompt),
                ("human", base_prompt + feedback)
            ])

            data = json.loads(response.content)

            result = schema.model_validate(data)

            print(
                f"{agent_name}: validation passed",
                flush=True
            )

            return result

        except Exception as error:

            last_error = error
            status = getattr(error, "status_code", None)

            if isinstance(error, ValidationError):
                details = [
                    {
                        "field": ".".join(
                            str(part)
                            for part in item["loc"]
                        ),
                        "error": item["msg"]
                    }
                    for item in error.errors()[:8]
                ]

                feedback = (
                    "\nCorrect these validation errors: "
                    + json.dumps(details)
                )

            elif isinstance(error, json.JSONDecodeError):
                feedback = (
                    "\nPrevious JSON was invalid. "
                    "Return a complete JSON object."
                )

            elif status == 429:
                feedback = ""

            elif status in (408, 500, 502, 503, 504):
                feedback = ""

            else:
                raise RuntimeError(
                    f"{agent_name} failed: "
                    f"{type(error).__name__}"
                ) from error

            print(
                f"{agent_name}: attempt failed - "
                f"{type(error).__name__}",
                flush=True
            )

            if feedback:
                print(feedback, flush=True)

            if attempt < max_attempts:
                sleep_fn(60 if status == 429 else 2)

    raise RuntimeError(
        f"{agent_name} failed after "
        f"{max_attempts} attempts"
    ) from last_error
