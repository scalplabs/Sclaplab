# KURO person with recorded human motion

`glb/ka_human_hq_suit_move.glb` = `ka_human_hq_suit_v2` with all 36 old clips plus 9 new ones made from recorded people.
Three mesh fixes: the breast-pocket welt no longer sticks out, the hair stays on when the neck bends, and the jacket rides on the thighs instead of being cut by them.

| clip | what | length | how to use |
|---|---|---|---|
| `walk_real` | walk | 1.12 s loop | in place: move the root forward 1.371 m/s |
| `jog_real` | easy run | 0.73 s loop | in place: 3.647 m/s |
| `run_real` | full run, upright | 0.70 s loop | in place: 4.270 m/s |
| `sprint_real` | rushing run, leaning far forward | 0.63 s loop | in place: 4.302 m/s |
| `walk_turn` | stands, walks 4.3 m, stops, turns, walks back | 6.4 s | travels by itself: do not move the root |
| `run_turn` | stands, runs, brakes, turns, runs back, stops | 4.4 s | travels by itself |
| `run_stop_real` | running, brakes to a stop | 1.6 s | travels by itself (3.5 m) |
| `jump_real` | crouch, forward jump, landing | 4.0 s | travels by itself (2.5 m) |
| `pick_up` | bends down (hand stays above the floor), comes up, walks on | 3.1 s | travels by itself |

For the loops use the speed exactly, or change speed and `timeScale` together; any other speed makes the feet slide.
The speed is also in the file: `clip.userData.speed_mps` in three.js.

```js
const p = await lib.load('ka_human_hq_suit_move');   // after adding index/ka_human_hq_suit_move.json to assets.json
p.play('walk_real'); const v = p.gltf.animations.find(c => c.name === 'walk_real').userData.speed_mps;
// each frame:  lib.update(dt); p.scene.position.z += v * dt;      (the person faces +z)
```

Other people on the same skeleton: `python3 src/a_human_move.py glb/ka_human_hq_NAME.glb glb/ka_human_hq_NAME_move.glb`.
Skirts and long coats have not been tried. Source and terms: `third_party/cmu_mocap/NOTICE.txt`.
