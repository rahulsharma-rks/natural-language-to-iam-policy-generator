import json
import boto3
import re

bedrock = boto3.client(
    service_name="bedrock-runtime",
    region_name="ap-south-1"
)

MODEL_ID = "apac.anthropic.claude-3-5-sonnet-20241022-v2:0"


# -------- Extract JSON (self-healing) --------
def extract_json(text):

    text = re.sub(r"```json|```", "", text)

    match = re.search(r"\{.*", text, re.DOTALL)
    if not match:
        raise ValueError("No JSON found")

    json_str = match.group()

    # Detect truncation
    if json_str.count('"') % 2 != 0:
        raise ValueError("Truncated JSON string")

    # Fix brackets
    json_str += "}" * (json_str.count("{") - json_str.count("}"))
    json_str += "]" * (json_str.count("[") - json_str.count("]"))

    return json.loads(json_str)


# -------- Generate policy --------
def generate_policy(prompt):

    body = json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 500,
        "temperature": 0.1,
        "messages": [
            {
                "role": "user",
                "content": f"""
Generate AWS IAM policy JSON.

Return ONLY JSON.
No explanation.
Ensure valid syntax.

Requirement:
{prompt}
"""
            }
        ]
    })

    response = bedrock.invoke_model(
        modelId=MODEL_ID,
        body=body,
        contentType="application/json",
        accept="application/json"
    )

    result = json.loads(response["body"].read())
    return result["content"][0]["text"]


# -------- Retry wrapper --------
def generate_with_retry(prompt, retries=2):

    for i in range(retries + 1):
        try:
            text = generate_policy(prompt)
            return extract_json(text)
        except Exception as e:
            print(f"Retry {i+1}:", str(e))
            prompt += "\nEnsure JSON is complete and valid."

    raise Exception("Failed after retries")


# -------- Split complex prompt --------
def split_prompt(prompt):

    services = ["S3", "Lambda", "DynamoDB", "SQS", "ECS", "CloudWatch", "Secrets"]

    chunks = []
    for svc in services:
        if svc.lower() in prompt.lower():
            chunks.append(f"{prompt}. Focus only on {svc} permissions.")

    if not chunks:
        return [prompt]

    return chunks


# -------- Merge policies --------
def merge_policies(policies):

    merged = {
        "Version": "2012-10-17",
        "Statement": []
    }

    for p in policies:
        stmts = p.get("Statement", [])
        if isinstance(stmts, dict):
            stmts = [stmts]
        merged["Statement"].extend(stmts)

    return merged


# -------- Validate --------
def validate_policy(policy):

    warnings = []

    for stmt in policy.get("Statement", []):
        actions = stmt.get("Action", [])
        if isinstance(actions, str):
            actions = [actions]

        for a in actions:
            if a == "*" or a.endswith(":*"):
                warnings.append(f"Wildcard action: {a}")

        if stmt.get("Resource") == "*":
            warnings.append("Wildcard resource detected")

    return warnings


# -------- Lambda handler --------
def lambda_handler(event, context):

    try:
        body = json.loads(event.get("body", "{}"))
        prompt = body.get("prompt")

        if not prompt:
            return response(400, {"error": "Prompt required"})

        # 🔥 STEP 1: Split prompt
        chunks = split_prompt(prompt)

        policies = []

        # 🔥 STEP 2: Generate per chunk
        for c in chunks:
            policy = generate_with_retry(c)
            policies.append(policy)

        # 🔥 STEP 3: Merge
        final_policy = merge_policies(policies)

        warnings = validate_policy(final_policy)

        return response(200, {
            "generated_policy": final_policy,
            "warnings": warnings
        })

    except Exception as e:
        return response(500, {
            "error": str(e),
            "message": "Try simplifying input"
        })


def response(code, body):
    return {
        "statusCode": code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(body)
    }