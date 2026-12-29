# Adding a museum object

No page code is needed. The Met and the Cleveland Museum of Art have a reader today.

1. **Receive the open record.** The number is the one in the object's web address. A record not marked open is refused, and an earlier copy is never replaced.

   ```
   uv run python -m nilothea.onboarding.museums met 546037
   ```

2. **Decide.** Copy a file in `objects/` and fill it in: `nature` (original or cast) and why, the day you checked the rights, a label in all six languages, and the names people use. `called` holds short words such as "the stela"; they mean this object only on its own page.
3. **Check.** `uv run pytest` refuses missing languages, a name used twice, or a number already in the collection.
4. **Restart the engine.** The object now has a page, ready questions, a place on the time line, a gap list and an export.

| Folder or file | Content |
|---|---|
| `received/` | Museum records as they came, CC0. Do not edit them |
| `objects/` | One file of human decisions per object |
| `wording.yaml` | Our sentence for each property and language |

Neither museum supports or has checked this project. Their pictures are not included.
