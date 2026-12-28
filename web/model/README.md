# The model shown on the page

`npm run model -- ../djedher_the_saviour_w302_combined.glb` writes these files here from the owner's download, which it only reads:

- `ent_model_w302.glb`: every face and the full photograph, packed smaller
- `ent_model_w302.light.glb`: a lighter copy for phones
- `ent_model_w302.json`: checksums, and what we changed

`ent_model_w302.points.json` is optional and written by hand. It ties a place on the model to a statement:

```json
[{ "claim": "clm_je_stela", "at": [0.1, 0.2, 0.6] }]
```

To find `at`, start the page with `npm run dev`, open the model and click a place on it. Someone who knows the statue should check every point.

`ent_model_w302.water.json` holds the paths of the water: `node scripts/water.mjs model/ent_model_w302.glb model/ent_model_w302.water.json`.
The pictures in `public/stills/` come from `scripts/stills.mjs` and the places in `lib/stops.ts`. Make all three again when the model changes.
Places are measured with the middle of the model at 0,0,0 and a radius of 1.
