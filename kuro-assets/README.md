# KURO assets (`kuro-assets/`)

Hand-modelled 3D assets for the KURO episodes, built in code with Blender Python (no AI generation, no paid tools).
Every asset is one self-contained `.glb` in `glb/` (textures embedded), with a preview render in `preview/`.
The full list with sizes, clip names and swappable materials is in **[CATALOG.md](CATALOG.md)**.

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
  thumb1-3, index1-3, middle1-3, ring1-3, pinky1-3. Free hands (`ka_hand_r`, `ka_hand_l`, `ka_glove_r`) have gesture clips
  `fist`, `point`, `peace`, `thumbs_up`, `ok`, `grab` (0.3 s in, hold to 1.2 s), `wave` (loop) and `count` (fist, then 1..5 fingers
  over 3 s). Prop hands are built already gripping: `ka_hand_phone` `scroll` (thumb swipes, feed scrolls), `ka_hand_pen` `write`,
  `ka_hand_coin` `flip`, `ka_hands_clap` `clap`, `ka_handshake` `shake`, `ka_hand_mouse` `move`/`click`,
  `ka_hand_pointer_sleeve` (4x size, pokes in from frame right) `poke`/`wag`. Scale the root up for close-ups.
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

### Mechanisms

Moving parts are separate named nodes with their pivot at the hinge, so you can also drive them directly
(`obj.getObjectByName('lid').rotation.x = ...`). Cutaway rooms name each door clip separately (e.g. `open_l0`,
`open_r1`, `open_end` in the hallway). The subway car's `roof` node can be hidden for top-down shots.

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

## Rebuilding or changing an asset

Sources are in `src/` (Blender 5.x `bpy` module, Python 3.13).

- `python3 src/a_ground.py` builds every asset in that file; `python3 src/a_ground.py ka_pond` builds one.
- `python3 src/preview.py ka_pond` renders `preview/ka_pond.jpg`.
- `python3 src/gen_catalog.py` regenerates CATALOG.md.
- Shared helpers: `kit.py` (materials, meshes, clips, export), `rig.py` (skeletons), `furn.py` (furniture parts),
  `textures*.py` (procedural textures written to `tex/`).
