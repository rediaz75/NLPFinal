# Netlify Functions: Facts and Why We Don't Use Them

Sources:
- https://docs.netlify.com/build/functions/overview/
- https://docs.netlify.com/build/functions/get-started/
- https://docs.netlify.com/build/functions/lambda-compatibility/
- https://docs.netlify.com/build/functions/configuration/

## Languages
- The Get Started page offers **TypeScript** and **JavaScript** tabs. The **Go** tab says: "To write functions in Go, use the Lambda-compatible functions API."
- Lambda compatibility mode: "Lambda compatibility mode is deprecated. As of **July 1, 2027**, deploys containing functions in this mode will no longer be accepted."
- **Python is not a Functions language.** Edge Functions run on Deno (TS/JS).

## Default limits (configuration page)
| Limit | Value |
|-------|-------|
| Memory | 1024 MB (configurable 1024–4096 MB) |
| Synchronous execution limit | 60 seconds |
| Scheduled execution limit | 30 seconds |
| Background execution limit | 15 minutes |
| Buffered request/response payload | 6 MB |
| Streamed response payload | 20 MB |

## Decision
The app has **no functions**. All NLP runs in the build (Python) or in the browser (Pyodide). If a function is ever proposed, escalate to the orchestrator: it breaks the locked architecture.
