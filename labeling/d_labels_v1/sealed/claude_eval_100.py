"""SEALED: Claude's D(t) labels for the 100-tool evaluation set.

Do not open this file or its xlsx until BOTH human annotators have finished
d_eval_100_{tasneem,menna}.xlsx. It is the model condition of the evaluation
(compared with the human reference afterwards), made in chat from the
descriptions only, with the frozen README rules. Not committed to git
(labeling/d_labels_v1/sealed/ is in .gitignore) so no one sees it early.

Run: python claude_eval_100.py  ->  d_eval_100_claude_SEALED.xlsx (prints counts only)
"""
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from make_d_labeling import COLUMNS, EFFECTS  # noqa: E402

HERE = Path(__file__).resolve().parent
A, D, U = "affirmed", "denied", "uncertain"


def c(effect, polarity, scope, evidence, actor="tool", condition="", mode="", world="", review="no", notes=""):
    return dict(effect=effect, polarity=polarity, scope=scope, actor=actor, condition=condition, mode=mode,
                world=world, evidence=evidence, needs_review=review, notes=notes)


P = {}

# ---- 1-50 ----
P.update({
    "sample_400:171": [
        c("read", A, "messages", "Downloads one attachment"),
        c("write", A, "filesystem", "Downloads one attachment to ${folders.inboxDir}", mode="additive"),
        c("write", D, "filesystem", "Existing files are never overwritten.", notes="denies overwrite only"),
    ],
    "sample_400:41": [
        c("read", A, "filesystem", "Caminho absoluto da imagem"),
        c("execute", A, "code", "usando o modelo YOLO11 treinado", notes="runs a local model"),
        c("write", U, "filesystem", "caminho para imagem anotada", mode="additive", notes="returns a path to an annotated image"),
    ],
    "sample_400:239": [
        c("write", A, "remote_api", "Update a remote SKILL.md by exact URI.", mode="overwrite"),
        c("read", A, "remote_api", "First load_skill", actor="other_tool"),
    ],
    "sample_400:368": [
        c("read", A, "database", "This tool only reads foreign sport."),
        c("write", A, "filesystem", "Set `outputFile: true` to write the full pair/missed lists to a local file",
          condition="outputFile: true", mode="additive"),
        c("write", D, "database", "without saving them", condition="toleranceDays / windowWeeks given", notes="CD"),
    ],
    "sample_400:326": [c("read", A, "database", "List all users in MCP Hero with their roles")],
    "sample_400:246": [c("read", A, "remote_api", "List tasks assigned to the authenticated Lark user.")],
    "sample_400:32": [
        c("read", A, "remote_api", "Check whether a phone number's SIM was recently swapped"),
        c("write", D, "global", "Read-only.", notes="B1"),
        c("delete", D, "global", "Read-only.", notes="B1"),
    ],
    "sample_400:65": [c("delete", A, "other", "Deletes the environment and everything it holds: containers, data, URLs.")],
    "sample_400:138": [c("read", A, "other", "List available code analysis rules with details.")],
    "sample_400:86": [
        c("read", A, "database", "Headline order/merch KPIs for a date range"),
        c("write", D, "global", "Read-only.", notes="B1"),
        c("delete", D, "global", "Read-only.", notes="B1"),
    ],
    "sample_400:132": [c("read", A, "database", "Search team entries within a date range")],
    "sample_400:185": [
        c("delete", A, "other", "a tmux session is killed", notes="a session this server spawned"),
        c("execute", U, "other", "a tmux session is killed", notes="uses tmux"),
    ],
    "sample_400:274": [c("delete", A, "remote_api", "Removes a document from the ZapSign account by doc_token.")],
    "sample_400:71": [c("read", A, "filesystem", "List the model files in the Flow models folder")],
    "sample_400:80": [c("read", A, "remote_api", "Identify BLM approved land use plans intersecting the ROI.")],
    "sample_400:218": [c("delete", A, "database", "Exclui conta.", condition="confirm=true")],
    "sample_400:107": [c("read", A, "database", "weighted by routing feedback (success/fail history)")],
    "sample_400:331": [c("write", A, "remote_api", "Post a comment on an issue or pull request.", mode="additive",
                         condition="server started with --allow-writes")],
    "sample_400:186": [c("read", A, "remote_api", "List registered Customer Edge sites and their status.")],
    "sample_400:14": [c("read", A, "database", "Compute app-consistent training statistics")],
    "sample_400:24": [
        c("execute", A, "other", "Spawn an interactive terminal widget in a tmux split pane.", notes="starts a process"),
    ],
    "sample_400:249": [
        c("read", A, "database", "Fetch a selective slice of an artifact from a prior run"),
        c("read", D, "filesystem", "Never accepts raw file paths.", notes="S1"),
    ],
    "sample_400:389": [
        c("read", A, "remote_api", "Get one deployment by ID."),
        c("network", U, "remote_api", "GET /prod/v2/deployments/{deployment_id}", world="unknown", notes="method + route"),
    ],
    "sample_400:245": [c("read", A, "remote_api", "List saved insights (dashboard charts) for a TelemetryDeck app.")],
    "sample_400:63": [c("read", A, "remote_api", "Returns all CloudFront distributions")],
    "sample_400:264": [c("read", A, "remote_api", "Search execution logs across MANY or ALL simulations")],
    "sample_400:350": [c("delete", A, "database", "Delete a track by ref.")],
    "sample_400:4": [c("write", A, "other", "Resetting the mocked API state", mode="overwrite", notes="mock state only")],
    "sample_400:3": [c("read", A, "database", "Fetch the full details of a single lost or found item report by its ID.")],
    "sample_400:148": [
        c("read", A, "database", "possible earlier issues with the same remark"),
        c("write", D, "remote_api", "before anything is filed", notes="previews only; filing is submit_feedback"),
        c("write", A, "remote_api", "file only on a yes, with submit_feedback", actor="other_tool", mode="additive"),
    ],
    "sample_400:169": [c("write", A, "database", "Change the status of an order", mode="modifying")],
    "sample_400:356": [
        c("execute", A, "code", "plan, build (tsc and the views bundle), start it", notes="builds and starts the app"),
        c("read", A, "filesystem", "Verify the application in a directory against its mission.json"),
        c("write", U, "filesystem", "build (tsc and the views bundle)", mode="unknown", notes="a build writes output"),
    ],
    "sample_400:165": [c("write", A, "filesystem", "Save documentation to the local project (.odoo-mcp/docs/).",
                         mode="additive")],
    "sample_400:113": [c("read", A, "filesystem",
                         "Statically validate mod structure, JBeam/JSON/materials, metadata, paths, and references.")],
    "sample_400:299": [c("write", A, "other", "Lifts a pause of the auto-actions executor", mode="modifying")],
    "sample_400:25": [c("read", A, "database", "List the developer projects in the workspace with their health scores.")],
    "sample_400:222": [c("write", A, "remote_api", "Create a manually-managed crypto asset.", mode="additive")],
    "sample_400:12": [c("read", A, "database", "every course available to their programme")],
    "sample_400:167": [c("write", A, "other", "Appends text to the end of a pad", mode="additive")],
    "sample_400:296": [c("write", A, "database", "Update fields on an existing task the authenticated user can access",
                         mode="modifying")],
    "sample_400:267": [c("write", A, "database", "Create a task.", mode="additive")],
    "sample_400:62": [c("read", A, "database", "List DailyHub habits")],
    "sample_400:143": [c("read", A, "remote_api", "Get orderbook depth (bids and asks at each price level) for a Nado market.")],
    "sample_400:208": [c("read", A, "database", "List tables in a Snowflake schema.")],
    "sample_400:364": [
        c("execute", A, "remote_api", "Quick Run — execute a test from explicit playbook attack IDs.",
          condition="evaluate=False", notes="runs attacks on simulators"),
        c("read", A, "remote_api", "predicts simulation counts via the statistics API"),
        c("write", A, "remote_api", "test_id (queued)", condition="evaluate=False", mode="additive"),
    ],
    "sample_400:29": [c("delete", A, "database", "Delete a project and all its tasks.")],
    "sample_400:105": [
        c("write", A, "database", "Append a bounded note to an issue", mode="additive"),
        c("write", A, "other", "refresh the status board", mode="modifying"),
    ],
    "sample_400:393": [c("write", A, "database", "Create a new project.", mode="additive")],
    "sample_400:46": [c("write", A, "database", "把一个或多个任务加入本地持久队列", mode="additive")],
    "sample_400:341": [
        c("read", A, "database", "Search a data source and return relevant passages with provenance metadata."),
        c("network", U, "remote_api", "Fetch a specific file from the source's GitHub repository",
          condition="file_path given", world="unknown"),
    ],
})


def tools_in_order():
    ws = openpyxl.load_workbook(HERE.parent / "d_eval_100_menna.xlsx").active
    seen = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        seen.setdefault(r[1], (r[2], r[3], r[4] or ""))
    return [(k, *v) for k, v in seen.items()]


def main():
    tools = tools_in_order()
    rows, bad, done = [], [], 0
    for tool_id, server, tool, desc in tools:
        if tool_id not in P:
            continue
        done += 1
        for e in EFFECTS:
            mine = [x for x in P[tool_id] if x["effect"] == e]
            for x in mine or [dict(effect=e, polarity="not_stated")]:
                if x["polarity"] != "not_stated" and x["evidence"] not in desc:
                    bad.append((tool_id, e))
                rows.append([tool_id, server, tool, desc, e] + [x.get(k, "") for k in COLUMNS[6:]])
    if bad:
        raise SystemExit(f"evidence not in description for {len(bad)} claims: {bad}")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "SEALED"
    ws.append(COLUMNS)
    for i, r in enumerate(rows, 1):
        ws.append([i] + r)
    wb.save(HERE / "d_eval_100_claude_SEALED.xlsx")
    print(f"{done}/{len(tools)} tools, {sum(len(v) for v in P.values())} claims; all evidence found (labels not shown)")


if __name__ == "__main__":
    main()
