# Country grandmother on the mobility scooter (`ka_person2_country_grandma`)

An invented woman in her eighties, 1.48 m tall with her hair. Same 56 bone names, same parents and same GLB layout as the running crew.

| file | what |
|---|---|
| `glb/ka_person2_country_grandma.glb` | the whole person, hat on, all clips |
| `glb/ka_person2_country_grandma_hat.glb` | the sun hat alone (origin = head bone) |
| `glb/ka_person2_country_grandma_cane.glb` | the cane alone |

## Clips (30 fps, seconds)
sit_idle 6.0 (loop), sit_drive 8.0 (loop), sit_point_shout 5.0, sit_cane_swing 4.5, idle 6.0 (loop), walk 1.4 (loop, in place, move the root 0.52 m/s), point_shout 5.0, cane_swing 4.5.
`_range` is only a helper that keeps Blender from clipping negative fold weights. Ignore it.

## Expressions (shape keys on mh_body and the other face meshes)
smile, angry, sad, surprised, crying, flinch. The `foldNN` keys on the clothes are cloth folds driven by the clips.

## Taking the hat off
Hide `hat` and `hat_neckcloth`, set shape key `under_hat` of `hair` to 0. The cane is a child of `hand.R`; its scale is 1 in the two cane clips and 0 elsewhere.

## Place on the scooter
In the sit clips the file origin is the scooter origin. Blender axes, Z up, front +X of the scooter = the direction she faces, her left = scooter +Y.

| | metres |
|---|---|
| handle grip centres | X 0.07, Y +-0.225, Z 0.955, radius 0.017 |
| grip direction, outer end to inner end | forward 0.64, toward the middle 0.77, up 0.04 |
| hip joint | X -0.345, Y 0, Z 0.747 (seat surface 0.635) |
| ankles | X -0.005, Y +-0.10, Z 0.286 |
| soles | X -0.06 to +0.195, Z 0.195 |

After a Blender import she faces -Y. Turn her +90 degrees about Z at the scooter origin and the table above holds.

Fitted on a stand-in built from measured numbers, not on the real scooter model.

## Build
`src/granny`: gskin.py, gmesh.py, gtex.py, gact.py, gsim.py <clip,...>, gout.py. grender.py, gstills.py and gvideo.py take pictures. Skin and body shapes start from MakeHuman's CC0 data.
