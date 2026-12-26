# Synthetic cranial-plate example

Minimal runnable example. **Synthetic geometry only** — procedurally
generated spherical-cap shell with screw holes, not patient data, not a
medical device design, not for clinical use.

```bash
python3 examples/cranial-plate/run_all.py
```

| File | What it does |
|---|---|
| `make_plate.py` | Generate `plate.stl` from a signed-distance field |
| `febio_plate.py` | Write a simplified FEBio model (`plate.feb`); run it if `FEBIO_BIN` is set |
| `render.py` | Regenerate README figures in `docs/images/` (matplotlib) |
| `run_all.py` | Quick start: plate → pre-print check → lattice → porosity → FEBio model |

Full workflow tutorial: [`docs/tutorial-cranial.md`](../../docs/tutorial-cranial.md).
Generated files (`plate.stl`, `gyroid.stl`, `plate.feb`, `plate.log`) are
outputs, not source; regenerate them with the scripts above.
