from pipeline.config import load_sources


def test_config_loads_and_has_threadguy():
    sources = load_sources()
    assert sources, "config/streamers.yaml has no sources"
    assert any(s.name == "threadguy" and s.platform == "twitch" for s in sources)


def test_every_source_has_a_web_address():
    for s in load_sources():
        assert s.url.startswith("https://"), f"{s.name}/{s.platform}: {s.url}"
