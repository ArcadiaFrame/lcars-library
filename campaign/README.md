# GM workspace

The editable part of the Library (spec [10](../docs/spec/10-gm-workspace-and-mcp.md)): campaign people, places, sessions, quests and notes made on the GM screen (`/gm`), through the API or with the MCP tools. Same record format as `data/records`, so you can also edit these files by hand.

- `records/<type>/<id>.yaml` (+ `<id>.md` for the long text)
- `media/<id>/` pictures attached to a record (e.g. ASTRA screenshots)
- `workspace.yaml` defaults for new entries

Commit and sync to Gitea as usual; git keeps every version.
