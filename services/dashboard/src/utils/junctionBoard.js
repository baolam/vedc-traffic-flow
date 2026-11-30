// Pure view logic for the junction board (components/JunctionBoard.jsx): the per-node cards first shown
// in the jury demo video, fed here by the live /ws/telemetry network state instead of a simulation.
// Kept free of React so it can be tested with plain node (utils/test_junctionBoard.mjs).

const DIRS = ['N', 'S', 'E', 'W'];
const AXIS_OF = { N: 'NS', S: 'NS', E: 'EW', W: 'EW' };
const AXIS_VN = { NS: 'Bắc–Nam', EW: 'Đông–Tây' };
const DIR_VN = { N: 'Bắc', S: 'Nam', E: 'Đông', W: 'Tây' };
// Same threshold graph-control's fairness guard uses for "unobserved approach" (FAIRNESS_* in docker-compose)
export const UNOBSERVED_CONFIDENCE = 0.2;

const APPROACH_RE = /_([NSEW])_IN$/;
const PHASE_AXIS_RE = /_(NS|EW)$/;

/** True when every node has compass approaches (J1_N_IN ...): the board only makes sense for those. */
export function isCompassTopology(nodes) {
  return nodes.length > 0 && nodes.every((n) => (n.approaches || []).length > 0
    && (n.approaches || []).every((a) => APPROACH_RE.test(typeof a === 'string' ? a : a.approach_id)));
}

export function greenAxisOf(phaseId) {
  const m = PHASE_AXIS_RE.exec(phaseId || '');
  return m ? m[1] : null;
}

/** "1,3" (vi-VN, one decimal) for passenger-car units; "2" for whole numbers. */
export function formatVeh(value) {
  const v = Math.round((Number(value) || 0) * 10) / 10;
  return Number.isInteger(v) ? String(v) : v.toFixed(1).replace('.', ',');
}

/** Device/camera problem worth a banner on the card, most severe first; null when the node is healthy. */
export function nodeAlert(node) {
  const act = node.device_health?.actuator?.status;
  const cam = node.device_health?.camera?.status;
  if (act === 'SAFE_STOP') return { tone: 'danger', text: 'NÚT KHẨN · nháy vàng' };
  if (act === 'HEARTBEAT_LOST') return { tone: 'danger', text: 'MẤT KẾT NỐI ESP32' };
  if (act === 'FALLBACK') return { tone: 'warn', text: 'DỰ PHÒNG 15 s/pha' };
  if (cam === 'SIGNAL_LOST') return { tone: 'danger', text: 'MẤT DỮ LIỆU CAMERA' };
  if (cam === 'ZERO_CONFIDENCE') return { tone: 'warn', text: 'CAMERA KHÔNG THẤY' };
  if (node.status === 'WAITING_FOR_TELEMETRY') return { tone: 'muted', text: 'CHỜ DỮ LIỆU' };
  return null;
}

/** Light each axis shows: 'G' | 'Y' | 'R' | '-' (unknown). */
export function axisLights(node) {
  const act = node.device_health?.actuator;
  if (node.status === 'WAITING_FOR_TELEMETRY') return { NS: '-', EW: '-' };
  if (act?.status === 'SAFE_STOP' || act?.clearance === 'FLASHING_YELLOW') return { NS: 'Y', EW: 'Y' };
  if (act?.status === 'HEARTBEAT_LOST') return { NS: '-', EW: '-' };
  const green = greenAxisOf(node.current_phase_id);
  if (!green) return { NS: '-', EW: '-' };
  const other = green === 'NS' ? 'EW' : 'NS';
  if (act?.clearance === 'ALL_RED') return { NS: 'R', EW: 'R' };
  if (act?.clearance === 'YELLOW') return { [green]: 'Y', [other]: 'R' };
  return { [green]: 'G', [other]: 'R' };
}

export function phaseTitle(lights) {
  if (lights.NS === 'Y' && lights.EW === 'Y') return { text: 'Nháy vàng', tone: 'Y' };
  if (lights.NS === 'R' && lights.EW === 'R') return { text: 'Đỏ toàn phần', tone: 'R' };
  const green = lights.NS === 'G' ? 'NS' : lights.EW === 'G' ? 'EW' : null;
  if (green) return { text: `${AXIS_VN[green]} xanh`, tone: 'G' };
  const yellow = lights.NS === 'Y' ? 'NS' : lights.EW === 'Y' ? 'EW' : null;
  if (yellow) return { text: `${AXIS_VN[yellow]} vàng`, tone: 'Y' };
  return { text: 'Chưa rõ pha', tone: '-' };
}

/** One card's data. greenSinceMs: when the dashboard saw the current green start (null = not seen yet). */
export function nodeView(node, nowMs, greenSinceMs) {
  const lights = axisLights(node);
  const byDir = {};
  (node.approaches || []).forEach((a) => {
    const m = APPROACH_RE.exec(a.approach_id || '');
    if (m) byDir[m[1]] = a;
  });
  const approaches = DIRS.map((d) => {
    const a = byDir[d];
    const conf = a ? (a.confidence ?? 1) : 0;
    return {
      dir: d,
      light: lights[AXIS_OF[d]],
      queue: a ? Number(a.queue_vehicles) || 0 : 0,
      observed: Boolean(a) && conf >= UNOBSERVED_CONFIDENCE,
    };
  });
  // Busiest approach still on red: what the controller is weighing against the current green
  const waiting = approaches.filter((a) => a.light === 'R' && a.observed && a.queue > 0)
    .sort((x, y) => y.queue - x.queue)[0];
  const blind = approaches.filter((a) => !a.observed && node.status !== 'WAITING_FOR_TELEMETRY');
  let hint = '';
  if (blind.length) hint = `không thấy: ${blind.map((a) => DIR_VN[a.dir]).join(', ')}`;
  else if (waiting) hint = `chờ đông nhất: ${DIR_VN[waiting.dir]} ${formatVeh(waiting.queue)} xe`;
  const title = phaseTitle(lights);
  const elapsedS = title.tone === 'G' && greenSinceMs != null ? Math.max(0, Math.floor((nowMs - greenSinceMs) / 1000)) : null;
  return {
    id: node.node_id,
    title,
    alert: nodeAlert(node),
    approaches,
    hint,
    elapsedS,
    totalQueue: approaches.reduce((s, a) => s + a.queue, 0),
  };
}

/**
 * Remembers when each node's green started, from what this page has observed (immutable update).
 * A green already running when the page opened has no known start: since = null until the next change.
 */
export function trackGreenStarts(prev, nodes, nowMs) {
  const next = {};
  nodes.forEach((n) => {
    const key = `${n.current_phase_id || ''}|${phaseTitle(axisLights(n)).tone}`;
    const old = prev[n.node_id];
    if (!old) next[n.node_id] = { key, since: null };
    else if (old.key !== key) next[n.node_id] = { key, since: nowMs };
    else next[n.node_id] = old;
  });
  return next;
}
