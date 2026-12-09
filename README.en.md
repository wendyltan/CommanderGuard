<div align="center">

<img src="Assets/AppIcon.png" width="112" alt="CommanderGuard icon" />

# CommanderGuard

**A macOS menu bar app that observes Desktop Commander message channels, local tool execution, and ChatGPT connection events per layer, and attempts cautious recovery when safety checks permit.**

<p>
  <img src="Assets/badge-macos.svg" alt="macOS: Native AppKit" height="22" />
  <img src="Assets/badge-swift.svg" alt="Swift: Zero External Deps" height="22" />
  <img src="Assets/badge-probes.svg" alt="Active Probes: Default OFF" height="22" />
  <img src="Assets/badge-privacy.svg" alt="Privacy: Local-first & Redacted" height="22" />
</p>

<p><a href="README.md">中文</a> · <strong>English</strong></p>

<p>
  <a href="#interface-preview">Preview</a> ·
  <a href="#what-it-does">What it does</a> ·
  <a href="#quick-start">Quick start</a> ·
  <a href="#everyday-use">Everyday use</a> ·
  <a href="#troubleshooting">Troubleshooting</a> ·
  <a href="#when-automatic-recovery-runs">Automatic recovery</a> ·
  <a href="#data-and-privacy">Data and privacy</a>
</p>

</div>

---

Your device shows as online, but remote tools fail to run. CommanderGuard observes the **message channel**, **local tool execution**, and **ChatGPT connection events** separately, presenting evidence per layer, and optionally displays your Desktop Commander cloud tool calls usage in the overview.

This project is for macOS users who already use [Remote Desktop Commander](https://github.com/desktop-commander/remote-desktop-commander). The app UI is currently in Chinese. Automatic recovery depends on a specific local service and log layout; check the compatibility requirements below before installing.

> [!IMPORTANT]
> Active cloud probes are OFF by default to avoid continuously sending potentially metered tool requests while idle. **A successful check establishes the state of that layer only**: device registration, a successful `ping`, a returned local tool call, and a complete ChatGPT answer each need their own evidence. Guard does not resend chat messages or retry business tasks.

## Interface preview

<table>
  <tr>
    <td width="50%" valign="top">
      <img src="Assets/preview-overview-light.png" alt="CommanderGuard light appearance overview panel using fixed redacted sample data" />
    </td>
    <td width="50%" valign="top">
      <img src="Assets/preview-overview-dark.png" alt="CommanderGuard dark appearance overview panel using fixed redacted sample data" />
    </td>
  </tr>
  <tr>
    <td align="center"><sub>Light appearance · Overview</sub></td>
    <td align="center"><sub>Dark appearance · Overview</sub></td>
  </tr>
</table>

<sub>Captured via <code>--preview-ui</code> / <code>--preview-dark</code> with fixed redacted sample data. No real device, account, or usage data is included, and monitoring/recovery is not started.</sub>

## What it does

```mermaid
flowchart LR
    DEV["Device registration<br/>device.json"] -->|"does not prove channel"| CH["Message channel layer<br/>Structured history / optional active check"]
    CH -->|"does not prove execution"| TOOL["Local tool execution layer<br/>Local logs / tool-history"]
    TOOL -->|"does not prove full reply"| CHAT["ChatGPT observation layer<br/>Desktop App stream & resume logs"]
    CH -.->|"3 explicit disconnects + idle + cooldown"| REC["Automatic recovery / one-time consent restart"]
```

| Feature | What you can see or do |
|---|---|
| **Live status** | Menu bar icon and text show channel status; the panel tracks the message channel, tool execution, and ChatGPT answer state separately |
| **Optional active probes** | OFF by default; choose a check every 5, 10, 15, or 30 minutes, or 1, 2, 3, or 6 hours. If `ping` is unsupported, Guard uses event-driven, read-only `list_sessions` under the same shared interval |
| **Automatic recovery** | After repeated explicit disconnects, checks tasks, logs, processes, and cooldown before deciding whether to restart the managed Commander service |
| **One-time start or restart** | Validates the fixed LaunchAgent when stopped, or shows the impact of a restart when running, then asks for confirmation |
| **Activity records** | Up to 100 recent local calls, with search, filters, redacted details, and anonymous session attribution when reliable upstream metadata exists |
| **Cloud usage** | Uses the official usage page in Chrome to display used, included, and remaining calls, progress, and the last successful sync time |
| **ChatGPT observation** | Reads local logs for some stream, resume, and update-connection events, separating current status from past incidents |
| **Keep awake** | Can prevent idle system sleep while the Commander service is running |

Guard tails known active ChatGPT logs every second and looks for new log files every 10 seconds. It looks for files on the first poll and on every poll while none are known.

## Quick start

### 1. Check the requirements

You need macOS, a working Swift compiler (such as Xcode Command Line Tools), and an installed, signed-in, paired Remote Desktop Commander. The build uses only system AppKit and IOKit frameworks without external Swift package dependencies.

The current version expects the following layout (there are no settings for custom paths or service labels yet):

| Item | Expected location |
|---|---|
| Device credentials | `~/.desktop-commander-device/device.json` |
| Managed LaunchAgent | The managed service expected by the bundled installer |
| Commander logs | `~/Library/Logs/RemoteDesktopCommander/stdout.log`, `stderr.log` |
| Commander program | `~/.local/share/remote-desktop-commander/node_modules/@wonderwhy-er/desktop-commander/dist/index.js` |
| ChatGPT App logs | `~/Library/Logs/com.openai.codex` |

With a different launch method, Guard may be unable to identify the service or establish that it is idle, making automatic recovery unavailable. It does not reconfigure Commander to match this layout.

### 2. Build and run from source

Download or clone this repository, then run these commands in the project directory:

```bash
./build.sh
./build/CommanderGuard.app/Contents/MacOS/CommanderGuard --self-test
```

Open `build/CommanderGuard.app` in Finder after the build completes. Click its menu bar icon for the compact overview, then open the full panel; right-click the icon for the utility menu. The source build is ad hoc signed locally; Developer ID notarization is not configured.

- **“云端主动探测（可能消耗额度）” (active cloud probes, may use quota)**: defaults to OFF, including upgrades.
- **“自动恢复本机 Commander” (automatic recovery)**: permission defaults to ON for a new configuration, but recovery is paused while active probes are OFF; the panel explains why.
- **“防止闲置睡眠（Guard）” (prevent idle sleep)**: independent toggle that does not require probes.

### 3. Decide whether to enable active probes

By default, Guard observes local logs, real calls, and device registration without sending MCP tool probes. To test device responsiveness, open Settings, enable active probes, and click “手动 ping（1次）” (one manual ping). In fallback mode the button reads “手动 只读 list_sessions（1次）” (one manual read-only session list). Each click submits at most one check under the same switch and shared interval.

If the cloud returns `Error: Tool ping not found` or `MCP error -32602: Tool ping not found`, Guard switches to read-only `list_sessions` for the rest of the run. Automatic fallback is event-driven and follows the active-probe switch and shared interval.

Choose **5, 10, 15, or 30 minutes, or 1, 2, 3, or 6 hours** under “探测频率” (probe interval; default is 1 hour — use 15 minutes for regular active checks, 1 hour for light ongoing observation, and 5 minutes for temporary diagnosis). Automatic, manual, command-line, and post-recovery probes all share the selected minimum interval since the last submitted request.

<details>
<summary>Estimated probe cadence, shared interval, and pause boundaries</summary>

- Failed and timed-out requests also start that wait and do not trigger rapid retries. Relaunches, toggles, and interval changes retain the last request time; changing the interval does not itself submit a request.
- This replaces the fixed six-attempt daily cap. Continuous probing at one fixed interval permits about 288, 144, 96, 48, 24, 12, 8, or 4 requests per day; the panel shows this estimate and the next allowed time. Event-driven fallback skips periods with recent health evidence.
- Both device `ping` and read-only `list_sessions` may consume quota. Earlier comparisons observed no usage increase during those specific windows. Usage-account reads are separate from MCP tool probes and do not consume this interval.
- OFF blocks new `tools/call` requests and pauses automatic recovery; submitted requests cannot be recalled. A corrupt ledger, backwards clock, or failed safe write also blocks probes. Logs, device-registration reads, ChatGPT observation, usage sync, and idle-sleep prevention continue. An unconfirmed state is not evidence of health or idleness.

</details>

### Optional: use the existing installer

> [!WARNING]
> **`install.sh` is currently tied to a maintainer-specific deployment layout and is not a general-purpose installer. For other environments, use the source build above; do not run this script unchanged.**

<details>
<summary>Details for environments matching the maintainer layout</summary>

Once your setup matches that layout, run:

```bash
./install.sh
```

The script builds the app, installs it to `~/Applications/CommanderGuard.app`, creates a desktop shortcut and login LaunchAgent, and restarts CommanderGuard. Before replacing the installed app, it sends TERM to CommanderGuard processes at that exact install path and waits up to 10 seconds; if one is still running, installation stops without overwriting the app. Preferences and the dedicated Chrome sign-in profile are preserved. Installation does not restart or modify Remote Desktop Commander. Once Guard starts, its recovery toggle and safety checks determine whether automatic recovery can run. The login LaunchAgent attempts to relaunch Guard after an unsuccessful exit; a normal quit does not trigger relaunch. The installer preserves an existing macOS disabled LaunchAgent override and opens Guard for the current session without silently re-enabling login startup.

The installer validates the new login LaunchAgent configuration before replacing the file atomically. If validation fails, the existing configuration is preserved.

</details>

## Everyday use

The compact menu bar overview shows the three status layers, local activity, and account summary, with entries for the full panel and “恢复与重启…” (Recovery and restart). The resizable full panel uses sidebar navigation supporting system light and dark appearance; important times include both the clock time and the age of the evidence.

| Page | What to look for |
|---|---|
| **概览 (Overview)** | The conclusion and next step; separate channel, tool, and ChatGPT evidence with times; local activity, recovery deferral reason, and a usage summary (expand “查看证据与限制” for full diagnosis) |
| **操作记录 (Activity)** | Time, action, and result; duration and anonymous session attribution appear in the selected detail, retaining stable session colors. `ping` is hidden by default; older records with unknown times expand separately; includes search, filters, and independent detail scrolling |
| **故障与恢复 (Incidents and recovery)** | Diagnosis and guidance first, then incident and recovery evidence; local recovery follows the explanation and retains impact checks and per-attempt confirmation |
| **设置 (Settings)** | Grouped switches show probe permission, automatic recovery permission and effective state, and keep-awake status. “更多选项” (More options) contains the probe interval and the one-time manual check. “账户与同步” (Account & Sync) contains connect/sign-in, refresh/finish sign-in, pause, and auto-sync interval controls, plus usage and the last successful sync time |

Routine status refreshes preserve the current page and selected record. Text reflows as you narrow the window, and you can scroll to content at the bottom of the page.

<details>
<summary>Channel evidence rules, unsupported-ping fallback, and toggle semantics</summary>

- **Recent tool receipts**: Guard observes both explicit execution successes from the legacy local activity log and recent remote-tool receipts in Desktop Commander's structured history. A verified receipt within 120 seconds can show “通道正常” (channel normal), with its source and time. A tool receipt does not establish that a background process or the original ChatGPT task completed.
- **Precedence and unconfirmed state**: An inconclusive connection check does not override that recent success, but a newer explicit disconnect, a stopped service, and active incidents still take precedence. Without valid success evidence, “通道待确认” (channel awaiting confirmation) does not mean the device is disconnected. Successful active checks retain their own short validity window; stale checks remain historical evidence only. Waiting for the next check is not a new failure.
- **Unsupported `ping` fallback**: When the cloud explicitly returns `Tool ping not found`, Guard switches to event-driven, read-only `list_sessions` for the current run. An active channel incident or abnormal, offline, or stale device registration can trigger a check within the active-probe switch and selected interval. Guard skips automatic fallback after a real business tool succeeds within the last 120 seconds, or when registration is online with no active incident. Relaunching Guard allows it to check `ping` support again. The fallback reads at most 32 KiB and discards the session payload, keeping only a fixed result category and device attribution.
- **Permission vs. effective state**: A toggle records your permission; its adjacent status explains whether Guard can act now. Automatic recovery can be enabled yet paused because incomplete logs prevent Guard from proving the host is idle. No observed operation is different from confirmed idle. ChatGPT connection recovery is shown separately from the completeness of the original answer.

</details>

### Connect cloud usage

This shows Desktop Commander cloud tool calls usage, separate from your ChatGPT subscription limits. It is optional and requires Google Chrome. The progress bar shows the used share of the included total (100% means the period's included calls are used, not a fixed count of 100); UI previews use sample data.

1. In Settings under “账户与同步” (Account & Sync), click **“连接”** (connect) or **“登录”** (sign in), then sign in on the official site in Guard's dedicated browser window (Google sign-in is supported).
2. While Guard's login window is open, the button says **“完成登录”** (finish sign-in); click it after signing in so Guard closes the login process it started and reads usage (or close the dedicated window and click **“刷新”**). Everyday Chrome is unaffected, and Guard will not force-close an unowned browser holding the dedicated profile.
3. Under **“自动同步”** (automatic sync), choose “手动” (manual) or 1, 2, 5, 10, 30, or 60 minutes (default 5 minutes; survives relaunches; changing it does not immediately send a request). Click **“暂停”** (pause) to stop future syncs and cancel an active read without signing out.

<details>
<summary>Headless Chrome lifecycle, orphan lock cleanup, and data boundaries</summary>

- **Session reuse and release**: Automatic syncing reuses one Guard-owned headless Chrome session and parks it on `about:blank` between reads (the process stays running and uses some memory). Switching to manual mode closes an idle session (or waits for an active read to finish); in manual mode, each refresh closes Chrome after the read. Pausing, signing in, quitting Guard, or a failed read also releases the session. macOS may add a Chrome recent-app entry on first launch; Guard does not clear existing entries or change global Dock settings. Only clicking Sign in opens the dedicated login window; automatic sync failures do not open one.
- **Orphan lock cleanup**: For the dedicated Chrome profile, Guard may reclaim a demonstrably orphaned local `SingletonLock` only after two minutes, when its recorded PID no longer exists and Guard holds its own profile mutex, with repeated file identity checks. Live, recent, foreign-host, malformed, or unverified locks are retained and reported; other Chrome instances and login data are never removed. When Guard's own sign-in process exits, Guard clears its verified `SingletonLock` and releases the profile lock before resuming sync.
- **Profile isolation and staleness**: The dedicated browser has its own sign-in profile and does not copy cookies or account data from everyday Chrome; the first connection needs a separate sign-in, and subsequent upgrades retain that profile. Guard receives only validated usage numbers, plan, and month. Unlimited Pro plans have no finite progress bar; temporary failures retain the last successful values and actual sync time; the stale threshold follows the selected interval with a minimum of 15 minutes; expired authentication prompts to sign in again.

> [!NOTE]
> The usage endpoint is the read-only interface currently used by the official website, rather than a guaranteed public API. Website changes may break syncing. See the [official Chrome Headless guide](https://developer.chrome.com/docs/automation-and-testing/headless) for its window-free mode.

</details>

## Troubleshooting

### The console says online, but tools fail

- An online console entry generally reflects registration or a heartbeat; inspect local errors and recent real calls first. If needed, enable active probes and use the one-time manual check within the selected interval. The device answers `ping` directly. Read-only `list_sessions` uses the local tool path.
- Tool execution uses either explicit local execution successes or verified remote-tool receipts from structured history; evidence older than 120 seconds is marked stale. Automatic `list_sessions` is reserved for event-driven channel confirmation. For a deliberate tool-execution check, use `--probe-tool` below (obeys the same switch and interval, may consume quota, discards the response body, and does not itself trigger a restart).
- Ordinary channel drops, including WebSocket `1006`, have a 15-second grace window. If Guard observes a reconnect during that window with fewer than three drops, it records the self-heal. The third drop or 15 seconds without a reconnect raises a channel incident. Once an incident is active, a reconnect brings forward the read-only recheck, and recovery still requires verification. Cloud connection-pool capacity errors appear immediately.

### Guard cannot safely confirm that the device is idle

- After a missing startup marker, truncation, or rotation, Guard can establish idle using the four checks below. Automatic recovery waits if the log is unreadable, catching up, or has an unfinished line.
- After verifying that the managed service PID changed and the old process exited, Guard rebuilds the call timeline from the new service's startup record and checks idleness only after reading the new service's call records. The warning alone establishes neither a disconnect nor task completion.

### Cloud Realtime connection pool error

- “云端实时服务连接池异常” means Guard observed `IncreaseConnectionPool` in the logs. This suppresses local automatic restarts for five minutes after the latest capacity event (new capacity events renew the window; ordinary disconnect checks do not). After five quiet minutes, history remains visible and later failures are treated as channel disruptions. Rechecks obey the selected probe interval; incident backoff cannot bypass it, and turning active probes OFF pauses rechecks. The automatic `list_sessions` fallback also pauses while capacity suppression is active.
- Assess current state using the latest check result and timestamp. Guard records the incident and rechecks, but cannot expand or repair the cloud connection pool. See [Realtime Error Codes](https://supabase.com/docs/guides/realtime/error_codes) and [Realtime Settings](https://supabase.com/docs/guides/realtime/settings).

### ChatGPT shows “Connection interrupted” or “Message delivery timed out”

- Guard can observe some answer-resume, refresh-failure, and update-connection events in local logs, but those logs do not provide a dedicated final event for every timeout shown on screen. Guard may miss the warning you saw and cannot reliably establish that the original answer fully recovered.
- An update connection reopening establishes only that connection's recovery; a resume-completed event applies to its corresponding recovery path. Guard cannot control or resume the original ChatGPT answer stream, resend messages, restart ChatGPT, or switch networks. See [CHAT-LIVENESS-REVIEW.md](CHAT-LIVENESS-REVIEW.md) (in Chinese).

## Authorize one start or restart

Choose **“恢复与重启…”** (Recovery and restart) in the compact overview or **“故障与恢复”** (Incidents and recovery) in the sidebar. While the service is running, **“人工授权重启本机服务…”** (Authorize one local-service restart) shows affected background processes, local calls, and cloud-check results before asking for confirmation. A completed tool call does not establish that the background service it launched has stopped.

When the managed service is stopped, choose **“人工授权启动本机服务…”** (Authorize one local-service start). Guard checks that the plist is a regular file owned by the current user and unwritable by the group or others, then checks the fixed command and the macOS disabled setting. Guard blocks the start if the agent is disabled, its state is unknown, or the five-minute cooldown is active. The confirmation shows the command. A loaded agent uses `kickstart`, and an unloaded agent uses `bootstrap` with the plist’s existing launch-on-load conditions. Guard rechecks before execution and then waits up to 10 seconds to confirm the new managed process.

- **One-time & expiring consent**: Canceling changes nothing; consent expires after 60 seconds and applies only to the displayed service instance and impact. Guard rechecks before execution; a changed scope requires new consent.
- **No recurring setting changes**: Does not require or enable automatic recovery or recurring active probes. Failed identity/impact checks, concurrent execution, and failed evidence storage cannot be overridden.
- **Optional cloud verification** is off by default. If selected, it may consume tool quota and respects the shared probe interval. Results remain unverified while waiting.
- **Recovery results** show the service start or restart, channel responsiveness, real tool execution, and business state separately. A restart may interrupt background services. Guard does not relaunch them or replay business calls.
- **Recovery records** distinguish automatic recovery, one-time manual authorization, and external restarts. A saved record cannot authorize another service operation. A submitted check with an unknown result is never resubmitted. Optional verification remains bound to the new service instance across Guard relaunches.

## When automatic recovery runs

Both **active probes** and **automatic recovery** must be enabled, and the probe ledger must be readable and safely writable. Turning probes OFF preserves the saved recovery permission but pauses new recovery attempts; the panel explains why.

A stopped service requires one-time manual authorization to start.

- **Trigger**: Automatic probes must accumulate **three** explicit “device has no live connection” results before recovery is evaluated (longer intervals delay this; unknown results between them do not clear that evidence, while a confirmed healthy `ping` or read-only `list_sessions` does). Commander still handles its own heartbeat and reconnection.
- **Four safety checks** (unattended automatic recovery only; one-time manual consent does not change them):
  1. The local call log is readable and caught up, with no unfinished lines or active calls. A complete log confirms idle from the service startup marker. With a missing marker or a coverage gap from truncation, rotation, or another interruption, the local log must be quiet for at least 300 seconds.
  2. The quiet-period path also requires readable, fully processed structured tool history. The latest record must be at least 300 seconds old. An empty file counts as no recent record.
  3. The cloud query explicitly confirms that there are no pending or executing calls. Guard immediately schedules a fresh read of the local log and structured history before rechecking the recovery conditions. The cloud result expires after 3 seconds.
  4. The service has exactly one MCP child and at most one `caffeinate` bound to the service PID. Its process group has no outside peers.

  The five-minute recovery cooldown and cloud capacity suppression still apply. The panel and the recovery records in `status.json` distinguish “idle confirmed by complete logs” from “idle confirmed by multiple sources after a quiet period.”
- **Does not trigger a restart**: Timeouts, expired authentication, unrecognized responses, failed tool probes, and cloud capacity errors; Guard does not unconditionally start a stopped service, repair the cloud, or sign you in again.
- **Post-restart verification**: Waits for the selected probe interval while showing recovery as unconfirmed; success is reported only after the service PID changes and the new service passes an active channel check (this does not establish that the original business task continued or finished). These checks cannot cover every independently running background task; turn off automatic recovery when you need manual control.

### Prevent idle sleep

With **“防止闲置睡眠（Guard）”** enabled, Guard requests that macOS prevent idle system sleep only while it identifies the Commander service as running (the panel distinguishes active, waiting for service, and unsuccessful states). Disabling it releases only Guard's own request; other apps (including Commander's own sleep-prevention process) can still keep the Mac awake. The display may turn off, and manual sleep, restart, or other forced sleep is not prevented. This preference survives relaunches and is independent of automatic recovery.

## Data and privacy

- Guard reads existing credentials and logs without writing or refreshing Commander credentials; usage sync uses a dedicated Chrome profile and headless browser without controlling everyday Chrome windows.
- Activity records include redacted command summaries, paths, times, and states. Common credentials and inline scripts are hidden, but custom secret formats may not be recognized; avoid putting sensitive values directly in commands and review records before sharing.
- Guard does not read chat bodies. Probe and tool result bodies, raw error responses, login tokens, raw session identifiers, and usage-account cookies, passwords, tokens, email addresses, or raw responses are not written to its state or decision logs.

<details>
<summary>Local data files and session attribution details</summary>

State files live in `~/Library/Application Support/CommanderGuard/`:

| File | Contents |
|---|---|
| `status.json` | Service, channel, tool execution, call state, and optional usage summary |
| `timeline.jsonl` | Redacted events, capped at 1 MiB with one rotated copy |
| `channel-incident.json` | Current and recent channel categories, timestamps, backoff, and recovery state |
| `channel-decisions.jsonl` | Probe and recovery decisions, capped at 512 KiB with one rotated copy |
| `channel-recovery.json` | Automatic-recovery preference, cooldown, and up to five sanitized recovery records; no replayable restart consent |
| `active-probe-budget.json` | Probe permission, interval, and last request time, without credentials; relaunches do not reset it; upgrading an old ledger switches probing OFF |

The status snapshot is independent of the one-second UI refresh: critical fault transitions are persisted immediately, regular activity changes at least 10 seconds apart, and stable state receives a 30-second heartbeat. Event JSONL files remain event-driven.

Session attribution accepts only upstream `_meta["openai/session"]` or `origin_context_id`, SHA-256 hashed into short anonymous fingerprints. Missing fields produce no attribution label; conflicting fields still show “归属冲突” (attribution conflict). Timing, the foreground chat, terminal processes, and `origin_instance` are not attribution evidence. Follow [Remote Desktop Commander #12](https://github.com/desktop-commander/remote-desktop-commander/issues/12) and [CHAT-COMMANDER-ATTRIBUTION-REVIEW.md](CHAT-COMMANDER-ATTRIBUTION-REVIEW.md).

Guard also reads `~/.claude-server-commander/tool-history.jsonl`, extracting only tool names, actual timestamps, duration, and return state while discarding argument and result bodies. That format lacks reliable call IDs, so Guard does not merge it with other records by timing or use it alone to establish idleness. Missing times and durations in reconstructed history are marked unknown; a returned local call does not establish that the cloud received the result or that the whole ChatGPT task completed.

</details>

## Manual checks and development

Run these from the repository root with `./build/CommanderGuard.app/Contents/MacOS/CommanderGuard`:

| Flag | Purpose and boundaries |
|---|---|
| `--probe-channel` / `--probe-tool` | Obeys the active-probe switch and shared interval; when enabled, uses the real connection and may consume quota without starting automatic recovery (`--probe-tool` sends a read-only call) |
| `--active-probe-status` | Reads the switch, interval, and next allowed time without loading credentials or sending requests |
| `--self-test` | Offline self-test; does not start the guard or operate the Commander service |
| `--probe-headless` | Launches one Chrome in a temporary profile on a blank page, runs two checks, verifies no lock remains and foreground app is unchanged; does not access account services |
| `--preview-ui` `[--preview-dark]` `[--verify-ui]` | Previews or verifies panel layout using fixed redacted sample data; does not start monitoring, recovery, or usage requests, and writes no state |

The app uses native AppKit. Its blue shield encloses a terminal prompt (`Assets/AppIcon.png`, `Assets/AppIcon.icns`, and shared vector mark `Assets/BrandMark.pdf`). Run `swift Assets/GenerateIcon.swift` from the repository root to regenerate all three assets, then `./build.sh` to package them. UI structure draws on [Little Snitch](https://help.obdev.at/littlesnitch6/lsm-overview) and [Stats](https://github.com/exelban/stats).

## Uninstall

For an installation made with the installer, run `./uninstall.sh` from the project directory (removes the Guard app, desktop shortcut, and login LaunchAgent while preserving source, state, and logs). If you only run `build/CommanderGuard.app`, quit it and delete the build output.

## Project documentation

- [TODO.md](TODO.md): priorities and acceptance criteria. Unfinished items are not current capabilities.
- [PROBE-QUOTA-REVIEW.md](PROBE-QUOTA-REVIEW.md): probe cadence, measured usage comparisons, and alternatives; unproven billing assumptions are marked as such.
- [CHAT-COMMANDER-ATTRIBUTION-REVIEW.md](CHAT-COMMANDER-ATTRIBUTION-REVIEW.md): session attribution and upstream metadata gaps.
- [CHAT-LIVENESS-REVIEW.md](CHAT-LIVENESS-REVIEW.md): ChatGPT answer streams and connection keepalive review.
- [DIAGNOSIS.md](DIAGNOSIS.md): historical timeout diagnosis.
- [RESEARCH.md](RESEARCH.md): long-running tasks, timeouts, and public approaches.

These detailed documents are currently mostly in Chinese. When reporting a problem, include your macOS and Commander versions, launch method, incident time, and redacted panel state. Do not submit credentials or complete private logs.
