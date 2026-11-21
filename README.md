# ReversingLabs open source projects, analyzed with AppMap

Two independent projects, one per folder, each as it was when analyzed:

| Folder | Project | Upstream | Commit |
| --- | --- | --- | --- |
| `pkgscanner/` | rl-mcp-community, the Spectra Assure Community MCP server (package checks for AI assistants) | github.com/reversinglabs/rl-mcp-community | `f012807` |
| `python-sdk/` | reversinglabs-sdk-py3, the Python SDK (A1000 client) | github.com/reversinglabs/reversinglabs-sdk-py3 | `da12206` |

`main` holds the projects' code unchanged. The `appmap-analysis` branch adds, in each folder, the
AppMap recording config, the scenario tests written for the analysis, and
`appmap-analysis/REPORT.md` with the findings and their recorded evidence.
