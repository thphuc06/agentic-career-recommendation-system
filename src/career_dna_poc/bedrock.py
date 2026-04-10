from __future__ import annotations

import json

import boto3

from .config import get_settings


class BedrockExplanationClient:
    def __init__(self) -> None:
        settings = get_settings()
        self.model_id = settings.bedrock_model_id
        self.enabled = settings.use_bedrock_explanations and bool(self.model_id)
        self.client = None
        if self.enabled:
            self.client = boto3.client("bedrock-runtime", region_name=settings.aws_region)

    def generate(self, prompt: str) -> str | None:
        if not self.enabled or self.client is None or not self.model_id:
            return None
        if self.model_id.startswith("anthropic.") or self.model_id.startswith("amazon.nova"):
            return self._generate_converse(prompt)
        return self._generate_invoke(prompt)

    def _generate_converse(self, prompt: str) -> str | None:
        response = self.client.converse(
            modelId=self.model_id,
            messages=[{"role": "user", "content": [{"text": prompt}]}],
            inferenceConfig={"maxTokens": 500, "temperature": 0.2},
        )
        output = response.get("output", {})
        message = output.get("message", {})
        content = message.get("content", [])
        for block in content:
            text = block.get("text")
            if text:
                return text
        return None

    def _generate_invoke(self, prompt: str) -> str | None:
        body = json.dumps(
            {
                "inputText": prompt,
                "textGenerationConfig": {
                    "maxTokenCount": 500,
                    "temperature": 0.2,
                },
            }
        )
        response = self.client.invoke_model(modelId=self.model_id, body=body)
        payload = json.loads(response["body"].read())
        results = payload.get("results", [])
        if not results:
            return None
        return results[0].get("outputText")
