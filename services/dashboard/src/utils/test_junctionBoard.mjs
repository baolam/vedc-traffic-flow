/**
 * Tests for the junction board view logic (utils/junctionBoard.js).
 * Run: node services/dashboard/src/utils/test_junctionBoard.mjs
 */
import {
  isCompassTopology, formatVeh, axisLights, phaseTitle, nodeView, nodeAlert, trackGreenStarts,
} from './junctionBoard.js';

let passed = 0;
let failed = 0;
function check(cond, msg) {
  if (cond) { passed += 1; } else { failed += 1; console.error(`FAIL: ${msg}`); }
}

const appr = (dir, q, conf = 1) => ({ approach_id: `J1_${dir}_IN`, queue_vehicles: q, confidence: conf });
const node = (extra = {}) => ({
  node_id: 'J1', status: 'ONLINE', current_phase_id: 'J1_PHASE_NS',
  device_health: { actuator: { status: 'ACTIVE', clearance: 'GREEN' }, camera: { status: 'ACTIVE' } },
  approaches: [appr('N', 2), appr('S', 0), appr('E', 1.3), appr('W', 0.3)],
  ...extra,
});

// compass topology detection
check(isCompassTopology([{ approaches: ['J1_N_IN', 'J1_E_IN'] }]), 'compass ids accepted');
check(!isCompassTopology([{ approaches: ['edge_123'] }]), 'SUMO ids rejected');
check(!isCompassTopology([]), 'empty rejected');

// number format (vi-VN decimal comma, PCU)
check(formatVeh(2) === '2', 'integer');
check(formatVeh(1.3) === '1,3', 'decimal comma');
check(formatVeh(0.30000000004) === '0,3', 'float noise rounded');

// lights from phase + clearance
const g = axisLights(node());
check(g.NS === 'G' && g.EW === 'R', 'NS green');
const y = axisLights(node({ device_health: { actuator: { status: 'ACTIVE', clearance: 'YELLOW' } } }));
check(y.NS === 'Y' && y.EW === 'R', 'NS yellow during clearance');
const ar = axisLights(node({ device_health: { actuator: { status: 'ACTIVE', clearance: 'ALL_RED' } } }));
check(ar.NS === 'R' && ar.EW === 'R', 'all red');
const ss = node({ device_health: { actuator: { status: 'SAFE_STOP', clearance: 'FLASHING_YELLOW' } } });
check(axisLights(ss).NS === 'Y' && axisLights(ss).EW === 'Y', 'safe stop flashes both');
check(nodeAlert(ss).text.startsWith('NÚT KHẨN'), 'safe stop banner');
check(phaseTitle(axisLights(ss)).text === 'Nháy vàng', 'safe stop title');
check(axisLights(node({ status: 'WAITING_FOR_TELEMETRY' })).NS === '-', 'unknown before telemetry');

// card content
const v = nodeView(node(), 10_000, 4_000);
check(v.title.text === 'Bắc–Nam xanh', 'title');
check(v.elapsedS === 6, 'elapsed green seconds');
check(v.hint === 'chờ đông nhất: Đông 1,3 xe', `busiest red approach hint: ${v.hint}`);
check(Math.abs(v.totalQueue - 3.6) < 1e-9, 'total PCU');
check(nodeView(node(), 10_000, null).elapsedS === null, 'no elapsed when start not seen');
const blind = nodeView(node({ approaches: [appr('N', 2), appr('S', 0), appr('E', 0, 0), appr('W', 0)] }), 0, null);
check(blind.approaches.find((a) => a.dir === 'E').observed === false, 'covered approach unobserved');
check(blind.hint.includes('không thấy: Đông'), 'blind hint');

// green start tracking is immutable and only stamps on a change
const s0 = trackGreenStarts({}, [node()], 1000);
check(s0.J1.since === null, 'green already running at page open: unknown start');
const s1 = trackGreenStarts(s0, [node()], 2000);
check(s1.J1 === s0.J1, 'no change keeps entry');
const s2 = trackGreenStarts(s1, [node({ current_phase_id: 'J1_PHASE_EW' })], 3000);
check(s2.J1.since === 3000 && s1.J1.since === null, 'phase change stamps time without mutating');

console.log(`junctionBoard: ${passed} passed, ${failed} failed`);
if (failed) process.exit(1);
