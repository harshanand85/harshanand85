# Run Nifty50 AI Advisory from an Android phone

## Open the cloud development environment
1. Sign in to GitHub in Chrome on your Android phone.
2. Open the repository: https://github.com/harshanand85/harshanand85
3. Tap the green **Code** button, choose **Codespaces**, then **Create codespace on main**. If Codespaces is not available, your GitHub account may need to enable billing or have available included quota.
4. Wait for the browser editor to load. Open Terminal → New Terminal.
5. Run `python -m app.main` to verify the demo. Dependencies are installed automatically when the Codespace is created.

## Connect Zerodha securely
1. In the Codespaces editor, open the terminal and run `python -m app.data.kite_login`.
2. Open the Zerodha login URL printed in the terminal in a new browser tab, sign in directly with Zerodha, and approve the login.
3. Copy only the `request_token` from the redirect URL and paste it into the Codespaces terminal prompt. Do not paste your password, API secret, or access token into chat.
4. The script saves the resulting daily access token in the Codespace's local `.env` file. `.env` is ignored by Git and must never be committed.
5. Run `python -m app.data.kite_connection_test` to verify read-only access.

## Important
- Codespaces is a cloud computer, not a native Android app.
- Keep the Codespace private to your GitHub account and stop it when finished to avoid using compute quota.
- A Kite access token expires and needs refreshing through the official login flow.
- This project is for Nifty 50 research and paper trading. It does not place live orders.
