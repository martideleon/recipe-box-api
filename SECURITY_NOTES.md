# Security baseline – 2026-12-02

- Anonymous requester can `GET /recipes` and receive a `200 OK` with **all** recipes, including those where `is_public` is `false`.
  - Evidence: curl `GET /recipes` returns JSON containing `"Secret family hot sauce"` with `"is_public": false`.
  - Risk: Any client that can reach the API can see private recipe data.
- API correctness versus security:
  - The API returns the correct recipe data, but does not check who is asking.
  - The server trusts any requester by default, so a correct JSON response does **not** mean the API is secure.
- Obscurity is not protection:
  - The `/recipes` endpoint is callable directly; knowing the URL is enough to retrieve all data.
  - If the URL becomes known to others, they have the same access I do.