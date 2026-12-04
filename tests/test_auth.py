from tests.conftest import csrf_token, login


async def test_login_and_entries_page(client, seeded_users):
    await login(client, "alice@example.com", "alice-pass")
    page = await client.get("/")
    assert page.status_code == 200
    assert "Your entries" in page.text


async def test_login_rejects_wrong_password(client, seeded_users):
    token = await csrf_token(client, "/login")
    response = await client.post(
        "/login",
        data={"email": "alice@example.com", "password": "wrong", "csrf": token},
        follow_redirects=False,
    )
    assert response.status_code == 401
    assert "Invalid email or password" in response.text


async def test_login_rejects_bad_csrf(client, seeded_users):
    response = await client.post(
        "/login",
        data={"email": "alice@example.com", "password": "alice-pass", "csrf": "bad"},
        follow_redirects=False,
    )
    assert response.status_code == 400
