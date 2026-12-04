from tests.conftest import csrf_token, login, logout


async def test_bob_cannot_read_or_delete_alices_entry(client, seeded_users):
    await login(client, "alice@example.com", "alice-pass")
    token = await csrf_token(client, "/entries/new")
    created = await client.post(
        "/entries",
        data={
            "work": "Alice private work",
            "struggle": "Alice private struggle",
            "intention": "Alice private intention",
            "csrf": token,
        },
        follow_redirects=False,
    )
    assert created.status_code == 303
    entry_id = int(created.headers["location"].rsplit("/", 1)[1])

    await logout(client)
    await login(client, "bob@example.com", "bob-pass")

    listing = await client.get("/")
    assert "Alice private work" not in listing.text

    detail = await client.get(f"/entries/{entry_id}")
    assert detail.status_code == 404

    token = await csrf_token(client, "/")
    deleted = await client.post(
        f"/entries/{entry_id}/delete",
        data={"csrf": token},
        follow_redirects=False,
    )
    assert deleted.status_code == 404
