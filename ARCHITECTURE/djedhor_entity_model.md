# Djedhor entity and relationship model

Checked 25 December 2026. Source keys are in `../RESEARCH/references.md`. Conflicting values are in `../RESEARCH/discrepancy_register.csv`.

## The records

Nine records for objects and models. None may be merged with another.

| Id | What it is | Kind | Number |
|---|---|---|---|
| `ent_je46341` | Healing statue of Djedhor, as registered in Cairo: figure and base together | Original | Cairo JE 46341 |
| `ent_je46341_statue` | Its figure, one block with the Horus stela | Original, part | none of its own |
| `ent_je46341_socle` | Its separate base with two linked basins | Original, part | none of its own |
| `ent_cast_1933` | Plaster cast of the whole monument, reunited in Swansea | Replica | W302 and W302a; earlier Wellcome A129212, R77/1935 |
| `ent_cast_1933_statue` | Cast of the figure | Replica, part | W302a |
| `ent_cast_1933_base` | Cast of the base | Replica, part | W302 |
| `ent_oim_e10589` | Statue base of Djedhor in Chicago. The statue on it is missing | Original, **separate monument** | OIM E10589 (printed "OIM 10589" in its catalogue) |
| `ent_cairo_4_6_19_1` | Headless standing statue holding a shrine | Original, **separate object** | Cairo 4/6/19/1 |
| `ent_model_w302` | 3D model of the reunited cast | Digital model | Sketchfab 6d103e81… |

Daressy says figure and base are two separate pieces [DAR]. That is why they are recorded as parts, each with its own measurements.

```mermaid
flowchart TB
  subgraph Cairo original
    J[JE 46341] 
    JS[Figure] -->|part of| J
    JB[Base] -->|part of| J
  end
  subgraph 1933 plaster cast, Swansea
    C[Reunited cast]
    CS[W302a figure] -->|part of| C
    CB[W302 base] -->|part of| C
  end
  M[3D model] -->|shows| C
  C ==>|cast of| J
  CS ==>|cast of| JS
  CB ==>|cast of| JB
  O[Chicago base OIM E10589] -.->|probably same monument| T[Cairo torso 4/6/19/1]
  O --- |same person, not the same object| J
```

## Kinds of link

| Kind | Meaning | Used for | Never implies |
|---|---|---|---|
| **Identity** | Two records concern one physical thing | Chicago base and torso, **probable only** | A merge |
| **Component** | One physical piece belongs to a larger object | Figure and base of JE 46341; W302a and W302 | That a piece from another record fits |
| **Replica** | A physical copy made from an original | The 1933 cast | Ancient date, stone material or findspot |
| **Representation** | A digital record of a thing | The 3D model shows the cast | A scan of the original |
| **Association** | Shared person, place, owner or history | Same Djedhor, Athribis, Wellcome collection | Physical connection |

**Uncertainty is not a kind of link.** Any link can be supported, probable, rejected or unknown. Keeping the two apart lets us say "component link, rejected" for the Chicago base.

## The links

| From | Link | To | Status | Source |
|---|---|---|---|---|
| Figure of JE 46341 | component of | JE 46341 | Supported | [DAR] p. 113; [JR] p. 2 |
| Base of JE 46341 | component of | JE 46341 | Supported | [DAR] p. 113; [JR] p. 2 |
| 1933 cast | replica of | JE 46341 | Supported | [EC]; [EC-N] |
| W302a, W302 | components of | 1933 cast | Supported | [EC] |
| 3D model | represents | 1933 cast | Supported | [EC] fig. 4 links to this model |
| Chicago base | same monument as | Cairo torso | **Interpretation, probable** | [EC]: "In all probably" |
| Chicago base | component of | JE 46341 | **Rejected** | JE 46341 has its own base [DAR]; Chicago speaks of "another statue" in Cairo [OIMP] |
| JE 46341, Chicago base, torso | associated with | Djedhor | Supported | [EC]; [OIMP] |
| JE 46341 | found at | Tell Atrib, Benha | Supported | [DAR]; [JR]; [CM] |
| Chicago base | came from | Athribis | Not established by us | Its texts name Athribis [OIMP], but it was bought from a dealer [EC-N]. A findspot is not given |
| JE 46341 | mentions | another "saviour-statue" in the necropolis | Supported | Inscription quoted in [EC] |
| That statue | same as | Chicago monument | **Unknown** | No source we opened settles it |

## The cast through time

| Date | Event | Source |
|---|---|---|
| 1933 | Made by the Cairo Museum for Henry Wellcome | [EC] |
| 1935 | Later Wellcome number R77/1935 (the year is part of the number) | [EC] |
| 1964 | Transferred to University College London | [EC], [EC-N] |
| By 1971 | Figure at the Petrie Museum, base in Swansea | [EC] |
| September 2021 | Petrie Museum announces the gift of the figure | [EC] |
| 29 November 2022 | Figure reaches the Egypt Centre and rejoins its base | [EC] |

## Rules that prevent mistakes

1. Facts do not travel across a replica link. The cast is plaster, made in 1933. It is not granite and was not found at Athribis.
2. Measurements attach to the part that was measured.
3. The 3D model is never evidence for the size, stone or condition of the original.
4. A probable link is always shown with the word "probable".
5. "Athribis" alone is never enough to link a place. The Benha and Sohag sites have separate records.
