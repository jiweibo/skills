---
name: cooper-approval
description: Cooper MCP 的审批技能。用于查看 Cooper 消息中心「待处理」里的待审批消息（文档权限申请、文档协作申请、申请加入团队空间、知识库页面加入申请、知识库加入申请），并在用户确认后同意或驳回。当用户说"我有哪些待审批""看看 Cooper 待处理""帮我同意/驳回这个申请""审批文档权限申请"时使用。
---

# Cooper MCP — Approval

## CRITICAL

开始前必须先读取 [`../cooper-shared/SKILL.md`](../cooper-shared/SKILL.md)。

**审批是不可撤销的真实操作。** 每一条申请都必须先向用户展示详情，并得到用户对该条申请的明确同意或驳回指示后，才能调用 `handleApproval`。禁止批量自动审批，禁止根据"全部同意"这类笼统指令一次处理多条而不逐条列出。

如果目标不是审批，应立即切换：

- 文档或知识页面正文、搜索定位：使用 `cooper-doc`
- 知识库、标签、评论、发布：使用 `cooper-knowledge`
- 空间目录、文件、协作成员：使用 `cooper-space`

## 能力范围

**支持审批的消息类型（`messageType`）：**

| messageType | 含义 |
|-------------|------|
| `DocApplicationPermCreateToApproverMessage` | 文档权限申请 |
| `CooperationApplication` | 文档/空间协作申请（申请加入文档协作） |
| `SpaceApplication` | 申请加入团队空间 |
| `PageApplication` | 知识库页面加入申请 |
| `MetisApplication` | 知识库加入申请 |

同意时授予的权限：查看权限固定授予；编辑/下载默认与申请消息（`mergeFields.write` / `download`）里申请的一致。审批人想授予与申请不同的权限（例如「通过并给编辑权限」），调 `handleApproval` 时传 `write` / `download` 覆盖，见下方「授予权限」。向用户展示详情时要写明申请的权限和审批人身份（`approverType`）。

**不支持（请勿承诺）：** `SpaceOwnerApplyAppliedMessage`、`DocOwnerApplyAppliedMessage`（所有权转移，不可撤销）等其他待处理类型。列表里 `supported=false` 的消息只展示给用户，并提示到 Cooper 消息中心处理。

## 快捷入口

| 用户意图 | 操作 |
|----------|------|
| 查看我的待审批 | `listPendingApprovals`，可选 `pageNum`（从 0 起）、`pageSize`（默认 20，最大 50） |
| 同意某条申请 | `handleApproval`，`notificationId` 取自列表，`accept=true`，可选 `message`、`write`、`download` |
| 同意并指定编辑/下载权限 | 同上，`write=true` 授予编辑，`download=true` 授予下载；传 `false` 表示明确不授予 |
| 驳回某条申请 | `handleApproval`，`notificationId` 取自列表，`accept=false`，可选 `message` |

## 工作规则

### 标准流程

1. 调 `listPendingApprovals` 取列表。
2. 把每条消息整理给用户：申请人（`from`）、申请的资源与权限（`mergeFields` 中的资源名、权限/角色、申请理由等）、时间（`createdOn` 毫秒时间戳，换算成本地时间）、是否支持审批（`supported`）。
3. 询问用户对**哪一条**做同意还是驳回，是否附审批意见。
4. 用户明确后，才用该条的 `notificationId` 调 `handleApproval`。
5. 按返回结果如实告知用户；`success=false` 时原样转述 `message`，不要重试。

### 参数规则

- `notificationId` 必须取自本次会话中 `listPendingApprovals` 返回的 `notificationId`，禁止自行编造或用其他 ID（如 `applyId`、资源 ID）代替。
- `accept` 为布尔值：`true` 同意，`false` 驳回。
- `message` 可选。不传时沿用申请自带的 `responseMessage`；用户给了意见就原样传入，不要改写。
- `write` / `download` 可选布尔值，仅 `accept=true` 时有效。不传沿用申请里的权限；传了就以传入值为准。只在用户明确说要授予（或不授予）某项权限时才传，不要自行推断。
- 服务端会按 `notificationId` 重新读取最新待处理列表，找不到说明消息已被处理或失效。

### 授予权限

| messageType | `write`（编辑） | `download`（下载） |
|-------------|-----------------|--------------------|
| `CooperationApplication` | 支持；资源类型 4 不支持 | 支持；资源类型 1、4 不支持 |
| `PageApplication` / `MetisApplication` | 支持（决定加入后是成员还是只读成员） | 不支持 |
| 其他类型 | 不支持 | 不支持 |

- 对不支持的类型或资源传了对应参数，或驳回时传 `write` / `download`，工具会直接返回失败并说明原因，此时不要重试，改为不传该参数或如实告知用户。
- 同意前把「准备授予的权限」连同申请详情一起展示给用户，由用户确认后再调用。
- 已经同意过的申请，不能再用 `handleApproval` 改权限；需要调整时让用户到 Cooper 里修改该协作者的权限。

### 结果处理

- `success=true`：告知"已同意"或"已驳回"。
- `success=false` 的常见原因（`message` 已翻译好，直接转述）：申请者已离职、管理员权限已被收回、该用户已获得权限、已被其他管理员处理、没有审批权限、申请已失效、文档已被删除。这些都是终态，不需要重试。
- 返回"暂不支持审批该类型"时，告诉用户到 Cooper 消息中心手动处理。
- 返回"未在待处理列表中找到"时，建议重新拉一次列表确认状态。

### 分页

- 列表默认每页 20 条。用户要看更多时，递增 `pageNum` 再调一次。
- 只展示本次拉到的内容，不要承诺总数；`totalCount` 仅供参考。

## smartwork-cli 对应命令

若环境已安装 smartwork-cli（`dws`），且用户未明确要求用 MCP，可用对应命令，语义与上面一致：

```bash
dws approval pending [--page-num <N>] [--page-size <N>]
dws approval decide <NOTIFICATION_ID> --action <approve|reject> [--message <TEXT>] [--write <true|false>] [--download <true|false>]
```

`--write` / `--download` 与 `handleApproval` 的 `write` / `download` 一致，需要 CLI 版本带有这两个参数。

注意 `dws approval todo/done/initiated/info` 是另一套 BPM 审批，与 Cooper 消息中心的待审批不是同一份数据。

## 跨域切换

- 想先看申请的是哪篇文档 → 切到 `cooper-doc` 用 `readContent` 读取
- 想看谁在协作某篇文档 → 切到 `cooper-space` / `cooper-knowledge` 查协作成员
