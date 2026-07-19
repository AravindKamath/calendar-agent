# AI Calendar Scheduling Agent

> A lightweight AI-powered Google Calendar assistant built using **Python**, **Gemini**, **Pydantic**, and the **Google Calendar API**. The project is being developed incrementally to understand how modern AI agents are architected, starting from deterministic tools and gradually evolving into a conversational agent.

---

# Project Goals

This project aims to answer a simple question:

> **How can a Large Language Model safely interact with external tools such as Google Calendar?**

Instead of relying on the LLM to perform every task, the application separates responsibilities into distinct layers:

* **Gemini** understands natural language.
* **Pydantic** validates structured data.
* **Python** makes deterministic decisions.
* **Calendar Tools** interact with Google Calendar.
* **Google Calendar API** performs the actual CRUD operations.

This separation keeps the application reliable, testable, and extensible.

---

# Technology Stack

| Component              | Technology          |
| ---------------------- | ------------------- |
| Language               | Python              |
| Package Manager        | uv                  |
| LLM                    | Google Gemini       |
| Validation             | Pydantic            |
| Calendar Integration   | Google Calendar API |
| Authentication         | OAuth 2.0           |
| Environment Management | python-dotenv       |

---

# Development Roadmap

| Phase                                 | Status                                           |
| ------------------------------------- | ------------------------------------------------ |
| Phase 0 – Project Setup               | ✅ Complete                                       |
| Phase 1 – Google Calendar Integration | ✅ Complete                                       |
| Phase 2 – Structured LLM Output       | ✅ Complete                                       |
| Phase 3 – Calendar Tool Integration   | 🟡 Implemented – Final live verification pending |
| Phase 4 – Agent & Routing             | ⏳ Planned                                        |
| Phase 5 – Conversation Context        | ⏳ Planned                                        |
| Phase 6 – Safety & Reliability        | ⏳ Planned                                        |
| Phase 7 – Documentation & Cleanup     | ⏳ Planned                                        |

---

# Project Evolution

```mermaid
flowchart LR

A[Phase 0<br/>Project Setup]
-->B[Phase 1<br/>Google Calendar]

B
-->C[Phase 2<br/>Gemini + Pydantic]

C
-->D[Phase 3<br/>Calendar Tool Integration]

D
-->E[Phase 4<br/>Agent]

E
-->F[Phase 5<br/>Conversation Memory]

F
-->G[Phase 6<br/>Safety]

G
-->H[Phase 7<br/>Documentation]
```

---

# Phase 0 – Project Setup

## Objective

Create a clean project structure that separates configuration, AI logic, routing, and tools.

### Achievements

* Project initialized using **uv**
* Virtual environment configured
* `.env` support added
* Modular package structure created
* Configuration centralized

---

# Phase 1 – Google Calendar Integration

## Objective

Connect Python to Google Calendar using OAuth 2.0.

### Achievements

* Google Cloud Console project configured
* OAuth authentication implemented
* Secure token storage
* Google Calendar API connectivity established

### Architecture

```mermaid
flowchart LR

Python
-->OAuth

OAuth
-->GoogleCalendarAPI

GoogleCalendarAPI
-->UserCalendar
```

At the end of this phase, Python could communicate with Google Calendar without any AI involvement.

---

# Phase 2 – Structured LLM Output

## Objective

Teach Gemini to convert natural language into structured Python objects.

Instead of allowing the LLM to directly manipulate the calendar, Gemini produces validated structured data.

Example:

User:

> Schedule DSA tomorrow at 7 PM

↓

Gemini extracts

* Intent
* Title
* Date
* Time
* Duration

↓

Pydantic validates

↓

Python receives a strongly typed object.

### Architecture

```mermaid
flowchart LR

User

-->Gemini

Gemini

-->CalendarRequest

CalendarRequest

-->Validation

Validation

-->Python
```

### Why Structured Output?

Instead of receiving unpredictable text:

```
Maybe create an event tomorrow...
```

The application receives a deterministic object similar to:

```python
CalendarRequest(
    intent=CREATE_EVENT,
    title="DSA Practice",
    start_time=...
)
```

This makes downstream processing significantly more reliable.

---

# Phase 3 – Calendar Tool Integration

## Objective

Connect validated requests to deterministic Google Calendar operations.

This phase introduced reusable Calendar tools responsible for interacting with Google Calendar.

### Calendar Tools

* Create Event
* List Events
* Update Event
* Delete Event

These tools contain **no AI logic**.

They simply receive validated data and communicate with the Google Calendar API.

### Overall Workflow

```mermaid
flowchart TD

User

-->Gemini

Gemini

-->CalendarRequest

CalendarRequest

-->Validation

Validation

-->Router

Router

-->CreateEvent

Router

-->ListEvents

Router

-->UpdateEvent

Router

-->DeleteEvent

CreateEvent-->GoogleCalendar

ListEvents-->GoogleCalendar

UpdateEvent-->GoogleCalendar

DeleteEvent-->GoogleCalendar
```

---

## Router Responsibilities

The Router acts as the bridge between structured requests and deterministic tools.

It does **not** interpret English.

Gemini has already completed that task.

Instead, the Router:

* examines the validated intent
* selects the appropriate Calendar tool
* resolves target events when necessary
* invokes deterministic Python functions

Example:

```
Intent = CREATE_EVENT
```

↓

```
create_event()
```

```
Intent = UPDATE_EVENT
```

↓

```
resolve_event()
```

↓

```
update_event()
```

---

## Separation of Responsibilities

```mermaid
flowchart TD

UserInput

-->Gemini

Gemini

-->Parser

Parser

-->CalendarRequest

CalendarRequest

-->Router

Router

-->CalendarTools

CalendarTools

-->GoogleCalendarAPI
```

| Component           | Responsibility                             |
| ------------------- | ------------------------------------------ |
| Gemini              | Understand user intent                     |
| Parser              | Convert LLM output into structured objects |
| Pydantic            | Validate extracted data                    |
| Router              | Choose the correct tool                    |
| Calendar Tools      | Execute deterministic CRUD operations      |
| Google Calendar API | Persist calendar changes                   |

---

# Current Architecture

```mermaid
flowchart TD

User

-->CLI

CLI

-->Parser

Parser

-->Gemini

Gemini

-->StructuredOutput

StructuredOutput

-->PydanticValidation

PydanticValidation

-->Router

Router

-->CalendarTools

CalendarTools

-->GoogleCalendarAPI

GoogleCalendarAPI

-->GoogleCalendar
```

---

# Design Principles

The project follows several important engineering principles.

### Separation of Concerns

Each component has a single responsibility.

### Deterministic Tool Layer

Calendar operations never depend on AI reasoning.

### Structured Data Contracts

All AI output must pass through Pydantic validation before execution.

### Validation Before Execution

Python validates requests before any Calendar operation is performed.

### Modular Architecture

Each layer can evolve independently without affecting the others.

---

# Current Status

## Completed

* Project initialization
* Gemini integration
* OAuth authentication
* Google Calendar connectivity
* Structured output using Pydantic
* Calendar CRUD tool implementation
* Router-to-tool integration

## Pending Verification

The final live verification for Phase 3 consists of:

* Updating an existing event through a natural-language request.
* Deleting an existing event through a natural-language request.

These tests are currently pending due to the Gemini free-tier daily request limit.

---

# Next Phase

The next milestone is **Phase 4 – Agent & Routing Enhancements**.

The application currently executes a single request at a time.

Upcoming work will introduce:

* Multi-turn conversations
* Clarification questions
* Pending actions
* Short-term conversation memory
* Agent orchestration
* Smarter decision-making before invoking tools

The goal is to evolve the project from an **LLM-powered utility** into a **true conversational AI agent** while preserving deterministic execution and clean architectural boundaries.
