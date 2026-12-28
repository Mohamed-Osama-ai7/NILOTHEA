# 16. A small 3D viewer that loads only when asked

**Status:** partly replaced by 0017, 28 December 2026

**Context.** The published model has 736,916 faces, too many for ordinary phones. Museum networks are weak.

**Decision.** React Three Fiber without Drei. A visitor taps a button before the viewer or the model is downloaded. A script reduces the model to about 150,000 faces and records the changes. The engine is asked about the licence each time the file is requested.

**Alternatives.**
- Sketchfab's own viewer is ready, but it loads that company's scripts for every visitor and cannot show our statements.
- Drei adds about 100 MB of packages for helpers we hardly need.
- Stronger compression would need a decoder and a looser content policy.

**Cost.** Fine detail is lost, so the page says it must not be used for measuring or reading inscriptions. Every marked place is set by hand.

**Reconsider when** the real file has been tried on ordinary phones.

The surface is not coloured by certainty, because the model page does not say how it was captured.
