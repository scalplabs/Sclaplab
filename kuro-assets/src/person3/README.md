# person3: people with a scan-based head, real skin layers, single hairs and sewn clothes

Work in progress. Needs numpy, scipy, numba, pillow and, for pictures, bpy (Blender 5). Uses `../person2` for body, hands, shoes, motion and GLB writing.

- `gnm.py`, `face.py`: head shape (sampled from the scan model, then `reface()` gives each person their own eyes, nose, jaw, ears), 9 expressions
- `skin.py`: `bake(V, cfg, out, size)` paints colour, height and gloss: melanin, blood, pores, lines, beard, eyelid fold, brow tint. Age with `age`, `circles`, `freckle`, `moles`
- `hairs.py`: `Scalp`, `settle` (hanging guides), `comb` (short hair), `fill`, `woman()`, `man()`, `brows`, `lashes`
- `gar.py`, `wear.py`, `dress.py`: flat cloth pieces, sewing, cloth solver; `python dress.py <w|m> rest`, then `sim`
- `weave.py`: knit, denim, wool pictures on the flat pieces
- `p3.py <w|m>`: builds the GLB. `film.py`: the same person in Blender with every hair. Output folder: `P3_OUT`

Licences: `gnm_head_v3.npz`, `identity_decoder_model.npz`, `expression_decoder_model.npz`, `head_sparse_68.txt` come from Google GNM (https://github.com/google/gnm), Apache License 2.0, repacked as plain arrays; text in `licenses/GNM_LICENSE.txt`. Body, hands and shoes: MakeHuman, CC0. Motion: CMU motion capture database.
