# 8. Show the cast in our own 3D viewer

**Status:** proposed, 25 December 2026

**Context.** The Egypt Centre's model of the cast is CC BY 4.0: 736,916 faces, published on Sketchfab. No scan of the original was found.

**Decision.** The owner downloads the file with their own Sketchfab account. We make a lighter copy and show it with React Three Fiber, with a still image for weak phones. Beside it, always: "1933 plaster cast, not the original", the credit, the licence and what we changed. Sketchfab's page does not say this itself, so our label is the only place a visitor learns it.

**Why.** Our own viewer can link points on the model to evidence and works without internet.

**Cost.** Reducing the file loses detail, so no measurements or inscription readings from the light copy.

**Fallback.** Sketchfab's own embedded viewer, if ours is not ready. It needs internet and shares visitor data with Sketchfab.

CesiumJS waits until a map or terrain view is in scope.
