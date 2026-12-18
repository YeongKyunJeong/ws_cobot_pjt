// 웹 화면 로봇 시뮬레이션: 팀 URDF (M0609 + RG2) 모양을 실제 관절 각도로 움직여 그립니다.
// 외부 라이브러리 없이 WebGL2만 씁니다 (현장 PC가 인터넷 없이도 돌게).
// 모델: robot_model.json (관절 트리 · 메시 목록) + robot_model.bin (메시), tools/make_robot_model.py가 만듦.
// 끌면 돌리고, 휠 · 두 손가락으로 확대 · 축소, 두 번 누르면 처음 시점 (위에서 내려다봄).
// 셀 (실제 셀 사진대로): 아래가 막힌 책상 위에 은색 받침판의 로봇, 흰 받침대(바닥판 · 스티로폼 · 판),
// 검은 펜꽂이의 펜. 위치 확정(3단계)이 끝나면 스폰지가 정렬 자리에 생기고
// 배출(11단계)이 끝나면 사라집니다. 움직임은 누르기 · 마킹(4~9단계)과 수동 조작 때만 보이고, 투입 · 위치
// 확정 · 배출 동안은 멈춰 둡니다 (스폰지를 옮기는 동작은 안 보임). 대기 중에는 로봇이 멈춰 있을 때만 그 자세로
// 천천히 맞춥니다. 로봇 자세는 HMI가 넘긴 0.1초 간격 기록을 0.5초 늦게 이어 그려 고르게 움직입니다.
// 스폰지는 그리퍼 · 펜 메시가 윗면 아래로 들어간 만큼 눌려 들어가고, 떼면 부풀어 원래대로 돌아옵니다.
// 펜은 곁에서 닫히면 집고 열리면 놓으며, 펜 끝이 스폰지에 닿은 자리는 잉크로 남습니다.
'use strict';

const RobotView = (() => {
  // ------------------------------------------------------------ 4x4 행렬 (열 우선)
  const I = () => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]);
  function mul(a, b) {
    const o = new Float32Array(16);
    for (let c = 0; c < 4; c++)
      for (let r = 0; r < 4; r++)
        o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2]
          + a[12 + r] * b[c * 4 + 3];
    return o;
  }
  function fromRot(m, t) {           // m = 3x3 행 우선, t = 이동
    return new Float32Array([m[0], m[3], m[6], 0, m[1], m[4], m[7], 0, m[2], m[5], m[8], 0,
                             t[0], t[1], t[2], 1]);
  }
  function rpy(r, p, y) {             // URDF: R = Rz(y) Ry(p) Rx(r)
    const cr = Math.cos(r), sr = Math.sin(r), cp = Math.cos(p), sp = Math.sin(p);
    const cy = Math.cos(y), sy = Math.sin(y);
    return [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr,
            sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr,
            -sp, cp * sr, cp * cr];
  }
  function axisAngle(a, q) {
    const n = Math.hypot(a[0], a[1], a[2]) || 1, x = a[0] / n, y = a[1] / n, z = a[2] / n;
    const c = Math.cos(q), s = Math.sin(q), t = 1 - c;
    return [t * x * x + c, t * x * y - s * z, t * x * z + s * y,
            t * x * y + s * z, t * y * y + c, t * y * z - s * x,
            t * x * z - s * y, t * y * z + s * x, t * z * z + c];
  }
  function perspective(fovy, aspect, near, far) {
    const f = 1 / Math.tan(fovy / 2), nf = 1 / (near - far);
    return new Float32Array([f / aspect, 0, 0, 0, 0, f, 0, 0, 0, 0, (far + near) * nf, -1,
                             0, 0, 2 * far * near * nf, 0]);
  }
  function lookAt(eye, at, up) {
    const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
    const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
                             a[0] * b[1] - a[1] * b[0]];
    const norm = v => { const n = Math.hypot(...v) || 1; return v.map(x => x / n); };
    const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
    const z = norm(sub(eye, at)), x = norm(cross(up, z)), y = cross(z, x);
    return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0,
                             -dot(x, eye), -dot(y, eye), -dot(z, eye), 1]);
  }

  const tr = (x, y, z) => fromRot([1, 0, 0, 0, 1, 0, 0, 0, 1], [x, y, z]);
  function rotZ(a) { const c = Math.cos(a), s = Math.sin(a); return [c, -s, 0, s, c, 0, 0, 0, 1]; }
  function rotY(a) { const c = Math.cos(a), s = Math.sin(a); return [c, 0, s, 0, 1, 0, -s, 0, c]; }
  function m3(a, b) {                 // 3x3 행 우선 곱
    const o = [];
    for (let r = 0; r < 3; r++)
      for (let c = 0; c < 3; c++) o.push(a[r * 3] * b[c] + a[r * 3 + 1] * b[3 + c] + a[r * 3 + 2] * b[6 + c]);
    return o;
  }
  function inv(T) {                   // 강체 변환의 역
    const R = [T[0], T[1], T[2], T[4], T[5], T[6], T[8], T[9], T[10]];   // = Rᵀ (행 우선)
    const t = [T[12], T[13], T[14]];
    return fromRot(R, [-(R[0] * t[0] + R[1] * t[1] + R[2] * t[2]), -(R[3] * t[0] + R[4] * t[1] + R[5] * t[2]),
                       -(R[6] * t[0] + R[7] * t[1] + R[8] * t[2])]);
  }
  const apply = (T, p) => [T[0] * p[0] + T[4] * p[1] + T[8] * p[2] + T[12],
                           T[1] * p[0] + T[5] * p[1] + T[9] * p[2] + T[13],
                           T[2] * p[0] + T[6] * p[1] + T[10] * p[2] + T[14]];
  const dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  /** 두산 자세 [x, y, z mm, a, b, c °] (ZYZ 오일러) → 4x4 */
  function doosan(p) {
    const d = Math.PI / 180;
    return fromRot(m3(m3(rotZ(p[3] * d), rotY(p[4] * d)), rotZ(p[5] * d)), [p[0] / 1000, p[1] / 1000, p[2] / 1000]);
  }

  // ------------------------------------------------------------ 기본 도형 (삼각형 목록, m)
  function box(x0, y0, z0, x1, y1, z1) {
    const P = [[x0, y0, z0], [x1, y0, z0], [x1, y1, z0], [x0, y1, z0],
               [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]];
    const out = [];
    for (const f of [[0, 1, 2, 3], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])
      for (const k of [0, 1, 2, 0, 2, 3]) out.push(...P[f[k]]);
    return out;
  }
  function tube(r0, r1, z0, z1, n = 20) {    // z축 원뿔대 (막힌 끝)
    const out = [];
    for (let i = 0; i < n; i++) {
      const a = 2 * Math.PI * i / n, b = 2 * Math.PI * (i + 1) / n;
      const p = (r, z, t) => [r * Math.cos(t), r * Math.sin(t), z];
      out.push(...p(r0, z0, a), ...p(r0, z0, b), ...p(r1, z1, b), ...p(r0, z0, a), ...p(r1, z1, b), ...p(r1, z1, a));
      out.push(0, 0, z0, ...p(r0, z0, b), ...p(r0, z0, a), 0, 0, z1, ...p(r1, z1, a), ...p(r1, z1, b));
    }
    return out;
  }
  /** 선 (점 [[x, y], ..] 여럿) → 폭 w 띠 (z 높이). 잉크 */
  function ribbons(lines, w, z) {
    const out = [];
    for (const pts of lines)
      for (let i = 1; i < pts.length; i++) {
        const [ax, ay] = pts[i - 1], [bx, by] = pts[i], L = Math.hypot(bx - ax, by - ay) || 1;
        const nx = -(by - ay) / L * w / 2, ny = (bx - ax) / L * w / 2;
        const ex = (bx - ax) / L * w / 2, ey = (by - ay) / L * w / 2;   // 이음매가 안 끊기게 조금 늘림
        const A = [ax - ex + nx, ay - ey + ny, z], B = [ax - ex - nx, ay - ey - ny, z];
        const C = [bx + ex - nx, by + ey - ny, z], D = [bx + ex + nx, by + ey + ny, z];
        out.push(...A, ...B, ...C, ...A, ...C, ...D);
      }
    return out;
  }

  // ------------------------------------------------------------ 셀 배치 (로봇 베이스 기준 m · 책상 윗면 z = 0)
  // 스폰지 정렬 자리: seat_ui constants SHEET_OFFSET (305, -127.5) mm, 한 변 300 mm. TCP: link_6 + 208 mm.
  // 스폰지 윗면: 실제 로봇은 닫은 손가락이 TCP z 168에서 닿고 (marking.py 주석, 검사 실측), 이 모델의
  // 닫은 손가락 끝은 TCP 25.6 mm 아래라 168 - 25.6 = 142.4 mm (sim_arm.SIM_TOP). 그래야 실제로 닿을 때 화면도 닿음.
  // 펜: 펜꽂이 자세는 marking.py pen_pick_pose. 펜은 실제로 TCP z 192~194에서 닿으므로 TCP 193에서 끝이
  // 윗면에 오게 축 길이를 맞춤 (24° 기울어 세로 50.6 mm). 펜 굵기 14 mm (쥐면 약 25 mm로 읽힘 - 팁 오프셋 11).
  const CELL = {
    sheet: [0.305, -0.1275, 0.300], top: 0.1424, thick: 0.06, tcp: 0.208,
    penPick: [296.86, 255.18, 111.52, 95.65, 155.55, -80.76],
    penTip: 0.0556,         // 펜 축 따라 그리퍼 끝(TCP) → 펜 끝
    penBack: 0.085, penR: 0.0071,
  };
  // 실제 셀 (사진 12-18) 배치, 로봇 베이스 기준 mm [x0, y0, z0, x1, y1, z1, 색]. 스폰지 자리 · 윗면 · 펜꽂이 축은
  // 실측 값이고, 나머지 크기 · 두께는 사진으로 짐작한 값. 로봇은 은색 받침판(15 mm) 위, 책상은 아래가 막힌 책상.
  // 앞(-X)에 티치 펜던트, +Y 쪽에 검은 펜꽂이, -Y 쪽 끝에 투입대 (그리지 않음). 받침대 위 정렬 블록 · 세운 판은
  // 화면을 가려서 그리지 않음 (12-18).
  const SB = 82.4;            // 스폰지 밑면 = 윗면 142.4 - 두께 60
  const PROPS = [
    [-350, -700, -45, 900, 750, -15, 'deskTop'],          // 책상 윗판 (합판)
    [-340, -690, -760, 890, 740, -45, 'deskBody'],        // 책상 몸통 (아래가 막힘)
    [-140, -140, -15, 140, 140, 0, 'mount'],              // 로봇 받침판
    [150, -215, -15, 670, 235, -5, 'board'],              // 흰 바닥판
    [190, -190, -5, 650, 215, 77, 'foam'],                // 스티로폼
    [250, -165, 77, 640, 205, SB, 'plate'],               // 흰 판 (투명 필름)
  ];
  // RG2: 드라이버가 읽는 폭(아래 공식)은 손가락 팁 오프셋을 품어, 다 닫아도(명령 0 mm) 약 11 mm로 읽힘
  // (seat_ui constants GRIP_RAW_CLOSED). 이 모델의 두 패드는 공식 폭 10.135 mm에서 맞닿으므로 (sim_arm
  // FINGER_TOUCH_MM) 읽은 폭에서 그만큼 빼고 그림: 다 닫힌 값이 오면 패드가 딱 붙고, 더 좁게는 안 그림.
  const RG2_CLOSED_MM = 11.0, RG2_TOUCH_MM = 10.135;
  const PEN_GRIP_MM = 40;     // 펜 곁에서 이보다 좁게 닫히면 집음, 다시 넓어지면 놓음 (쥐면 약 25, 놓을 때 50)
  const INK_MM = 3;           // 펜 끝이 스폰지 윗면에서 이만큼 안(또는 아래)이면 그림
  const NEAR_SAMPLES = 8;     // 집을 때 볼 최근 자세 수 (값이 띄엄띄엄 와도 곁이었던 자세로 집음)
  const DELAY_S = 0.5;        // 자세 기록을 이만큼 늦게 따라 그림 (기록은 0.25초마다 몰려 옴)
  const GAP_S = 0.45;         // 기록 사이가 이보다 벌면 잇지 않고 다음 값으로 넘어감
  // 스폰지 눌림: 3 mm 격자. 그리퍼 · 펜이 윗면 아래로 들어간 칸은 그 바닥보다 CLEAR 아래로 (겹쳐 보이지 않게),
  // 둘레는 깊이의 SPREAD배 거리(SPAN 안)까지 부드럽게 따라 내려감. 떼면 RECOVER_S 시간 상수로 부풂
  const GRID = 100;
  const CLEAR = 0.0007, SPREAD = 1.2, SPAN = [0.002, 0.015], RECOVER_S = 0.3;
  const MAX_DENT = 0.8;       // 스폰지 두께의 이만큼까지만 눌림
  const PRESSER = link => link.startsWith('rg2_');   // 스폰지를 누르는 링크 (그리퍼)
  /** 스폰지가 보이는 단계 (위치 확정 뒤 ~ 배출 끝) */
  const spongeOn = step => step >= 4 && step <= 11;
  const working = step => step >= 4 && step <= 9;   // 움직임을 보이는 단계: 누르기 · 마킹
  const GLIDE_S = 1.2;        // 멈춰 둔 자세에서 다시 움직일 때 이 시간 동안 천천히 따라감 (순간 이동 없게)
  const STILL_RAD = 0.002;    // 대기 중: 앞 기록과 관절 차이가 이보다 작으면 멈춰 있음
  /** 눌린 칸 둘레 (격자 칸 차이 di, dj, 거리 m): 가장 넓은 둘레까지 */
  const RING = (() => {
    const h = CELL.sheet[2] / GRID, R = Math.ceil((h + SPAN[1]) / h), out = [];
    for (let dj = -R; dj <= R; dj++)
      for (let di = -R; di <= R; di++) {
        const d = Math.hypot(di, dj) * h;
        if (d < h + SPAN[1]) out.push([di, dj, d]);
      }
    return out;
  })();
  function bound(v) {                 // 꼭짓점 [x, y, z, ..] → 감싸는 공 {c, r}
    const lo = [Infinity, Infinity, Infinity], hi = [-Infinity, -Infinity, -Infinity];
    for (let i = 0; i < v.length; i++) {
      lo[i % 3] = Math.min(lo[i % 3], v[i]);
      hi[i % 3] = Math.max(hi[i % 3], v[i]);
    }
    return {c: lo.map((a, k) => (a + hi[k]) / 2), r: Math.hypot(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) / 2};
  }
  const COLOR = {deskTop: [0.87, 0.78, 0.63], deskBody: [0.74, 0.67, 0.57], mount: [0.72, 0.74, 0.77],
                 board: [0.95, 0.95, 0.94], foam: [0.89, 0.90, 0.91], plate: [0.88, 0.92, 0.96],
                 holderBase: [0.17, 0.17, 0.19], holder: [0.08, 0.08, 0.09],     // 검은 펜꽂이
                 sponge: [1.0, 0.96, 0.34], pen: [0.16, 0.33, 0.82],
                 penTip: [0.54, 0.07, 0.71], ink: [0.54, 0.07, 0.71]};
  /** RG2 손가락 관절 (rad) ↔ 그리퍼 폭 (mm). seat_ui constants grip_width_mm · grip_joint와 같은 식 */
  const RG2 = {L1: 0.108505, L3: 0.055, T1: 1.41371, T3: 0.76794, DY: -0.0144};
  const gripWidth = q => 2000 * (RG2.L3 * Math.cos(q + RG2.T3) + RG2.DY + RG2.L1 * Math.cos(RG2.T1));
  const gripJoint = w => Math.acos(Math.max(-1, Math.min(1,
    (w / 2000 - RG2.DY - RG2.L1 * Math.cos(RG2.T1)) / RG2.L3))) - RG2.T3;
  /** 받은 손가락 관절 → 그릴 관절: 팁 오프셋을 빼서 다 닫힘(11 mm)이 패드가 맞닿는 자세가 되게 */
  const shownFinger = q => gripJoint(Math.max(gripWidth(q), RG2_CLOSED_MM) - RG2_CLOSED_MM + RG2_TOUCH_MM);

  // ------------------------------------------------------------ 셰이더
  const VS = `#version 300 es
    in vec3 aPos;
    uniform mat4 uModel, uViewProj;
    uniform vec3 uLo; uniform float uStep;
    out vec3 vWorld;
    void main() {
      vec4 w = uModel * vec4(uLo + aPos * uStep, 1.0);
      vWorld = w.xyz;
      gl_Position = uViewProj * w;
    }`;
  // 면 법선은 화면 미분으로 (메시에 법선을 싣지 않아 파일이 작음). 뒷면도 밝게 (양면)
  const FS = `#version 300 es
    precision highp float;
    in vec3 vWorld;
    uniform vec3 uColor, uEye; uniform float uFlat;
    out vec4 o;
    void main() {
      if (uFlat > 0.5) { o = vec4(uColor, 1.0); return; }
      vec3 n = normalize(cross(dFdx(vWorld), dFdy(vWorld)));
      vec3 v = normalize(uEye - vWorld);
      if (dot(n, v) < 0.0) n = -n;
      vec3 key = normalize(vec3(0.5, -0.6, 0.9)), fill = normalize(vec3(-0.7, 0.5, 0.3));
      float d = 0.38 + 0.52 * max(dot(n, key), 0.0) + 0.22 * max(dot(n, fill), 0.0)
              + 0.12 * pow(max(dot(n, v), 0.0), 2.0);
      o = vec4(uColor * d, 1.0);
    }`;

  function shader(gl, type, src) {
    const s = gl.createShader(type);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }

  // 처음 자세 = 실제 홈 (motion_server HOME_JOINTS 0, 0, 90, 0, 90, 180°)
  const HOME = {joint_1: 0, joint_2: 0, joint_3: Math.PI / 2, joint_4: 0, joint_5: Math.PI / 2,
                joint_6: Math.PI};
  // 처음 시점: 위에서 내려다봄. 화면 위 = 로봇 +X, 오른쪽 = -Y (HMI 누름 시트 그림과 같은 방향)
  const VIEW = {yaw: Math.PI, pitch: 1.53, dist: 1.75, at: [0.27, 0.04, 0.0]};
  const PITCH = [-0.2, 1.55];

  class View {
    constructor(canvas) {
      this.canvas = canvas;
      this.q = Object.assign({}, HOME);         // 그리는 각도 (rad)
      this.goal = Object.assign({}, HOME);      // 받은 각도 (재생 중이면 지금까지 재생한 기록)
      this.aim = Object.assign({}, HOME);       // 재생: 지금 그릴 각도 (기록 사이를 이음)
      this.samples = [];                        // 재생: 아직 안 그린 기록
      this.cam = Object.assign({}, VIEW);
      this.ready = false;
      this.dirty = true;
      this.gl = canvas.getContext('webgl2', {antialias: true});
      if (!this.gl) throw new Error('이 브라우저는 WebGL2를 지원하지 않아요');
      const gl = this.gl;
      this.prog = gl.createProgram();
      gl.attachShader(this.prog, shader(gl, gl.VERTEX_SHADER, VS));
      gl.attachShader(this.prog, shader(gl, gl.FRAGMENT_SHADER, FS));
      gl.linkProgram(this.prog);
      this.u = {};
      for (const n of ['uModel', 'uViewProj', 'uLo', 'uStep', 'uColor', 'uEye', 'uFlat'])
        this.u[n] = gl.getUniformLocation(this.prog, n);
      this._scene();
      this._controls();
      new ResizeObserver(() => { this.dirty = true; this._kick(); }).observe(canvas);
    }

    async load(base) {
      const [model, bin] = await Promise.all([
        fetch(base + 'robot_model.json').then(r => r.json()),
        fetch(base + 'robot_model.bin').then(r => r.arrayBuffer())]);
      const gl = this.gl;
      this.model = model;
      this.meshes = model.meshes.map(m => {
        const vao = gl.createVertexArray();
        gl.bindVertexArray(vao);
        const vb = gl.createBuffer();
        gl.bindBuffer(gl.ARRAY_BUFFER, vb);
        gl.bufferData(gl.ARRAY_BUFFER, new Uint16Array(bin, m.v_off, m.v_n * 3), gl.STATIC_DRAW);
        gl.enableVertexAttribArray(0);
        gl.vertexAttribPointer(0, 3, gl.UNSIGNED_SHORT, false, 0, 0);
        const ib = gl.createBuffer();
        gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ib);
        const idx = m.u32 ? new Uint32Array(bin, m.f_off, m.f_n * 3)
                          : new Uint16Array(bin, m.f_off, m.f_n * 3);
        gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);
        gl.bindVertexArray(null);
        return {vao, n: m.f_n * 3, type: m.u32 ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT,
                lo: m.lo, step: m.step};
      });
      this.kids = {};
      for (const j of model.joints) (this.kids[j.parent] = this.kids[j.parent] || []).push(j);
      this._pressers(model, bin);
      this.ready = true;
      this.dirty = true;
      this._kick();
    }

    /**
     * 관절 각도 (rad) {joint_1: .., rg2_finger_joint: ..}를 바로 받음 (자세 기록이 없을 때). 없는 관절은 그대로.
     * 투입 · 위치 확정 · 배출 단계에는 받지 않음 (로봇을 멈춰 둠, 수동 조작 · 대기 중은 받음). cell()을 먼저.
     */
    set(values) {
      this.off = undefined;                     // 기록 재생을 그만둠
      this.samples = [];
      const c = this.c || {};
      if (!working(c.step) && !c.manual && c.step) return;
      for (const [k, v] of Object.entries(values))
        if (v !== null && v !== undefined && isFinite(v)) this.goal[k] = v;
      if (this.ready) this._update(c.step);
      this._kick();
    }

    /**
     * HMI 자세 기록 [[시각 s, J1~J6 rad, 손가락 rad | null, 단계, 수동 0/1], ..] (0.1초 간격) · 그때 HMI 시각.
     * 기록을 DELAY_S 늦게 사이를 이어 그립니다. 펜 집기 · 잉크는 기록 하나마다 (탭이 숨어도). 없으면 false.
     */
    feed(track, now) {
      if (!Array.isArray(track) || !isFinite(now)) return false;
      const est = now - performance.now() / 1000;       // HMI 시각 - 이 브라우저 시각
      this.off = this.off === undefined || Math.abs(est - this.off) > 1 ? est : this.off + (est - this.off) * 0.2;
      for (const s of track)
        if (Array.isArray(s) && s.length >= 10 && !(s[0] <= this.lastT)) { this.samples.push(s); this.lastT = s[0]; }
      if (this.samples.length > 600) this.samples.splice(0, this.samples.length - 600);
      this._play();
      this._kick();
      return true;
    }

    /** 재생 시각까지의 기록을 차례로 받고 (펜 · 잉크), 그 다음 기록 사이를 이어 aim을 정함. 남은 기록이 있으면 true */
    _play() {
      if (this.off === undefined || !this.ready) return this.samples.length > 0;
      const pt = performance.now() / 1000 + this.off - DELAY_S, S = this.samples;
      while (S.length && S[0][0] <= pt) this._take(S.shift());
      const a = this.prev, b = S[0], aim = Object.assign({}, this.goal);
      if (a && b && a.shown && (working(b[8]) || b[9]) && b[0] - a[0] < GAP_S) {
        const u = (pt - a[0]) / (b[0] - a[0]);
        for (let i = 0; i < 6; i++) aim['joint_' + (i + 1)] = a[1 + i] + (b[1 + i] - a[1 + i]) * u;
        if (typeof a[7] === 'number' && typeof b[7] === 'number') aim.rg2_finger_joint = a[7] + (b[7] - a[7]) * u;
      }
      this.aim = aim;
      return S.length > 0;
    }

    /**
     * 기록 하나를 받음: 누르기 · 마킹 단계, 수동 조작, 또는 대기(0단계) 중 멈춰 있을 때만. 그 밖은 건너뜀
     * (멈춰 둠). 멈춰 뒀다 다시 받을 때는 GLIDE_S 동안 천천히 따라감.
     */
    _take(s) {
      const p = this.prev;
      this.prev = s;
      const still = p && s[0] - p[0] < GAP_S
        && [1, 2, 3, 4, 5, 6].every(i => Math.abs(s[i] - p[i]) < STILL_RAD);
      s.shown = working(s[8]) || !!s[9] || (s[8] === 0 && !!still);
      if (!s.shown) { this.paused = true; return; }
      if (this.paused) { this.paused = false; this.glide = GLIDE_S; }
      for (let i = 0; i < 6; i++) if (typeof s[1 + i] === 'number') this.goal['joint_' + (i + 1)] = s[1 + i];
      if (typeof s[7] === 'number') this.goal.rg2_finger_joint = s[7];
      this._update(s[8], s[10]);
    }

    /** 스폰지를 누르는 몸 (그리퍼 링크 메시 · 펜): 꼭짓점 · 삼각형을 CPU에도 둠 */
    _pressers(model, bin) {
      this.bodies = [];
      for (const [link, list] of Object.entries(model.links)) {
        if (!PRESSER(link)) continue;
        for (const s of list) {
          const m = model.meshes[s.mesh], q = new Uint16Array(bin, m.v_off, m.v_n * 3), v = new Float32Array(q.length);
          for (let i = 0; i < q.length; i++) v[i] = m.lo[i % 3] + q[i] * m.step;
          const idx = m.u32 ? new Uint32Array(bin, m.f_off, m.f_n * 3) : new Uint16Array(bin, m.f_off, m.f_n * 3);
          this.bodies.push(Object.assign({link, v, idx}, bound(v)));
        }
      }
      this.bodies.push(Object.assign({pen: true, v: this.penTris, idx: null}, bound(this.penTris)));
      this.scratch = new Float32Array(Math.max(...this.bodies.map(b => b.v.length)));
    }

    /** 링크 자세 (base_link 기준 4x4, 열 우선). 받은 각도(goal) 그대로 계산 (시험 · 확인용). */
    pose(link) {
      const save = this.q;
      this.q = Object.assign({}, this.goal);
      let out = null;
      this._walk((name, T) => { if (name === link) out = Array.from(T); });
      this.q = save;
      return out;
    }

    _walk(visit) {
      const go = (link, T) => {
        visit(link, T);
        for (const j of this.kids[link] || []) {
          let C = mul(T, fromRot(rpy(...j.rpy), j.xyz));
          const q = this._value(j);
          if (j.type === 'revolute' || j.type === 'continuous') C = mul(C, fromRot(axisAngle(j.axis, q), [0, 0, 0]));
          else if (j.type === 'prismatic') C = mul(C, fromRot([1, 0, 0, 0, 1, 0, 0, 0, 1], j.axis.map(x => x * q)));
          go(j.child, C);
        }
      };
      go(this.model.root, I());
    }

    resetView() { this.cam = Object.assign({}, VIEW); this.dirty = true; this._kick(); }

    _value(j) {
      if (j.mimic) return j.mimic.mult * this._value({name: j.mimic.joint}) + j.mimic.offset;
      const q = this.q[j.name] || 0;
      return j.name === 'rg2_finger_joint' ? shownFinger(q) : q;
    }

    /** 셀 값 {state, step, item_id, marks: [[기호, x, y, 크기 mm]], manual, live} (HMI가 0.25초마다). */
    cell(c) {
      if (!c) return;
      const old = this.c || {};
      this.c = c;
      // 스폰지가 사라짐(배출 끝 · 리셋) 또는 다른 시트: 잉크 · 눌린 자리를 지움
      if (!spongeOn(c.step) || old.item_id !== c.item_id) { this._clearInk(); this._flatten(); }
      if (c.state === 0 && !this.pen.held) this.pen.T = this.penHome;   // 대기: 사람이 펜을 꽂아 둔 상태
      const key = JSON.stringify(c.marks || []);
      if (key !== this.marksKey) {
        this.marksKey = key;
        const [x0, y0] = CELL.sheet, lines = [];
        for (const [sym, x, y, size] of c.marks || []) {   // marking.py symbol_strokes와 같은 모양
          const cx = x / 1000 - x0, cy = y / 1000 - y0, r = size / 2000;
          if (sym === 2) lines.push(Array.from({length: 49}, (_, i) => [cx + r * Math.cos(i * Math.PI / 24), cy + r * Math.sin(i * Math.PI / 24)]));
          else if (sym === 0) {
            const h = r / Math.SQRT2;
            lines.push([[cx - h, cy - h], [cx + h, cy + h]], [[cx - h, cy + h], [cx + h, cy - h]]);
          } else {
            const p = [90, 210, 330, 90].map(a => [cx + r * Math.cos(a * Math.PI / 180), cy + r * Math.sin(a * Math.PI / 180)]);
            lines.push(p);
          }
        }
        this.markMesh = this._mesh(ribbons(lines, 0.003, 0.0006), this.markMesh);
      }
      this.dirty = true;
      this._kick();
    }

    /** 시험 · 확인용: 펜 · 스폰지 상태 (펜 끝 m, 잉크 선 수, 가장 깊이 눌린 mm) */
    scene() {
      const tcp = this.tcp, pen = tcp && this.pen.held ? mul(tcp, this.pen.rel) : this.pen.T;
      const c = this.c || {}, step = c.step;
      return {penHeld: this.pen.held, sponge: spongeOn(step), frozen: !working(step) && !c.manual,
              penTip: apply(pen, [0, 0, CELL.penTip]), ink: this.ink.length,
              tcp: tcp ? apply(tcp, [0, 0, 0]) : null, width: this.width,
              dentMm: +(this.dentMax * 1000).toFixed(1)};
    }

    _scene() {
      const [x0, y0, side] = CELL.sheet, mm = v => v / 1000, groups = {};
      for (const [ax, ay, az, bx, by, bz, color] of PROPS)      // 같은 색은 한 메시로
        (groups[color] = groups[color] || []).push(...box(mm(ax), mm(ay), mm(az), mm(bx), mm(by), mm(bz)));
      this.penHome = doosan(CELL.penPick);
      // 펜꽂이 (검정): 펜 축이 윗면(z 65 mm)을 지나는 자리에 조금 밝은 검은 바닥판과 검은 기둥. 펜 끝(z 57)은 그 안
      const hz = 0.065, a = apply(this.penHome, [0, 0, 0]), d = apply(this.penHome, [0, 0, 1]);
      const k = (hz - a[2]) / (d[2] - a[2]), hx = a[0] + (d[0] - a[0]) * k, hy = a[1] + (d[1] - a[1]) * k;
      const holder = (z0, z1, r, color) => (groups[color] = groups[color] || []).push(
        ...box(hx - r, hy - r, z0, hx + r, hy + r, z1));
      holder(-0.015, -0.0118, 0.04, 'holderBase');
      holder(-0.0118, hz, 0.022, 'holder');
      this.statics = Object.entries(groups).map(([color, tris]) => [this._mesh(tris), COLOR[color]]);
      this.spongeT = tr(x0, y0, CELL.top);        // 스폰지 원점 = 정렬 자리 왼쪽 아래 윗면
      this.spongeBack = inv(this.spongeT);
      this._sponge(side);
      const body = tube(CELL.penR, CELL.penR, -CELL.penBack, CELL.penTip - 0.018);
      const tip = tube(CELL.penR * 0.8, 0.0015, CELL.penTip - 0.018, CELL.penTip, 14);
      this.penMesh = this._mesh(body);
      this.penTipMesh = this._mesh(tip);
      this.penTris = new Float32Array(body.concat(tip));   // 스폰지 누름용
      this.pen = {T: this.penHome, held: false, rel: null};
      this.ink = [];          // 스폰지 위 선들 (스폰지 좌표 m)
      this.inkOpen = false;
      this.width = null;
      this.first = true;
      this.dentMax = 0;
    }

    /**
     * 스폰지 한 덩어리: 윗면 격자 ((GRID+1)² 꼭짓점, z를 눌린 만큼 내림) + 옆면 (윗 모서리 = 격자 테두리라 함께
     * 내려감, 아래 모서리는 두께만큼 밑) + 밑면. 인덱스는 고정, 윗면 꼭짓점 z만 바꿈.
     */
    _sponge(side) {
      const gl = this.gl, n = GRID + 1, grid = n * n, idx = [];
      const pos = new Float32Array((grid + 4 * n) * 3);
      for (let j = 0; j < n; j++)
        for (let i = 0; i < n; i++) pos.set([side * i / GRID, side * j / GRID, 0], (j * n + i) * 3);
      for (let j = 0; j < GRID; j++)
        for (let i = 0; i < GRID; i++) {
          const a = j * n + i;
          idx.push(a, a + 1, a + n + 1, a, a + n + 1, a + n);
        }
      const run = f => Array.from({length: n}, (_, k) => f(k));
      const rims = [run(k => k), run(k => k * n + GRID), run(k => GRID * n + GRID - k), run(k => (GRID - k) * n)];
      let b = grid;
      for (const rim of rims) {                 // 테두리를 한 바퀴: 옆면 띠
        const b0 = b;
        for (const g of rim) pos.set([pos[g * 3], pos[g * 3 + 1], -CELL.thick], 3 * b++);
        for (let k = 0; k < GRID; k++) idx.push(rim[k], rim[k + 1], b0 + k + 1, rim[k], b0 + k + 1, b0 + k);
      }
      idx.push(grid, grid + n, grid + 2 * n, grid, grid + 2 * n, grid + 3 * n);   // 밑면 (네 귀)
      const vao = gl.createVertexArray(), buf = gl.createBuffer();
      gl.bindVertexArray(vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, buf);
      gl.bufferData(gl.ARRAY_BUFFER, pos, gl.DYNAMIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer());
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(idx), gl.STATIC_DRAW);
      gl.bindVertexArray(null);
      this.top = {vao, buf, pos, n: idx.length, grid, z: new Float32Array(grid), raw: new Float32Array(grid),
                  aim: new Float32Array(grid), flat: true};
    }

    /** 눌린 자리를 바로 없앰 (스폰지가 사라지거나 다른 시트) */
    _flatten() {
      const t = this.top;
      if (t.flat) return;
      t.z.fill(0);
      for (let k = 0; k < t.grid; k++) t.pos[k * 3 + 2] = 0;
      this._upload();
      t.flat = true;
      this.dentMax = 0;
    }

    _upload() {
      const gl = this.gl, t = this.top;
      gl.bindBuffer(gl.ARRAY_BUFFER, t.buf);
      gl.bufferSubData(gl.ARRAY_BUFFER, 0, t.pos, 0, t.grid * 3);
    }

    /**
     * 그린 자세의 그리퍼 · 펜이 윗면 아래로 들어간 만큼 스폰지를 누르고, 떠나면 부풀려 되돌림 (dt 초).
     * 칸마다 그 위 메시의 가장 낮은 높이를 구해 (삼각형을 격자에 투영 + 꼭짓점) CLEAR만큼 더 내리고,
     * 둘레를 깊이에 비례한 거리까지 코사인으로 따라 내림. 그 뒤 z = min(누를 깊이, z · e^(-dt/RECOVER_S)):
     * 누를 때는 바로 들어가고 (겹쳐 보이지 않음), 뗄 때는 부드럽게 올라옴.
     */
    _press(Ts, penT, dt) {
      const t = this.top, n = GRID + 1, side = CELL.sheet[2], h = side / GRID, raw = t.raw, V = this.scratch;
      let hit = false;
      raw.fill(0);
      const low = (k, z) => { if (z - CLEAR < raw[k]) { raw[k] = z - CLEAR; hit = true; } };
      for (const b of this.bodies || []) {
        const T = b.pen ? penT : Ts[b.link];
        if (!T) continue;
        const M = mul(this.spongeBack, T), c = apply(M, b.c);
        if (c[2] - b.r > CLEAR || c[0] < -b.r || c[0] > side + b.r || c[1] < -b.r || c[1] > side + b.r) continue;
        const v = b.v, nv = v.length / 3;
        for (let i = 0; i < v.length; i += 3) {
          const x = v[i], y = v[i + 1], z = v[i + 2];
          V[i] = M[0] * x + M[4] * y + M[8] * z + M[12];
          V[i + 1] = M[1] * x + M[5] * y + M[9] * z + M[13];
          V[i + 2] = M[2] * x + M[6] * y + M[10] * z + M[14];
        }
        for (let i = 0; i < nv; i++) {          // 꼭짓점: 가는 모서리도 놓치지 않게
          if (V[i * 3 + 2] >= CLEAR) continue;
          const gi = Math.round(V[i * 3] / h), gj = Math.round(V[i * 3 + 1] / h);
          if (gi >= 0 && gi <= GRID && gj >= 0 && gj <= GRID) low(gj * n + gi, V[i * 3 + 2]);
        }
        const idx = b.idx, nt = idx ? idx.length / 3 : nv / 3;
        for (let f = 0; f < nt; f++) {          // 삼각형: 덮는 격자점마다 그 높이
          const A = (idx ? idx[f * 3] : f * 3) * 3, B = (idx ? idx[f * 3 + 1] : f * 3 + 1) * 3;
          const C = (idx ? idx[f * 3 + 2] : f * 3 + 2) * 3;
          const az = V[A + 2], bz = V[B + 2], cz = V[C + 2];
          if (az >= CLEAR && bz >= CLEAR && cz >= CLEAR) continue;
          const ax = V[A], ay = V[A + 1], bx = V[B], by = V[B + 1], cx = V[C], cy = V[C + 1];
          const area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay);
          if (Math.abs(area) < 1e-12) continue;
          const i0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) / h)), i1 = Math.min(GRID, Math.floor(Math.max(ax, bx, cx) / h));
          const j0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) / h)), j1 = Math.min(GRID, Math.floor(Math.max(ay, by, cy) / h));
          for (let j = j0; j <= j1; j++)
            for (let i = i0; i <= i1; i++) {
              const px = i * h, py = j * h;
              const wa = ((bx - px) * (cy - py) - (cx - px) * (by - py)) / area;
              const wb = ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / area;
              const wc = 1 - wa - wb;
              if (wa < -1e-6 || wb < -1e-6 || wc < -1e-6) continue;
              const z = wa * az + wb * bz + wc * cz;
              if (z < CLEAR) low(j * n + i, z);
            }
        }
      }
      if (!hit && t.flat) { this.dentMax = 0; return; }
      const aim = t.aim, deep = -CELL.thick * MAX_DENT;
      aim.fill(0);
      if (hit)
        for (let j = 0; j <= GRID; j++)
          for (let i = 0; i <= GRID; i++) {
            const d0 = raw[j * n + i];
            if (d0 >= 0) continue;
            const d = Math.max(d0, deep), span = Math.min(SPAN[1], Math.max(SPAN[0], -d * SPREAD));
            for (const [di, dj, r] of RING) {
              if (r >= h + span) continue;
              const ii = i + di, jj = j + dj;
              if (ii < 0 || ii > GRID || jj < 0 || jj > GRID) continue;
              const k = jj * n + ii, v = d * (r <= h ? 1 : 0.5 * (1 + Math.cos(Math.PI * (r - h) / span)));
              if (v < aim[k]) aim[k] = v;
            }
          }
      const z = t.z, keep = Math.exp(-dt / RECOVER_S);
      let flat = true, most = 0;
      for (let k = 0; k < t.grid; k++) {
        let v = Math.min(aim[k], z[k] * keep);
        if (v > -2e-5) v = 0;
        else flat = false;
        z[k] = v;
        t.pos[k * 3 + 2] = v;
        if (v < most) most = v;
      }
      this._upload();
      t.flat = flat;
      this.dentMax = -most;
    }

    _clearInk() {
      if (!this.ink.length) return;
      this.ink = [];
      this.inkOpen = false;
      this.inkMesh = this._mesh([], this.inkMesh);
    }

    /** 삼각형 목록 → VAO (float). old가 있으면 그 버퍼를 다시 씀 */
    _mesh(tris, old) {
      const gl = this.gl, m = old || {vao: gl.createVertexArray(), buf: gl.createBuffer()};
      gl.bindVertexArray(m.vao);
      gl.bindBuffer(gl.ARRAY_BUFFER, m.buf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(tris), gl.DYNAMIC_DRAW);
      gl.enableVertexAttribArray(0);
      gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0);
      gl.bindVertexArray(null);
      m.n = tris.length / 3;
      return m;
    }

    /**
     * 받은 자세(goal)로 펜을 집고 놓고, 잉크를 남깁니다. 값이 올 때마다 (화면을 안 그려도: 탭이 숨어도).
     * 집기 = 그리퍼가 펜 곁에서 닫히는 순간 (폭이 기준을 넘어 좁아짐), 놓기 = 다시 넓어지는 순간.
     * 잡은 펜은 그리퍼 끝(TCP) 기준 상대 자세(rel)를 지니고, 화면에는 부드럽게 따라가는 TCP에 붙여 그림.
     * 값이 띄엄띄엄 오면 닫힘이 보일 때 손이 벌써 들렸을 수 있음: 최근 자세 몇 개 중 곁이었던 자세로 집음.
     * step = 그 자세 때의 단계 (잉크는 스폰지가 있을 때만).
     */
    _update(step, down) {
      const L6 = this.pose('link_6');
      if (!L6) return;
      const tcp = mul(new Float32Array(L6), tr(0, 0, CELL.tcp)), at = apply(tcp, [0, 0, 0]);
      this.tcp = tcp;
      this.recent = [tcp, ...(this.recent || [])].slice(0, NEAR_SAMPLES);
      const fq = this.goal.rg2_finger_joint;
      const w = fq === undefined ? null : gripWidth(fq), was = this.width;
      this.width = w;
      const pen = this.pen, home = apply(this.penHome, [0, 0, 0]);
      if (this.first && w !== null) {   // 페이지를 마킹 중에 열었음: 펜은 이미 손에 (꽂이 자세 그대로)
        this.first = false;
        if (step >= 7 && step <= 9 && w <= PEN_GRIP_MM && dist(at, home) > 0.03)
          Object.assign(pen, {held: true, rel: I()});
      }
      const thr = PEN_GRIP_MM;
      if (pen.held) {
        if (w !== null && was !== null && was <= thr && w > thr) {
          const T = mul(tcp, pen.rel);
          Object.assign(pen, {held: false, T: dist(apply(T, [0, 0, 0]), home) < 0.04 ? this.penHome : T});
        }
      } else if (w !== null && was !== null && was > thr && w <= thr) {
        const T = this.recent.find(R => dist(apply(R, [0, 0, 0]), apply(pen.T, [0, 0, 0])) < 0.03);
        if (T) Object.assign(pen, {held: true, rel: mul(inv(T), pen.T)});
      }
      // 잉크: 기록에 펜 닿음(down, 12-18 · HMI가 마킹 힘으로 판단)이 있으면 그대로 따름 (실제 시트 높이가
      // 모델 윗면과 달라도 실제로 그린 획만 남김). 없으면(옛 HMI · 데모) 펜 끝이 윗면 INK_MM 안일 때.
      const real = typeof down === 'number';
      if ((pen.held || (real && down)) && spongeOn(step)) {
        const rel = pen.held ? pen.rel : I();
        const p = apply(this.spongeBack, apply(mul(tcp, rel), [0, 0, CELL.penTip])), side = CELL.sheet[2];
        const touch = real ? down === 1 : p[2] <= INK_MM / 1000;
        if (p[0] >= 0 && p[0] <= side && p[1] >= 0 && p[1] <= side && touch) {
          const line = this.inkOpen ? this.ink[this.ink.length - 1] : null, last = line && line[line.length - 1];
          if (!line) { this.ink.push([[p[0], p[1]]]); this.inkOpen = true; }
          else if (Math.hypot(p[0] - last[0], p[1] - last[1]) > 0.001) line.push([p[0], p[1]]);
          this.inkMesh = this._mesh(ribbons(this.ink, 0.003, 0.0008), this.inkMesh);
          this.dirty = true;
        } else this.inkOpen = false;
      }
    }

    _controls() {
      const c = this.canvas, pts = new Map();
      let pinch = null;
      c.style.touchAction = 'none';
      c.addEventListener('pointerdown', e => { c.setPointerCapture(e.pointerId); pts.set(e.pointerId, e); });
      c.addEventListener('pointerup', e => { pts.delete(e.pointerId); pinch = null; });
      c.addEventListener('pointercancel', e => { pts.delete(e.pointerId); pinch = null; });
      c.addEventListener('pointermove', e => {
        const p = pts.get(e.pointerId);
        if (!p) return;
        if (pts.size === 1) {
          this.cam.yaw -= (e.clientX - p.clientX) * 0.008;
          this.cam.pitch = Math.max(PITCH[0], Math.min(PITCH[1], this.cam.pitch + (e.clientY - p.clientY) * 0.008));
        } else if (pts.size === 2) {
          const [a, b] = [...pts.values()].map(q => q.pointerId === e.pointerId ? e : q);
          const d = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
          if (pinch) this._zoom(pinch / d);
          pinch = d;
        }
        pts.set(e.pointerId, e);
        this.dirty = true;
        this._kick();
      });
      c.addEventListener('wheel', e => { e.preventDefault(); this._zoom(Math.exp(e.deltaY * 0.001)); },
                         {passive: false});
      c.addEventListener('dblclick', () => this.resetView());
    }

    _zoom(f) {
      this.cam.dist = Math.max(0.6, Math.min(5, this.cam.dist * f));
      this.dirty = true;
      this._kick();
    }

    _kick() {
      if (!this.raf) this.raf = requestAnimationFrame(t => this._frame(t));
    }

    _frame(t) {
      this.raf = 0;
      const dt = this.last ? Math.min(0.1, (t - this.last) / 1000) : 0.016;
      this.last = t;
      const playing = this.off !== undefined, pending = playing && this._play();
      const aim = playing ? this.aim : this.goal;
      // 재생: 이은 값을 거의 그대로 (끊김만 살짝 메움), 멈춰 뒀다 다시 움직일 때는 천천히.
      // 바로 받기: 0.25초마다 오는 값을 부드럽게 따라감
      this.glide = Math.max(0, (this.glide || 0) - dt);
      const a = 1 - Math.exp(-dt * (!playing ? 10 : this.glide > 0 ? 3 : 30));
      let moving = false;
      for (const [k, g] of Object.entries(aim)) {
        const q = this.q[k] === undefined ? g : this.q[k];
        const d = g - q;
        this.q[k] = Math.abs(d) < 1e-4 ? g : q + d * a;
        if (Math.abs(d) >= 1e-4) moving = true;
      }
      const top = this.top;
      if (moving || this.dirty || !top.flat) this._draw(dt);
      this.dirty = false;
      if (moving || pending || !top.flat) this._kick();
      else this.last = 0;
    }

    _draw(dt) {
      const gl = this.gl, c = this.canvas, dpr = window.devicePixelRatio || 1;
      const w = Math.max(1, Math.round(c.clientWidth * dpr)), h = Math.max(1, Math.round(c.clientHeight * dpr));
      if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
      gl.viewport(0, 0, w, h);
      gl.clearColor(0.957, 0.973, 1.0, 1);
      gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      gl.enable(gl.DEPTH_TEST);
      gl.useProgram(this.prog);
      const cam = this.cam, cp = Math.cos(cam.pitch);
      const eye = [cam.at[0] + cam.dist * cp * Math.cos(cam.yaw), cam.at[1] + cam.dist * cp * Math.sin(cam.yaw),
                   cam.at[2] + cam.dist * Math.sin(cam.pitch)];
      gl.uniformMatrix4fv(this.u.uViewProj, false,
                          mul(perspective(0.7, w / h, 0.05, 20), lookAt(eye, cam.at, [0, 0, 1])));
      gl.uniform3fv(this.u.uEye, eye);
      if (!this.ready) return;
      const Ts = {};
      this._walk((link, T) => { Ts[link] = T; });
      const tcp = Ts.link_6 ? mul(Ts.link_6, tr(0, 0, CELL.tcp)) : null;   // 그리는 (부드러운) TCP
      const penT = tcp && this.pen.held ? mul(tcp, this.pen.rel) : this.pen.T;
      const step = (this.c || {}).step, on = spongeOn(step);
      if (on) this._press(Ts, penT, dt);       // 그린 그리퍼 · 펜 아래로 스폰지가 눌림 (겹쳐 보이지 않게)
      const solid = (m, T, color, flat = 0) => {
        if (!m || !m.n) return;
        gl.uniform1f(this.u.uFlat, flat);
        gl.uniformMatrix4fv(this.u.uModel, false, T);
        gl.uniform3fv(this.u.uLo, [0, 0, 0]);
        gl.uniform1f(this.u.uStep, 1);
        gl.uniform3fv(this.u.uColor, color);
        gl.bindVertexArray(m.vao);
        gl.drawArrays(gl.TRIANGLES, 0, m.n);
      };
      for (const [m, color] of this.statics) solid(m, I(), color);
      if (on) {
        gl.uniform1f(this.u.uFlat, 0);
        gl.uniformMatrix4fv(this.u.uModel, false, this.spongeT);
        gl.uniform3fv(this.u.uLo, [0, 0, 0]);
        gl.uniform1f(this.u.uStep, 1);
        gl.uniform3fv(this.u.uColor, COLOR.sponge);
        gl.bindVertexArray(this.top.vao);
        gl.drawElements(gl.TRIANGLES, this.top.n, gl.UNSIGNED_SHORT, 0);
        // 잉크: 그리는 중(8단계)에는 펜이 지나간 자리, 다 그린 뒤에는 표시 모양 그대로 (값이 0.25초 간격이라
        // 지나간 자리는 꺾은선에 가까움). 표시를 모르면 지나간 자리를 그대로 둠
        if (step >= 9 && this.markMesh && this.markMesh.n) solid(this.markMesh, this.spongeT, COLOR.ink, 1);
        else solid(this.inkMesh, this.spongeT, COLOR.ink, 1);
      }
      solid(this.penMesh, penT, COLOR.pen);
      solid(this.penTipMesh, penT, COLOR.penTip);
      gl.uniform1f(this.u.uFlat, 0);
      for (const [link, T] of Object.entries(Ts)) {
        for (const s of this.model.links[link] || []) {
          const m = this.meshes[s.mesh];
          gl.uniformMatrix4fv(this.u.uModel, false, T);
          gl.uniform3fv(this.u.uLo, m.lo);
          gl.uniform1f(this.u.uStep, m.step);
          gl.uniform3fv(this.u.uColor, s.color);
          gl.bindVertexArray(m.vao);
          gl.drawElements(gl.TRIANGLES, m.n, m.type, 0);
        }
      }
      gl.bindVertexArray(null);
    }
  }
  return View;
})();
