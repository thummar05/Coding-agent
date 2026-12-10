# Coding Agent with Google ADK

A Google Agent Development Kit (ADK) coding agent with MCP-based tools for editing a project workspace, running a limited set of shell commands, and optionally publishing changes to GitHub.

## Features

- **Coding agent** powered by Google's Gemini model through Google ADK
- **Workspace file tools** for listing, reading, creating, and editing files
- **Safe shell execution** for `python`, `pytest`, `pip`, and `git`
- **Command confirmation** for shell operations outside an allowlisted set
- **Long-running web server tools** for starting, stopping, checking, and viewing logs for FastAPI apps
- **Optional GitHub integration** for reading repositories/issues and creating branches or pull requests

## Project structure

```text
coding_agent/
  agent.py                 # ADK agent and MCP tool configuration
  server/
    shell_servers.py       # Safe shell and background server MCP server
  workspace/               # Agent-editable project workspace
requirements.txt           # Google ADK and MCP dependencies
```

## Requirements

- Python 3.10 or newer
- Node.js and `npx` for the filesystem MCP package
- A Google API key for Gemini
- Optional: a GitHub personal access token for GitHub MCP tools

## Setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install fastapi uvicorn pytest httpx
```

Create `coding_agent/.env`:

```dotenv
GOOGLE_GENAI_USE_ENTERPRISE=0
GOOGLE_API_KEY=your_google_api_key

# Optional; this exact variable name is used by coding_agent/agent.py
GITHUB_PAT=your_github_personal_access_token

# Optional; defaults to coding_agent/workspace
WORKSPACE_DIR=/absolute/path/to/workspace
```

Do not commit `coding_agent/.env`. It is excluded by `coding_agent/.gitignore`.

## Run the coding agent

Start the ADK web interface from the repository root:

```bash
adk web
```

Open the local interface shown in the terminal, then select the `coding_agent` application.

The agent's default workspace is `coding_agent/workspace`. Commands and filesystem operations are scoped to that directory. It uses port `8001` for apps started through the MCP server tools.

## Safety model

The shell MCP server does not use a system shell. It parses commands with `shlex`, invokes executables directly, and only permits:

- `python`
- `pytest`
- `pip`
- `git`

It blocks selected operations such as `git push`, `git reset`, `pip uninstall`, pipes, redirects, and command chaining. Commands have a maximum timeout of 60 seconds and run with the workspace directory as their working directory.

GitHub write operations require confirmation. GitHub read operations are enabled only when `GITHUB_PAT` is set.

## Known configuration mismatch

The agent configuration currently points to `coding_agent/servers/shell_server.py`, while the implemented file is `coding_agent/server/shell_servers.py`.

Until those paths are aligned, the agent's shell tools will fail to start with a missing server file error. The shell server can be used directly for testing with:

```bash
python coding_agent/server/shell_servers.py --root /absolute/path/to/coding_agent/workspace
```