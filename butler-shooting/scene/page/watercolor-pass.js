// watercolor-pass.js — Reusable Three.js r128 Architectural & Anatomical Watercolor NPR Pipeline
// Translates live 3D scenes (Butler Farm Show grounds, crowd, and Da Vinci anatomical skull)
// into Thomas Wells Schaller / LessWrong ink-and-wash watercolor at 60 fps.
// Zero external dependencies beyond Three.js r128.
(function () {
  const V3 = THREE.Vector3;

  // ---- 1. Re-style existing Grounds scene materials into the 8-pigment watercolor palette ----
  function makeWatercolorSky() {
    const c = document.createElement('canvas');
    c.width = 4; c.height = 256;
    const ctx = c.getContext('2d');
    const g = ctx.createLinearGradient(0, 0, 0, 256);
    g.addColorStop(0.00, '#dde5eb'); // pale cerulean-slate upper wash
    g.addColorStop(0.45, '#efeae0'); // warm cotton paper horizon
    g.addColorStop(1.00, '#f4efe4'); // cold-press paper base
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 4, 256);
    const t = new THREE.CanvasTexture(c);
    t.encoding = THREE.sRGBEncoding;
    return t;
  }

  // Re-grade the aerial ground photo into airy sunlit Raw Sienna / Cream Paper + cool Payne's Grey shadows
  function regradeGroundTexture(groundMesh) {
    const map = groundMesh && groundMesh.material && groundMesh.material.map;
    if (!map || !map.image) return;
    const img = map.image;
    const cv = document.createElement('canvas');
    cv.width = img.width; cv.height = img.height;
    const ctx = cv.getContext('2d');
    ctx.drawImage(img, 0, 0);
    const id = ctx.getImageData(0, 0, cv.width, cv.height);
    const p = id.data;
    for (let i = 0; i < p.length; i += 4) {
      const r = p[i] / 255, g = p[i + 1] / 255, b = p[i + 2] / 255;
      const lum = 0.2126 * r + 0.7152 * g + 0.0722 * b;
      // Airy watercolor ramp: soft slate shadows -> sunlit warm ochre-cream field -> untouched paper highlights
      let nr, ng, nb;
      if (lum < 0.38) {
        const k = lum / 0.38;
        nr = 0.46 + (0.89 - 0.46) * k;
        ng = 0.53 + (0.80 - 0.53) * k;
        nb = 0.62 + (0.63 - 0.62) * k;
      } else {
        const k = Math.min(1, (lum - 0.38) / 0.62);
        nr = 0.89 + (0.97 - 0.89) * k;
        ng = 0.80 + (0.95 - 0.80) * k;
        nb = 0.63 + (0.91 - 0.63) * k;
      }
      const greenness = Math.max(0, g - Math.max(r, b));
      if (greenness > 0.03) {
        const gk = Math.min(0.35, greenness * 2.0);
        nr = nr * (1 - gk) + 0.64 * gk;
        ng = ng * (1 - gk) + 0.72 * gk;
        nb = nb * (1 - gk) + 0.68 * gk;
      }
      p[i]     = Math.min(255, Math.max(0, Math.round(nr * 255)));
      p[i + 1] = Math.min(255, Math.max(0, Math.round(ng * 255)));
      p[i + 2] = Math.min(255, Math.max(0, Math.round(nb * 255)));
    }
    ctx.putImageData(id, 0, 0);
    const nt = new THREE.CanvasTexture(cv);
    nt.encoding = THREE.sRGBEncoding;
    nt.anisotropy = 8;
    groundMesh.material.map = nt;
    groundMesh.material.color.setHex(0xffffff);
    groundMesh.material.needsUpdate = true;
  }

  // Custom Da Vinci Bone & Anatomical Ink-Wash ShaderMaterial for the 3D skull/jaw/spine
  function makeDaVinciBoneMaterial(clipPlanes) {
    return new THREE.ShaderMaterial({
      uniforms: {
        uSunDir: { value: new V3(-0.55, 0.72, 0.42).normalize() },
        uPaperCol: { value: new THREE.Color('#f6f0e4') },
        uBoneMid:  { value: new THREE.Color('#e3cca2') },
        uBoneShad: { value: new THREE.Color('#a48258') },
        uInkCol:   { value: new THREE.Color('#2a211a') },
        uOpacity:  { value: 1.0 }
      },
      vertexShader: `
        varying vec3 vNormalW;
        varying vec3 vViewDir;
        varying vec3 vPosL;
        #include <clipping_planes_pars_vertex>
        void main() {
          vPosL = position;
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vNormalW = normalize(mat3(modelMatrix) * normal);
          vViewDir = normalize(cameraPosition - wp.xyz);
          vec4 mvPosition = viewMatrix * wp;
          gl_Position = projectionMatrix * mvPosition;
          #include <clipping_planes_vertex>
        }
      `,
      fragmentShader: `
        uniform vec3 uSunDir;
        uniform vec3 uPaperCol;
        uniform vec3 uBoneMid;
        uniform vec3 uBoneShad;
        uniform vec3 uInkCol;
        uniform float uOpacity;
        varying vec3 vNormalW;
        varying vec3 vViewDir;
        varying vec3 vPosL;
        #include <clipping_planes_pars_fragment>

        float hash(vec2 p) {
          return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
        }
        float noise(vec2 p) {
          vec2 i = floor(p), f = fract(p);
          f = f * f * (3.0 - 2.0 * f);
          return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
                     mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
        }

        void main() {
          #include <clipping_planes_fragment>
          vec3 N = normalize(vNormalW);
          if (!gl_FrontFacing) N = -N;
          vec3 V = normalize(vViewDir);
          float ndl = dot(N, normalize(uSunDir)) * 0.5 + 0.5;
          float fres = 1.0 - max(0.0, dot(N, V));

          // Smooth watercolor bone wash with subtle organic granulation
          float gran = noise(vPosL.xz * 0.06 + vPosL.y * 0.04);
          float w = clamp(ndl + (gran - 0.5) * 0.12, 0.0, 1.0);
          vec3 col = mix(uBoneShad, uBoneMid, smoothstep(0.18, 0.62, w));
          col = mix(col, uPaperCol, smoothstep(0.62, 0.92, w));

          // Delicate Renaissance engraving hairlines in deep shadow crevices
          float p1 = vPosL.x * 1.9 + vPosL.y * 2.4 + vPosL.z * 1.1;
          float p2 = vPosL.x * 1.6 - vPosL.y * 2.2 + vPosL.z * 1.5;
          float wobble1 = noise(vPosL.xy * 0.08) * 1.2;
          float wobble2 = noise(vPosL.yz * 0.08) * 1.2;
          float h1 = smoothstep(0.86, 0.97, sin(p1 + wobble1) * 0.5 + 0.5);
          float h2 = smoothstep(0.88, 0.98, sin(p2 + wobble2) * 0.5 + 0.5);
          float hatchMask1 = smoothstep(0.46, 0.16, ndl);
          float hatchMask2 = smoothstep(0.28, 0.08, ndl);
          float ink = clamp(h1 * hatchMask1 * 0.34 + h2 * hatchMask2 * 0.24, 0.0, 0.48);

          // Delicate iron-gall rim contour
          float rim = smoothstep(0.60, 0.88, fres) * 0.72;
          col = mix(col, uInkCol, clamp(ink + rim, 0.0, 0.86));

          gl_FragColor = vec4(col, uOpacity);
        }
      `,
      side: THREE.DoubleSide,
      transparent: true,
      clipping: true,
      clippingPlanes: clipPlanes || []
    });
  }

  // Translucent anatomical parchment/cerulean Fresnel veil for skin (highlights the right ear margin!)
  function makeDaVinciSkinMaterial(clipPlanes) {
    return new THREE.ShaderMaterial({
      uniforms: {
        uInkCol:   { value: new THREE.Color('#4a3c30') },
        uSkinWash: { value: new THREE.Color('#e3cfb5') },
        uEarWash:  { value: new THREE.Color('#1d689e') },
        uEarGold:  { value: new THREE.Color('#d49e3a') },
        uOpacity:  { value: 0.50 },
        uHighlightEar: { value: 1.0 }
      },
      vertexShader: `
        varying vec3 vNormalW;
        varying vec3 vViewDir;
        varying vec3 vPosL;
        #include <clipping_planes_pars_vertex>
        void main() {
          vPosL = position;
          vec4 wp = modelMatrix * vec4(position, 1.0);
          vNormalW = normalize(mat3(modelMatrix) * normal);
          vViewDir = normalize(cameraPosition - wp.xyz);
          vec4 mvPosition = viewMatrix * wp;
          gl_Position = projectionMatrix * mvPosition;
          #include <clipping_planes_vertex>
        }
      `,
      fragmentShader: `
        uniform vec3 uInkCol;
        uniform vec3 uSkinWash;
        uniform vec3 uEarWash;
        uniform vec3 uEarGold;
        uniform float uOpacity;
        uniform float uHighlightEar;
        varying vec3 vNormalW;
        varying vec3 vViewDir;
        varying vec3 vPosL;
        #include <clipping_planes_pars_fragment>

        void main() {
          #include <clipping_planes_fragment>
          vec3 N = normalize(vNormalW);
          if (!gl_FrontFacing) N = -N;
          vec3 V = normalize(vViewDir);
          float fres = 1.0 - max(0.0, dot(N, V));

          // Spherical halo centered on right ear helix (~(-90, 4, -4) mm in head_model frame)
          float dEar = length(vPosL - vec3(-88.0, 4.0, -4.0));
          float earMask = (1.0 - smoothstep(26.0, 42.0, dEar)) * smoothstep(-62.0, -76.0, vPosL.x) * uHighlightEar;

          vec3 base = mix(uSkinWash, uInkCol, smoothstep(0.48, 0.86, fres));
          vec3 earCol = mix(uEarWash, uEarGold, smoothstep(0.55, 0.88, fres) * 0.35);
          vec3 col = mix(base, earCol, earMask * 0.94);

          float a = mix(0.08, 0.65, smoothstep(0.40, 0.88, fres)) * uOpacity;
          a = max(a, earMask * 0.84);
          gl_FragColor = vec4(col, a);
        }
      `,
      side: THREE.DoubleSide,
      transparent: true,
      depthWrite: false,
      clipping: true,
      clippingPlanes: clipPlanes || []
    });
  }

  function styleScene(world, overlay, O) {
    world.background = makeWatercolorSky();
    world.fog = new THREE.Fog(0xf3ede1, 280, 1200);

    // Luminous golden afternoon sunlight + cool slate sky fill (apply to both world and overlay if split)
    const lightScenes = overlay && overlay !== world ? [world, overlay] : [world];
    lightScenes.forEach(sc => sc.traverse(o => {
      if (o.isHemisphereLight) {
        o.color.setHex(0xe2ebf2);
        o.groundColor.setHex(0xc9ac84);
        o.intensity = 0.92;
      } else if (o.isDirectionalLight) {
        o.color.setHex(0xfff3d9);
        o.intensity = 0.96;
      }
    }));

    if (O.ground) regradeGroundTexture(O.ground);
    world.traverse(o => {
      if (o.isMesh && o.geometry && o.geometry.type === 'PlaneGeometry' && o !== O.ground && o.position.y < -0.1) {
        o.material = new THREE.MeshLambertMaterial({ color: new THREE.Color('#eee1c7').convertSRGBToLinear() });
      }
    });
    // Harmonize podium/lectern in slate indigo-grey whether it sits in world or overlay
    lightScenes.forEach(sc => {
      const pod = sc.getObjectByName && sc.getObjectByName('podium');
      if (pod) pod.traverse(o => {
        if (o.isMesh && o.material && o.material.color) {
          o.material.color.set('#3c4959').convertSRGBToLinear();
        }
      });
    });

    // Lighter, luminous Thomas Schaller crowd washes (indigo-slate + warm sienna)
    const SCHALLER_CROWD = [0x455a73, 0x556a82, 0x3a4d63, 0x7b654f, 0xa3825c, 0x627385, 0xb59469, 0x4e6073];
    let seed = 41;
    const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
    const tmpC = new THREE.Color();

    world.traverse(o => {
      if (!o.isMesh) return;
      if (o.isInstancedMesh) {
        if (o.instanceColor) {
          for (let i = 0; i < o.count; i++) {
            tmpC.setHex(SCHALLER_CROWD[Math.floor(rnd() * SCHALLER_CROWD.length)]).convertSRGBToLinear();
            o.setColorAt(i, tmpC);
          }
          o.instanceColor.needsUpdate = true;
        } else {
          o.material = new THREE.MeshLambertMaterial({ color: new THREE.Color('#4a5d73').convertSRGBToLinear() });
        }
        return;
      }

      const name = (o.name || '').toLowerCase();
      if (name === 'trees' && o.geometry.attributes.color) {
        // Airy Prussian-slate & sunlit raw-umber watercolor foliage
        const ca = o.geometry.attributes.color;
        const pa = o.geometry.attributes.position;
        for (let i = 0; i < ca.count; i++) {
          const h = pa ? pa.getY(i) : 5;
          const x = pa ? pa.getX(i) : 0;
          const z = pa ? pa.getZ(i) : 0;
          const n = Math.sin(x * 0.17 + z * 0.13) * 0.5 + 0.5;
          const c = n > 0.54 ? tmpC.setHex(0xa88a60) : tmpC.setHex(0x58738f);
          c.lerp(new THREE.Color(0x7d928f), Math.min(1, Math.max(0, (h - 2) / 14)) * 0.35);
          c.convertSRGBToLinear();
          ca.setXYZ(i, c.r, c.g, c.b);
        }
        ca.needsUpdate = true;
      } else if (o.geometry.attributes.color && name !== 'trees') {
        const ca = o.geometry.attributes.color;
        for (let i = 0; i < ca.count; i++) {
          tmpC.setRGB(ca.getX(i), ca.getY(i), ca.getZ(i)).convertLinearToSRGB();
          const l = 0.2126 * tmpC.r + 0.7152 * tmpC.g + 0.0722 * tmpC.b;
          const target = l > 0.42 ? new THREE.Color('#f6f1e6') : new THREE.Color('#7f8a98');
          tmpC.lerp(target, 0.80).convertSRGBToLinear();
          ca.setXYZ(i, tmpC.r, tmpC.g, tmpC.b);
        }
        ca.needsUpdate = true;
      }
    });

    // Stylize the translucent 3D head (O.hd) into a live Da Vinci Anatomical Ink-and-Wash Sculpture!
    if (O.hd) {
      const boneMats = [];
      const skinMats = [];
      O.hd.traverse(o => {
        if (!o.isMesh) return;
        const cp = o.material && o.material.clippingPlanes ? o.material.clippingPlanes : [];
        if (o.name === 'skull' || o.name === 'jaw_teeth' || o.name === 'spine') {
          const m = makeDaVinciBoneMaterial(cp);
          m.userData.base = 1.0;
          o.material = m;
          boneMats.push(m);
        } else if (o.name === 'skin') {
          const m = makeDaVinciSkinMaterial(cp);
          m.userData.base = 0.65;
          o.material = m;
          skinMats.push(m);
        } else if (o.name === 'vessels') {
          o.material = new THREE.MeshLambertMaterial({
            color: new THREE.Color('#9e3b2e').convertSRGBToLinear(),
            transparent: true, opacity: 0.75, side: THREE.DoubleSide, clippingPlanes: cp
          });
          o.material.userData.base = 0.75;
        } else if (o.name === 'brain' || o.name === 'airway' || o.name === 'eyes') {
          o.material = new THREE.MeshLambertMaterial({
            color: new THREE.Color(o.name === 'eyes' ? '#ede4d4' : '#8a7a6e').convertSRGBToLinear(),
            transparent: true, opacity: 0.45, side: THREE.DoubleSide, clippingPlanes: cp
          });
          o.material.userData.base = 0.45;
        } else {
          // Hair strands: soft raw-ochre graphite wash
          o.material = new THREE.MeshLambertMaterial({
            color: new THREE.Color('#c8a76b').convertSRGBToLinear(),
            transparent: true, opacity: 0.22, depthWrite: false, side: THREE.DoubleSide, clippingPlanes: cp
          });
          o.material.userData.base = 0.22;
        }
      });
      O.hd.userData.setOpacity = a => {
        O.hd.traverse(o => {
          if (!o.isMesh) return;
          const m = o.material;
          const base = m.userData.base != null ? m.userData.base : 1;
          if (m.uniforms && m.uniforms.uOpacity) {
            m.uniforms.uOpacity.value = base * a;
          } else {
            m.opacity = base * a;
          }
          o.visible = a > 0.002;
        });
      };
      O.hd.userData.boneMats = boneMats;
      O.hd.userData.skinMats = skinMats;
    }

    // Stylize bullet trajectory in rich vermilion ink (#b83422) and counter-sniper in Prussian blue
    if (O.shot && O.shot.userData.mat) {
      O.shot.userData.mat.color.set('#b83422').convertSRGBToLinear();
    }
    if (O.tracer && O.tracer.material && O.tracer.material.color) {
      O.tracer.material.color.set('#c4321e').convertSRGBToLinear();
    }
    if (O.counter && O.counter.userData.mat) {
      O.counter.userData.mat.color.set('#1e6091').convertSRGBToLinear();
    }
    if (O.pinTrump) O.pinTrump.material.color.set('#b83422').convertSRGBToLinear();
    if (O.pinCrooks) O.pinCrooks.material.color.set('#b83422').convertSRGBToLinear();
    if (O.pinCS) O.pinCS.material.color.set('#1e6091').convertSRGBToLinear();
  }

  // ---- 2. Fullscreen WebGL Architectural Watercolor & Iron-Gall Ink Post-Processor ----
  class WatercolorPipeline {
    constructor(renderer, opts = {}) {
      this.renderer = renderer;
      this.alphaMode = !!opts.alpha;
      this.width = 1;
      this.height = 1;

      const rtOpts = {
        minFilter: THREE.LinearFilter,
        magFilter: THREE.LinearFilter,
        format: THREE.RGBAFormat
      };
      this.rtColor = new THREE.WebGLRenderTarget(1, 1, rtOpts);
      this.rtColor.depthTexture = new THREE.DepthTexture(1, 1);
      this.rtColor.depthTexture.type = THREE.UnsignedShortType;

      this.rtNormal = new THREE.WebGLRenderTarget(1, 1, rtOpts);
      this.normalMat = new THREE.MeshNormalMaterial({ side: THREE.DoubleSide });

      this.fsScene = new THREE.Scene();
      this.fsCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);

      this.uniforms = {
        tColor:     { value: this.rtColor.texture },
        tDepth:     { value: this.rtColor.depthTexture },
        tNormal:    { value: this.rtNormal.texture },
        uRes:       { value: new THREE.Vector2(1920, 1080) },
        uNear:      { value: 0.1 },
        uFar:       { value: 6000.0 },
        uInkWeight: { value: 1.05 },
        uWashAmt:   { value: 0.85 },
        uHatchAmt:  { value: 0.55 },
        uPaperAmt:  { value: 0.72 },
        uFrameBorder: { value: this.alphaMode ? 0.0 : 1.0 },
        uAlphaMode: { value: this.alphaMode ? 1.0 : 0.0 },
        uBoilFrame: { value: 0.0 }
      };

      this.fsMat = new THREE.ShaderMaterial({
        uniforms: this.uniforms,
        vertexShader: `
          varying vec2 vUv;
          void main() {
            vUv = uv;
            gl_Position = vec4(position.xy, 0.0, 1.0);
          }
        `,
        fragmentShader: `
          #include <packing>
          uniform sampler2D tColor;
          uniform sampler2D tDepth;
          uniform sampler2D tNormal;
          uniform vec2 uRes;
          uniform float uNear;
          uniform float uFar;
          uniform float uInkWeight;
          uniform float uWashAmt;
          uniform float uHatchAmt;
          uniform float uPaperAmt;
          uniform float uFrameBorder;
          uniform float uAlphaMode;
          uniform float uBoilFrame;
          varying vec2 vUv;

          float hash(vec2 p) {
            return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
          }
          float vnoise(vec2 p) {
            vec2 i = floor(p), f = fract(p);
            f = f * f * (3.0 - 2.0 * f);
            return mix(
              mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
              mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x),
              f.y
            );
          }
          float fbm(vec2 p) {
            float v = 0.0, a = 0.5;
            for (int i = 0; i < 4; i++) {
              v += a * vnoise(p);
              p *= 2.03;
              a *= 0.5;
            }
            return v;
          }

          float getLinearDepth(vec2 uv) {
            float fragCoordZ = texture2D(tDepth, uv).x;
            float viewZ = perspectiveDepthToViewZ(fragCoordZ, uNear, uFar);
            return -viewZ;
          }

          float luma(vec3 c) { return dot(c, vec3(0.2126, 0.7152, 0.0722)); }

          void main() {
            vec2 texel = 1.0 / uRes;
            vec2 boilOff = vec2(uBoilFrame * 13.7, uBoilFrame * 29.3);

            // Subtle hand-painted wet-brush UV wobble (paper tooth displacement)
            float nX = fbm(vUv * 42.0 + boilOff * 0.05) - 0.5;
            float nY = fbm(vUv * 42.0 + vec2(19.2, 7.4) + boilOff * 0.05) - 0.5;
            vec2 wobble = vec2(nX, nY) * texel * 1.45 * uWashAmt;
            vec2 uv = clamp(vUv + wobble, texel, 1.0 - texel);

            vec4 centerSample = texture2D(tColor, uv);
            vec3 centerCol = centerSample.rgb;
            float centerAlpha = centerSample.a;
            float centerDepth = getLinearDepth(uv);
            float skyMask = smoothstep(uFar * 0.45, uFar * 0.85, centerDepth);

            // Alpha-edge silhouette check for transparent overlay canvas (cOver)
            float aTL = texture2D(tColor, uv + texel * vec2(-1.0,  1.0)).a;
            float aTC = texture2D(tColor, uv + texel * vec2( 0.0,  1.0)).a;
            float aTR = texture2D(tColor, uv + texel * vec2( 1.0,  1.0)).a;
            float aML = texture2D(tColor, uv + texel * vec2(-1.0,  0.0)).a;
            float aMR = texture2D(tColor, uv + texel * vec2( 1.0,  0.0)).a;
            float aBL = texture2D(tColor, uv + texel * vec2(-1.0, -1.0)).a;
            float aBC = texture2D(tColor, uv + texel * vec2( 0.0, -1.0)).a;
            float aBR = texture2D(tColor, uv + texel * vec2( 1.0, -1.0)).a;
            float maxA = max(centerAlpha, max(max(max(aTL, aTC), max(aTR, aML)), max(max(aMR, aBL), max(aBC, aBR))));
            if (uAlphaMode > 0.5 && maxA < 0.005) {
              gl_FragColor = vec4(0.0);
              return;
            }
            float gxA = -aTL - 2.0 * aML - aBL + aTR + 2.0 * aMR + aBR;
            float gyA = -aTL - 2.0 * aTC - aTR + aBL + 2.0 * aBC + aBR;
            float alphaEdge = length(vec2(gxA, gyA));

            // 1. Painterly wash smoothing + wider blur for capillary wet-edge darkening
            vec3 washCol = centerCol * 0.28;
            vec3 wideCol = vec3(0.0);
            float wSum = 0.28;
            float wideSum = 0.0;
            for (int j = -1; j <= 1; j++) {
              for (int i = -1; i <= 1; i++) {
                if (i == 0 && j == 0) continue;
                vec2 off = vec2(float(i), float(j)) * texel * 1.8;
                vec4 s4 = texture2D(tColor, uv + off);
                float d = abs(luma(s4.rgb) - luma(centerCol));
                float am = mix(1.0, s4.a, uAlphaMode);
                float w = exp(-d * 14.0) * 0.14 * am;
                washCol += s4.rgb * w;
                wSum += w;
                vec4 sw4 = texture2D(tColor, uv + vec2(float(i), float(j)) * texel * 4.5);
                float aw = mix(1.0, sw4.a, uAlphaMode);
                wideCol += sw4.rgb * aw;
                wideSum += aw;
              }
            }
            washCol /= max(wSum, 0.001);
            wideCol = wideSum > 0.001 ? (wideCol / wideSum) : centerCol;

            vec3 col = mix(centerCol, washCol, 0.72 * uWashAmt);

            // Capillary wet-edge pigment pooling (water pushes pigment slightly darker at wash borders)
            float edgePool = clamp((luma(wideCol) - luma(col)) * 3.6, 0.0, 0.45) * uWashAmt;
            col *= (1.0 - edgePool * 0.45);
            // Warm-cool artistic wash tinting: push mid-shadows subtly toward indigo-slate, highlights toward cream paper
            float l = luma(col);
            vec3 shadowTint = vec3(0.24, 0.30, 0.40);
            vec3 paperTint  = vec3(0.96, 0.94, 0.89);
            col = mix(col, mix(shadowTint, col, 0.68), smoothstep(0.50, 0.14, l) * 0.48 * uWashAmt);
            col = mix(col, paperTint, smoothstep(0.84, 0.99, l) * 0.35 * uWashAmt);

            // 2. Sobel Edge Detection on Normal + Linear Depth -> Iron-Gall Architectural Ink Outlines
            vec3 nTL = texture2D(tNormal, uv + texel * vec2(-1.0,  1.0)).rgb;
            vec3 nTC = texture2D(tNormal, uv + texel * vec2( 0.0,  1.0)).rgb;
            vec3 nTR = texture2D(tNormal, uv + texel * vec2( 1.0,  1.0)).rgb;
            vec3 nML = texture2D(tNormal, uv + texel * vec2(-1.0,  0.0)).rgb;
            vec3 nMR = texture2D(tNormal, uv + texel * vec2( 1.0,  0.0)).rgb;
            vec3 nBL = texture2D(tNormal, uv + texel * vec2(-1.0, -1.0)).rgb;
            vec3 nBC = texture2D(tNormal, uv + texel * vec2( 0.0, -1.0)).rgb;
            vec3 nBR = texture2D(tNormal, uv + texel * vec2( 1.0, -1.0)).rgb;
            vec3 gxN = -nTL - 2.0 * nML - nBL + nTR + 2.0 * nMR + nBR;
            vec3 gyN = -nTL - 2.0 * nTC - nTR + nBL + 2.0 * nBC + nBR;
            float normalEdge = length(gxN) + length(gyN);

            float dTL = getLinearDepth(uv + texel * vec2(-1.0,  1.0));
            float dTC = getLinearDepth(uv + texel * vec2( 0.0,  1.0));
            float dTR = getLinearDepth(uv + texel * vec2( 1.0,  1.0));
            float dML = getLinearDepth(uv + texel * vec2(-1.0,  0.0));
            float dMR = getLinearDepth(uv + texel * vec2( 1.0,  0.0));
            float dBL = getLinearDepth(uv + texel * vec2(-1.0, -1.0));
            float dBC = getLinearDepth(uv + texel * vec2( 0.0, -1.0));
            float dBR = getLinearDepth(uv + texel * vec2( 1.0, -1.0));
            float gxD = -dTL - 2.0 * dML - dBL + dTR + 2.0 * dMR + dBR;
            float gyD = -dTL - 2.0 * dTC - dTR + dBL + 2.0 * dBC + dBR;
            float depthEdge = (abs(gxD) + abs(gyD)) / max(centerDepth, 0.35);

            // Fade ink gently with distance so far trees & crowds dissolve into atmospheric washes
            float distFade = 1.0 - smoothstep(140.0, 440.0, centerDepth);
            float nibNoise = 0.72 + 0.56 * vnoise(vUv * 120.0 + boilOff * 0.2);
            float edge = max(
              smoothstep(0.64, 1.55, normalEdge) * 0.72,
              smoothstep(0.16, 0.58, depthEdge) * 1.02
            ) * distFade * (1.0 - skyMask) * nibNoise * uInkWeight;
            if (uAlphaMode > 0.5) {
              float silEdge = smoothstep(0.28, 1.10, alphaEdge) * 0.92 * nibNoise * uInkWeight;
              edge = max(edge * centerAlpha, silEdge);
            }

            // Preserve luminous vermilion accent (do not muddy the red bullet path with black ink!)
            float redness = clamp(centerCol.r - max(centerCol.g, centerCol.b), 0.0, 1.0);
            float isRedAccent = smoothstep(0.22, 0.42, redness);
            edge *= (1.0 - isRedAccent * 0.75);

            // 3. Delicate diagonal pen crosshatching in dark architectural shadows
            vec2 pxCoord = vUv * uRes;
            float diag1 = sin((pxCoord.x + pxCoord.y) * 0.95 + nX * 5.0) * 0.5 + 0.5;
            float diag2 = sin((pxCoord.x - pxCoord.y) * 0.95 + nY * 5.0) * 0.5 + 0.5;
            float shadowMask = smoothstep(0.44, 0.16, l) * (1.0 - skyMask) * distFade * mix(1.0, centerAlpha, uAlphaMode);
            float hatch = (smoothstep(0.72, 0.94, diag1) * 0.42 + smoothstep(0.76, 0.96, diag2) * smoothstep(0.28, 0.12, l) * 0.30) * shadowMask * uHatchAmt;

            vec3 ironGall = vec3(0.15, 0.12, 0.10);
            col = mix(col, ironGall, clamp(edge * 0.85 + hatch, 0.0, 0.90));

            // Lift red bullet trajectory cleanly so it glows as vermilion ink
            col = mix(col, vec3(0.78, 0.20, 0.12), isRedAccent * 0.55);

            // 4. Cold-press 300gsm cotton rag paper tooth & granulation multiply
            vec2 pCoord = (vUv * uRes) * 0.19 + boilOff;
            float tooth = vnoise(pCoord) * 0.55 + vnoise(pCoord * 2.3 + 4.1) * 0.30 + hash(floor(pCoord * 1.5)) * 0.15;
            float macro = fbm(vUv * 6.5 + vec2(3.1, 8.7));
            vec3 paperTex = vec3(0.965, 0.945, 0.905) * (0.94 + (tooth - 0.5) * 0.10 + (macro - 0.5) * 0.06);
            col = mix(col, col * paperTex * 1.04, uPaperAmt);

            // 5. Subtle warm paper vignette & optional crisp 19th-century plate margin hairline
            if (uAlphaMode < 0.5) {
              vec2 dv = (vUv - 0.5) * vec2(1.0, 1.0);
              float vig = smoothstep(0.46, 0.82, length(dv));
              col = mix(col, col * vec3(0.92, 0.89, 0.83), vig * 0.45);
            }

            if (uFrameBorder > 0.5 && uAlphaMode < 0.5) {
              // Soft cream paper mat + crisp thin iron-gall architectural border frame
              vec2 margin = vec2(26.0, 26.0) * texel;
              vec2 inEdge = min(vUv, 1.0 - vUv);
              float outsideMat = 1.0 - step(margin.x, inEdge.x) * step(margin.y, inEdge.y);
              vec3 matCol = vec3(0.957, 0.937, 0.894) * (0.96 + (tooth - 0.5) * 0.06);
              col = mix(col, matCol, outsideMat);
              float bx = abs(inEdge.x - margin.x) / texel.x;
              float by = abs(inEdge.y - margin.y) / texel.y;
              float onLine = max(
                (1.0 - smoothstep(0.6, 1.8, bx)) * step(margin.y, inEdge.y),
                (1.0 - smoothstep(0.6, 1.8, by)) * step(margin.x, inEdge.x)
              );
              col = mix(col, ironGall, onLine * 0.78);
            }

            float outAlpha = uAlphaMode > 0.5 ? clamp(max(centerAlpha, edge * 0.85 * maxA), 0.0, 1.0) : 1.0;
            gl_FragColor = vec4(col, outAlpha);
          }
        `,
        transparent: this.alphaMode,
        depthTest: false,
        depthWrite: false
      });

      this.fsQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), this.fsMat);
      this.fsScene.add(this.fsQuad);
    }

    setSize(w, h, pr = 1) {
      const rw = Math.max(1, Math.round(w * pr));
      const rh = Math.max(1, Math.round(h * pr));
      if (rw === this.width && rh === this.height) return;
      this.width = rw;
      this.height = rh;
      this.rtColor.setSize(rw, rh);
      this.rtNormal.setSize(rw, rh);
      this.uniforms.uRes.value.set(rw, rh);
    }

    render(scene, cam, opts = {}) {
      const r = this.renderer;
      const keep = opts.keep || null;
      const keepVis = keep ? keep.map(o => o.visible) : null;
      if (keep) keep.forEach(o => { o.visible = false; });

      this.uniforms.uNear.value = cam.near;
      this.uniforms.uFar.value = cam.far;
      if (opts.boilFrame != null) this.uniforms.uBoilFrame.value = opts.boilFrame;

      // Pass 1: Stylized Color + Depth
      r.setRenderTarget(this.rtColor);
      if (this.alphaMode) r.setClearColor(0x000000, 0);
      r.clear();
      r.render(scene, cam);

      // Pass 2: View-Space Normals for crisp interior ink creases & skull sutures
      // Skip fine hair strands (renderOrder === 4) and faded transparent shells so they don't speckle
      const skipNorm = [];
      scene.traverse(o => {
        if (!o.isMesh || !o.visible) return;
        const m = o.material;
        const lowAlpha = m && !Array.isArray(m) && m.transparent && m.opacity < 0.65;
        if (o.renderOrder === 4 || lowAlpha) {
          skipNorm.push(o);
          o.visible = false;
        }
      });
      const prevBg = scene.background;
      const prevFog = scene.fog;
      scene.background = null;
      scene.fog = null;
      scene.overrideMaterial = this.normalMat;
      r.setRenderTarget(this.rtNormal);
      r.setClearColor(0x8080ff, this.alphaMode ? 0 : 1);
      r.clear();
      r.render(scene, cam);
      scene.overrideMaterial = null;
      scene.background = prevBg;
      scene.fog = prevFog;
      skipNorm.forEach(o => { o.visible = true; });

      // Pass 3: Fullscreen Watercolor & Iron-Gall Ink Composite to screen
      r.setRenderTarget(null);
      if (this.alphaMode) {
        r.setClearColor(0x000000, 0);
        r.clear();
      }
      r.render(this.fsScene, this.fsCam);

      // Optional Pass 4: Crisp overlay elements (Da Vinci skull, vermilion bullet path, gap marks) on top
      if (keep) {
        const hide = scene.children.filter(o => !keep.includes(o) && !o.isLight && o.visible);
        hide.forEach(o => { o.visible = false; });
        keep.forEach((o, i) => { o.visible = keepVis[i]; });
        r.autoClear = false;
        r.clearDepth();
        r.render(scene, cam);
        r.autoClear = true;
        hide.forEach(o => { o.visible = true; });
      }
      if (this.alphaMode) r.setClearColor(0x000000, 0);
    }
  }

  window.WatercolorPass = { styleScene, WatercolorPipeline, makeDaVinciBoneMaterial, makeDaVinciSkinMaterial };
})();
