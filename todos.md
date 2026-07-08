# Calendar Agent — Project Roadmap

## Phase 0 — Project Setup

- [x] Initialize the uv project
- [x] Create the folder structure
- [x] Install initial dependencies
- [x] Create environment configuration files
- [x] Create .gitignore
- [x] Verify the project runs

## Phase 1 — Google Calendar Integration

- [x] Configure Google OAuth
- [x] Authenticate with Google Calendar
- [x] List upcoming events
- [x] Create an event without using an LLM

## Phase 2 — Structured LLM Output

- [x] Connect to the Gemini API
- [ ] Create Pydantic schemas
- [ ] Extract structured event data from natural language
- [ ] Handle missing information

## Phase 3 — Calendar Tools

- [ ] Create event tool
- [ ] List events tool
- [ ] Update event tool
- [ ] Delete event tool

## Phase 4 — Agent and Routing

- [ ] Classify user intent
- [ ] Route requests to the correct workflow
- [ ] Connect structured LLM output to calendar tools
- [ ] Return useful responses

## Phase 5 — Conversation Context

- [ ] Maintain lightweight in-memory state
- [ ] Resolve references such as "it" and "that event"
- [ ] Support follow-up commands

## Phase 6 — Safety and Reliability

- [ ] Ask for missing required information
- [ ] Confirm destructive operations
- [ ] Handle API errors
- [ ] Prevent duplicate actions
- [ ] Validate timezone handling

## Phase 7 — Documentation and Reflection

- [ ] Complete README
- [ ] Add an architecture diagram
- [ ] Document example conversations
- [ ] Document limitations
- [ ] Explain how the project can evolve
