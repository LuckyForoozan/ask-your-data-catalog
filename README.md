# Ask-Your-Data-Catalog

An AI agent that answers questions about datasets, such as "which dataset has financial sentiment and who owns it?".
It pulls dataset metadata (descriptions, owners, tags, columns) from a self-hosted DataHub catalog.
The same agent runs on a closed model (Gemini) and a self-hosted open model (Qwen via Ollama).
PostHog logs every query with its model, latency, tokens, answer and correctness.
A PostHog dashboard compares accuracy, speed and token usage per model over 20 test questions.

## Architecture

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

![python](https://img.shields.io/badge/python-3.14-3776AB?logo=python&logoColor=white)
![DataHub](https://img.shields.io/badge/catalog-DataHub-1e3a8a)
![Docker](https://img.shields.io/badge/container-Docker-2496ED?logo=docker&logoColor=white)
![Gemini](https://img.shields.io/badge/closed%20model-gemini--3.5--flash--lite-065f46)
![Qwen](https://img.shields.io/badge/open%20model-Qwen2.5--1.5B-4c1d95)
![Ollama](https://img.shields.io/badge/served%20with-Ollama-374151)
![PostHog](https://img.shields.io/badge/analytics-PostHog-9a3412)
![Codespaces](https://img.shields.io/badge/dev-GitHub%20Codespaces-24292e?logo=github&logoColor=white)

 ## Results (20 test questions, 19 auto-graded)

| Model | Accuracy | Avg latency |
|---|---|---|
| gemini-3.5-flash-lite (closed) | 19/19 | ~0.9 s |
| qwen2.5:1.5b (self-hosted) | 9/19 | ~8 s |

![PostHog dashboard]

<img width="1280" height="808" alt="image" src="https://github.com/user-attachments/assets/d26e13e0-a399-4d68-a067-aa213570cf17" />

## Model types compared

The categories overlap: "pre-trained" is how a model is built, "closed vs open" is who controls the weights, and "self-hosted vs API" is where it runs.

| | Pre-trained | Closed model | Open model | Self-hosted |
|---|---|---|---|---|
| Meaning | Trained on large general data before any task-specific use; every model here is one | Weights are private, used only through a vendor API | Weights are published and can be downloaded | You run the model on your own machine or server |
| In this project | Gemini and Qwen | gemini-3.5-flash-lite | Qwen2.5-1.5B | Qwen via Ollama |
| Quality (my test) | n/a | 19/19 | 9/19 | 9/19 (same model) |
| Speed (my test) | n/a | ~0.9 s per answer | ~8 s per answer (CPU only) | ~8 s per answer |
| Cost | n/a | Free tier, then pay per token | Free to download | No per-token fee, but you pay for hardware and RAM |
| Privacy | n/a | Data is sent to the vendor | Depends on where it runs | Data stays on your machine |

**Takeaway:** the small self-hosted model was much less accurate and slower on a CPU, but it is free to run and keeps data local. The closed model was accurate and fast with no setup, but sends every question to a vendor and has rate limits on the free tier.

## DataHub vs Atlan (from their docs)

| | DataHub | Atlan |
|---|---|---|
| Type | Open source (Apache 2.0), self-hosted or DataHub Cloud | Commercial platform |
| Positioning | Open-source AI data catalog for discovery, governance and observability | "Context layer for AI" that connects metadata, lineage and business knowledge |
| Getting metadata in | Ingestion recipes, CLI and Python SDK (I used the Python emitter) | Crawls metadata automatically from connected tools |
| APIs | GraphQL, OpenAPI, Python and Java SDKs | API-driven, with an API for developers |
| AI agents | MCP server and an open-source analytics agent | MCP access to governed context |
| Cost and setup | Free; I ran it locally with Docker (needs 8 GB+ RAM) | Paid; I did not run it |

**Why DataHub here:** it is free, runs locally, and its Python SDK made it easy to load my datasets and query them from the agent. Atlan looks stronger for large teams that want automatic crawling and managed governance, but I only compared it through its documentation.

Sources: [docs.datahub.com](https://docs.datahub.com/docs/introduction), [docs.atlan.com](https://docs.atlan.com/get-started/what-is-atlan)



