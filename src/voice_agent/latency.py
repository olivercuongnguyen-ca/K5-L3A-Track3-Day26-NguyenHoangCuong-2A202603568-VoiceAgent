"""Đo latency tự động (bài nâng cao C).

Latency một lượt = từ lúc người dùng thật sự ngừng nói (VAD stop trừ ``VAD_STOP_SECS``) đến
lúc bot bắt đầu phát tiếng (``BotStartedSpeakingFrame``). Pipecat đã có
``UserBotLatencyObserver`` đo đúng khoảng này; ``LatencyRecorder`` nhận sự kiện của observer
và ghi vào transcript JSONL:

    {"role": "latency", "latency_secs": 1.234, "parts": [{"label": ..., "secs": ...}, ...]}

Đầu mỗi phiên ghi thêm một dòng ``{"role": "config", ...}`` (không có API key) để biết phiên
đó chạy cấu hình nào. Lệnh ``voice-agent latency`` đọc lại các file này, in trung bình và p90.

Module này không import Pipecat để test offline được.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import AgentConfig
from .transcript import TranscriptLogger, read_transcript

LATENCY_ROLE = "latency"
CONFIG_ROLE = "config"


# ---------------------------------------------------------------- ghi (lúc chạy bot)
def config_snapshot(cfg: AgentConfig) -> dict[str, Any]:
    """Các tham số ảnh hưởng latency/chất lượng. Không chứa API key."""
    return {
        "llm": f"{cfg.llm_provider}:{cfg.model_for('llm') or 'default'}",
        "llm_temperature": cfg.llm_temperature,
        "llm_max_tokens": cfg.llm_max_tokens,
        "stt": f"{cfg.stt_provider}:{cfg.model_for('stt') or 'default'}",
        "tts": f"{cfg.tts_provider}:{cfg.model_for('tts') or 'default'}",
        "tts_voice": cfg.tts_voice,
        "tts_speed": cfg.tts_speed,
        "vad_stop_secs": cfg.vad_stop_secs,
        "vad_confidence": cfg.vad_confidence,
        "allow_interruptions": cfg.allow_interruptions,
        "kb_top_k": cfg.kb_top_k,
        "kb_min_score": cfg.kb_min_score,
    }


class LatencyRecorder:
    """Nhận sự kiện của ``UserBotLatencyObserver`` và ghi một dòng ``latency`` mỗi lượt.

    Observer phát ``on_latency_measured`` rồi ngay sau đó ``on_latency_breakdown`` cho cùng
    một lượt. Recorder giữ số đo, chờ breakdown để ghi kèm phần chia nhỏ. Lượt chào (đo từ lúc
    client kết nối) không có ``on_latency_measured`` nên không bị tính.
    """

    def __init__(self, transcript: TranscriptLogger):
        self.transcript = transcript
        self._pending: float | None = None

    def write_config(self, cfg: AgentConfig) -> None:
        self.transcript.event(CONFIG_ROLE, **config_snapshot(cfg))

    def on_measured(self, latency_secs: float) -> None:
        if self._pending is not None:  # breakdown của lượt trước không tới: ghi số đo trần
            self._write(self._pending, [])
        self._pending = float(latency_secs)

    def on_breakdown(self, breakdown: Any) -> None:
        if self._pending is None:
            return
        parts = [
            {"label": c.label, "owner": c.owner, "secs": round(c.duration_secs, 3)}
            for c in getattr(breakdown, "contributions", None) or []
        ]
        self._write(self._pending, parts)
        self._pending = None

    def flush(self) -> None:
        if self._pending is not None:
            self._write(self._pending, [])
            self._pending = None

    def _write(self, latency_secs: float, parts: list[dict[str, Any]]) -> None:
        self.transcript.event(LATENCY_ROLE, latency_secs=round(latency_secs, 3), parts=parts)


def attach_latency_observer(cfg: AgentConfig, transcript: TranscriptLogger):
    """Tạo observer Pipecat đã nối với ``LatencyRecorder``. Trả về (observer, recorder)."""
    from pipecat.observers.user_bot_latency_observer import UserBotLatencyObserver

    observer = UserBotLatencyObserver()
    recorder = LatencyRecorder(transcript)
    recorder.write_config(cfg)

    @observer.event_handler("on_latency_measured")
    async def _measured(_observer, latency_secs):
        recorder.on_measured(latency_secs)

    @observer.event_handler("on_latency_breakdown")
    async def _breakdown(_observer, breakdown):
        recorder.on_breakdown(breakdown)

    return observer, recorder


# ---------------------------------------------------------------- đọc (lệnh CLI)
@dataclass(frozen=True)
class LatencyStats:
    count: int
    mean: float
    p50: float
    p90: float
    minimum: float
    maximum: float


def percentile(values: Sequence[float], pct: float) -> float:
    """Percentile kiểu nearest-rank: giá trị nhỏ nhất mà ít nhất ``pct``% số đo không vượt."""
    if not values:
        raise ValueError("percentile của danh sách rỗng")
    if not 0 < pct <= 100:
        raise ValueError("pct phải trong (0, 100]")
    ordered = sorted(values)
    rank = math.ceil(pct / 100 * len(ordered))
    return ordered[rank - 1]


def summarize(values: Iterable[float]) -> LatencyStats | None:
    data = [float(v) for v in values]
    if not data:
        return None
    return LatencyStats(
        count=len(data),
        mean=sum(data) / len(data),
        p50=percentile(data, 50),
        p90=percentile(data, 90),
        minimum=min(data),
        maximum=max(data),
    )


@dataclass(frozen=True)
class SessionLatency:
    path: Path
    session: str
    config: dict[str, Any]
    latencies: list[float]
    user_turns: int
    interrupted_replies: int

    @property
    def stats(self) -> LatencyStats | None:
        return summarize(self.latencies)


def load_session(path: Path) -> SessionLatency:
    rows = read_transcript(Path(path))
    config: dict[str, Any] = {}
    latencies: list[float] = []
    user_turns = interrupted = 0
    for row in rows:
        role = row.get("role")
        if role == CONFIG_ROLE:
            config = {k: v for k, v in row.items() if k not in {"ts", "session", "role"}}
        elif role == LATENCY_ROLE and isinstance(row.get("latency_secs"), int | float):
            latencies.append(float(row["latency_secs"]))
        elif role == "user":
            user_turns += 1
        elif role == "assistant" and row.get("interrupted"):
            interrupted += 1
    session = rows[0].get("session", Path(path).stem) if rows else Path(path).stem
    return SessionLatency(Path(path), str(session), config, latencies, user_turns, interrupted)


def format_stats(stats: LatencyStats | None) -> str:
    if stats is None:
        return "chưa có số đo latency"
    return (
        f"n={stats.count}  TB={stats.mean:.2f}s  p50={stats.p50:.2f}s  p90={stats.p90:.2f}s  "
        f"min={stats.minimum:.2f}s  max={stats.maximum:.2f}s"
    )


def describe_config(config: dict[str, Any]) -> str:
    if not config:
        return "(không ghi cấu hình)"
    keys = ("vad_stop_secs", "llm", "llm_max_tokens", "tts_voice", "tts_speed", "kb_top_k")
    return ", ".join(f"{k}={config[k]}" for k in keys if k in config)
