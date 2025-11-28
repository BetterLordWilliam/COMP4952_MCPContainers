# Get last unread Gmail message (local script)

This small helper shows how to retrieve your last unread Gmail message using IMAP and an app password.

Files added:
- `scripts/get_last_unread_gmail.py` — Python script to fetch and print the most recent unread Gmail message.

Security notes:
- Use an App Password (if your Google account has 2FA) instead of your main password.
- Do not check credentials into source control.

How to run (PowerShell on Windows):

```powershell
$Env:GMAIL_USER = 'your.email@gmail.com'
$Env:GMAIL_PASSWORD = 'your_app_password_here'
python .\scripts\get_last_unread_gmail.py
```

If you prefer OAuth instead of app passwords, you'll need a more involved flow and a different script.

About MCP server in `.vscode/mcp.json`:
- The file contains an MCP server entry called `mcp_docker_lab` that runs: `docker mcp gateway run`.
- That MCP server is not used by this script — the script is meant to run locally and requires network access and credentials.

If you want, I can:
- Add an OAuth-based flow using Google APIs (requires creating OAuth client credentials).
- Wrap the script in an MCP-compatible server command if you want to expose it through your MCP gateway.
