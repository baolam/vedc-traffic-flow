import React, { useState } from 'react';
import { Download, Loader2 } from 'lucide-react';

const HOUR_MS = 3600 * 1000;

// Report window choices; `from` returns epoch ms or null (= everything in the history DB)
const WINDOWS = [
  { id: '15m', label: '15 phút qua', from: (now) => now - 15 * 60 * 1000 },
  { id: '1h', label: '1 giờ qua', from: (now) => now - HOUR_MS },
  { id: 'today', label: 'Hôm nay', from: () => new Date().setHours(0, 0, 0, 0) },
  { id: 'all', label: 'Toàn bộ', from: () => null },
];

/**
 * Downloads the incident report (zip of markdown pages) built by the API from its history DB.
 * @param {{ apiBase: string }} props
 */
export default function IncidentReportButton({ apiBase }) {
  const [windowId, setWindowId] = useState('1h');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const exportReport = async () => {
    setBusy(true);
    setError(null);
    const now = Date.now();
    const from = WINDOWS.find((w) => w.id === windowId).from(now);
    const params = new URLSearchParams({ to_ms: String(now) });
    if (from !== null) params.set('from_ms', String(from));
    try {
      const resp = await fetch(`${apiBase}/api/v1/system/incident-report?${params}`);
      if (!resp.ok) {
        const body = await resp.json().catch(() => ({}));
        throw new Error(body.detail || `API trả lỗi ${resp.status}`);
      }
      const blob = await resp.blob();
      const match = /filename="([^"]+)"/.exec(resp.headers.get('content-disposition') || '');
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = match ? match[1] : 'bao_cao_su_co.zip';
      document.body.appendChild(link);
      link.click();
      link.remove();
      URL.revokeObjectURL(url);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Không xuất được báo cáo');
    } finally {
      setBusy(false);
    }
  };

  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', position: 'relative' }}>
      <select
        aria-label="Khoảng thời gian của báo cáo sự cố"
        value={windowId}
        onChange={(e) => setWindowId(e.target.value)}
        disabled={busy}
        style={{
          border: '1px solid #e2e8f0', borderRadius: '7px', padding: '6px 8px',
          fontSize: '0.78rem', fontWeight: 600, color: '#334155', backgroundColor: '#ffffff'
        }}
      >
        {WINDOWS.map((w) => <option key={w.id} value={w.id}>{w.label}</option>)}
      </select>
      <button
        type="button"
        onClick={exportReport}
        disabled={busy}
        title="Tải file zip: BAO_CAO_SU_CO.md + mỗi sự cố một trang (từ lúc lỗi tới lúc phục hồi)"
        style={{
          display: 'flex', alignItems: 'center', gap: '6px', border: '1px solid #0f172a',
          borderRadius: '7px', padding: '6px 12px', fontSize: '0.78rem', fontWeight: 700,
          cursor: busy ? 'wait' : 'pointer', backgroundColor: busy ? '#334155' : '#0f172a', color: '#ffffff'
        }}
      >
        {busy ? <Loader2 size={14} className="spin" /> : <Download size={14} />}
        {busy ? 'Đang tạo…' : 'Xuất báo cáo sự cố'}
      </button>
      {error && (
        <span role="alert" style={{ fontSize: '0.74rem', color: '#b91c1c', fontWeight: 600, maxWidth: '260px' }}>
          {error}
        </span>
      )}
    </div>
  );
}
