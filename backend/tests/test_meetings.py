import os

os.environ["ASR_ENGINE"] = "mock"
os.environ["DATABASE_URL"] = "sqlite:///./data/test_meeting.db"

from fastapi.testclient import TestClient

from app.main import app


def test_health_and_meeting_flow():
    with TestClient(app) as client:
        health = client.get("/api/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"
        assert health.json()["asr_engine"] == "mock"

        created = client.post("/api/meetings", json={"title": "开题讨论"})
        assert created.status_code == 200
        meeting_id = created.json()["id"]

        started = client.post(f"/api/meetings/{meeting_id}/start")
        assert started.json()["status"] == "recording"

        listed = client.get("/api/meetings")
        assert any(item["id"] == meeting_id for item in listed.json())

        stopped = client.post(f"/api/meetings/{meeting_id}/stop")
        assert stopped.json()["status"] == "stopped"

        renamed = client.patch(f"/api/meetings/{meeting_id}", json={"title": "开题讨论修订", "pinned": True})
        assert renamed.status_code == 200
        assert renamed.json()["title"] == "开题讨论修订"
        assert renamed.json()["pinned"] is True


def test_hotword_and_mock_realtime():
    with TestClient(app) as client:
        created_hotword = client.post("/api/hotwords", json={"word": "FunASR", "weight": 20})
        assert created_hotword.status_code in {200, 409}

        created = client.post("/api/meetings", json={"title": "实时联调"})
        meeting_id = created.json()["id"]

        with client.websocket_connect(f"/ws/meetings/{meeting_id}") as websocket:
            ready = websocket.receive_json()
            assert ready["type"] == "ready"
            assert ready["asr_engine"] == "mock"

            partial = websocket.receive_json()
            assert partial["type"] == "partial"

            websocket.send_bytes(b"\x00" * 3200)
            websocket.send_json({"type": "stop"})

            saw_final = False
            for _ in range(8):
                message = websocket.receive_json()
                if message["type"] == "final":
                    saw_final = True
                if message["type"] == "ended":
                    break
            assert saw_final

        transcripts = client.get(f"/api/meetings/{meeting_id}/transcripts")
        assert transcripts.status_code == 200
        assert len(transcripts.json()) >= 1
        segment_id = transcripts.json()[0]["id"]
        edited = client.patch(
            f"/api/meetings/{meeting_id}/transcripts/{segment_id}",
            json={"text": "改过的句子", "speaker_name": "主持人"},
        )
        assert edited.status_code == 200
        assert edited.json()["text"] == "改过的句子"
        assert edited.json()["speaker_name"] == "主持人"
        audio = client.get(f"/api/meetings/{meeting_id}/audio")
        assert audio.status_code == 200
