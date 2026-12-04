from app.models import Entry
from tests.conftest import csrf_token, login


async def test_analysis_updates_entry(client, session_factory, seeded_users):
    await login(client, "alice@example.com", "alice-pass")
    token = await csrf_token(client, "/entries/new")
    created = await client.post(
        "/entries",
        data={
            "work": "Finished the authentication work",
            "struggle": "Was stuck on the ownership query",
            "intention": "Add a regression test",
            "csrf": token,
        },
        follow_redirects=False,
    )
    assert created.status_code == 303
    entry_id = int(created.headers["location"].rsplit("/", 1)[1])

    token = await csrf_token(client, f"/entries/{entry_id}")
    analyzed = await client.post(
        f"/entries/{entry_id}/analyze",
        data={"csrf": token},
        follow_redirects=False,
    )
    assert analyzed.status_code == 303

    page = await client.get(f"/entries/{entry_id}")
    assert "local-heuristic" in page.text
    assert "Sentiment" in page.text

    async with session_factory() as session:
        entry = await session.get(Entry, entry_id)
        assert entry is not None
        assert entry.analysis_json["source"] == "local-heuristic"
        assert entry.analysis_json["summary"]
