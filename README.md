# CodePlus AI

A serverless web tool built with **Python**, **Pydantic**, and the **Google GenAI SDK** to analyze code time/space complexity, surface edge cases, and suggest optimizations.

## Features
- Evaluates Big-O time and space complexity across languages (Python, C++, JavaScript).
- Enforces structured JSON output using a Pydantic schema.
- Identifies edge cases and suggests practical improvements.

## Environment Variables
- `GEMINI_API_KEY`: Your Google AI Studio API key.

## Deployment
1. Push the repository to GitHub.
2. Import the repository into Netlify.
3. Add `GEMINI_API_KEY` in Netlify environment variables and deploy.