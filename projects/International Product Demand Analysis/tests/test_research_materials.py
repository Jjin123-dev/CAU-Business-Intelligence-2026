"""Research evidence must remain attached to its current analytical sources."""
from scripts import build_report
from src.common import checksum,json_write


def test_video_status_rejects_changed_rankings_and_screenshots(tmp_path,monkeypatch):
    monkeypatch.setattr(build_report,'ROOT',tmp_path)
    report=tmp_path/'report'
    rankings=tmp_path/'results/uci'
    report.mkdir()
    rankings.mkdir(parents=True)
    video=report/'demo_walkthrough.mp4'
    screenshot=report/'capture.png'
    original=rankings/'recommendations.parquet'
    revised=rankings/'revision_recommendations.parquet'
    for path in [video,screenshot,original,revised]:
        path.write_bytes(b'fixture evidence')
    source={'file':'report/capture.png','dataset_id':'uci','sha256':checksum(screenshot),
            'source_recommendations_sha256':checksum(original),
            'source_revised_recommendations_sha256':checksum(revised)}
    receipt={'dataset_id':'uci','sha256':checksum(video),'source_screenshots':[source]}
    json_write(report/'video_receipt.json',receipt)
    assert build_report.verified_video('uci')
    revised.write_bytes(b'changed rankings')
    assert not build_report.verified_video('uci')
    revised.write_bytes(b'fixture evidence')
    screenshot.write_bytes(b'changed screenshot')
    assert not build_report.verified_video('uci')
    screenshot.write_bytes(b'fixture evidence')
    source['file']='../outside.png'
    json_write(report/'video_receipt.json',receipt)
    assert not build_report.verified_video('uci')
