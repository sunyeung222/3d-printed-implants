# Evidence "research object" field — design (not yet applied to data)

Status: design only. `data/evidence.csv` is unchanged by this document.
Applying it is a schema change: it needs a separate decision, a
data-dictionary row, a validator rule, and a backfill pass over every
evidence row before the column ships.

## Why

`data/evidence.csv` describes what was studied only in free text
(`device_or_material`, plus `study` / `anatomy`). A reader cannot filter
"evidence about implants that stay in the body" from "evidence about
printed anatomical models or surgical guides used during an operation"
without reading every row. Those are different claims with different
risk and regulatory meaning, so the distinction belongs in a controlled
field, not in prose.

## Proposed fields

| Field | Type | Required | Meaning |
|---|---|---|---|
| `evidence_object_type` | controlled vocabulary (below) | yes, once applied | What kind of object the study actually investigated |
| `evidence_object_detail` | short free text | no | Normalised name of the object as studied (e.g. `porous titanium interbody cage`), kept close to the paper's own wording |

`evidence_object_detail` is optional companion text; the filterable
signal is `evidence_object_type`. Neither field replaces
`device_or_material`, which stays as the source-faithful description.

## Controlled vocabulary for `evidence_object_type`

| Value | 中文 | Definition |
|---|---|---|
| `implant` | 植入物 | A printed device intended to remain in the body after the procedure (cage, plate, prosthesis, mesh, dental implant, etc.), whether patient-specific or off-the-shelf |
| `printed_model` | 打印模型 | A printed anatomical model, replica, phantom or rehearsal/planning model that is not implanted and does not itself guide a cut or drill |
| `surgical_guide` | 手术导板 | A printed guide, template, jig or splint-like aid used intra-operatively to position a cut, drill, screw or implant, then removed |
| `other` | 其他 | Anything else: material coupons and bench specimens, software/workflow studies, mixed reviews spanning several object types, and objects that fit none of the above |

## Decision rules

Apply in order; stop at the first rule that matches the study's
**primary investigated object** (the thing whose performance or outcome
the paper measures), not every object mentioned.

1. **Stays in the body?** If the measured object is implanted and
   intended to remain after wound closure, use `implant` — even if a
   printed guide or model was also used to place it.
2. **Guides the operation, then removed?** If the measured object
   positions a cut/drill/screw/implant during surgery and is removed,
   use `surgical_guide` — even though an implant is the end result.
   Accuracy-of-guide-placement studies are `surgical_guide`, not
   `implant`.
3. **Model only?** If the measured object is an anatomical model,
   replica or phantom used for planning, rehearsal, education or
   fit-checking outside the body, use `printed_model`.
4. **Otherwise `other`.** Bench specimens/coupons, material or process
   characterisation with no device, software-only studies, and reviews
   or meta-analyses that pool several object types without a single
   primary object are `other`; say why in `evidence_object_detail`
   (e.g. `mixed: models, guides, splints and implants`).
5. **Comparator does not decide.** A printed implant compared against a
   conventional (non-printed) implant is still `implant`; a printed
   guide compared against freehand technique is still
   `surgical_guide`.
6. **Do not guess.** If the title/abstract/`device_or_material` do not
   establish the object type, do not infer it from the anatomy or the
   journal. Mark the row for source re-checking during backfill; until
   then it must not be silently forced into `implant`. (Open question
   for the maintainer: add an explicit `unknown` value for this case
   instead of overloading `other`, mirroring the dataset's existing
   `unknown` convention.)

## Examples (from current `data/evidence.csv` rows)

| Study (short) | `device_or_material` as recorded | `evidence_object_type` | Rule |
|---|---|---|---|
| Comparison of lumbar interbody fusion with 3D-printed porous titanium cage vs PEEK cage (meta-analysis) | 3D-printed porous titanium cage vs PEEK cage | `implant` | 1, 5 |
| Accuracy of 3D printed tooth-supported implant surgical guides by region | 3D printed tooth-supported implant surgical guides (instrumentation, not the implant itself) | `surgical_guide` | 2 |
| Accuracy of metallic-sleeved vs sleeve-free surgical guides in static computer-assisted implant surgery | metallic-sleeved vs sleeve-free 3D-printed surgical guides (instrumentation, not the implant itself) | `surgical_guide` | 2 |
| Meta-analysis of 3D printing applications in traumatic fractures | 3D printing-assisted surgery (printed anatomical models) | `printed_model` | 3 |
| New classification of 3D printing technologies for patient-specific craniomaxillofacial surgery (review) | 3D-printed contour models, guides, splints and implants | `other` | 4 (mixed) |

## Backfill and validation plan (when approved)

1. Add the two columns to `data/evidence.csv` and matching rows to
   `data/data-dictionary.csv` (allowed values, `unknown` semantics,
   source requirement: value must be derivable from the cited source).
2. Extend `scripts/validate.py`: `evidence_object_type` must be one of
   the controlled values; empty is an error once backfill completes.
3. Backfill row by row from `study` + `device_or_material` first, then
   re-check the source for every row the rules leave ambiguous; record
   the ambiguous count instead of guessing.
4. Report the resulting distribution (implant / printed_model /
   surgical_guide / other) in the changelog of the release that ships
   the column, so readers can see how much of the evidence base is
   about implants proper.
