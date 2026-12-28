# 2. One application, no background worker yet

**Status:** proposed, 25 December 2026

**Context.** The directive asks for a modular monolith with a small background worker.

**Decision.** Keep one Python application with clear internal parts. Import runs as a command. **Leave out the background worker and Redis for the first slice.** This departs from the directive, so it needs the owner's approval.

**Why.** Importing a few dozen records takes a moment, and no other long job exists yet.

**Cost.** Long jobs cannot run inside the application until a worker is added.

**Reconsider when** the first long job arrives, such as 3D conversion, bulk import or model processing.
