# GameFeelings connection

The installer copies skills only. Configure the intended Hermes profile separately. Check existing servers with `hermes mcp list`. For a new server use `hermes mcp add gamefeelings https://gamefeelings.web.app/mcp --auth oauth`. For an existing server use `hermes mcp login gamefeelings --flow browser`. Use the clips scope. Sign in on the service itself. Never save tokens or redirect URLs in the repository.

On a remote runner pin oauth.redirect_port in the server entry and forward that loopback port through SSH from the browser machine. For example, with port 18473 run `ssh -L 127.0.0.1:18473:127.0.0.1:18473 user@runner 'hermes mcp login gamefeelings --flow browser'`. Open the printed authorization link on the forwarding computer. Close the tunnel after login.

Inspect available tools with `hermes mcp test gamefeelings`. Restrict tool selection to discovery and read operations with `hermes mcp configure gamefeelings` before enabling for routine use. For a staged disabled connection run `hermes mcp enable gamefeelings` when ready. Restart the agent session and verify one generic search and one clip retrieval. Record which operations succeeded. An OAuth challenge, successful login or list of tool names alone cannot establish media access. Disable with `hermes mcp disable gamefeelings`.
