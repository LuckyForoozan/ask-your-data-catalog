# Ask-Your-Data-Catalog

An AI agent that answers questions about datasets, such as "which dataset has financial sentiment and who owns it?".
It pulls dataset metadata (descriptions, owners, tags, columns) from a self-hosted DataHub catalog.
The same agent runs on a closed model (Gemini) and a self-hosted open model (Qwen via Ollama).
PostHog logs every query with its model, latency, tokens, answer and correctness.
A PostHog dashboard compares accuracy, speed and token usage per model over 20 test questions.

## Architecture
| Icon | Technology | Role |
|---|---|---|
| <img src="https://cdn.simpleicons.org/python/3776AB" width="28"> | Python 3.14 | Agent, loader and evaluation code |
| 🗂️ | DataHub | Self-hosted metadata catalog (descriptions, owners, tags) |
| <img src="https://cdn.simpleicons.org/docker/2496ED" width="28"> | Docker | Runs DataHub locally |
| <img src="https://cdn.simpleicons.org/googlegemini/8E75B2" width="28"> | Gemini API | Closed model (gemini-3.5-flash-lite) |
| 🧠 | Qwen2.5-1.5B | Open, pre-trained model |
| <img src="https://cdn.simpleicons.org/ollama/000000" width="28"> | Ollama | Serves Qwen on my own machine (self-hosted) |
| <img src="https://cdn.simpleicons.org/posthog/F9BD2B" width="28"> | PostHog | Logs queries and compares models on a dashboard |
| <img src="https://cdn.simpleicons.org/github/181717" width="28"> | GitHub Codespaces | Development environment |

```mermaid
flowchart LR
    A[questions.json<br/>20 test questions] --> B[agent.py]
    B -->|search_catalog tool| C[(DataHub<br/>Docker quickstart)]
    C -->|metadata| B
    B <-->|closed model| D[Gemini API<br/>gemini-3.5-flash-lite]
    B <-->|self-hosted model| E[Ollama<br/>Qwen2.5-1.5B]
    B -->|events: model, latency,<br/>tokens, answer, correct| F[PostHog<br/>dashboard]
    G[load_catalog.py<br/>catalog.json] -->|ingest| C

    classDef data fill:#1e3a8a,stroke:#0f172a,color:#ffffff,stroke-width:2px
    classDef agent fill:#4c1d95,stroke:#0f172a,color:#ffffff,stroke-width:2px
    classDef model fill:#065f46,stroke:#0f172a,color:#ffffff,stroke-width:2px
    classDef track fill:#9a3412,stroke:#0f172a,color:#ffffff,stroke-width:2px
    classDef input fill:#374151,stroke:#0f172a,color:#ffffff,stroke-width:2px
    class A,G input
    class B agent
    class C data
    class D,E model
    class F track
```

## Technologies

- Python
- DataHub (metadata catalog, run with Docker)
- Docker
- Gemini API (gemini-3.5-flash-lite, closed model)
- Ollama + Qwen2.5-1.5B (open, self-hosted model)
- PostHog (analytics and dashboard)
- GitHub Codespaces (development environment)

 ## Results (20 test questions, 19 auto-graded)

| Model | Accuracy | Avg latency |
|---|---|---|
| gemini-3.5-flash-lite (closed) | 19/19 | ~0.9 s |
| qwen2.5:1.5b (self-hosted) | 9/19 | ~8 s |

![PostHog dashboard]

<img width="1280" height="808" alt="image" src="https://github.com/user-attachments/assets/d26e13e0-a399-4d68-a067-aa213570cf17" />



