# TechPulse — Live Visual Audit Report

**Status:** Blocked — Browser automation could not connect to Google Chrome.

---

## 1. Browser Automation Limitation

Attempted to launch the browser inspection agent against `http://localhost:8501`, but Chrome DevTools failed to connect:

```text
Could not connect to Chrome. Check if Chrome is running and remote debugging is enabled by going to chrome://inspect/#remote-debugging.
Cause: Could not find DevToolsActivePort for chrome at C:\Users\soham\AppData\Local\Google\Chrome\User Data\DevToolsActivePort
Cause: ENOENT: no such file or directory, open 'C:\Users\soham\AppData\Local\Google\Chrome\User Data\DevToolsActivePort'
```

Because live browser automation was unavailable:
- No live browser inspection was performed.
- No screenshots were captured in `docs/dashboard-audit/`.
- No code-only observations are presented as live visual observations here. For the code-level UI/UX and feature audit, see [docs/dashboard_ui_ux_audit.md](../dashboard_ui_ux_audit.md).

---

## 2. How to Enable Live Browser Inspection

1. Open Google Chrome and navigate to `chrome://inspect/#remote-debugging` (or launch Chrome with `--remote-debugging-port` enabled).
2. Enable remote debugging so Chrome writes `C:\Users\soham\AppData\Local\Google\Chrome\User Data\DevToolsActivePort`.
3. Ensure both TechPulse services are running (`http://127.0.0.1:8000` for FastAPI and `http://localhost:8501` for Streamlit).
4. Re-run the live visual audit request.
