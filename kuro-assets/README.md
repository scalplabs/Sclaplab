# KURO assets (`kuro-assets/`)

Hand-modelled 3D assets for the KURO episodes, built in code with Blender Python (no AI generation, no paid tools).
Every asset is one self-contained `.glb` in `glb/` (textures embedded), with a preview render in `preview/`.
The full list with sizes, clip names and swappable materials is in **[CATALOG.md](CATALOG.md)**.
**Browse by category (사람·동물·음식·여의도 ... 17 categories, Korean/English) in [index/INDEX.md](index/INDEX.md)**: contact sheets,
`index/assets.json` for code, `by_category/<id>/` folders (links to `glb/`), and loaders `index/kuro_assets.js` (three.js) / `index/kuro_assets.py` (Blender).

Branch: `claude/project-thread-tv17b9`. Nothing here touches the episode code; copy what you need.

## Using an asset in an episode

1. Copy the files you need into the episode's asset folder, e.g. `cp kuro-assets/glb/ka_*.glb $P/k2e1/a/x/`
   (or add the copy to `make.sh` next to the other `a/x` models).
2. Load it like any other model: `L('x/ka_tent')`.

Conventions, so assets drop in without fiddling:

- Units are metres. People are about 1.7 m tall.
- The origin is on the floor, centred under the object (y = 0 is the ground). Exceptions: sky domes (`ka_sky_*`),
  `ka_pond` and `ka_subway_entrance` keep their modelled origin, so put them at the scene origin.
- The front of every asset faces **+Z** in three.js (the camera side in a default shot).
- Materials are PBR (`MeshStandardMaterial` / `MeshPhysicalMaterial` after loading). Emissive parts (screens,
  neon, lamps, fire) glow on their own; add a bloom pass for the best look.
- Ground pieces have real thickness, so they will not z-fight with a floor plane.
- Loaded without playing any clip, every asset shows its "rest" pose: icons are at full size, chests and boxes
  show their best state (e.g. `ka_treasure_chest` open, `ka_umbrella` open). Play a clip to animate from there.
- POV kits (`ka_pov_*`, for 9:16 shorts) keep their modelled origin and contain an empty node `pov_eye`.
  Put the camera at that node's world position looking along -Z in three.js (the kit's forward), tilted down ~18°,
  e.g. `cam.position.copy(gltf.scene.getObjectByName('pov_eye').getWorldPosition(new THREE.Vector3()))`.
  Clips: phone `scroll`/`tap`, car `steer`/`wipe`, desk `type`, bus `ride`, umbrella `walk`.
- 3D infographics (`ka_info_*`) stand upright facing the camera (-Z in three.js). Their default pose is the finished chart; play the clip (`build`, `draw`, `merge`, `advance`, `stack`, `pop`, `clash`, `sweep`, `tilt`, `flow`, `spin`) to animate it in. `ka_info_digits` has one node per glyph (`char_0`..`char_9`, `char_pct`, `char_plus`, `char_minus`, `char_eq`, `char_q`): clone the ones you need. Recolour any slice by material name (`Pie0`..`Pie4`, `Tier0`..`Tier4`).
- Symbolic animals (`ka_lion`, `ka_camel`, `ka_horse`, `ka_sheep`, `ka_deer`, `ka_wolf`, `ka_rabbit`) share one quadruped skeleton (hips, chest, neck, head, jaw, front/back_upper/lower.L/R, tail1-3), so `idle` and `walk` play on any of them. Extra clips: lion `roar`, camel `chew`, horse `gallop`, sheep `graze`, deer `alert`, wolf `howl`, rabbit `hop`, eagle `glide`/`flap`/`fold`, snake `slither`/`flick`, butterfly `flutter`, frog_well `croak`/`jump` (the frog leaps out of the well), whale `swim`.
- Scene transitions (`ka_tr_*`): place them between the camera and the set, fill the frame, and cut behind them. Clips:
  stage_curtain `open`/`close` (halves scale from the side pivots), page_flip `flip`, iris `close`/`open` (keeps its centre origin,
  hole radius 1.5 m), roller_shutter `down`/`up`, paper_tear `tear`, projector `spin`, countdown `count` (3 s, digits 3-2-1),
  folding_screen `unfold`, blinds `tilt`/`raise`, card_flip `flip` (MAG `?` front, TEAL `!` back), hanji_doors `open`, crt_off `off`.
- Street shopfronts (`ka_shop_*`): 4.2 m wide 2-storey modules, origin at the front-left pavement corner, facing -y, so
  `x += 4.2` lines them up into a street. Signs and interiors glow for night shots. Clips: chicken/pcbang/hof `blink`,
  pharmacy `spin` (green cross), bunsik `steam`, bakery `breeze`, hair `spin` (barber pole), realestate/vacant `flutter`,
  laundry `rotate` (garment rail), academy `sway`, every AC fan `run`. `ka_alley_set` is two rows facing a 2 m alley with a
  utility pole, sagging wires and a street lamp (`flicker`).
- Hands (`ka_hand_*`, `ka_glove_r`, `ka_hands_clap`, `ka_handshake`): real scale (palm+fingers ~0.18 m), bones forearm, hand,
- Space (`ka_space_earth`, `ka_galaxy`, `ka_black_hole`, `ka_orrery`, ...): clips `spin`/`orbit`/`swirl`/`float`/`wave`/`fall`/`twinkle`/`rotate`/`pan`. `ka_star_dome` is an 8 m inside-out night hemisphere (put the camera inside); `ka_meteor_shower` is empty at t=0, play `fall` (3 s loop).
- Water & landscape (`ka_ocean_tile`, `ka_waterfall`, `ka_fountain`, `ka_rowboat`, `ka_sailboat`, `ka_pier`, `ka_desert_island`, `ka_iceberg`, `ka_volcano`, `ka_whirlpool`, `ka_beach`, `ka_cliff_edge`): water surface sits at z=0 (keep_origin). Clips `swell` (ocean scrolls one 2 m wavelength per 4 s loop, seamless), `flow`, `spray`, `bob`/`row`/`sail`, `lap`, `sway`, `erupt`, `swirl`, `crumble`. `ka_iceberg` shows the small tip above and the big mass below through clear water, for 'what you see vs what is hidden'.
- Games & play (`ka_baduk`, `ka_yut`, `ka_claw_machine`, `ka_arcade_cabinet`, `ka_slot_machine`, `ka_gacha`, `ka_house_of_cards`, `ka_roulette`, `ka_basketball_hoop`, `ka_jenga`, `ka_treadmill`, `ka_ping_pong`): clips `place`, `toss`, `grab` (claw lowers, grabs the bear, drops it in the chute), `attract`, `pull` (slot lands 7-7-7; Jenga block slides out), `dispense`, `collapse`, `spin`, `shoot`, `fall` (Jenga tower topples), `run`, `rally`.
- Science & tech (`ka_dna`, `ka_neuron`, `ka_atom`, `ka_molecule_caffeine`, `ka_microscope`, `ka_lab_glassware`, `ka_virus`, `ka_cell_cutaway`, `ka_robot_arm`, `ka_server_rack`, `ka_plasma_ball`, `ka_newtons_cradle`): clips `spin`, `fire` (signal pulses run down the axon), `orbit`, `rotate`, `focus`, `bubble`, `drift`, `pulse`, `pick` (arm reaches down, closes the gripper and swings 115 degrees; the teal part does not move with it), `blink`, `crackle`, `swing`. `ka_cell_cutaway` has its open wedge toward +x/-y.
- Construction & emergency (`ka_excavator`, `ka_tower_crane`, `ka_forklift`, `ka_dump_truck`, `ka_cement_mixer`, `ka_ambulance`, `ka_police_car`, `ka_fire_truck`, `ka_helicopter`, `ka_road_roller`, `ka_garbage_truck`, `ka_construction_site`): front faces -Y like the city vehicles. Clips `dig`, `slew`/`hoist`, `lift`, `dump`, `mix`, `lights` (beacons flash), `ladder`, `rotor`/`hover`, `roll`, `drive` (wheels/tracks).
- Korean heritage & folk (`a_hanguk.py`): `ka_cheomseongdae` (stars), `ka_turtle_ship` (row, smoke), `ka_haetae` (glow), `ka_bell_pavilion` (strike: log swings, bell sways), `ka_lotus_lanterns` (sway), `ka_jangseung` (creak), `ka_onggi_terrace` (peek: one lid lifts), `ka_janggu` (play), `ka_hahoe_mask` (laugh: hinged jaw), `ka_folk_toys` (spin top, fly kite), `ka_sotdae` (sway), `ka_taegeuk_fan` (open).
- Seasonal events & mystery (`a_events.py`): `ka_fireworks` (launch: 3 shells rise and burst), `ka_christmas_tree` (twinkle), `ka_snowman` (wave, melt), `ka_jack_o_lantern` (flicker, peek), `ka_detective_board` (reveal: red strings appear one by one), `ka_crystal_ball` (swirl), `ka_tarot_spread` (flip), `ka_potion_shelf` (bubble), `ka_spell_book` (fly), `ka_interrogation` (swing lamp), `ka_music_box` (play: lid opens, ballerina spins), `ka_time_capsule` (open).
- More rigged animals (`a_animals2.py`): quadrupeds share the `a_animals` skeleton, so `idle` and `walk` work on each, plus `ka_elephant` (trumpet), `ka_bear` (stand), `ka_panda` (munch), `ka_fox` (pounce), `ka_pig` (sniff), `ka_giraffe` (browse), `ka_cow` (moo). Own rigs: `ka_penguin` (idle, waddle, flap), `ka_duck` (swim, dabble, quack; feet hang below the body for water), `ka_chicken` (idle, peck, walk). Object-animated: `ka_octopus` (swim, wave), `ka_bee` (buzz: circles the flower).
- Sports & fitness (`a_sports.py`): `ka_soccer_goal` (shoot: ball into the net, net bulges), `ka_boxing_bag` (hit: swings), `ka_bowling` (strike: ball scatters the pins), `ka_golf_green` (putt: putter swings, ball drops in the cup), `ka_skateboard` (ollie, roll), `ka_tennis_net` (rally), `ka_swimming_pool` (ripple; water sits at z=0), `ka_scoreboard` (goal: home score turns 1 to 2, GOAL! flashes), `ka_hurdles` (topple), `ka_barbell` (lift: clean and jerk, then drop), `ka_dumbbell_rack` (curl), `ka_trampoline` (bounce).
- Music instruments & performance (`a_music.py`): `ka_grand_piano` (open: lid; play: keys press a melody), `ka_guitar` (strum: strings vibrate), `ka_drum_kit` (beat: kick, snare, hi-hat, crash, sticks), `ka_violin` (bow), `ka_dj_deck` (spin: platters, crossfader, VU meters), `ka_speaker_stack` (pump: woofers move to the beat), `ka_saxophone` (sway), `ka_metronome` (tick), `ka_gramophone` (play: record and crank turn), `ka_xylophone` (play: mallets run up the scale), `ka_conductor` (conduct: baton beats 4/4), `ka_music_notes` (float: glowing notes rise and fade, loops).
- Cooking action set (`a_cooking.py`, origin kept at the stove/board centre): `ka_frying_pan` (flip: pancake tossed and caught), `ka_wok` (toss: stir-fry jumps, flame burst), `ka_stock_pot` (boil: lid rattles, bubbles, steam), `ka_chopping_board` (chop: knife slices a carrot), `ka_stand_mixer` (whisk: head lowers, whisk spins), `ka_toaster` (pop), `ka_blender` (blend: fruit spins into smoothie), `ka_oven` (open: door drops, glowing cookies, steam), `ka_espresso_machine` (brew: shot pours, cup fills), `ka_kettle` (whistle: rattles, steam jet), `ka_bbq_grill` (sizzle: Korean BBQ pork belly flipped with tongs, smoke), `ka_steamer` (steam: bamboo lid lifts off dumplings).
- Weather & nature FX (`a_weather.py`, all loop, origin kept): `ka_tornado` (spin: funnel rings and orbiting debris), `ka_aurora` (wave: glowing curtains, best on a dark sky), `ka_storm_cloud` (strike: rain plus lightning bolt and cloud flash at ~1.0 s), `ka_falling_leaves` (fall), `ka_geyser` (erupt), `ka_ocean_wave` (crash: curl rolls in, foam splash), `ka_whirlpool` (swirl: paper boat spirals in), `ka_blizzard` (blow), `ka_sun_rays` (shine), `ka_soap_bubbles` (rise), `ka_dandelion` (blow: seeds detach and float off), `ka_puddle_ripples` (drip: drops land, rings spread).
- Hospital & medical props (`a_medical.py`): `ka_hospital_bed` (raise: back section lifts), `ka_iv_drip` (drip: drops fall, bag empties), `ka_patient_monitor` (beep: ECG trace scrolls and heart LED blinks; flatline: flat trace), `ka_wheelchair` (roll), `ka_gurney` (roll), `ka_defibrillator` (charge: paddles lift, button blinks, shock flash at 3 s), `ka_stethoscope` (swing), `ka_syringe` (inject), `ka_pill_bottle` (spill: tips over, pills roll out), `ka_xray_lightbox` (on: flickers on, chest film), `ka_surgical_lamp` (swivel, with OR table), `ka_medicine_cabinet` (open: mirror door swings).
- Gadgets & tech (`a_gadgets.py`, origin kept): `ka_drone` (fly: rotors spin, hovers and banks, gimbal pans), `ka_vr_headset` (look), `ka_printer_3d` (print: nozzle traces, vase grows layer by layer), `ka_office_printer` (print: 3 sheets feed out), `ka_shredder` (shred), `ka_robot_vacuum` (clean: figure-eight path, side brushes spin), `ka_retro_tv` (channel: static, knob turns, KURO test card), `ka_walkie_talkie` (talk: PTT, red LED, radio waves), `ka_arcade_cabinet` (play: joystick, buttons, screen sprite), `ka_drawing_tablet` (draw: stylus draws a stroke), `ka_gaming_pc` (rgb: glass case, fans spin, LEDs pulse), `ka_claw_machine` (grab: claw drops, grabs the bear, drops it in the chute).
- Playground & public spaces (`a_playground.py`, origin kept): swing set (swing), slide (slide), merry-go-round (spin), spring rider (bounce), seesaw (teeter), escalator (run), revolving door (spin), turnstile (pass), photo booth (flash), mailbox (post), flag pole (wave), sandbox (dig).
- Office action set (`a_office2.py`, origin kept): water cooler (glug), filing cabinet (open), stapler (staple, open_wide), dojang seal + ink pad (stamp), calculator (tap), punch time clock (punch), desk phone (ring, pickup), hole punch (punch), sticky-note wall (flutter), tape dispenser (pull), mail cart (roll), binder shelf (pull).
- Home chores & daily routine (`a_home2.py`, origin kept): upright vacuum (push), iron & board (press), mop & bucket (mop), broom & dustpan (sweep), ceiling fan (spin), kitchen faucet & sink (run), toothbrush cup (brush; the green brush is a held prop placed at a mouth), hair dryer (blow), Korean digital door lock (unlock), video intercom (ring), light switch (flip), humidifier (mist).
- Hero architecture (`a_hero_arch.py`, origin kept, real scale in meters, ~64 x 72 m, 41 m tall, 348k tris, 13 MB): `ka_hero_grand_rotunda`, a neoclassical domed rotunda with portico & pediment, 24-column drum, gilded ribbed dome & lantern, twin curved colonnades with statues, reflecting pool, lamps and cypress rows. It is fully enterable: bronze doors open onto a marble hall (verde/rosso medallion floor, 16-column inner colonnade, blue coffered ceiling), an open well with a balcony up into the drum and a coffered inner dome with a sky oculus, furnished with the museum props below. Clips: `illuminate` (windows, oculi, lamps and pool lights switch on in a wave; rest pose is lit), `open` (doors swing open, 0-3 s), `flythrough` (20 s: node `cam_flythrough` glides from the plaza up the stair, through the doors and tilts up into the dome while the doors open; in three.js add your camera as a child of node `cam_lens`, in Blender use `cam_flythrough` itself), plus the props' own clips. Cinematic renders: `python3 hero_render.py dusk|day|night out.jpg 1600 64 front|aerial|close|door|hall|dome|fly@SECONDS`.
- Museum / grand-interior props (`a_museum.py`, origin kept, real scale; placed inside the rotunda, also usable alone): `ka_winged_statue` (glint), `ka_grand_chandelier` (sway, flicker; origin at the ceiling hook), `ka_display_case` (spin: vase on a turntable), `ka_museum_bench`, `ka_rope_barrier` (sway), `ka_framed_painting` (light: picture lamp switches on; origin at the wall), `ka_reception_desk` (ring: bell), `ka_wall_sconce` (flicker; origin at the wall), `ka_potted_palm` (sway), `ka_hanging_banner` (sway; origin at the rod).
- Landmark buildings (`a_lm_*.py`, origin kept, real scale in meters, each enterable, each with `illuminate`, `open` and a `flythrough` camera clip on node `cam_flythrough` / child `cam_lens` exactly like the rotunda). Renders: `python3 lm_render.py GLBNAME dusk|day|night out.jpg 1280 32 "x,y,z/tx,ty,tz/lens[/in]"|fly@SECONDS [extra,clips]` (env `FILL`, `EXPO` tune interior shots).
  - `ka_lm_lighthouse` (`a_lm_lighthouse.py`, 28 m red-and-white tower on a rocky islet with jetty): green door, 96-step iron spiral stair round a newel, keeper's room (desk, stove, barrels, rope, shelf, ship in a bottle), watch room with telescope, gallery, lantern with Fresnel lens. Clips: `beam` (lens and two light beams turn once per 8 s, loop), `spin` (vane), `flythrough` (16 s: jetty -> door -> up the stair). Props alone: `ka_keeper_desk` (flicker), `ka_ship_in_bottle`, `ka_life_ring`, `ka_coiled_rope`, `ka_oil_barrel`, `ka_brass_telescope` (scan), `ka_harbor_rowboat` (bob), `ka_cast_iron_stove` (flicker).
  - `ka_lm_clocktower` (`a_lm_clocktower.py`, ~66 m Gothic-revival clock tower): buttressed sandstone shaft with lancet windows, four backlit Roman-numeral dials, open belfry with pointed arches, louvres and bell, pinnacles, slate spire with dormers, gold finial and vane. Inside: entrance hall with a clockmaker's bench and grandfather clock, a square stair climbing the walls (10 flights) to the clock room with the iron-framed gear train, pendulum and leading-off rods to every dial. Clips: `time` (hands turn, minute hand once every 12 s, loop), `run` (gears and rods), `swing` (pendulums), `ring` (bell), `spin` (vane), `flythrough` (20 s: square -> doors -> up the hollow core -> along the last flight into the clock room). Props alone: `ka_grandfather_clock` (time, swing), `ka_pocket_watch` (open, time), `ka_tower_bell` (ring), `ka_clock_gearbox` (run, swing), `ka_tower_hourglass` (flip), `ka_clockmaker_bench` (lamp, hourglass, watch).
  - `ka_lm_cathedral` (`a_lm_cathedral.py`, Gothic cathedral, nave 52 m + apse, twin towers with spires to 70 m): portal with archivolts, tympanum and doors, gallery of statues, rose window, buttressed aisles with flying buttresses and pinnacles, lead roofs, gargoyles. Inside: compound piers and pointed arcades, triforium, clerestory and aisle windows of stained glass, ribbed pointed vault with gold bosses, organ loft with pipe organ, 42 pews, candle coronas, votive stands, font, pulpit, lectern, raised chancel with rail, two angels and the altar in an apse of tall stained-glass windows. Clips: `illuminate` (the stained glass lights up in a wave), `open` (west doors), `flicker` (every candle), `sway` (coronas), `glint` (angels), `flythrough` (20 s: plaza -> portal -> down the nave -> up into the vault -> turns back to the rose window). Props alone: `ka_church_pew`, `ka_cathedral_altar` (flicker), `ka_pulpit`, `ka_baptismal_font` (open: cover lifts), `ka_votive_stand` (flicker), `ka_candle_corona` (flicker, sway; origin at the hook), `ka_pipe_organ`, `ka_stained_glass_window` (illuminate), `ka_rose_window` (illuminate).
  - `ka_lm_operahouse` (`a_lm_operahouse.py`, grand opera house, ~48 m facade, dome to ~41 m): front steps with bronze torcheres, rusticated arcade with lanterns, loggia of paired gilt-capital columns, 'KURO OPERA' frieze, attic with statues and lyre cartouche, corner pavilions with copper domes, copper foyer roof, pilastered drum with oculi, ribbed copper dome with lit lantern and gilt lyre, stage house with gables. Inside: grand foyer with a three-flight marble staircase, galleries on columns, upper colonnade, painted glowing ceiling and two chandeliers; horseshoe auditorium with 13 raked rows of velvet seats, three tiers of boxes with gilt parapets and lamps, a royal box, top gallery, painted ceiling and a giant crystal chandelier, gilt proscenium with paired columns, valance and curtain, orchestra pit (podium, chairs, lit stands, harp, timpani), stage with footlights, wings, borders, fly grid, a street set and a glowing night-sky backdrop. Clips: `illuminate` (windows, lanterns, box lamps, chandeliers, footlights), `open` (front doors), `curtain` (main curtain parts), `sway` (chandeliers), `flythrough` (22 s: plaza -> doors -> up the grand stair -> through the royal box -> over the stalls as the curtain opens). Props alone: `ka_opera_seat` (fold), `ka_opera_chandelier` (sway; origin at the hook), `ka_opera_curtain` (open), `ka_conductor_podium` (turn: score page), `ka_concert_harp` (pluck), `ka_opera_glasses` (extend), `ka_bronze_torchere`.
  - `ka_lm_skyscraper` (`a_lm_skyscraper.py`, 'KURO TOWER' glass skyscraper, 36 m square base, roof 162 m, spire with blinking beacon to ~205 m): plaza with reflecting pool and lit jets, trees in granite planters, benches, LED bollards, glass entrance canopy on tension rods; three set-back glass shafts with steel fins, floor spandrels, LED floor lines and scattered lit offices, planted roof terraces, a crown of lit fins. Inside: 14 m glass atrium lobby with sliding doors and two revolving doors, reception desk and backlit 'KURO TOWER' wall, security gates, two escalators to side mezzanines with lounges, steel columns, wood-slat ceiling with downlights, a 24 x 9 m LED media wall over six elevators, a kinetic sculpture of 121 gilt discs, and one elevator cab you can step into. Clips: `illuminate` (lobby, floor lines rising, offices, media wall, crown), `open` (entrance doors, gates, elevator), `spin` (revolving doors), `run` (escalators), `wave` (sculpture), `blink` (beacon), `flythrough` (22 s: tower top -> plaza -> doors -> under the sculpture -> through a gate -> into the elevator, turning to look out). Props alone: `ka_lobby_revolving_door` (spin), `ka_lobby_escalator` (run; origin at the bottom landing), `ka_security_gate` (open), `ka_elevator_cab` (open), `ka_kinetic_sculpture` (wave), `ka_lobby_lounge`, `ka_media_wall` (illuminate).
  - `ka_lm_obstower` (`a_lm_obstower.py`, 'KURO SKY' observation tower, round 46 m entrance hall, two-level pod at 145-162 m, antenna to ~236 m): plaza with lamps and palms, glass entrance hall with sliding doors, canopy sign, ticket counter, queue ropes and a 1:200 tower model; concrete shaft with three buttress fins, LED lines and an outside glass elevator on a lit rail; pod with a ribbed bowl, an observation deck with outward-leaning clear windows, coin binoculars, benches and a glass 'SKYWALK' floor sector over the 145 m drop, a revolving restaurant with 18 tables above it, LED rings, antenna with aviation lights. Clips: `illuminate`, `open` (hall doors, elevator doors), `ride` (elevator up and down, 40 s), `rotate` (restaurant, 60 s per turn), `look` (binoculars), `blink` (aviation lights), `flythrough` (28 s: plaza -> hall -> into the glass elevator -> ride up the shaft facing out -> onto the deck, turning along the windows). Props alone: `ka_obs_binocular` (look), `ka_glass_elevator` (open), `ka_skyview_table`, `ka_tower_model`, `ka_aviation_light` (blink).
  - `ka_lm_palace` (`a_lm_palace.py`, 'KURO-JEON' Joseon-style throne hall, original design; walled courtyard ~92 x 96 m, two-tier granite terrace 46 x 34 m, two-storey hall 31.5 x 18 m, ridge ~21 m): palace gate, raised royal path with two rows of rank stones, terrace with balustrades, three-lane stairs with phoenix slabs and bronze cauldrons; red columns, dancheong-painted beams and bracket sets, lattice doors with hanji paper (lit from inside), lower skirt roof and an upper hip-and-gable roof with giwa tiles, white ridges, rafter ends and ridge figurines, name board. Inside: one tall hall with a painted coffered ceiling, tiled floor, red aisle carpet, silk lanterns and lamp stands, the throne on a three-step dais under a gilt canopy with dragons, in front of a five-peaks sun-and-moon screen. Clips: `illuminate` (doors, windows, lanterns, canopy), `open` (front lattice doors), `sway` (lanterns), `flythrough` (26 s: over the gate -> along the royal path -> up the terrace -> doors open -> inside, up at the ceiling -> toward the throne). Props alone: `ka_cheongsa_lantern` (sway, illuminate), `ka_eojwa_throne`, `ka_sun_moon_screen`, `ka_bronze_cauldron`, `ka_lattice_door` (open, illuminate), `ka_rank_stone`.
  - `ka_lm_glasshouse` (`a_lm_glasshouse.py`, 'KURO GLASSHOUSE' Victorian-style palm house, original design; glass dome r 13 m with a lantern to ~27 m, two barrel-vaulted wings, ~84 m long): parterre with box-hedge knots, rose beds and topiary, gravel avenue with a reflecting pool and jets, vintage lamps; white iron ribs, rings and cresting over clear glass, glazed entrance porch with double doors. Inside the dome: lily pond with a two-tier fountain, four raised beds of royal palms, banana plants, tree ferns, bromeliads and flowers, benches, a ring gallery at 7 m reached by an iron spiral stair, hanging baskets, string lights, butterflies. West wing: tropical fern walk with orchid tables; east wing: desert house with cactus groups, agaves and succulents on potting tables. Clips: `illuminate` (lamps, string lights, lantern), `open` (entrance doors), `spray` (fountain and pool jets), `flutter` (butterflies), `sway` (baskets), `flythrough` (26 s: across the pool -> doors open -> past the fountain -> up to the gallery circling the dome -> down the west wing). Props alone: `ka_royal_palm`, `ka_banana_plant`, `ka_tree_fern`, `ka_cactus_group`, `ka_iron_spiral_stair`, `ka_hanging_basket` (sway), `ka_bromeliad_bed`.
  - `ka_lm_castle` (`a_lm_castle.py`, 'KURO CASTLE' fairytale castle, original design; island r 46 m in a ring moat, curtain walls 10 m with merlons, 8 round towers with blue cone roofs and pennants, a great tower to ~58 m): drawbridge over the moat, gatehouse with a portcullis, cobbled courtyard with a well, trees and torch posts. Keep with stained-glass windows, a rose window, dormers, corner turrets and facade banners. Great hall inside (enterable): blue star-painted rib vault on two arcades, minstrels' gallery, long carpet, banquet table set with platters and candles, dais and throne, stone fireplace, suits of armor, wall torches, four candle chandeliers, hall banners. Clips: `illuminate` (torches, chandeliers, windows), `lower` (drawbridge), `raise` (portcullis), `open` (keep doors), `burn` (fireplace), `flicker` (torches), `wave` (pennants), `flythrough` (28 s: over the moat as the drawbridge lowers -> under the rising portcullis -> across the courtyard -> keep doors open -> down the hall past the table to the throne -> up to the chandeliers and vault). Props alone: `ka_suit_of_armor`, `ka_banquet_table`, `ka_castle_fireplace` (burn), `ka_wall_torch` (flicker), `ka_portcullis` (raise), `ka_drawbridge` (lower), `ka_tower_pennant` (wave).
- Walk-in sets (`a_set_*.py`, origin kept, real scale in meters, each with `illuminate` and a `flythrough` camera clip; run `python3 src/textures7.py` once before rebuilding the stadium):
  - `ka_set_themepark` (`a_set_themepark.py`, 'KURO LAND', original design, ~150 x 140 m, 587k tris): entrance gate with lit 'KURO LAND' letters, turnstiles and ticket booths, a two-deck carousel (20 galloping horses, 2 chariots, striped canopy), a 36 m Ferris wheel with 20 enclosed gondolas, a steel roller coaster (~330 m: station, chain lift to 23 m, first drop, vertical loop, hill, turns) with a 4-car train, snack stalls, a balloon cart, lamp posts, string lights, trees, benches. Clips: `illuminate`, `spin` (carousel with bobbing horses, Ferris wheel with level gondolas), `ride` (coaster lap ~34 s; the node `cam_ride` on the front car gives a rider's POV), `bob` (balloons), `flythrough` (30 s: gate -> carousel -> Ferris wheel -> coaster). Props alone: `ka_carousel` (spin), `ka_carousel_horse`, `ka_ferris_wheel_giant` (spin), `ka_roller_coaster` (ride, cam_ride), `ka_park_gate`, `ka_balloon_cart` (bob), `ka_snack_stall`, `ka_ticket_booth`.
  - `ka_set_aquarium` (`a_set_aquarium.py`, 'KURO AQUA', ~52 x 64 m building, 446k tris): plaza with a whale-tail fountain, glass entrance with a wave canopy, lobby with a jellyfish column and a hanging whale sculpture, a dark gallery with six reef tanks facing a 32 m ocean window, and a ~70 m U-shaped acrylic tunnel through the big tank (shark x2, manta ray, sea turtle, three fish schools, kelp, rocks, corals, sea fans, anemones, light rays, blue water tint). Clips: `illuminate`, `open` (doors), `swim` (all animals, 30 s loop), `pulse` (jellyfish), `sway` (kelp), `spray` (fountain), `flythrough` (32 s: plaza -> lobby -> gallery -> tunnel under the sharks). Props alone: `ka_shark`, `ka_manta_ray`, `ka_sea_turtle`, `ka_fish_school` (all swim), `ka_jellyfish` (pulse), `ka_clownfish`, `ka_reef_patch`, `ka_kelp` (sway), `ka_jellyfish_column` (pulse), `ka_whale_sculpture`, `ka_reef_tank` (swim).
  - `ka_set_airport` (`a_set_airport.py`, 'KURO AIR', 90 m terminal on a 3 m podium, 170k tris): curbside drop-off with taxis under a canopy, glass facades and a wave roof on tree columns, two check-in islands with bag belts, a double-sided departure board, a cafe, gate seating and a 'GATE 7' podium, an L-shaped jet bridge, and a 38 m twin-engine airliner parked nose-in with a full cabin (27 rows of 3+3 seats, overhead bins, cove lights, lit windows, galley), plus a pushback tug, baggage carts, a belt loader and apron markings. Clips: `illuminate`, `open` (terminal doors), `board` (plane door swings in), `spin` (engine fans), `pushback` (20 s: bridge pulls back, the tug pushes the plane out and turns it), `flythrough` (34 s: curb -> check-in under the board -> gate window with the plane -> down the jet bridge -> through the door -> along the cabin aisle). Props alone: `ka_airliner` (takeoff: 24 s roll, rotate, climb, gear up; spin; board), `ka_jet_bridge`, `ka_departure_board`, `ka_checkin_counter`, `ka_gate_seats`, `ka_baggage_tug` (with 2 bag carts), `ka_luggage_trolley`, `ka_suitcase_set`, `ka_airline_seat_row`.
  - `ka_set_stadium` (`a_set_stadium.py`, 'KURO ARENA', 216 x 180 m bowl, 62k tris): full-size striped pitch with every marking, goals with nets, dugouts, corner flags, an LED advertising ring, a 22-row lower tier and a 24-row upper tier filled with a seated crowd (texture `tex/crowd_col.jpg`; `crowd_empty_col.jpg` is the empty-seat version), concourse, glass railings, a cantilevered roof ring with a floodlight strip and trusses, a glass-and-fin facade, two hanging video screens and the players' tunnel ('THIS IS KURO'). Clips: `illuminate` (floodlights, LED ring, screens), `goal` (9 s: kick at 3.4 s into the east net, net bulges, screens flash GOAL! and switch 1:1 -> 2:1, six fireworks over the roof), `sway` (corner flags), `flythrough` (36 s: plaza -> down the tunnel -> out onto the pitch -> rising over the centre circle -> high view of the bowl). Props alone: `ka_stadium_goal` (goal), `ka_stadium_screen` (goal), `ka_dugout`, `ka_corner_flag` (sway), `ka_floodlight_mast` (illuminate), `ka_firework_burst` (goal), `ka_stand_block` (an 18 m slice of 8 seat rows with the crowd).
  - `ka_set_station` (`a_set_station.py`, 'KURO CENTRAL', grand rail terminus, 216k tris): stone headhouse with a great arched window, an attic clock and two copper-roofed corner towers, a plaza with steps and taxis; a marble concourse with a coffered ceiling, brass chandeliers, a hanging double-sided departure board, a four-face pillar clock, ticket machines, a convenience kiosk and a bakery, benches and a 48-lane line of ticket gates; a 122 m iron-and-glass barrel-vault train shed (lattice ribs, brick arcade walls, glazed fan window at the open end, a big gable clock) over 4 tracks with buffer stops, overhead wires and 4 platforms (lamps, benches, info screens, number pylons, vending machines). Two 104 m four-car bullet trains (white and navy, lofted noses with cab windscreens and headlamps, bogies, pantograph); car 2 of each has a full 2+3 saloon (19 rows, luggage racks, light strips, vestibules, sliding end doors). Clips: `illuminate`, `open` (front doors, gate flaps), `tick` (all clock hands, 60 s loop), `doors` (train doors open then close), `depart` (the train on track 3 pulls out, 17 s), `flythrough` (40 s: plaza -> front doors -> concourse under the board and clock -> through a gate -> platform 3 as the train arrives and stops -> doors open -> into car 2 -> down the aisle). Props alone: `ka_kuro_express` (doors, depart; the four-car train alone), `ka_station_clock` (tick), `ka_ticket_gates` (open), `ka_rail_board`, `ka_buffer_stop`, `ka_platform_lamp`, `ka_platform_bench`, `ka_train_seat_row`, `ka_station_kiosk`, `ka_track_section`.
  - `ka_set_concert` (`a_set_concert.py`, 'KURO LIVE', arena concert, 297k tris): a 108 x 104 m dark arena with roof girders; a 40 m stage with a 36 x 12 m LED wall (two graphics, switched mid-show), two LED pillars, drum riser and kit, keyboards, amp stacks, mic stands, wedges, 8 flame jets, 4 CO2 jets and 2 laser fans; a box-truss rig on ground-support towers with 26 moving heads with visible beams plus 8 more on a round pod over the B-stage, hanging line-array speakers; a lit catwalk to a round B-stage, crowd barriers, a front-of-house desk, ~3,600 standing fans (raised hands, light sticks, phones) and three 18-row seated stands full of people and phone lights. Clips: `illuminate`, `show` (16 s loop: moving heads sweep, lasers fan, LED wall switches at 8 s, flames at 4 and 12 s, CO2 at 8 s, crowd bounces), `confetti` (four colour clouds fall from 3 s), `flythrough` (36 s: high over the back -> down over the crowd -> along the catwalk from the B-stage -> stage front -> turn to face the crowd -> rise over the stage). Props alone: `ka_concert_stage` (show), `ka_moving_head` (show), `ka_truss_section`, `ka_line_array`, `ka_flame_jet` (show), `ka_laser_fan` (show), `ka_concert_crowd` (show), `ka_confetti_burst` (confetti), `ka_foh_desk`.
  - `ka_set_orbital` (`a_set_orbital.py`, 'KURO ORBITAL', space station, 157k tris): a 60 m octagonal spine module from a docking airlock (two sliding split doors, suit lockers) through a node and a long lit corridor to an observation module with side windows and a glass dome over a fictional blue planet; side modules for the command bridge (two pilot seats, wrap-around consoles with live screens, a holo table with a spinning planet hologram, a big octagonal front window), a hydroponics bay (racks of glowing grow trays) and a cryo bay (six sleep pods). Outside: white hull plating, a turning habitat ring on four spokes, two solar wings, radiators, antennas, running lights, the planet with an atmosphere glow and a star field. Clips: `illuminate`, `open` (airlock and module doors slide), `spin` (habitat ring and holo planet, 60 s loop), `pods` (cryo lids lift, 4 s from 3 s), `float` (astronauts drift, 6 s loop), `flythrough` (40 s: approach from space -> airlock -> node -> bridge window -> corridor -> observation dome). Render it with `lm_render.py` mode `space` (black sky, no ground). Props alone: `ka_orbital_bridge_console`, `ka_holo_table` (spin), `ka_cryo_pod` (pods), `ka_hydro_rack`, `ka_scifi_door` (open), `ka_solar_wing`, `ka_habitat_ring` (spin), `ka_orbital_planet`.
  - `ka_set_datacenter` (`a_set_datacenter.py`, 'KURO DATA', hyperscale data centre, 148k tris): a 48 x 68 m hall on a raised perforated floor with four contained pods (480 server racks with lit fronts and blinking status LEDs), glass cold-aisle roofs with sliding end doors, yellow fibre trays and cable ladders, wall cooling units, a bank of exhaust fans, fire-suppression cylinders and sprinkler pipes; a lobby with security turnstiles and a glass network operations centre (14 m video wall, two tiers of operator desks with triple monitors). Outside: a concrete box with a glowing sign, rooftop chillers, a generator yard, fence and car park. Clips: `illuminate`, `blink` (rack LEDs, 2 s loop), `spin` (fans, 1 s loop), `open` (front door, turnstiles, containment doors), `flythrough` (36 s: car park -> lobby -> NOC -> down a cold aisle -> rise over the hall). Props alone: `ka_rack_row` (blink), `ka_noc_desk`, `ka_crah_unit`, `ka_exhaust_fan` (spin), `ka_rooftop_chiller` (spin), `ka_generator_set`, `ka_turnstile_gate` (open).
  - `ka_set_exchange` (`a_set_exchange.py`, 'KURO EXCHANGE', stock exchange, 85k tris): a neoclassical building on a stepped plaza (six-column portico, pediment with the name in gold, bronze doors, flags) opening into a 40 x 50 m marble trading hall 18 m high with a coffered ceiling and long skylight, pilasters, tall arched windows and wall-long ticker bands; six round trading posts with screen crowns and turning ticker drums, ~170 traders in coloured jackets (some with hands or phones up), trading desks with triple monitors, paper slips on the floor, hanging lamps, and a balcony with the opening-bell podium under a 19 m market wall (index chart and quote board). Clips: `illuminate`, `open` (front doors), `scroll` (ticker drums, 20 s loop), `trade` (traders bob, 2 s loop), `bell` (bell rings, 3 s from 3 s), `confetti` (paper falls from 3 s), `flythrough` (40 s: plaza -> steps -> doors -> between the posts -> up to the balcony -> look down over the floor). Props alone: `ka_trading_post` (scroll), `ka_trader_crowd` (trade), `ka_trading_desk`, `ka_opening_bell` (bell), `ka_market_wall`, `ka_exchange_facade` (open).
  - `ka_set_mansion` (`a_set_mansion.py`, 'KURO MANSION', chaebol hillside villa for drama scenes, 153k tris): a two-storey modern villa in white render, travertine and black steel on a lawn above the city, with a full-width glass front (centre panels slide open) onto a teak deck, a 28 m infinity pool with underwater lights and loungers, and a cantilevered upper wing. Inside: a double-height living room under a cascading crystal chandelier, a cream leather sofa group, a black grand piano, a marble media wall with a fireplace slot and TV; a floating walnut staircase to a mezzanine that looks down over the living room; a dining room with a 5 m marble table for 12 and a lit glass wine wall; art, palms, hedges, bollards and a white sedan on the drive. Clips: `illuminate`, `open` (glass front slides, pivot door turns), `sway` (chandelier, 8 s loop), `flythrough` (40 s: over the pool at dusk -> through the glass -> under the chandelier -> dining room -> up the stairs -> mezzanine). Props alone: `ka_cascade_chandelier` (sway), `ka_floating_stair`, `ka_lounge_sofa_set`, `ka_banquet_dining`, `ka_wine_wall`, `ka_media_fireplace`, `ka_infinity_pool`, `ka_pool_lounger`.
  - `ka_set_wedding` (`a_set_wedding.py`, 'KURO WEDDING', grand wedding hall for drama scenes, 424k tris): a lobby with a photo wall, guest-book desk and flower stands, then tall double doors (made to burst open mid-ceremony) into a 28 x 40 m ballroom 9 m high with a mirrored ceiling and eight crystal chandeliers, pleated drapes and sconces, a mirror runway lit from beneath and lined with flower pillars and crystal candle stands, 16 round guest tables with ~150 seated guests in formal wear, and a stage with a white flower arch, a starlight curtain, an officiant's lectern and a five-tier cake. Clips: `illuminate`, `open` (hall doors, 3 s), `sway` (chandeliers), `petals` (petals fall over the runway from 3 s), `twinkle` (starlight curtain, 2 s loop), `flythrough` (40 s: lobby -> doors open -> down the runway -> under the arch -> look back to the doors). Props alone: `ka_flower_pillar`, `ka_flower_arch`, `ka_guest_round_table`, `ka_wedding_cake`, `ka_starlight_curtain` (twinkle), `ka_wedding_runway`, `ka_officiant_lectern`.
  - `ka_set_hq` (`a_set_hq.py`, 'KURO GROUP', chaebol group chairman's floor for drama scenes, 149k tris): the top floor of a tower at night, glass on three sides over a dense lit city with blinking aircraft lights. Two elevators open into a black-marble lobby with a gold KURO GROUP logo wall and reception; glass doors lead to a corridor between a glass-walled boardroom (10 m walnut table, 18 high-backed leather chairs, a 6 m display, credenza) and the chairman's office (huge walnut desk, a high-backed chair that turns round to face the room, bookcases, globe, awards shelf, dark leather sofa group, whisky cart, bonsai, art). Linear and recessed ceiling lights. Clips: `illuminate`, `open` (elevator doors, glass doors), `turn` (chairman's chair swivels round, 2 s from 3 s), `twinkle` (aircraft lights, 2 s loop), `flythrough` (40 s: elevator opens -> lobby -> corridor -> boardroom -> into the office -> the chair turns round). Props alone: `ka_boardroom_table`, `ka_chairman_desk`, `ka_executive_chair` (turn), `ka_elevator_doors` (open), `ka_whisky_cart`, `ka_logo_reception`, `ka_city_night_towers` (twinkle).
  - `ka_set_restaurant` (`a_set_restaurant.py`, 'KURO 72', rooftop fine-dining restaurant for drama scenes, 230k tris): the 72nd floor at night above a lit city, glass on both sides. Walnut double doors and a maitre d' stand open onto a dark-walnut dining room with a slatted ceiling, warm cove light and brass-capped opal globe pendants over white-cloth two- and four-tops (candles, roses, wine and water glasses, seated diners) and a velvet banquette; an open kitchen with a stainless pass under copper heat lamps, a range whose pans flare up, hanging copper pans and chefs in whites; a backlit onyx bar with stools and a lit bottle wall; a VIP room behind sliding walnut doors with a round table for eight, a glass lazy susan and a crystal chandelier; a terrace with string lights, planters and tables. Drama props on the tables: a glass of water that gets thrown, a silver cloche, a ring box. Clips: `illuminate`, `open` (entrance and VIP doors), `flicker` (candles, 1 s loop), `flambe` (pan flare-ups), `spin` (lazy susan, 8 s loop), `twinkle` (string lights, aircraft lights), `splash`, `reveal`, `flythrough` (40 s: entrance -> dining room -> kitchen pass -> bar -> into the VIP room). Props alone: `ka_fine_dining_table` (flicker), `ka_water_splash` (splash: water thrown from a glass, 1.4 s), `ka_cloche_reveal` (reveal), `ka_ring_box_open` (open: lid opens, diamond sparkles), `ka_open_kitchen` (flambe), `ka_onyx_bar`, `ka_vip_round_table` (spin), `ka_terrace_string_lights` (twinkle), `ka_maitre_d_stand`.
  - `ka_set_hospital` (`a_set_hospital.py`, 'KURO MEDICAL CENTER', VIP hospital floor for drama scenes, 67k tris): elevators open onto a bright corridor with handrails and a white curved nurse station (monitors, files, two nurses); a waiting lounge with linked seat rows, a vending machine, a TV and waiting families; a three-bay ICU behind glass (beds with patients, monitors, IV stands, gas rails, privacy curtains); an operating theatre behind double doors under a lit IN SURGERY sign (operating table with a draped patient, twin surgical lamps, surgeons in green, instrument trolley, anaesthesia cart, x-ray viewer, steel cabinets, wall screens) with the family bench outside; and a VIP suite behind a sliding door (bed with a sleeping patient, monitor, IV, get-well flowers, fruit basket, cream sofa group, TV, city view). Clips: `illuminate`, `open` (OR doors, VIP door), `on` (IN SURGERY sign on from 3 s, off at 10 s), `beep` (ECG traces, heart LEDs), `breathe` (patients' chests, 4 s loop), `twinkle`, `flythrough` (40 s: elevator -> nurse station -> ICU -> the benches under the sign -> through the sliding door to the VIP bed). Props alone: `ka_nurse_station`, `ka_surgery_sign` (on), `ka_operating_table`, `ka_icu_bay` (beep), `ka_waiting_seats`, `ka_lying_patient` (breathe), `ka_get_well_flowers`, `ka_fruit_basket`.
  - `ka_set_garage` (`a_set_garage.py`, 'KURO TOWER B3', underground car park for drama scenes such as an ambush, a kidnapping or a face-off in the headlights, 293k tris): a 40 x 40 m concrete level 3 m high with painted bays, aisle arrows and road studs, a grid of columns with B3 signs and red-and-white corner guards, beams, red sprinkler mains and ducts, rows of fluorescent tubes (a few flicker), about 30 parked cars in assorted colours, a black hero sedan whose headlights snap on and which drives down the aisle, a ramp up with a clearance bar and barrier arm, a glass lift vestibule, green exit signs, fire hose cabinets and dome cameras that pan. Wear from the decal pack: oil stains under the bays, tyre scuffs in the aisles, wet patches and grime along the walls. Clips: `illuminate`, `flicker` (tubes, 3 s loop), `pan` (cameras, 6 s), `lights` (headlights on at 3 s), `drive` (sedan drives 24 m from 4 s), `open` (lift doors and barrier), `flythrough` (40 s: down the ramp -> along the aisle -> the flickering corner -> headlights come on -> back to the lift). Props alone: `ka_parking_column`, `ka_flicker_tube_light` (flicker), `ka_dome_cctv` (pan), `ka_exit_sign_glow`, `ka_hero_sedan` (lights, drive), `ka_garage_ramp`, `ka_lift_vestibule` (open), `ka_fire_hose_cabinet`.
  - `ka_set_hanok` (`a_set_hanok.py`, 'KURO BONGA', a chaebol family's traditional head house for drama scenes, 470k tris, at dusk): a walled hanok compound with a tall soseul gate and a black sedan waiting in the lane outside; a pale gravel courtyard with granite paving stones, stone lanterns, pines and a maple; the sarangchae on the left with the head of the family's study (writing desk, baduk board, shelves, calligraphy scroll); a square lotus pond with a pine island, koi and a pavilion over the water; the anchae on a granite platform at the back, a 7-bay hall whose open maru is set for an ancestral rite (8-panel peony screen, rite table with fruit towers and brass candlesticks, incense) with the family in hanbok bowing; the anbang with a glossy ondol floor, a mother-of-pearl wardrobe, the grandmother at a tea table and a paper lamp. Flower terraces, a jar terrace and bamboo behind. Clips: `illuminate`, `open` (gate leaves, lift-up doors, wardrobe), `bow` (6 s loop), `flicker` (candles), `smoke` (incense), `sway` (lanterns, bamboo), `swim` (koi, 20 s loop), `flythrough` (40 s: lane -> gate opens -> courtyard -> pond -> sarangchae -> onto the maru behind the bowing family -> into the anbang). Props alone: `ka_soseul_gate` (open), `ka_jesa_table` (flicker, smoke), `ka_peony_screen`, `ka_najeon_wardrobe` (open), `ka_jeol_bow` (bow), `ka_pond_pavilion` (swim), `ka_giwa_wall`, `ka_sarang_desk`, `ka_hanok_main_hall` (open), `ka_hanji_lamp`.
  thumb1-3, index1-3, middle1-3, ring1-3, pinky1-3. Free hands (`ka_hand_r`, `ka_hand_l`, `ka_glove_r`) have gesture clips
  `fist`, `point`, `peace`, `thumbs_up`, `ok`, `grab` (0.3 s in, hold to 1.2 s), `wave` (loop) and `count` (fist, then 1..5 fingers
  over 3 s). Prop hands are built already gripping: `ka_hand_phone` `scroll` (thumb swipes, feed scrolls), `ka_hand_pen` `write`,
  `ka_hand_coin` `flip`, `ka_hands_clap` `clap`, `ka_handshake` `shake`, `ka_hand_mouse` `move`/`click`,
  `ka_hand_pointer_sleeve` (4x size, pokes in from frame right) `poke`/`wag`. Scale the root up for close-ups.
- Atmosphere & background-motion pack (`a_atmo.py`, origin kept, real scale in meters, every clip loops seamlessly; drop into any set to add depth and life, no characters needed). Atmosphere: `ka_atmo_haze_room` (20 x 20 x 5 m soft haze, `drift`; makes distance read as distance), `ka_atmo_dust_room` (12 x 12 x 4 m floating dust motes, `drift`), `ka_atmo_god_rays` (3 x 2.4 m window with slanted light shafts, a lit floor patch with the bars' shadows and dust in the beam, `drift`, `shimmer`; put it against a wall, the room is on its -y side), `ka_atmo_ground_mist` (40 x 40 m low outdoor mist, `drift`), `ka_atmo_spot_cone` (visible 3 m downlight beam, origin on the floor under the lamp; for dark rooms, bars and stages). Background motion: `ka_bg_traffic_lane` (80 m two-lane road with 10 cars, headlights and tail lights, `traffic`, 16 s loop; hide `tl_road`, `tl_dashes`, `tl_edge*` to run the cars on your own street), `ka_bg_walkers` (14 pedestrians on a 30 m pavement walking both ways, `walk`, 20 s loop), `ka_bg_window_life` (12-storey night facade, 20 m wide, windows switch on and off and one TV flickers, `life`, 30 s loop), `ka_bg_bird_flock` (18 birds crossing about 25 m up, `fly`, 12 s loop), `ka_bg_curtain_breeze` (2.4 m sheer curtain billowing from its rod, `breeze`, 4 s loop), `ka_bg_cup_steam` (mug with steam rising, `steam`, 3 s loop), `ka_bg_failing_sign` (wall light-box sign that buzzes and drops out, `flicker`, 6 s loop). In three.js the haze and mist cards look best with `depthWrite: false` on their materials and `renderOrder` above the set; add `scene.fog = new THREE.FogExp2(color, 0.015)` and a bloom pass for the full effect. In Blender/Cycles raise Light Paths > Transparent to 64 or more, or stacked haze cards render black. Preview with a set: `EXTRA_GLBS="ka_atmo_haze_room@x,y,z,rz;..." python3 lm_render.py ka_set_X ...`.
- Weather & time-of-day pack (`a_wx.py`, origin kept, loops seamlessly). Skies, 100 m domes like `ka_sky_day`/`ka_sky_sunset`/`ka_sky_night` (scale up for big sets): `ka_tod_dawn` (low pink sun), `ka_tod_bluehour` (deep blue, first stars, thin moon; lit windows read best now), `ka_tod_overcast` (flat grey cloud, no hard shadows), `ka_tod_storm` (dark cloud; `flash`: lightning bolt and sky flash at 2.1 s and 5.6 s, 8 s loop). Matching three.js light, fog and exposure settings for day, golden, dusk, dawn, blue hour, night, overcast, storm and two interior looks are in `presets/time_of_day.json`. Weather: `ka_wx_rain_volume` (20 x 20 x 10 m rain with splashes on the ground, `fall`, 1.1 s loop; tile two or more for a street), `ka_wx_snow_volume` (20 x 20 x 10 m snowfall with sway, `fall`, 10 s loop), `ka_wx_wet_street` (20 x 20 m wet-ground overlay with mirror puddles and rings where drops land, `drip`, 2 s loop; lay it 2 mm over the road or pavement), `ka_wx_window_rain` (2 x 2.4 m pane with droplets and drops running down, `run`, 4 s loop; faces -y, put it in a window opening for rainy interior shots).
- Wear & tear decals (`a_wear.py`): single transparent cards that sit a few millimetres off a surface. Wall decals stand in the XZ plane facing -y, origin at their bottom centre: `ka_decal_grime_streaks` (2 m dirt runs under a sill or roof line), `ka_decal_water_stain` (1.2 m, also for ceilings), `ka_decal_crack` (1.5 m), `ka_decal_rust_drip` (0.5 x 1 m, under a bolt), `ka_decal_edge_grime` (4 x 1 m, along the foot of a wall), `ka_decal_peeling_paint` (1.5 m), `ka_decal_smudge` (0.8 m fingerprints for glass, screens, doors), `ka_decal_scratches` (1 m, metal or wood). Floor decals lie flat, origin at their centre: `ka_decal_floor_scuffs` (2 m), `ka_decal_oil_stain` (2 m, slightly glossy). Scale and rotate them freely and overlap a few for variety; in three.js set `polygonOffset: true, polygonOffsetFactor: -2, depthWrite: false` on their materials. `ka_wear_sampler` is a 6 m concrete corner with every decal applied (decal objects are named `dc_*`). Textures are in `tex/decal_*.png` for use on your own meshes.
- Camera transitions (`a_tr2.py`): screen effects to parent to the camera (`camera.add(obj)`); the cards sit 1 m in front of the lens and cover a 16:9 frame down to about a 24 mm lens. Give their materials `depthTest: false` and a high `renderOrder`, and swap the dark cards to `MeshBasicMaterial` so they stay pure black. Play once: `ka_tr_light_leak` (`leak`, 1.6 s, warm film leaks bloom over the frame at 0.8 s; cut there), `ka_tr_push_wipe` (`push`, 1.0 s, black panel with a soft edge covers the frame 0.4-0.6 s; cut at 0.5 s), `ka_tr_slide_wipe` (`wipe`, 1.2 s, five slanted KURO-colour bands, the last fills the frame at 0.6 s), `ka_tr_flash_white` (`flash`, 0.5 s, white flash peaking at 0.15 s).
- Cartoon FX (`ka_fx_*`) and `ka_room_subway_platform` keep their centre / platform-floor origin: put an FX at the spot it
  should burst from (next to a head, on a hit point) and scale it freely.

## Animation

Each asset's clips are glTF animations named in CATALOG.md. They are all in place (no root motion), so move the object
yourself for walks and runs.

```js
const gltf = await L('x/ka_person_student');            // or new GLTFLoader().loadAsync(url)
const obj = gltf.scene; scene.add(obj);
const mixer = new THREE.AnimationMixer(obj);
const clip = n => THREE.AnimationClip.findByName(gltf.animations, n);
const walk = mixer.clipAction(clip('walk')).play();

// one-shot gestures: play once and hold the last pose
const a = mixer.clipAction(clip('raise_hand'));
a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.reset().play();

// in the render loop
mixer.update(dt);
```

- **Looping clips** (walk, idle, flicker, spin, drift, fall, twinkle, float...) loop seamlessly.
- **Play once** with `LoopOnce` + `clampWhenFinished`: `raise_hand`, `point`, every icon's `pop`, FX `hit`/`burst`/`poof`/`blast`, `open` clips
  (doors, gift box, envelope, keyhole door), `turn` (book), `strike` (lightning), `clap` (clapperboard).
- Blend between clips with `action.crossFadeTo(other, 0.3)`.
- To scrub a clip to an exact frame for a shot: `action.play(); action.paused = true; action.time = t;`.

### People

All rigged people (every human in "Characters (rigged)", "More people" and "Rigged thinkers" in CATALOG.md; animals have their own rigs) share one 17-bone skeleton:
`hips, spine, chest, neck, head, upper_arm.L/R, forearm.L/R, hand.L/R, thigh.L/R, shin.L/R, foot.L/R`.
Because the bone names match, a clip from one person plays on any other
(`mixer.clipAction(otherGltf.animations[i], obj)`), and you can pose bones by hand:
`obj.getObjectByName('head').rotation.x = 0.3` (positive X bends forward / nods down).

Every rigged person has these 27 clips:

- loops: `idle, walk, run, wave, cheer, stand_phone, sit, sit_phone, clap, think, laugh, cry, look_around, dance,
  sit_type, sit_sleep, sit_think`
- hold the last pose (play with `LoopOnce` + `clampWhenFinished`): `raise_hand, point, slump, facepalm, surprised`
- one-shot that ends back at rest: `nod, shrug, bow` (Korean polite bow), `jump, head_shake`

The `sit_*` clips assume a seat about 0.45 m high under the hips (desk about 0.75 m for `sit_type` / `sit_sleep`).
Crowds (`ka_crowd_*`) are low-poly and unrigged, with one `sway` clip for background life.

### HQ human (`ka_human_hq`)

Version 3 (Dec 25, current): a natural young East Asian man about 1.78 m (white crewneck sweatshirt, navy chinos, white
sneakers), built by `src/a_human_hq3.py` on the MakeHuman hm08 base mesh and macro targets (CC0 1.0, files and licence in
`third_party/makehuman/`). The base body is shaped (70% Asian / 30% Caucasian young male, ideal proportions), re-posed to the
KURO A-pose, and skinned with bone-heat weights; jaw and upper-eyelid weights are added by hand so `talk` and blinks work.
The sweatshirt and chinos are grown from the body surface with clean neck, cuff, hem and ankle openings and fabric folds;
sneakers are sculpted separately. Hair is about 2,600 combed alpha cards over a thin scalp cap, brows are cards, skin tone
and contact shading are in vertex colours (glTF `COLOR_0`). Bone names and the 10 clips are the same as v1/v2.
About 180k triangles, 9 MB.

More people on the same pipeline and skeleton (`src/a_human_hq4.py`, same 10 clips): `ka_human_hq_woman` (young woman, 1.63 m,
chin-length bob, sweater and jeans), `ka_human_hq_suit` (office man, charcoal suit with shirt and tie, dress shoes) and
`ka_human_hq_senior` (middle-aged man, 1.70 m, salt-and-pepper hair, cardigan and slacks). The woman and the senior are scaled
on their root node, so read heights from the glTF scene, not the bones.
Work and school outfits on the same skeleton: `ka_human_hq_schoolgirl` (1.60 m, white blouse, red bow, pleated navy skirt that
follows the hips and thighs, knee socks, loafers), `ka_human_hq_schoolboy` (navy blazer, red tie, grey trousers),
`ka_human_hq_chef` (white chef jacket, long apron, toque) and `ka_human_hq_rider` (delivery rider, mint top, helmet with visor).
More jobs: `ka_human_hq_doctor` (knee-length white coat, blue shirt, tie), `ka_human_hq_nurse` (blue scrubs, white sneakers),
`ka_human_hq_police` (navy uniform, peaked cap with badge), `ka_human_hq_grandma` (short grey hair, cardigan, long skirt) and
`ka_human_hq_office_woman` (navy jacket, white blouse, pencil skirt).
Everyday crowd: `ka_human_hq_worker` (orange top, yellow hard hat), `ka_human_hq_shirt_man` (button shirt, slacks),
`ka_human_hq_ajeossi` (middle-aged man, grey top, khaki trousers), `ka_human_hq_tracksuit` (dark tracksuit with front zip) and
`ka_human_hq_hoodie` (grey hoodie with hood and drawstrings, jeans).

Kids and drama cast: `ka_human_hq_kid_boy` (1.30 m) and `ka_human_hq_kid_girl` (1.27 m) use the MakeHuman child targets
(`src/a_human_hq5.py`); `ka_human_hq_teen_boy`, `ka_human_hq_teen_girl` (PE tracksuits), `ka_human_hq_chaebol` (cream suit),
`ka_human_hq_gangster` (black suit, heavy build), `ka_human_hq_madam` (camel skirt suit, brown bob) and `ka_human_hq_young_mom`
(knit, apron, long hair) are in `src/a_human_hq6.py`, each with its own face shape from MakeHuman face targets.
Drama cast 2 (`src/a_human_hq7.py`): `ka_human_hq_chairman` (older man, silver hair, navy suit, burgundy tie),
`ka_human_hq_secretary` (black skirt suit, dark bob), `ka_human_hq_bodyguard` (tall, heavy build, black suit and tie),
`ka_human_hq_groom` (black suit, black tie), `ka_human_hq_bride` (white floor-length gown, long hair) and
`ka_human_hq_prisoner` (blue-grey uniform).
Drama cast 3 (`src/a_human_hq8.py`): `ka_human_hq_detective` (beige trench coat over a dark suit), `ka_human_hq_anchor`
(red jacket, navy skirt), `ka_human_hq_doctor_woman` (white coat), `ka_human_hq_grandpa` (white hair, brown knit),
`ka_human_hq_idol` (white jacket over black, bleached hair) and `ka_human_hq_housekeeper` (knit and apron).

Drama cast 4 (`src/a_human_hq9.py`): `ka_human_hq_soldier` (olive fatigues, patrol cap), `ka_human_hq_college_woman` (beige knit,
jeans), `ka_human_hq_barista` (black tee, brown apron), `ka_human_hq_lawyer_woman` (charcoal suit and skirt),
`ka_human_hq_flight_attendant` (navy suit and skirt) and `ka_human_hq_street_guy` (black cap, grey hoodie). A new
`hat='cap'` option (baseball cap, colour from `hat_col`) is available to every variant.

Drama cast 5 (`src/a_human_hq10.py`): `ka_human_hq_heiress` (cream jacket, camel skirt), `ka_human_hq_teacher_man`
(brown knit, slacks), `ka_human_hq_intern_woman` (light-blue blouse, navy skirt), `ka_human_hq_security_guard` (grey
uniform with cap and tie), `ka_human_hq_cleaner` (blue cap, apron) and `ka_human_hq_hiker` (red cap, zip jacket).

Drama cast 6 (`src/a_human_hq11.py`): `ka_human_hq_firefighter` (navy duty zip jacket and cap),
`ka_human_hq_reporter_woman` (beige trench coat), `ka_human_hq_tattoo_artist` (black hoodie), `ka_human_hq_trainee_girl`
(pink zip jacket), `ka_human_hq_producer` (long dark coat) and `ka_human_hq_market_vendor` (red apron, short grey hair).
From cast 6 on, casual tops fall from the bust apex instead of hugging it, and cloth AO is blurred so no dark points print.

Drama cast 7 (`src/a_human_hq12.py`): `ka_human_hq_police_woman` (navy uniform, cap, tie), `ka_human_hq_pilot`
(navy suit, cap, tie), `ka_human_hq_ceo_woman` (white trouser suit), `ka_human_hq_chef_woman` (whites, chef hat, apron),
`ka_human_hq_trainer` (black zip jacket, cap) and `ka_human_hq_fitness_woman` (teal zip jacket).

Drama cast 8 (`src/a_human_hq13.py`): `ka_human_hq_nail_artist` (pink apron), `ka_human_hq_painter_woman`
(canvas apron over a denim shirt), `ka_human_hq_fishmonger` (navy rubber apron, cap), `ka_human_hq_band_guitarist`
(black zip jacket), `ka_human_hq_skater_girl` (white zip jacket, navy skirt, knee socks) and `ka_human_hq_streamer_guy`
(purple hoodie). They pair with the nail salon, atelier, raw-fish restaurant, club room, ice rink and streamer room sets.

Drama cast 9 (`src/a_human_hq14.py`): `ka_human_hq_taxi_driver` (grey zip jacket, navy cap), `ka_human_hq_tarot_reader`
(plum top, long dark skirt), `ka_human_hq_football_player` (navy team top), `ka_human_hq_dabang_madam` (red skirt suit),
`ka_human_hq_toll_attendant` (navy uniform, tie and cap) and `ka_human_hq_matchmaker` (camel long-coat suit). They pair with the
drivers' diner, tarot cafe, locker room, dabang, toll plaza and matchmaking agency sets.

Drama cast 10 (`src/a_human_hq15.py`): `ka_human_hq_daycare_teacher` (pastel yellow top, jeans), `ka_human_hq_beauty_advisor`
(black skirt suit), `ka_human_hq_ferry_captain` (navy suit, tie, white cap), `ka_human_hq_pet_groomer` (teal top, black trousers),
`ka_human_hq_drummer` (black top, grey jeans) and `ka_human_hq_science_teacher` (white lab coat over shirt and tie). They pair with the
daycare, cosmetics floor, ferry cabin, pet salon, band room and science lab sets. Previews: `previews/human_hq/cast10/`.

Drama cast 11 (`src/a_human_hq16.py`): `ka_human_hq_hotel_concierge` (black suit, gold tie), `ka_human_hq_immigration_officer`
(navy uniform suit, tie, cap), `ka_human_hq_tennis_player` (white top, short white skirt, cap), `ka_human_hq_sales_manager` (grey skirt
suit), `ka_human_hq_bellhop` (red jacket, black tie, cap) and `ka_human_hq_tourist_woman` (pink top, light jeans). They pair with the
hotel lobby, passport control, tennis court, model house and arrivals hall sets. Previews: `previews/human_hq/cast11/`.

Drama cast 12 (`src/a_human_hq17.py`): `ka_human_hq_paramedic` (red-orange top, cap), `ka_human_hq_fisherman` (mustard top, cap,
older), `ka_human_hq_ski_instructor` (red top, black trousers, cap), `ka_human_hq_bartender` (black suit, burgundy tie),
`ka_human_hq_idol_boy` (white stage suit) and `ka_human_hq_idol_girl` (pastel top, short pleated skirt). They pair with the crash scene,
fishing boat, ski lodge, infinity pool, fan sign and idol dorm sets. Previews: `previews/human_hq/cast12/`.

Drama cast 13 (`src/a_human_hq18.py`): `ka_human_hq_film_director` (black cap, navy top, khaki trousers),
`ka_human_hq_radiographer` (bob hair, light blue scrubs), `ka_human_hq_range_instructor` (police cap, navy uniform),
`ka_human_hq_office_manager` (bob hair, beige top, black skirt), `ka_human_hq_courier` (brown cap and top) and
`ka_human_hq_stage_manager` (long hair, all black). They pair with the film stage, MRI suite, shooting range, police lineup,
subway exit and balcony sets. Previews: `previews/human_hq/cast13/`.

Drama cast 14 (`src/a_human_hq19.py`): `ka_human_hq_baseball_player` (blue cap, white uniform), `ka_human_hq_umpire`
(black cap, navy top, grey trousers), `ka_human_hq_physio` (bob hair, white top, navy trousers), `ka_human_hq_wedding_guest`
(long hair, pink top and long skirt), `ka_human_hq_video_owner` (older man, brown top, beige trousers) and
`ka_human_hq_boat_attendant` (white cap, orange top). They pair with the ballpark, rehab gym, garden wedding, video rental
and swan lake sets. Previews: `previews/human_hq/cast14/`.

Drama cast 15 (`src/a_human_hq20.py`): `ka_human_hq_pawnbroker` (older man, dark green top, brown trousers),
`ka_human_hq_jockey` (red helmet, red silks, white breeches), `ka_human_hq_bank_teller` (bob hair, navy top, grey trousers),
`ka_human_hq_mourner` (long hair, all black, long skirt), `ka_human_hq_ground_crew` (navy cap, high-vis yellow top) and
`ka_human_hq_burglar` (black cap, all black). They pair with the pawn shop, race track, bank vault, grave hill and jet
tarmac sets. Previews: `previews/human_hq/cast15/`.

Drama cast 16 (`src/a_human_hq21.py`): `ka_human_hq_potter` (bob hair, clay-brown top, grey trousers),
`ka_human_hq_tea_farmer` (older woman, pink cap, green top), `ka_human_hq_postal_worker` (navy cap, sky-blue top, navy
trousers), `ka_human_hq_tailor` (older man, charcoal top, grey trousers), `ka_human_hq_rafting_guide` (white helmet,
orange top, black trousers) and `ka_human_hq_lifeguard` (red cap, red top, yellow trousers). They pair with the pottery
studio, tea field, post office, tailor shop, rafting gorge and water park sets. Previews: `previews/human_hq/cast16/`.

Drama cast 17 (`src/a_human_hq22.py`): `ka_human_hq_baduk_master` (older man, grey hair, charcoal jacket),
`ka_human_hq_radio_dj` (long hair, black top, dark jeans), `ka_human_hq_archer` (bob, white top, navy trousers),
`ka_human_hq_stable_hand` (brown cap, olive top, brown trousers), `ka_human_hq_museum_docent` (navy jacket, long navy
skirt) and `ka_human_hq_dock_worker` (orange cap, safety-orange top, navy trousers). They pair with the baduk club, radio
booth, archery range, stable, museum hall and container port sets. Previews: `previews/human_hq/cast17/`.

All 121 HQ people (Dec 27) share 29 clips: the 10 base clips above, six expressions, eight drama gestures and five whole-body actions.
- Expressions (`src/human_expr.py`): `smile`, `laugh`, `angry`, `shout`, `sad`, `surprised`. The face shapes are glTF morph
  targets named `smile`, `angry`, `sad`, `surprised` on the skin (and brows), so you can also mix them over any other clip by
  setting `mesh.morphTargetInfluences[mesh.morphTargetDictionary['smile']] = 0.8` (e.g. `talk` + smile).
- Gestures (`src/human_actions.py`, posed with IK at each person's own head size, then baked): `phone` (hand at the ear,
  talking, holds), `drink` (cup from chest to mouth and back), `slap` (raise and swing across), `point`, `arms_crossed` (holds),
  `cry` (hands over the face, sad face), `shock` (hands to the eyes, surprised face), `clap`.
- Whole-body actions: `kneel` (drops to both knees, hands pressed together, bows twice), `bow` (polite 90-degree insa),
  `punch` (right straight), `lie_back` (lies flat face up on the floor, breathing; lift the root for a bed), `type` (seated like
  `sit_idle`, hands on a keyboard about 0.74 m high and 0.35 m in front, fingers tapping). All 26 HQ people have 29 clips.
- Hand props: non-deforming bones `grip.L` / `grip.R` sit in each palm. Parent a prop to the grip bone's node: an upright
  object (cup, bottle, glass) needs no rotation, its +z points up when the hand is held at the chest; move it down along z so the
  palm closes around its lower half (`ka_iced_americano`: offset z -0.06). A phone (`ka_smartphone_hero`) at the ear in
  `phone` uses rotation (90, 0, 90) degrees.

Versions 1-2 (`src/a_human_hq.py`, Dec 23) were sculpted with signed-distance shapes; their notes follow.

A higher-detail, smoothly skinned young man (white crewneck sweatshirt, navy chinos, white sneakers), about 1.78 m.
It is one armature with skinned meshes (clothes/body, head and neck, two hands with five-finger bones each) plus hair,
brows, eyes, moving upper eyelids and teeth. Built by `src/a_human_hq.py` (smooth signed-distance modelling in `src/sdfmesh.py`).

Version 2 (Dec 23): rebuilt head anatomy (skull and fuller back of head, brow ridge, eye sockets and lid creases, cheekbones,
jaw, nose wings, lip shapes, detailed ears; `src/human_parts2.py`), hair as about 1,700 combed alpha cards over a thin cap,
card brows and lashes, skin tone variation and baked contact shading in vertex colours (glTF `COLOR_0`; clothes colours are
in the vertex colours too), fabric folds (cuffs, elbows, armpits, hem, knees, ankles), fingernails and smoothed joint weights.
Bones and clip names are unchanged. Hair, brow and lash cards use alpha: in three.js keep `alphaTest`/`transparent` from the
glTF material and use vertex colours (`vertexColors: true` is set by GLTFLoader when `COLOR_0` exists).

- Bones: the shared names above (`hips, spine, chest, neck, head, upper_arm.L/R, forearm, hand, thigh, shin, foot`) plus
  `shoulder.L/R, toe.L/R, jaw, eye.L/R, lid.L/R` and `f_{thumb,index,middle,ring,pinky}{1,2,3}.L/R`.
- Rest pose is an A-pose (arms about 36 degrees from vertical), so the older 17-bone clips do not line up on it; use its own clips.
- Clips (in place, play the model yourself for travel): `idle` (breathing, blinks), `walk`, `sit_down`, `sit_idle`, `stand_up`
  (seat about 0.45 m high, 0.16 m behind the heels), `talk` (jaw + hand gestures), `turn_head` (eyes lead), `wave`, `nod`, `think`.
- Face: `jaw` rotation X opens the mouth; `lid.L/R` rotation X about -0.95 closes the eyes; `eye.L/R` Z looks left/right, X up/down.

### Mechanisms

Moving parts are separate named nodes with their pivot at the hinge, so you can also drive them directly
(`obj.getObjectByName('lid').rotation.x = ...`). Cutaway rooms name each door clip separately (e.g. `open_l0`,
`open_r1`, `open_end` in the hallway). The subway car's `roof` node can be hidden for top-down shots.

## Hero-quality sets (close-up ready)

`ka_set_bike_shop` was rebuilt for close-ups (`src/a_set_bike_shop_hq.py`, bikes in `src/bike_hq.py`, tools in
`src/tools_hq.py`). The bikes use real 54 cm road geometry (wheelbase 973 mm, chainstays 410 mm, 73/73 degrees),
a real chain (figure-of-eight plates, rollers, pins), 2x11 cassette, disc rotors, 24 laced spokes, drop bar with hoods
and gumwall tyres. Materials are tileable PBR sets from `src/pbrgen.py` (albedo, roughness, normal; no photos).
The real light sources are saved next to the GLB as `glb/ka_set_bike_shop.lights.json`; render with
`python3 src/set_render.py ka_set_bike_shop out.jpg 1600 128 "x,y,z/tx,ty,tz/lens"` (area lights, HDRI through the
glazing, skin subsurface, optional `FSTOP=`). `glb/ka_set_bike_shop_lite.glb` is a decimated copy for wide shots.
Its shop mechanic is `ka_human_hq_bike_mechanic` (`src/a_human_hq23.py`: woven fabric maps with wrinkles, canvas
apron, denser hair, skin pore map). Previews and before/after sheets: `previews/hero_bikeshop/`.

## Swappable materials (screens, boards, pages)

Materials listed under "swappable materials" in CATALOG.md have clean 0–1 UVs across their face, so you can put
your own image, canvas or video on them:

```js
obj.traverse(o => { if (o.material?.name === 'Screen') {
  o.material.map = new THREE.VideoTexture(videoEl);       // or CanvasTexture / TextureLoader
  o.material.map.colorSpace = THREE.SRGBColorSpace; o.material.map.flipY = false;
  o.material.emissiveMap = o.material.map; o.material.emissive.set(0xffffff); o.material.needsUpdate = true;
}});
```

Names used: `Screen, Whiteboard, Chalkboard, ProjScreen, Signboard, AdPanel, Menu, NameTag, PageL, PageR,
LetterPaper, ScrollPage, Sign0-2, Wallpaper`.

## Yeouido (whole-island city set)

Seoul's Yeouido island, built from knowledge at real scale (1 unit = 1 m). Blender x runs along the island axis
(west → east), +y points north across the Han toward Mapo; in three.js that is x, z = -y.

- `ka_set_yeouido` is the island: roads with lanes, crosswalks and sidewalks, Yeouido Park (pond, pavilion, plaza,
  ~1,400 trees, cherry edges), Hangang Park and the ferry pier, the riverbank, all bridges (Mapo, Wonhyo, Seogang arch,
  Hangang railway truss, three over Saetgang), about 110 office/low-rise blocks and about 170 apartment slabs with
  balconies, railings, AC units and lit entrance halls, street trees and lamps. The 9 landmarks below are placed in it.
  Office towers have 6 m deep glass lobbies (mullion grid, columns, steel entrance canopy, revolving door, sign monolith,
  bollards) and tall ones carry a BMU crane, louvre screen and cooling towers on the roof. Low-rise shop blocks have real
  glazed shop fronts at street level (granite riser, mullions, glass doors, a lit 4 m deep shop with counters, shelves
  and pendants), fabric awnings and lit blade signs (`storefront()` in `a_yd_kit.py`). Tower shop podiums get a lighter
  version (glass, piers, mullions, doors, counters; `podium_base='shops_lite'`, the default) so the island GLB stays
  under 100 MB; `podium_base='shops'` gives the full one, `'painted'` only the painted band and `'lobby'` a glass office
  lobby (KBS, KRX). Road paint is flat quads.
- `ka_set_yeouido_banks` is everything across the water: the Mapo and Yeongdeungpo banks (detailed first two rows,
  simple far blocks behind), Bamseom, Namsan with N Seoul Tower, Gwanaksan and a ring of horizon ridges.
- `ka_set_yeouido_traffic` holds the moving parts: about 280 cars on the main roads and a cruise boat (clip `traffic`,
  40 s loop) and `cam_flythrough` (clip `flythrough`, a 60 s aerial pass).
- `ka_set_yeouido_cars` holds the ~1,050 parked and queued cars (kept out of the island GLB so it stays under GitHub's
  100 MB limit; positions in `src/yd_car_spots.json`). All cars, parked and moving, are Sketchfab models: Tesla Model S,
  Model Y and Cybertruck, BMW M4 and M3 Touring, Porsche 911 GT3, Lamborghini Aventador, Mercedes-AMG G 63, Rolls-Royce
  Dawn. Seven of them are CC BY-NC / CC BY-NC-SA: non-commercial videos only. Credits: `sketchfab/yeouido/credits.txt`.
  Load all four GLBs at the same origin.
- Landmarks, each also its own GLB with its origin at the building's centre: `ka_yd_63` (63 Building), `ka_yd_parc1`
  (Parc1 towers and The Hyundai), `ka_yd_ifc` (IFC towers and mall), `ka_yd_assembly` (National Assembly),
  `ka_yd_kbs`, `ka_yd_lgtwin`, `ka_yd_fki`, `ka_yd_gospel` (Full Gospel Church), `ka_yd_krx` (Korea Exchange).
  KRX has vertical panel fins, floor bands, a crown, a glass lobby and the bronze bull and bear on a plinth in its
  forecourt (moved outdoors in 2022); KBS has deep concrete fins, the red-white mast with relay drums and guy lines,
  a satellite dish farm on the annex roof, an entrance canopy, a plaza with flagpoles and three OB trucks.
- Sources: `src/a_yd_kit.py` (facade materials, office/apartment/low-rise generators, rooftops, lobbies),
  `src/a_yd_landmarks.py`, `src/a_set_yeouido.py`, facade textures from `src/textures15.py` (`tex/yd_*`).
  Previews: `previews/yeouido/` in the shared project folder.
- Rendering in Blender with `src/lm_render.py`: `NOGROUND=1` hides the default ground, `CLIP=60000` sets the camera
  far clip, `MIST=0.00003` adds a bounded haze layer, `LAMPLIGHTS=15000` puts a warm spotlight under every street lamp
  for night shots, and `EXTRA_GLBS="ka_set_yeouido_banks@0,0,0,0;ka_set_yeouido_traffic@0,0,0,0;ka_set_yeouido_cars@0,0,0,0"` loads the other parts.
  `EXPO=-0.5` sets the exposure for outdoor shots, and `SUNEL=28 SUNAZ=100` set the sun's height and direction (a low side
  sun brings out the facade depth). Signs are in English (no Korean font in the build).
- `yeouido_full.blend` (87 MB, open straight in Blender 4.2+/5): the whole Yeouido set in one file with every texture
  packed: island, landmarks, Brighten, streets, park, river, opposite banks, parked cars, the night look from
  `nightfx.py` (window lights, aviation lights, uplights, street lights, light trails) and nine cameras named `CAM_*`
  (night street, night skyline, night 63, street corner, crossing, Brighten, park C-47, river stage, main). Cycles is set
  up; on a Mac pick Metal in Preferences > System for GPU rendering. The driving cars and the aerial flythrough are in
  `yeouido_traffic.blend` (33 MB, same origin): File > Append its objects to add them. Made with
  `SAVE_BLEND=... CAMS=... python3 lm_render.py` (see `src/lm_render.py`).
- Street, park and river detail (`src/a_yd_street.py`, `ka_set_yeouido_street`, same origin as the island, 11 MB):
  Korean horizontal 4-lamp signals on mast arms with blue road-name plates, pedestrian signals, yellow tactile paving
  at every crosswalk and a guide line along the sidewalks, lane arrows, manholes, median guard fences on the 40 m+
  roads, bus shelters with arrival screens, benches, twin bins, hydrants, cabinets, bollards, tree grates, glass metro
  entrances with line-number posts (Yeouido 5/9, Yeouinaru 5, National Assembly 9), public-bike racks; in Yeouido Park
  lamps and benches on the promenade, the C-47 transport plane on display, toilets, boards and fountains; on the river
  a railing and lamps all round, stepped river stands, the Mulbit floating stage, convenience pavilions with parasols,
  shade canopies and Seoul Marina with yachts. Road names on the plates are approximate.
- Named buildings from the research (`src/a_yd_named.py`, `ka_set_yeouido_named`): Brighten Yeouido on the former MBC
  site (two 49-floor apartment towers and a 46-floor officetel turned 45 degrees, glass-railing balconies on every
  floor, uneven planted terraces low down, Anchor One 32-floor office with fins, the terraced Brighten Square podium
  with a roof garden). In the island: West Yeouido kept to 12 floors (Assembly height limit), Sibeom Apartments at
  12 floors in white, apartment names from the real complexes. Notes and sources: `research/yeouido_areas.md`.
- Night look (`src/nightfx.py`, render time only): `NIGHTFX=1` with mode `night` breaks every facade's lit-window map
  into single windows that are on or off (offices about 45 % on, homes more; `WINDOWS_ON=.45`) in warm, neutral or
  cool white, adds red aviation lights on roofs over 90 m and white strobes over 200 m, uplights on the landmarks
  (`UPLIGHT=1`), a light under every street and park lamp, long-exposure head and tail light trails in every lane
  (`TRAILS=0` turns them off), mirror-dark water and a deep blue sky with a warm city glow at the horizon.
  Example: `NIGHTFX=1 NOGROUND=1 CLIP=60000 EXPO=0.8 EXTRA_GLBS="ka_set_yeouido_banks@0,0,0,0;ka_set_yeouido_street@0,0,0,0" python3 lm_render.py ka_set_yeouido night out.jpg 1920 128 "-138,-430,9/-150,200,4/24"`
- Photoreal pass (`src/photoreal.py`, render time only, the GLBs stay the same): `PHOTO=1` adds weathering to every
  facade and kit material (rain streaks, dirt near the ground, grime in corners and worn edges; `WEATHER=1.6` is the
  default strength, 0 turns it off, 2.5 is heavy), turns glass into clear reflective glass with slight waviness, adds a
  real camera (36 mm sensor, depth of field focused on the target; `FSTOP=8` for wide shots, `FSTOP=4` for close ones),
  bloom (`BLOOM=.25`), slight lens dispersion and a vignette, denoising and AgX colour. `HDRI=/path/sky.exr` (with
  `HDRI_S` strength and `HDRI_ROT` degrees) lights the scene from a sky photo instead of the built-in sky.
- Facades have real depth: glass towers carry 3D mullions, floor bands and fins on the painted window grid, stone
  towers carry piers and window sills (`SKIN` in `a_yd_kit.py`; `SKIN_ON[0] = False` builds the flat version).
- Landmarks were checked against published facts (heights, floors, plan sizes, facade systems): the Assembly is
  122 x 81 m with 24 octagonal 32.5 m columns and a 64 m copper dome topping out near 69 m; FKI has the folded facade
  (vision glass tilted 15 degrees down, PV spandrels 30 degrees up); 63 is one smooth taper of near-mirror gold glass
  with the mast frame on the roof; Parc1 has red mega braces and Tower 2 at 247 m, The Hyundai six floors under three
  pitched skylights; IFC's mall is underground under two glass pavilions and an angular skylight spine; KRX has amber
  stone panels (`stone_amber`). Each function's docstring in `a_yd_landmarks.py` lists the figures it follows.

## Rebuilding or changing an asset

Sources are in `src/` (Blender 5.x `bpy` module, Python 3.13).

- `python3 src/a_ground.py` builds every asset in that file; `python3 src/a_ground.py ka_pond` builds one.
- `python3 src/preview.py ka_pond` renders `preview/ka_pond.jpg`.
- `python3 src/gen_catalog.py` regenerates CATALOG.md.
- Shared helpers: `kit.py` (materials, meshes, clips, export), `rig.py` (skeletons), `furn.py` (furniture parts),
  `textures*.py` (procedural textures written to `tex/`).

## Elevator cast v2 (2026-12-27)

New files (the old `ka_human_hq_<name>.glb` files are unchanged):
`glb/ka_human_hq_suit_v2.glb`, `ka_human_hq_ajeossi_v2.glb`, `ka_human_hq_grandma_v2.glb`,
`ka_human_hq_security_guard_v2.glb`, `ka_human_hq_rider_v2.glb`, `ka_human_hq_kid_boy_v2.glb`,
`ka_human_hq_science_teacher_v2.glb`. Same skeleton and all old clip names; built by `src/a_human_hq_v2.py`.

What changed: neutral brows (strand brows, no sad tilt), fuller lower lip, age lines on older people,
ajeossi moustache + belly, grandma white perm + thinner lips, rider open-face helmet clear of the eyes,
suit/guard/teacher tie rebuilt flat on the shirt (no float, does not poke through the jacket),
woven fabric maps on clothes, security guard has his own face and navy uniform.

New clips (all characters): `sprint` (0.6 s loop, in place, about 5.5-5.7 m/s root speed if you move the
root forward), `run_stop` (2.4 s, in place: two strides, brake lunge, wobble, recover),
`button_mash` (2 s, right index jabbing a panel ~0.4 m in front), `panic_look` (3 s),
`shrug` (1.6 s), `blink` (0.4 s), `eyes_closed` (2 s hold). Feet are grounded per frame from the shoe
meshes (sole error under 1 mm at build time).

Previews: `previews/elevator_cast_v2/`.

### Elevator cast v2, pass 2 (2026-12-28)

Same file names, skeleton and clip names. Per-person bone structure (jaw, cheeks, chin, nose, mouth width),
thinner lips set back, neutral brows, hair cuts (side part, short, buzz, bowl, swept back with receding temples),
reading glasses on the science teacher, turn-down shirt collars, knit neck ribs on crew necks, heather/slub fabric
maps with a crinkle normal, cloth wrinkles, a clean hem band where the jacket/lab coat meets its skirt part,
security guard in a light-blue uniform shirt with collar, epaulettes, flap pockets, name tag and a plain badge
(fictional marks only). `button_mash` now reaches a chest-high panel with the index finger out; `sprint` leans
further forward with bigger arm swings. Mechanic: thinner lips, smooth neck strap. Before/after photos:
`previews/elevator_cast_v2/pass2/`.

### Elevator cast v2, pass 3 (2026-12-28)

Same file names, skeleton and clip names. Suit and lab coat are now one garment down to the hip: the lower part
continues the jacket (same colour, texture scale and weights, no waist seam), the suit front curves open below the
waist button, both have notched lapels, buttons on the front line, hip pockets and a breast pocket. Fabric wrinkles
are finer, with big folds only at the elbows, armpits and waist. Guard collar lies down round the neck; crew necks
have a thin knit rib. Eyes differ per person (size, outer-corner tilt, single or double lid) and so do brow
thickness and spacing. Before/after photos: `previews/elevator_cast_v2/pass3/`.

### Elevator cast v2, final pass (2026-12-28)

Same file names, skeleton and clip names. Suit and lab coat: the jacket body falls straight from the chest to the
hips and blends into the lower part over 7 cm, so there is no waist step; a closing edge runs from the bottom of the
lapel to the hem; suit hip pockets have thick flaps with top-stitching and a welt opening. Guard: shirt strips that
ran up the neck are trimmed, the collar band wraps the neck and its fall lies on the shirt, epaulettes sit flat on
the shoulders. Photos: `previews/elevator_cast_v2/pass4/`.
