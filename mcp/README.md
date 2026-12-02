# LCARS Library MCP server

Lets Claude Desktop, Claude Code or any MCP client use the Library while you write or prep: search it, read records, get a library-first research dossier, and save notes into the GM workspace. It talks to a running Library (desktop app, `npm start` or Docker) over the HTTP API, so it sees only what that API allows.

```sh
cd mcp
npm install
LCARS_URL=http://127.0.0.1:3210 npm test     # optional smoke test against a running Library
```

| Setting | Meaning |
|---|---|
| `LCARS_URL` | The Library's address. Desktop app: the address in its title bar or settings; Docker: `http://<server>:3000` |
| `LCARS_VIEW` | `gm` (default) or `players`: players keeps an assistant spoiler-safe for player-facing text |
| `LCARS_TOKEN` | The `LCARS_EDIT_TOKEN` of a Docker server, for writing. Not needed for the desktop app's own server |

## Claude Desktop

Settings › Developer › Edit config, then add (Windows paths shown):

```json
{
  "mcpServers": {
    "lcars-library": {
      "command": "node",
      "args": ["C:\\Users\\<you>\\Documents\\LCARS\\mcp\\server.mjs"],
      "env": { "LCARS_URL": "http://127.0.0.1:3210", "LCARS_VIEW": "gm" }
    }
  }
}
```

## Claude Code

```sh
claude mcp add lcars-library --env LCARS_URL=http://127.0.0.1:3210 -- node /path/to/lcars-library/mcp/server.mjs
```

## Tools

`library_research` (start here), `library_search`, `library_find`, `library_resolve`, `library_get`, `library_tree`, `workspace_list`, `workspace_note`, `workspace_create`, `workspace_update`. Writes go only to the GM workspace, are validated like a GM screen save, and can only carry the statuses Theory, Proposed, Open or Carrington. Details in `docs/spec/10-gm-workspace-and-mcp.md`.
