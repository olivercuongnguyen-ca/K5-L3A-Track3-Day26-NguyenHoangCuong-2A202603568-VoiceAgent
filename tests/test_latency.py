"""Bài nâng cao C: đo latency tự động, ghi vào transcript, lệnh ``voice-agent latency``."""

from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace

import pytest

from voice_agent.cli import main
from voice_agent.config import load_config
from voice_agent.latency import (
    LatencyRecorder,
    attach_latency_observer,
    config_snapshot,
    load_session,
    percentile,
    summarize,
)
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_percentile_nearest_rank():
    values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    assert percentile(values, 50) == 5.0
    assert percentile(values, 90) == 9.0
    assert percentile(values, 100) == 10.0
    assert percentile([2.5], 90) == 2.5
    with pytest.raises(ValueError):
        percentile([], 90)


def test_summarize_stats():
    stats = summarize([1.2, 0.8, 1.0, 2.0])
    assert stats is not None
    assert stats.count == 4
    assert stats.mean == pytest.approx(1.25)
    assert (stats.minimum, stats.maximum) == (0.8, 2.0)
    assert stats.p90 == 2.0
    assert summarize([]) is None


def test_config_snapshot_has_no_secret(base_env):
    snapshot = config_snapshot(load_config(base_env))
    assert snapshot["vad_stop_secs"] == 0.2
    assert "sk-test" not in json.dumps(snapshot)


def test_recorder_pairs_measurement_with_breakdown(tmp_path):
    log = TranscriptLogger("s1", log_dir=tmp_path)
    recorder = LatencyRecorder(log)
    part = SimpleNamespace(label="LLM inference", owner="OpenAILLMService#0", duration_secs=0.4321)
    recorder.on_breakdown(SimpleNamespace(contributions=[part]))  # lượt chào: bỏ qua
    recorder.on_measured(1.23456)
    recorder.on_breakdown(SimpleNamespace(contributions=[part]))
    recorder.on_measured(0.9)  # không có breakdown -> flush ghi số đo trần
    recorder.flush()
    rows = [r for r in read_transcript(log.path) if r["role"] == "latency"]
    assert [r["latency_secs"] for r in rows] == [1.235, 0.9]
    expected = {"label": "LLM inference", "owner": "OpenAILLMService#0", "secs": 0.432}
    assert rows[0]["parts"] == [expected]
    assert rows[1]["parts"] == []


async def test_pipecat_observer_writes_latency(base_env, tmp_path):
    """Chạy observer thật của Pipecat với frame giả lập một lượt hỏi đáp."""
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        VADUserStartedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection, FrameProcessor

    log = TranscriptLogger("s2", log_dir=tmp_path)
    observer, recorder = attach_latency_observer(load_config(base_env), log)
    src, dst = FrameProcessor(), FrameProcessor()

    async def push(frame):
        await observer.on_push_frame(
            FramePushed(src, dst, frame, FrameDirection.DOWNSTREAM, timestamp=0)
        )

    await push(VADUserStartedSpeakingFrame())
    await push(VADUserStoppedSpeakingFrame(stop_secs=0.2))
    await push(BotStartedSpeakingFrame())
    for _ in range(5):  # handler sự kiện chạy trong task riêng
        await asyncio.sleep(0)
    recorder.flush()

    rows = read_transcript(log.path)
    assert rows[0]["role"] == "config" and rows[0]["vad_stop_secs"] == 0.2
    latency = [r for r in rows if r["role"] == "latency"]
    assert len(latency) == 1
    # Latency tính từ lúc người dùng thật sự ngừng nói, nên ít nhất bằng stop_secs.
    assert 0.2 <= latency[0]["latency_secs"] < 2.0


def _write_session(path, session, latencies, interrupted=0):
    rows = [{"ts": 0, "session": session, "role": "config", "vad_stop_secs": 0.6, "llm": "x"}]
    for value in latencies:
        rows.append({"ts": 1, "session": session, "role": "user", "text": "hỏi"})
        rows.append({"ts": 2, "session": session, "role": "latency", "latency_secs": value})
    rows += [
        {"ts": 3, "session": session, "role": "assistant", "text": "a", "interrupted": True}
    ] * interrupted
    path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")


def test_load_session(tmp_path):
    path = tmp_path / "transcript-abc.jsonl"
    _write_session(path, "abc", [1.0, 2.0, 3.0], interrupted=2)
    session = load_session(path)
    assert session.session == "abc"
    assert session.config["vad_stop_secs"] == 0.6
    assert session.latencies == [1.0, 2.0, 3.0]
    assert (session.user_turns, session.interrupted_replies) == (3, 2)


def test_latency_command(tmp_path, capsys):
    a, b = tmp_path / "transcript-a.jsonl", tmp_path / "transcript-b.jsonl"
    _write_session(a, "a", [1.0, 2.0])
    _write_session(b, "b", [3.0])
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "transcript-a.jsonl" in out and "vad_stop_secs=0.6" in out
    assert "Tổng 2 phiên: n=3  TB=2.00s" in out


def test_latency_command_without_logs(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "none-*.jsonl")]) == 1
