# 🔐 AI-Powered AWS IAM Policy Generator

![AWS](https://img.shields.io/badge/AWS-Serverless-orange)
![Bedrock](https://img.shields.io/badge/AI-Amazon%20Bedrock-blue)
![Python](https://img.shields.io/badge/Python-3.x-green)
![License](https://img.shields.io/badge/License-MIT-lightgrey)

Generate **AWS IAM policies from natural language** using a fully serverless architecture powered by Amazon Bedrock.

---

## 🚀 Project Overview

This system converts plain English requirements into structured IAM policies using AI.

It leverages core AWS services to build a scalable, serverless workflow:

* **AWS Lambda** → Backend logic
* **Amazon API Gateway (HTTP POST)** → API layer
* **Amazon Bedrock** → AI model for policy generation
* **Amazon S3** → Frontend hosting
* **Amazon CloudWatch** → Monitoring & logging

---

## 🏗️ Architecture

```id="arch123"
User (Browser UI - S3 Hosted)
        ↓
API Gateway (HTTP POST)
        ↓
AWS Lambda (Python Backend)
        ↓
Amazon Bedrock (Claude Model)
        ↓
IAM Policy JSON + Warnings
        ↓
CloudWatch Logs (Monitoring)
```

---

## ⚙️ AWS Services Used

### 🧠 Amazon Bedrock

* Used for natural language → IAM policy generation
* Model: Claude 3.5 Sonnet
* Ensures structured JSON output

---

### ⚡ AWS Lambda

* Core backend execution layer
* Handles:

  * Prompt processing
  * Retry logic
  * JSON correction
  * Policy merging
  * Security validation

---

### 🌐 API Gateway (HTTP API)

* Exposes POST endpoint: `/generate-policy`
* Handles:

  * Request routing
  * CORS configuration
  * Integration with Lambda

---

### 🪣 Amazon S3

* Hosts static frontend (`index.html`)
* Enables lightweight UI access via browser

---

### 📊 Amazon CloudWatch

* Logs Lambda execution
* Tracks:

  * Errors
  * Retries
  * Performance bottlenecks

---

## ✨ Features

* Natural language → IAM policy conversion
* Multi-service request handling (S3, Lambda, DynamoDB, etc.)
* Intelligent:

  * Prompt splitting
  * Policy merging
  * Retry mechanism
* Self-healing JSON parsing
* Built-in security warnings:

  * Wildcard actions
  * Wildcard resources

---

## 📁 Project Structure

```id="struct456"
.
├── index.html          # Frontend (S3 hosted UI)
├── lambda_function.py  # AWS Lambda backend
```

---

## 🧪 Example

### Input

```id="inp789"
Allow EC2 instances to read from S3 bucket project-data and write logs to CloudWatch
```

### Output (Simplified)

```json id="out321"
{
  "Version": "2012-10-17",
  "Statement": [...]
}
```

### Warnings

```id="warn654"
⚠ Wildcard resource detected
⚠ Over-permissive access found
```

---

## 🛠️ Deployment Steps

### 1. Backend Setup (Lambda)

* Create Lambda function (Python 3.x)
* Upload `lambda_function.py`
* Attach IAM role with:

  * `bedrock:InvokeModel`
  * CloudWatch logging permissions

---

### 2. API Gateway Setup

* Create HTTP API
* Add POST route: `/generate-policy`
* Integrate with Lambda
* Enable CORS

---

### 3. Frontend Deployment (S3)

* Upload `index.html` to S3 bucket
* Enable static website hosting
* Update API endpoint in JS:

```javascript id="api999"
fetch("https://<api-id>.execute-api.<region>.amazonaws.com/generate-policy")
```

---

## 🔐 Security Considerations

* Generated policies should be manually reviewed
* Warnings highlight risky permissions
* Avoid blindly applying wildcard policies in production

---

## ⚠️ Limitations

* AI-generated output may require refinement
* Complex inputs may increase latency
* Service detection is keyword-based

---

## 🧠 Future Enhancements

* IAM policy optimization engine
* Fine-grained least-privilege suggestions
* UI improvements (history, editing)
* Policy simulation integration
* Support for SCPs & permission boundaries

---

## 📜 License

MIT License

---

## 👨‍💻 Author

Built as a real-world cloud + AI integration project demonstrating:

* Serverless architecture design
* AI-driven automation
* IAM security awareness

