# KURO2 EP14 「돈 보고 만나면 속물?」 — recipe

- 5:4 1350x1080 30fps, 48.23s. Voice Typecast ssfm-v30 (series voice), TEMPO 1.1, one take per line (p11 tonedown).
- Philosopher: Georg Simmel, Philosophie des Geldes (1900): money as the most interchangeable thing.
- Argument: money feels like "buying" love because it is interchangeable, but every reason (face, cuteness) is interchangeable too, so love is in not swapping.
- `bash make.sh` = assets vo mix render post encode cover shorts (shared pipeline from kuro2_ep06/build/pipeline).
- Sets are KURO hand-made Blender assets (branch claude/project-thread-tv17b9, kuro-assets/glb), driven by their own animation clips through MIX(gltf,root).at({clip:{t}}).

## Stages (k2e14/_stage14.js)
| group | x | set | what |
|---|---|---|---|
| GC café | 0 | ka_cafe_interior | blind-date couple at table (-.37,.63); balance scale (ka_balance_scale, clip 'balance') with 얼굴/돈 tags; POV hand + phone |
| GT rotunda | 1000 | ka_hero_grand_rotunda | aerial establishing then cam_lens flythrough clip (Simmel); hall (floor y=3) with 4 people and a gold "8천" tag hopping head to head; night plaza (y=.3, crowd z 22.6–24.5, couple z 23.5) with 56 instanced mannequins, the couple holding hands (holdHands IK), 3 better-condition passers |
| GX exchange | 2000 | ka_set_exchange | couple on trading floor (y 1.8), clips scroll/trade/bell, "LOVE ▲ 8,000 체결" ticker |
| GS rooftop | 3000 | ka_set_restaurant | him at table (-13,-13), dates swap (X1/W2/W3) at 더/내일도/나옵니다 with flash |
| GW wedding | 4000 | ka_set_wedding | groom and bride swap at 얼굴도/귀여움도, rapid swaps at 전부 |

## Shots (k2e14/_shots14.part)
C1 café push-in (취향/속물 labels) · PV1 POV group chat (hearts vs 정색) · C2 two-shot reason tags · SC scale macro, stamps 통과/반칙 · RX rotunda aerial → doors flythrough · RH hall, gold 8천 hops, = 똑같은 8천 · EX exchange 체결, 거래의 냄새 · C3 face ring 얼굴 · RS rooftop swaps · WD wedding swaps · PZ night plaza, crane-up at '안' · PV2 dating app swipe stops at '멈춘', app deleted.

## Gotchas
- A part file must end with `</script></body></html>` or the module never runs (no error, just no load).
- Identifier clashes with the shared infra (CT, LS): rename stage constants (couple table is TBL).
- The rotunda podium steps run z 17–21.75; the flat plaza starts at z 22 (y .3); the pool rim starts at z 24.75 for |x|<3.8, so keep people in z 22.6–24.5 and the camera above 2m there.
- Broken library audio: M04, M05, M07, S02, S05–S09, S13, S15, S16, S18–S20, S22–S27, S30, S32–S34 (stamp and shutter are synthesized in synth14.py).
- Mix: M01 bed → M02 piano from the wedding shot, sidechain duck, loudnorm -14.

## Camera (v2: strong moves)
Helpers in _shots14.part: CRS (Catmull-Rom camera path), eo (ease-out), rig (handheld micro-shake + roll), dist3 (focus distance).
C1 top-down drone dive to the table · C2 130° orbit · SC lateral slide, crash zoom onto the 반칙 pan · RX aerial spiral down then flythrough with roll · RH camera rides the gold 8천 tag head to head, cranes up at 똑같은 (keep r ≤ 5.9: hall columns) · EX long swoop from the market wall · C3 crash zoom · RS arc behind him · WD runway dolly then dolly-zoom (vertigo) at 전부 · PZ lateral track along the crowd, crane-up at 안.
- v3 fixes: no handheld shake (rig keeps roll only); her forearm lowered (armDown) so the hand rests on the café table; C2 reason tags laid out left/right of the camera over the table; restaurant diners hidden after GS.updateMatrixWorld (the hide ran on stale matrices), the couple's two chairs rotated 180° about their seats (the set's chairs face away from the table); hand-holding IK targets moved to the couple's outer side.
