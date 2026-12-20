---
name: cooper-shared
description: 所有 cooper-* MCP 技能的基础。定义 Cooper 资源标识符含义、URL 拼接规则和通用错误处理约定。请与其他 cooper-* 技能一并加载。
---

# Cooper MCP — 共享基础

本技能定义所有 cooper-* 子技能共用的概念和约定。子技能开始执行前须先读取本文件。

## MCP 工具约定

### 工具调用模式检测（必须在第一次 Cooper 操作前执行一次）

Cooper 能力的获取有三级优先级，**按以下顺序依次检测，命中即用，全程只需判断一次**：

#### 🚀 直连快速通道

若当前 agent 工具列表中**直接可见** `mcp__cooper-mcp__readContent`、`mcp__cooper-mcp__listCooperSpaces` 等 `mcp__cooper-mcp__*` 形式的工具，说明 Cooper MCP server 已直连。**跳过后续所有检测步骤，直接调用 MCP 工具即可。**

#### 优先级 1 — 直连 MCP（agent 已接入 Cooper MCP server）

检查当前 agent 的可用工具列表，若存在名称中包含 `listCooperSpaces`、`readContent`、`listKnowledgeBases` 等 Cooper 功能的工具，则说明 Cooper MCP server 已直接接入 agent。

- **调用方式**：直接以自然语言描述工具功能，由 agent 匹配实际工具名称调用。不要硬编码 server 名称或工具前缀，用户的 MCP 配置决定实际工具名。
- 本文档所有章节中"使用 `xxx` 工具"即指这种方式。
- 命中此项后直接使用，无需再检查下面两级。

#### 优先级 2 — mcporter 已有可用的 Cooper 配置

若 agent 未直连 Cooper MCP，**先判断当前环境是否已经具备可以继续使用的 mcporter + Cooper 配置**，不要跳过检测直接引导安装：

1. 检查 `mcporter` 命令是否存在，且 `~/.mcporter/mcporter.json` 中已有 Cooper 相关 server 配置。
2. 若存在，校验并**可自动修复**以下字段（修复后不打断可用性判定）：
   - `baseUrl` 是否为 `http://127.0.0.1:28582/v1/hub/cooper_mcp`；不是则直接修正。
   - `headers.Authorization` 字符串长度是否 ≥ 100 字符（视为已配置有效令牌）。
   - `headers.Accept` 是否**同时**包含 `application/json` 与 `text/event-stream`（MCP Streamable HTTP 强制要求）。缺失或不全时，直接写入：
     ```text
     Accept: application/json, text/event-stream
     ```
     不要拆成两个 header；也不必在 mcporter 配置里强制写 `Content-Type`（POST JSON 时由客户端自动携带）。
3. 若 `baseUrl`、`Authorization`（修复后）均满足 → 判定 mcporter 的 Cooper 能力**可用**，沿用现有配置继续本次及后续所有 Cooper 操作，无需引导用户新装，按下方"调用格式"调用即可。`Accept` 缺失只做静默修复，不因此判定不可用。
4. 若 `mcporter` 未安装，或已安装但没有 Cooper 配置，或 `Authorization` 缺失/过短（token 无效）→ 判定为**不可用**，进入优先级 3。若是 `Authorization` 过短导致不可用，额外执行 `open https://mcphub.intra.xiaojukeji.com/square/Cooper`（macOS）帮助用户直接打开令牌获取页，并提示用户更新 `~/.mcporter/mcporter.json` 中的 `Authorization` 字段后重试。

**推荐的 mcporter 配置形态（校验/引导安装时按此对齐）：**

```json
{
  "mcpServers": {
    "Cooper": {
      "baseUrl": "http://127.0.0.1:28582/v1/hub/cooper_mcp",
      "headers": {
        "Authorization": "Bearer <token>",
        "Accept": "application/json, text/event-stream"
      }
    }
  }
}
```

**调用格式（判定可用后使用）：**

```bash
# 基本格式
mcporter call Cooper.<tool_name> <param>=<value> --output json

# 复杂参数（含 JSON / 数组 / 带空格的字符串）使用 --args
mcporter call Cooper.<tool_name> --args '{"param": "value"}' --output json
```

工具名映射规则：本文档所有工具名（如 `listCooperSpaces`、`readContent`）直接以 `Cooper.<tool_name>` 格式传给 mcporter，例如：

```bash
mcporter call Cooper.listCooperSpaces type=1 --output json
mcporter call Cooper.readContent resourceId=<id> appId=2 --output json
```

`readContent` 的 `range` 可不传。读全文时不要传；只有读取表格单元格时再传，格式 `{工作表}!A1:B2`。

#### 优先级 3 — 均不可用：优先引导配置直连 MCP，其次才引导 mcporter

若 agent 未直连 Cooper MCP，且 mcporter 也没有可用的 Cooper 配置，**优先推荐用户直接配置 Cooper MCP**，而不是默认走 mcporter；具体分支取决于当前 agent 是否支持 MCP 配置能力（如 Claude Code、Claude Desktop、支持 `mcpServers` 配置的 IDE 插件等）：

1. **agent 支持 MCP 配置** → 引导用户前往 [Cooper MCP 配置说明页](https://mcphub.intra.xiaojukeji.com/square/Cooper) 获取最新令牌，并将以下配置添加到 agent 的 MCP 配置中：

   ```json
   {
     "mcpServers": {
       "Cooper": {
         "url": "http://127.0.0.1:28582/v1/hub/cooper_mcp",
         "type": "http",
         "headers": {
           "Authorization": "Bearer 替换此处为新版令牌",
           "Accept": "application/json, text/event-stream"
         }
       }
     }
   }
   ```

   提示用户将 `Authorization` 替换为从上述页面获取的真实令牌（需保留 `Bearer ` 前缀）。`Accept` 为 MCP Streamable HTTP 要求；多数现代 agent 客户端会自动带上，但显式写入可避免 406。配置完成后按 agent 要求重启/重新加载使其生效。中止当前任务，等待用户完成配置并确认后重试（此时会重新命中优先级 1）。

2. **agent 不支持 MCP 配置**（只能通过 CLI 转发调用）→ 引导用户安装并配置 mcporter：
   - 若未安装，先提示执行：`npm install -g mcporter`
   - 提示用户前往 [Cooper MCP 配置说明页](https://mcphub.intra.xiaojukeji.com/square/Cooper) 获取令牌，并在 `~/.mcporter/mcporter.json` 中按上方「推荐的 mcporter 配置形态」写入：`baseUrl` 固定为 `http://127.0.0.1:28582/v1/hub/cooper_mcp`，`headers.Authorization` 填令牌（`Bearer ` 前缀），`headers.Accept` 固定为 `application/json, text/event-stream`
   - 配置完成后回到优先级 2 的校验流程确认可用，再继续后续操作

两种分支在用户完成配置前都不要虚构调用结果，中止任务等待用户确认。

## 资源标识符

| 字段 | 含义 |
|------|------|
| `resourceId` | 资源唯一 ID，用于读取、编辑、追加等操作 |
| `appId` | 资源所属应用：`2` = Cooper 协作文档，`4` = 知识库页面 |
| `spaceId` | 空间 ID：`0` = 个人空间，正整数 = 团队空间 ID |
| `knowledgeId` | 知识库 ID，操作知识库及其页面时必须 |
| `pageId` | 知识库页面 ID，部分场景与 `resourceId` 相同 |
| `parentId` | 父目录或父页面 ID：`0` = 根目录 / 顶层页面 |
| `teamId` | 团队空间 ID，用于拼接团队空间 URL |

### appId 选择规则

- 目标是协作文档（石墨文档、新版文档等 Cooper 文件，resourceTypeStr 含 NEWDOC / SHIMO2_WORD / COOPER_DOC 等）→ `appId: 2`
- 目标是知识库页面（resourceTypeStr = DK_PAGE）→ `appId: 4`
- 不确定时，先通过搜索工具获取资源信息，再根据返回的 `resourceTypeStr` 判断

⚠️ **appId 给错时报 `无权执行此操作`**，文案不提示是 appId 问题，极易被误判为权限不足。遇到"无权操作"且确认账号有权限时，优先检查 appId 是否与资源类型匹配。

**例外：`readContent` 自动探测 appId**。`readContent` 工具在服务端会先以 appId=2 查询，失败后再以 appId=4 重试，无需调用方显式判断；只有操作 `updateKnowledgeDocumentV2`（编辑文档）、`appendSheetData`（追加表格数据）等写操作时，才必须手动指定正确的 appId。

## URL 拼接规则

统一生产域名前缀：`https://cooper.didichuxing.com`

### 优先级

1. 如果工具返回结果里已有 `url`、`shareUrl`、`accessLink` 或绝对 `linkUrl`，优先原样使用
2. 如果 `linkUrl` 是 `/` 开头的相对路径，拼接为 `https://cooper.didichuxing.com{linkUrl}`
3. 否则按 `resourceTypeStr` 拼接（见下表）

### 各资源类型 URL

| resourceTypeStr | URL 格式 |
|-----------------|----------|
| `COOPER_DOC`、`COOPER_ANONYMOUS_DOC` | `https://cooper.didichuxing.com/docs/document/{resourceId}` |
| `COOPER_SHEET` | `https://cooper.didichuxing.com/docs/sheet/{resourceId}` |
| `SHIMO2_WORD` | `https://cooper.didichuxing.com/docs2/document/{resourceId}` |
| `SHIMO2_EXCEL` | `https://cooper.didichuxing.com/docs2/sheet/{resourceId}` |
| `SHIMO2_PPT` | `https://cooper.didichuxing.com/docs2/slide/{resourceId}` |
| `DI_DOC` | `https://cooper.didichuxing.com/didoc/file/{resourceId}` |
| `NEWDOC` | `https://cooper.didichuxing.com/didocs/{resourceId}` |
| `PO_FLOW` | `https://cooper.didichuxing.com/docs/diagraming/{resourceId}` |
| `PO_MIND` | `https://cooper.didichuxing.com/docs/mindmap/{resourceId}` |
| `METIS_SPACE`、`KNOWLEDGE` | `https://cooper.didichuxing.com/knowledge/{knowledgeId}/home` |
| `TEAM_SPACE`、`SPACE`、`team` | `https://cooper.didichuxing.com/team-file/{teamId}/home` |
| `PERSONAL_SPACE`、`PERSON_SPACE` | `https://cooper.didichuxing.com/disk` |
| `FILE` | `https://cooper.didichuxing.com/upload-file/{resourceId}` |
| `WIKI_PAGE`、`WIKI` | `http://wiki.intra.xiaojukeji.com/pages/viewpage.action?pageId={pageId \|\| resourceId}` |

### 知识库页面 URL

- 普通页面：`https://cooper.didichuxing.com/knowledge/{knowledgeId}/{pageId}`
  - `knowledgeId` 优先取 `knowledgeId`，否则取 `spaceId` 或 `metisId`
  - `pageId` 优先取 `pageId`，否则取 `resourceId`
- 页面分享（`shareType == PAGE_SHARE`）：`https://cooper.didichuxing.com/knowledge/share/page/{shareInfo || shareLink}`
- 知识库分享（`shareType == DK_SHARE`）：`https://cooper.didichuxing.com/knowledge/share/book/{shareInfo || shareLink}/{pageId}`

### 知识库首页 URL

`https://cooper.didichuxing.com/knowledge/{knowledgeId}/home`

### 团队空间 URL

`https://cooper.didichuxing.com/team-file/{teamId}/home`

### 协作文档 URL

- 新版文档（SHIMO2_WORD）：`https://cooper.didichuxing.com/docs2/document/{resourceId}`
- 协作表格（SHIMO2_EXCEL）：`https://cooper.didichuxing.com/docs2/sheet/{resourceId}`

### 目录 URL

- `linkUrl` 以 `/tome` 开头时：拼接生产域名前缀后直接使用
- 有 `teamId`：根目录 `https://cooper.didichuxing.com/team-file/{teamId}`，子目录 `https://cooper.didichuxing.com/team-file/{teamId}/{resourceId}`
- 无 `teamId`：根目录 `https://cooper.didichuxing.com/disk`，子目录 `https://cooper.didichuxing.com/files/{resourceId}`

### 特殊情况

- `FLOWCHART`：前端需先换取 `guid` 和 `fileName` 才能打开，工具返回结果没有时不要伪造链接
- `FILE`（普通空间文件）：优先用工具返回的 `url`；没有时拼 `https://cooper.didichuxing.com/upload-file/{resourceId}`。不要用空间首页或父目录链接代替文件自身 URL。

## URL 反向解析（从链接提取操作参数）

用户给出 `cooper.didichuxing.com` 链接时，按以下规则从 URL 路径中提取 `resourceId`、`appId`、`knowledgeId` 等操作参数：

| URL 路径模式 | resourceId | appId | 备注 |
|--------------|-----------|-------|------|
| `/knowledge/{knowledgeId}/{pageId}` | `pageId`（最后一段） | `4` | 知识库页面；`knowledgeId` 为倒数第二段 |
| `/knowledge/{knowledgeId}/home` | — | — | 知识库首页，操作需 `knowledgeId` |
| `/knowledge/share/page/{shareId}` | `shareId` | `4` | 知识库页面分享 |
| `/docs2/document/{resourceId}` | `resourceId` | `2` | SHIMO2_WORD 新版协作文档 |
| `/docs2/sheet/{resourceId}` | `resourceId` | `2` | SHIMO2_EXCEL 协作表格 |
| `/docs2/slide/{resourceId}` | `resourceId` | `2` | SHIMO2_PPT |
| `/docs/document/{resourceId}` | `resourceId` | `2` | COOPER_DOC 老版协作文档 |
| `/docs/sheet/{resourceId}` | `resourceId` | `2` | COOPER_SHEET 老版表格 |
| `/didocs/{resourceId}` | `resourceId` | `2` | NEWDOC 新版文档 |
| `/didoc/file/{resourceId}` | `resourceId` | `2` | DI_DOC |
| `/upload-file/{resourceId}` | `resourceId` | — | 空间普通文件；切 `cooper-space`，不要 `readContent` |
| `/team-file/{teamId}/...` | 路径中的子目录 id | — | 团队空间；`teamId` 为 `/team-file/` 后第一段 |

**解析步骤（遇到 Cooper 链接时执行）：**
1. 去掉域名和查询参数，只取路径部分
2. 按上表匹配路径模式，提取 `resourceId`（和 `knowledgeId`）
3. 根据路径模式确定 `appId`（知识库页面用 4，协作文档用 2；`/upload-file/` 不是文档）
4. `/upload-file/` 切到 `cooper-space`（下载用 `downloadCooperFile`）；其余文档/页面链接再调用 `readContent` 或其他工具

> `readContent` 会在服务端自动探测 appId，读取场景下无需强制传入；写操作（`updateKnowledgeDocumentV2`、`appendSheetData` 等）必须按上表传入正确 appId。

## 通用错误处理

| 情况 | 处理方式 |
|------|----------|
| 工具返回空结果 | 尝试更宽泛的关键词重试一次；仍无结果时如实告知用户 |
| 找不到 resourceId 对应资源 | 说明未找到，建议用户确认 ID 或通过搜索重新定位 |
| 权限不足 | 说明当前账号无权操作该资源，不要尝试变通绕过 |
| HTTP 405 / 406 / `SSE error: Non-200` / `Not Acceptable` | **优先按传输层问题处理，不要误判为权限或服务宕机。** ① 读取 `~/.mcporter/mcporter.json`，将 Cooper 的 `headers.Accept` 设为 `application/json, text/event-stream`（可自动修复）；确认 `baseUrl` 正确。② 修复后重试**一次**。③ 仍失败：提示升级 mcporter（旧版可能仍按 HTTP+SSE 先 GET，Streamable HTTP 端点会回 405），或改配 agent 直连 MCP（`type: "http"` + 同上 headers）。可用 curl 自检：`curl -s -o /dev/null -w "%{http_code}" -X POST "$baseUrl" -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" -H "Authorization: Bearer …" -d '{"jsonrpc":"2.0","id":1,"method":"tools/list","params":{}}'`，带正确 Accept 应为 200。 |
| 工具调用失败 | 说明失败原因（如可获取），不要静默重试超过一次（传输层 405/406 按上一行处理，不计入「业务重试」） |
| 能力边界 | 当前 skill 未覆盖的操作，直接说明边界，不要虚构替代方案 |
