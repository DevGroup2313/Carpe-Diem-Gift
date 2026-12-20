// The sound track for a preview film, made by the browser's own sound engine (an OfflineAudioContext), from Vesta's own code:
// room(), nz() and voice() are taken word for word from Carpe Diem's p_vesta95.py, with its bus at Vesta's usual level (2 x 0.5).
// Nothing is made louder or softer afterwards.
//   node stone_offline.js OUT.wav seconds "1.53:hop,4.33:glint,7.13:bloom" [pan]
const { chromium } = require('playwright');
const fs = require('fs');

const SRC = fs.readFileSync('/home/user/Carpe-Diem-Gift/source/carpe_diem_1095/p_vesta95.py', 'utf8');
function cut(start, endMark) {
  const a = SRC.indexOf(start); if (a < 0) throw new Error('not found: ' + start);
  const b = SRC.indexOf(endMark, a); if (b < 0) throw new Error('not found: ' + endMark);
  return SRC.slice(a, b + endMark.length);
}
const ROOM = cut('function room(c,sec,decay){', 'return b;}');
const NZ = cut('function nz(c){', 'return NZ=b;}');
const VOICE = cut('function voice(c,out,t,name,pan){', 'else{plunk(t,pan,0.85);}}');

(async () => {
  const [out, secs, spec, panArg] = process.argv.slice(2);
  const b = await chromium.launch();
  const p = await b.newPage();
  const res = await p.evaluate(async ({ secs, spec, pan, ROOM, NZ, VOICE }) => {
    const SR = 44100, c = new OfflineAudioContext(2, Math.ceil(SR * secs), SR);
    const W = window;
    // eslint-disable-next-line no-new-func
    const make = new Function('W', 'c', 'spec', 'pan',
      'var NZ=null;' + ROOM + NZ + VOICE +
      'var bus=c.createGain();bus.gain.value=1;var cv=c.createConvolver(),wet=c.createGain();cv.buffer=room(c,1.2,3.6);wet.gain.value=0.20;' +
      'bus.connect(c.destination);bus.connect(cv);cv.connect(wet);wet.connect(c.destination);' +
      'bus.gain.setValueAtTime(Math.max(0.0001,2*0.5),0);' +
      'spec.split(",").forEach(function(s){var a=s.split(":");voice(c,bus,(+a[0])+0.01,a[1],pan);});' +
      'return cv.normalize;');
    const norm = make(W, c, spec, pan);
    const buf = await c.startRendering();
    const L = buf.getChannelData(0), R = buf.getChannelData(1), n = L.length;
    let pk = 0, ss = 0;
    const i16 = new Int16Array(n * 2);
    for (let i = 0; i < n; i++) {
      const l = L[i], r = R[i];
      pk = Math.max(pk, Math.abs(l), Math.abs(r)); ss += l * l + r * r;
      i16[2 * i] = Math.max(-32768, Math.min(32767, Math.round(l * 32767)));
      i16[2 * i + 1] = Math.max(-32768, Math.min(32767, Math.round(r * 32767)));
    }
    let s = ''; const u8 = new Uint8Array(i16.buffer);
    for (let i = 0; i < u8.length; i += 32768) s += String.fromCharCode.apply(null, u8.subarray(i, i + 32768));
    return { b64: btoa(s), n, pk, rms: Math.sqrt(ss / (2 * n)), norm };
  }, { secs: +secs, spec, pan: +(panArg || 0), ROOM, NZ, VOICE });
  await b.close();
  const pcm = Buffer.from(res.b64, 'base64');
  const h = Buffer.alloc(44);
  h.write('RIFF', 0); h.writeUInt32LE(36 + pcm.length, 4); h.write('WAVE', 8); h.write('fmt ', 12);
  h.writeUInt32LE(16, 16); h.writeUInt16LE(1, 20); h.writeUInt16LE(2, 22); h.writeUInt32LE(44100, 24);
  h.writeUInt32LE(44100 * 4, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(16, 34); h.write('data', 36); h.writeUInt32LE(pcm.length, 40);
  fs.writeFileSync(out, Buffer.concat([h, pcm]));
  console.log('wrote', out, 'peak', res.pk.toFixed(4), 'rms', res.rms.toFixed(5), 'convolver normalised:', res.norm);
})();
