# person3: people with a scan-based head, real skin layers, single hairs and sewn clothes

Models: `../../glb/ka_person3_woman.glb`, `../../glb/ka_person3_man.glb` (45 clips, same clip and bone names as `ka_person2_*`, metres, y up; `*_real` walks and runs stay in place, move the root at the clip's `speed_mps`). Face shapes: smile, angry, sad, surprised, crying, flinch, blink, jaw, pucker. `foldNN` shapes carry the cloth folds and are keyed in every clip. The GLB has hair strips; for every single hair, fluff and skin that lets light in use the .blend made by `film.py blend <w|m> out.blend`.

Needs numpy, scipy, numba, pillow and, for pictures, bpy (Blender 5). Uses `../person2` for body, hands, shoes, motion and GLB writing.

- `gnm.py`, `face.py`: head shape (sampled from the scan model, then `reface()` gives each person their own eyes, nose, jaw, ears), 9 expressions
- `skin.py`: `bake(V, cfg, out, size)` paints colour, height and gloss: melanin, blood, pores, lines, beard, eyelid fold, brow tint. Age with `age`, `circles`, `freckle`, `moles`
- `hairs.py`: `Scalp`, `settle` (hanging guides), `comb` (short hair), `fill`, `woman()`, `man()`, `brows`, `lashes`
- `gar.py`, `wear.py`, `dress.py`: flat cloth pieces, sewing, cloth solver; `python dress.py <w|m> rest`, then `sim`
- `weave.py`: knit, denim, wool pictures on the flat pieces
- `p3.py <w|m>`: builds the GLB. `film.py`: the same person in Blender with every hair. Output folder: `P3_OUT`

- `mz.py`, `mzd.py`, `hand.py`, `bag.py`: the third person, `../../glb/ka_person3_mz.glb`, key `z`: an invented woman in her mid twenties with see-through bangs, curled low pony tail, peach make-up, short wool jacket, box-pleated skirt over opaque shorts, tights and boots. `hand.py` paints nails, creases and tendons. Her bag is its own file, `../../glb/ka_prop_mz_shoulder_bag.glb`: parent it to the chest at the left shoulder joint

Licences: `gnm_head_v3.npz`, `identity_decoder_model.npz`, `expression_decoder_model.npz`, `head_sparse_68.txt` come from Google GNM (https://github.com/google/gnm), Apache License 2.0, repacked as plain arrays; text in `licenses/GNM_LICENSE.txt`. Body, hands and shoes: MakeHuman, CC0. Motion: CMU motion capture database.
