// KURO asset library helper for three.js episodes.
//   const lib = await KuroAssets.open('../kuro-assets');
//   lib.categories()            -> [{id, ko, en, count}]
//   lib.list('food')            -> asset records (name, glb, preview, size_m, clips, ...)
//   lib.find('pot')             -> records whose name contains the text
//   const { scene, play, clips } = await lib.load('ka_human_hq');  play('walk'); lib.update(dt) every frame
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

export class KuroAssets {
  static async open(root = '../kuro-assets') {
    const lib = new KuroAssets(); lib.root = root.replace(/\/$/, '');
    lib.data = await (await fetch(`${lib.root}/index/assets.json`)).json();
    lib.byName = new Map(lib.data.assets.map(a => [a.name, a]));
    lib.loader = new GLTFLoader(); lib.mixers = [];
    return lib;
  }
  categories() { return this.data.categories; }
  list(cat) { return this.data.assets.filter(a => !cat || a.category === cat); }
  find(text) { const t = text.toLowerCase(); return this.data.assets.filter(a => a.name.includes(t) || (a.group || '').toLowerCase().includes(t)); }
  info(name) { return this.byName.get(name); }
  async load(name) {
    const a = this.byName.get(name); if (!a) throw new Error(`unknown asset ${name}`);
    const gltf = await this.loader.loadAsync(`${this.root}/${a.glb}`);
    const scene = gltf.scene, mixer = new THREE.AnimationMixer(scene); this.mixers.push(mixer);
    const clips = Object.fromEntries(gltf.animations.map(c => [c.name, c]));
    let cur = null;
    const play = (clip, { once = false, fade = 0.25 } = {}) => {
      const c = clips[clip]; if (!c) throw new Error(`${name} has no clip ${clip}: ${Object.keys(clips).join(', ')}`);
      const act = mixer.clipAction(c); act.reset();
      if (once) { act.setLoop(THREE.LoopOnce, 1); act.clampWhenFinished = true; }
      if (cur && cur !== act) cur.crossFadeTo(act, fade, false);
      act.play(); cur = act; return act;
    };
    return { scene, gltf, mixer, clips: Object.keys(clips), play, info: a };
  }
  update(dt) { for (const m of this.mixers) m.update(dt); }
}
