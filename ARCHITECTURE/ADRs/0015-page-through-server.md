# 15. The page asks the engine through its own server, and works without scripts

**Status:** proposed, 28 December 2026

**Context.** Visitors use phones on weak museum networks. The engine should not face the internet directly.

**Decision.** Next.js builds each page on the server and is the only caller of the engine. Questions are sent as an ordinary form. The statue drawing uses radio buttons, so it needs no script. Fonts are the visitor's own.

**Alternatives.** Calling the engine from the browser would expose it. A web font would look more distinctive, but it is another download and needs a licence check for Arabic.

**Cost.** Two programs must run. The page looks slightly different on each phone.

**Reconsider when** the 3D viewer is added. It needs scripts, so the drawing stays as the version for everyone else.
