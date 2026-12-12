import json
import os
from google import genai
from pydantic import BaseModel, Field


class CodeAuditResult(BaseModel):
    time_complexity: str = Field(description="Big-O time complexity, e.g. O(n log n)")
    space_complexity: str = Field(description="Big-O space complexity, e.g. O(n)")
    complexity_explanation: str = Field(description="Concise explanation of why those complexities apply")
    edge_cases: list[str] = Field(description="Up to 4 tricky inputs or edge cases to test")
    optimization_tip: str = Field(description="One concrete improvement for speed, readability, or safety")


def handler(event, context):
    if event.get("httpMethod") == "OPTIONS":
        return {
            "statusCode": 200,
            "headers": {
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Headers": "Content-Type",
                "Access-Control-Allow-Methods": "POST, OPTIONS",
            },
            "body": "",
        }

    try:
        payload = json.loads(event.get("body") or "{}")
        code = (payload.get("code") or "").strip()
        language = (payload.get("language") or "Python").strip()

        if not code:
            return {
                "statusCode": 400,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "Please provide a code snippet to analyze."}),
            }

        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            return {
                "statusCode": 500,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "Missing GEMINI_API_KEY environment variable."}),
            }

        client = genai.Client(api_key=api_key)
        prompt = (
            f"Analyze this {language} code snippet as a senior software engineer.\n"
            f"Focus on accurate Big-O analysis, realistic edge cases, and practical fixes.\n\n"
            f"Code:\n```{language.lower()}\n{code}\n```"
        )

        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": CodeAuditResult,
            },
        )

        raw_text = (getattr(response, "text", None) or "").strip()
        if not raw_text and getattr(response, "parsed", None) is not None:
            parsed = response.parsed
            raw_text = parsed.model_dump_json() if hasattr(parsed, "model_dump_json") else json.dumps(parsed)

        if not raw_text:
            return {
                "statusCode": 500,
                "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
                "body": json.dumps({"error": "Model returned an empty response."}),
            }

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": "application/json",
                "Access-Control-Allow-Origin": "*",
            },
            "body": raw_text,
        }

    except Exception as exc:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json", "Access-Control-Allow-Origin": "*"},
            "body": json.dumps({"error": str(exc)}),
        }
