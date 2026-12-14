# KURO2 EP13 「지금 네 나이가 몇인데」 — recipe

- 5:4 1350x1080 30fps, 55.84s. Voice Typecast ssfm-v30 (series voice), TEMPO 1.1, one take per line.
- Philosopher: Heidegger, das Man (Sein und Zeit §27) + being-toward-death (§46–53).
- `bash make.sh` = vo mix render post encode cover shorts (shared pipeline from kuro2_ep06/build/pipeline).

## Stages (k2e13/_stage13a.js, _stage13b.js)
| group | x | what |
|---|---|---|
| GB station | 0 | Sketchfab "Metro/Subway Station Interior" (film posters replaced by fictional ads AD1/AD2), procedural split-flap board (BOARD/boardTex, BS state), procedural station clock (setClock), Poly Haven payphone x2 / bench / bin, commuters (walkP), Minsu + British friend, smartwatch on Minsu's wrist (WATCH, screen faces model -x → inner.rotation.z=-π/2) |
| GR one-room | 40 | cutaway walls, messy bed, curtains, desk (procedural), table lamp, pothos, tear-off calendar (page retextured), task chair, Minsu sitting; POV hand+phone with group chat & invitation cards; notepad with age table + pen circle (END) |
| GH living room | 80 | White Modern Living Room, soban + food, relatives on sofa, 큰이모 (claudia b) facing Minsu, red "29" tag pops at '몇인데' |
| GL relay | 120 | mom / grandma / neighbour holding the same table sheet (IK both hands), CRT TV news, spotlights on in sequence |
| GD das Man | 170 | 190 instanced faceless mannequins (12 baked walk phases), Minsu walks then stops |

## Shots (k2e13/_shots13.part)
ST1 board close (flaps settle, 탑승 마감 at '마감입니다') · ST2 wide, row highlight 돈/결혼/아이 · RM1 room labels · POV chat invites · HM aunt + 29 · ST3 friend, footer 작성 ? ? ? · RL relay · DM1/DM2 crowd · ST4 clock stops at '끝난다는' (commuters freeze) · WR wrist watch ticking · ST5 over shoulder · END pen circles "30 — 결혼".

## Gotchas
- Anything placed from a world bounding box inside a group at x≠0 must subtract the group position (pad, pen, calendar).
- camSet pulls the camera toward the target (fov widening); use camRaw for over-the-shoulder.
- Broken library mp3: S08_tape_stop (plus the EP12 list). Mix: G01 → M08 from the wrist shot, -14 LUFS.
