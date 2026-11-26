BRAIN DESK AI — LOCAL WINDOWS STARTER

1) Extract this folder into your preferred OneDrive-synced folder, for example:
   C:\Users\YOUR_USER\OneDrive\blocknotes\braindesk_ai

2) Open PowerShell in this folder and run:
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\start.ps1

3) Make sure Ollama is installed and running. In another PowerShell window:
   ollama list
   ollama pull llama3.2

4) Open http://127.0.0.1:5000

FEATURES
- Create, edit, search and color-code notes
- Attach images, videos and common files
- Month calendar and events
- Local Ollama chat
- SQLite database and uploads stored in this project’s data folder

ONEDRIVE
For OneDrive syncing, keep the whole project folder inside your OneDrive-synced directory.
Wait for OneDrive to finish syncing before shutting down. Avoid editing the database simultaneously
from multiple computers. OneDrive sync is file sync, not a multi-user database service.

MCP / NEXT STEPS
This starter does not expose MCP servers yet. MCP should be added as a separate, permissioned
integration layer after choosing which services/tools you want to connect. Do not expose the local
Flask server or Ollama port to the public internet.

SECURITY
This is a local starter, not an internet-hardened multi-user service. Keep it bound to localhost.
Back up the data folder regularly. Large uploads are limited to 500 MB each.
