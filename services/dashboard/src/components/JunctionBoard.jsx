import React, { useEffect, useMemo, useRef, useState } from 'react';
import { isCompassTopology, nodeView, trackGreenStarts, formatVeh } from '../utils/junctionBoard';

const TICK_MS = 1000;
const CAPTION = { G: 'đã xanh', Y: 'vàng', R: 'đỏ toàn phần' };

/**
 * One card per junction, the layout first shown in the jury demo video, now on live data:
 * phase in words, seconds of green seen so far, and the lights + vehicle load (passenger-car units)
 * of each compass approach. Click a card to open the intersection detail page.
 *
 * @param {{ nodes: object[], controllerLabel: string, isLive: boolean, onSelect: (id: string) => void }} props
 */
function JunctionBoard({ nodes, controllerLabel, isLive, onSelect }) {
  const [now, setNow] = useState(() => Date.now());
  const starts = useRef({});

  useEffect(() => {
    const id = setInterval(() => setNow(Date.now()), TICK_MS);
    return () => clearInterval(id);
  }, []);

  // Re-stamp green starts whenever new telemetry arrives (not on every clock tick)
  const greenStarts = useMemo(() => {
    starts.current = trackGreenStarts(starts.current, nodes, Date.now());
    return starts.current;
  }, [nodes]);

  if (!isCompassTopology(nodes)) return null;
  const views = [...nodes]
    .sort((a, b) => String(a.node_id).localeCompare(String(b.node_id), 'vi', { numeric: true }))
    .map((n) => nodeView(n, now, greenStarts[n.node_id]?.since ?? null));
  const alerts = views.filter((v) => v.alert && v.alert.tone !== 'muted').length;

  return (
    <section className="jb-board" aria-labelledby="jb-title">
      <header className="jb-head">
        <span className="jb-lamps" aria-hidden="true"><i /><i /><i /></span>
        <h3 id="jb-title" className="jb-title">Bảng ngã tư</h3>
        <span className={`jb-live ${isLive ? 'is-on' : ''}`}>{isLive ? 'trực tiếp · WebSocket' : 'hỏi lại mỗi giây'}</span>
        <span className="jb-meta">
          bộ điều khiển <b>{controllerLabel}</b>
          {alerts > 0 && <span className="jb-alert-count">{alerts} nút cần chú ý</span>}
        </span>
      </header>
      <ol className="jb-grid">
        {views.map((v) => (
          <li key={v.id}>
            <button type="button" className={`jb-card tone-${v.title.tone} ${v.alert ? `has-${v.alert.tone}` : ''}`}
              onClick={() => onSelect(v.id)} aria-label={`${v.id}: ${v.title.text}. Mở chi tiết`}>
              <span className="jb-row">
                <span className="jb-node">{v.id}</span>
                <span className="jb-secs">
                  {v.elapsedS != null ? <>{v.elapsedS}<small> s</small></> : <span className="jb-dash">—</span>}
                  <em>{CAPTION[v.title.tone] || ''}</em>
                </span>
              </span>
              <span className="jb-phase">{v.title.text}</span>
              {v.alert
                ? <span className={`jb-banner ${v.alert.tone}`}>{v.alert.text}</span>
                : <span className="jb-hint">{v.hint || `tổng ${formatVeh(v.totalQueue)} xe đang chờ`}</span>}
              <span className="jb-dirs">
                {v.approaches.map((a) => (
                  <span key={a.dir} className={`jb-dir ${a.observed ? '' : 'is-blind'}`}
                    title={a.observed ? `${a.dir}: ${formatVeh(a.queue)} xe con quy đổi` : `${a.dir}: không quan sát được`}>
                    <span className={`jb-dot light-${a.light}`}>{a.dir}</span>
                    <span className="jb-q">{a.observed ? formatVeh(a.queue) : '?'}</span>
                  </span>
                ))}
              </span>
            </button>
          </li>
        ))}
      </ol>
      <p className="jb-foot">
        Số cạnh N/S/E/W = <b>xe con quy đổi</b> đang chờ, do YOLO ước lượng trong vùng đếm (xe máy 0,3). Giây xanh tính từ lúc
        trang thấy đổi pha; đèn và trạng thái lấy từ health của chính ESP32.
      </p>
    </section>
  );
}

export default JunctionBoard;
