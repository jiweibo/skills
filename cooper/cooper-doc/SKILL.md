---
name: cooper-doc
description: Cooper MCP 的协作文档技能。用于通过 MCP 工具创建协作文档或知识页面、读取文档正文、查询/添加/回复 Cooper 新文档全文或划线评论、基于 anchor 编辑文档编辑态正文（updateKnowledgeDocumentV2：pull/locate/apply）、搜索定位内容对象，并作为 Cooper 内容定位的统一入口：可跨协作文档、知识页面、协作表格和空间资源做关键词搜索，或在无关键词时遍历最近列表。当任务重点是"创建内容""读取正文""编辑正文"或"先把内容找出来"时使用。
---

# Cooper MCP — Doc

## CRITICAL

开始前必须先读取 [`../cooper-shared/SKILL.md`](../cooper-shared/SKILL.md)。

如果目标不是内容创建、读取或搜索定位，应立即切换：

- 知识库树、页面发布、标签、知识页面全文评论及协作成员：使用 `cooper-knowledge`；Cooper 新文档全文评论和划线评论留在本技能
- 协作表格、单元格读写、追加数据：使用 `cooper-sheet`
- 空间目录、文件上传下载、协作文档协作成员：使用 `cooper-space`

## 能力范围

**支持：**
- 创建协作文档（个人或团队空间）
- 创建知识库页面
- 读取文档 / 知识页面正文
- 查询 / 添加 / 回复 Cooper 新文档的全文评论和划线评论
- 查询文档/页面元数据、访问记录、编辑历史与最近编辑者
- 按分层（摘要/目录/章节正文）读取 Cooper didoc 文档（Sweet Spot）
- 关键词搜索或最近列表定位 Cooper 内容对象
- 编辑已有文档**当前编辑态**正文（v2：`pull` / `list_sections` / `locate` / `apply`，基于稳定 `anchor`）

## 快捷入口

| 用户意图 | 操作 |
|----------|------|
| 新建协作文档 | 使用"创建 Cooper 文档"工具，指定 spaceId、parentId、标题、内容 |
| 新建知识库页面或知识库内协作文档 | 类型未明确时先按下方「判断创建类型」询问用户；明确后使用 `createKnowledgePage`，指定 spaceId(knowledgeId)、parentId、标题、内容。需发布页面不传 `pageKind` 或传 `page`；知识库内协作文档传 `pageKind=collab` |
| **用户给出 Cooper 链接** | 参考 `cooper-shared` 的 **URL 反向解析**规则提取 resourceId。`/upload-file/` 切 `cooper-space`；其余再使用"读取内容"工具 |
| 读取文档或知识页面正文 | 使用"读取内容"工具，指定 resourceId（appId 可不传，服务端自动探测） |
| 查询 / 添加 / 回复 Cooper 新文档全文评论 | 使用 `getPageComments` / `addPageComment`，`pageId` 传新文档资源 ID、`appId=2`；回复按下方规则传评论 ID |
| 查询 Cooper 新文档划线评论 | 使用 `getDidocInlineComments`，传 `resourceId`、`appId=2`，可选 `status`、`includeContentDeleted` |
| 添加 / 回复 Cooper 新文档划线评论 | 使用 `addDidocInlineComment` / `replyDidocInlineComment`，传 `resourceId`、`appId=2`；添加必填 `quote`、`text`，回复必填 `commentId`、`text`，`replyUser` 可选 |
| 查文档元数据（不读正文） | `getDocumentMetadata(resourceId, appId?)`：名称、类型、空间、创建/最后修改时间；`appId=4` 另返回 `pageDetail`；NEWDOC 带 `recentEditors` |
| 查文档访问记录 | `listDocumentVisitRecords(resourceId, appId?, pageNum?, pageSize?)` |
| 查编辑历史 / 最近编辑者 | `listDocumentEditHistories(resourceId, appId?)` |
| 长文档先看摘要/目录，按需读章节 | `getSweetSpotStat(resourceId)` → `getSweetSpotData(resourceId, attr=abstract/outline/content, ...)` |
| 关键词或最近记录找内容 | 使用"搜索文档"工具 |
| 编辑文档正文（插入/替换/删除） | 使用 **`updateKnowledgeDocumentV2`**，流程：`pull`（或 `list_sections`）→ `locate` → `apply` |

全文评论和划线评论是两套接口：Cooper 新文档全文评论传 `getPageComments(pageId, appId=2)` 或 `addPageComment(pageId, commentContent, appId=2, commentParentId?, responseUser?)`，`pageId` 是新文档资源 ID；省略 `appId` 会默认 4（知识库），不要省略。新增或回复前确认目标与内容；不传 `commentParentId` 新增顶层评论；回复一级评论时，`commentParentId` 传该一级评论 ID，不传 `responseUser`；回复已有回复时，`commentParentId` 仍传所属一级评论 ID，`responseUser` 传被回复人的组织成员 ID（仅在这种情形使用，不能只在正文中拼 @）。两个 ID 均为完整十进制**字符串**，不可用 JSON 数字以免精度丢失；先从实际评论列表核对一级评论与被回复人。传 `responseUser` 必须同时传有效 `commentParentId`。此工具不支持编辑已有评论，不传 `commentId`。

划线评论的 `status` 是字符串：`0` 正常、`1` 已完成、`2` 已删除，多个状态用逗号组合如 `"0,1"`，不传默认 `0`。传 Cooper `resourceId`，不要传 Didoc `docId` 或 Bearer Token。`includeContentDeleted` 为布尔值，默认 `false`：在 Didoc 返回根数组或 `data` 数组时会过滤 `contentDeleted=true` 的评论；其他结构或解析失败可能原样返回，不能断言结果中绝无此类评论。用户要看这类评论时传 `true`。

添加划线评论用 `addDidocInlineComment(resourceId, appId=2, quote, text)`：`quote` 须完整出现在同一个段落或块内，多处出现时评论第一处；`text` 为纯文本。成功结果中的评论 ID 再交给 `replyDidocInlineComment(resourceId, appId=2, commentId, text, replyUser?)` 回复；`replyUser` 可选，传被回复人 ldap。写入身份是当前登录用户，不要也不必传评论人 username。操作前确认目标和内容。

## 工作规则

### 文档信息与分层读取

- 这几个工具的 `resourceId` 均为数字资源 ID，`appId` 可选 `2`（Cooper 文档）或 `4`（知识库页面），不传自动探测；都需要读权限。
- `getDocumentMetadata` 不读正文。`displayLastModified` 的口径因类型而异：知识库普通页面取最新发布版本时间（无版本用创建时间）；知识库协作文档和 Cooper 新文档（NEWDOC）取编辑历史最近一次编辑时间；其他 Cooper 文档取文档记录最后修改时间。时间均为 epoch 毫秒，展示时转成可读日期。
- `listDocumentVisitRecords`：`pageNum` 从 0 开始，`pageSize` 默认 20、最大 50；返回 `items[{visitTime, visitor{ldap, chineseName, ...}}]`。空列表不代表无人访问。
- `listDocumentEditHistories`：适用于 NEWDOC（知识库协作文档、Cooper 新文档），返回 `histories`（时间倒序、最多 50 条）、`lastEditTime`、`lastEditor`、`recentEditors`。这是**编辑历史**，不是发布版本；知识库已发布版本用 `listKnowledgePageHistories`（`cooper-knowledge`）。石墨等非 NEWDOC 文档不支持。
- Sweet Spot 分层读取只支持 Cooper didoc 文档，`resourceId` 必须是纯数字 ID；知识库分享 ID 或其他类型用 `readContent`。读取前先调用 `getSweetSpotStat`（不触发摘要生成，也不拉正文），`tiers[].id` 就是 `getSweetSpotData` 的 `attr`，按 `read_order` 选择。`tiers[].status`：`live` 实时拉取、`ready` 最新、`stale` 已过期仍可读旧内容、`absent` 未生成（读一次即触发）、`pending` 生成中、`failed` 约 1 分钟后可重试、`unknown` 无法判断。
- `getSweetSpotData` 的 `attr`：`abstract` 一段话摘要（异步生成，未就绪返回「生成中」，稍后重试；失败改读 `outline` 和 `content`）；`outline` 章节目录（`sections[].id` 可作为 `content` 的 `section`，`sections[].tokens` 为估算 token 数）；`content` 正文（实时拉取，可用 `section` 读章节、`maxTokens` 限制长度，被截断时用返回的 `nextOffset` 续读）。`section`、`maxTokens`、`offset`、`ifMatch` 只对 `content` 有效，`waitSeconds` 只对 `abstract` 有效。

### 创建内容

**判断创建类型：**
- 用户只说「在知识库里创建一个文档」或类似表述，且当前对话尚未明确类型时，必须先询问：「你希望创建哪一种：不需要发布、创建后即可阅读的协作文档，还是需要发布的知识库页面？」等待用户选择后再调用创建工具；不得因工具默认 `pageKind=page` 而直接创建知识库页面。
- 用户已明确选择协作文档、知识库页面或对应的发布方式时，沿用其选择，不重复询问。选择需要发布的知识库页面只确定资源类型，不等于要求立即发布；发布仍遵循下方规则。
- 用户要在某个知识库里创建内容 → `createKnowledgePage`。其中用户明确说「创建页面 / 知识库页面 / 知识页面」时，直接创建需要发布的页面，传 `pageKind=page`；明确说「创建协作文档 / 实时文档 / 不用发布」时，直接创建不需要发布的协作文档，传 `pageKind=collab`，这两种情况均不再询问类型。「需发布 / 草稿」也使用 `pageKind=page`。不要改走 `createCooperDocument`。
- 用户要在个人空间或团队空间创建文档、协作文档 → `createCooperDocument`。这和知识库内协作文档不是同一种资源。

**创建协作文档：**
- 默认位置：个人空间根目录（spaceId=0，parentId=0）
- 用户指定团队空间时，先通过搜索或空间列表确认 spaceId
- 默认内容格式：Markdown
- ⚠️ **name 字段禁忌**：`name` 会被服务端用正则 `^(<name>)([0-9]*)$` 校验，**不要包含正则元字符** `[ ] ( ) { } . * + ? ^ $ \ |`，否则报 `Illegal character range`。安全字符：中英文、数字、`-`、`_`、空格。此限制同样适用于 `createCooperSheet`、`createKnowledgePage`、`createCooperDirectory`、`createKnowledgeBase` 等所有创建类工具。
- ⚠️ **name 不能为空**：`name` 必须是从用户意图/内容主题提炼出的有意义标题，禁止传空字符串或占位文案，否则落地为「无标题文档」。用户未指定标题时，从 `content` 首个标题行或核心主题自动生成一个简短标题，禁止留空。

**创建时的表格写法（`content` 参数）：**

与编辑态（`updateKnowledgeDocumentV2`）不同，**创建时 `content` 里的标准 GFM Markdown 表格能被正确解析成真正的 `table` 节点**（已实测验证，含表头行/分隔线行/ASCII 竖线、单元格内加粗/代码/链接、标题与表格无空行均正常），不是系统性不支持，不要因为编辑态有表格限制就默认创建时也要绕开表格语法。

真正会导致表格被拍扁成一段乱码文本、或整表不被识别、或结构被拉平的是几种具体语法瑕疵，写表格前务必自查：

| 瑕疵写法 | 后果 | 正确写法 |
|---|---|---|
| 数据行列数与表头列数不一致（多列或少列） | 该行（甚至后续多行被拼接）跳出表格，变成一段纯文本 | 每一数据行的 `\|` 分隔列数必须与表头行严格一致 |
| 用全角竖线 `｜` 代替 ASCII `\|` | 整个表格不被识别为表格，全部退化成段落 | 表格全程只用半角 ASCII `\|` |
| 缺分隔线行（表头下没有 `\|---\|---\|`） | 整个表格不被识别为表格 | 表头行下必须紧跟分隔线行，分隔线单元格数与表头一致（`---`、`:--`、`--:` 均可） |
| 单元格内塞真实换行符 | 该行解析异常 | 单元格内换行用 `<br>`，不要用真实换行符 |
| 表格写在列表项内部（缩进嵌套） | 表格会被整体**拽出列表**，变成跟列表项并列的独立块，不再保留"属于该列表项"的嵌套关系 | 不要假设列表项内的表格能保持嵌套层级；如需表格与某列表项关联，改用列表项文字描述 + 表格紧跟其后的方式，靠上下文顺序表达关系，不要依赖缩进 |

创建前建议在心里过一遍：表头行、分隔线行、每个数据行的 `\|` 数量是否完全一致；确认无误后直接把 Markdown 表格放进 `content` 创建即可，无需先建空文档再补表格。

**创建知识库页面（`createKnowledgePage`）：**
- 必须先确认 knowledgeId（通过知识库列表工具获取），作为 `spaceId` 传入
- parentId=0 表示顶层页面
- `pageKind` 可选。`page`（默认，也可不传）是需发布的知识库页面；`collab` 是知识库内协作文档，实时编辑、创建后即可阅读
- 只有 `page` 且用户明确要求时才调用 `publishKnowledgePage`。`collab` 没有发布态，不要传 `publish=true`，也不要在创建后再发布
- 返回 JSON 含 `pageKind`。优先使用返回的 `url`：`page` 在未发布时带 `/edit`，`collab` 不带 `/edit`。不要给 `collab` 再拼 `/edit`，也不要提示「还要发布才可见」

**创建后必须返回：**
- 创建类型（空间协同文档 / 知识库页面 / 知识库协作文档）
- 资源 ID（resourceId）
- `pageKind`（知识库创建时）
- 可访问 URL（优先用工具返回的 `url`）

### 读取内容

**用户给出 Cooper 链接时（最常见场景）：**
1. 参考 `cooper-shared` 的 **URL 反向解析**规则，从 URL 路径中提取 `resourceId`（和 `knowledgeId`，如适用）
2. 路径是 `/upload-file/{resourceId}` 时切到 `cooper-space`，不要 `readContent`
3. 其余文档/页面链接直接调用 `readContent`，appId 可不传（服务端自动探测）；写操作时按 URL 反解规则传正确 appId

**一般读取规则：**
- 已知 resourceId 时，直接使用"读取内容"工具（`readContent`）；**读取场景 appId 可不传**——服务端会先以 `appId=2`（Cooper 协作文档）查询，失败则自动切换到 `appId=4`（知识库页面）完成探测。
- **⚠️ 写操作（`updateKnowledgeDocumentV2`、`appendSheetData` 等）必须传正确 appId**：协作文档 `appId=2`，知识库页面 `appId=4`。给错时报 `无权执行此操作`，不会提示是 appId 问题。不确定时先用搜索工具获取 `resourceTypeStr` 后再判断（或参考 URL 反解规则）。
- `readContent` 同时支持**知识库分享 ID**（非纯数字，如 `TT3b35cdMEd6`）：服务端会先将分享 ID 转换为实际 pageId，再以 appId=4 读取内容。
- 读取 **SHIMO2_WORD / SHIMO2_WORD_PRO** 类型文档时，服务端走异步 Markdown 导出（创建导出任务 → 每 2s 轮询进度，最长约 60s），期间请勿重复调用；超时则回退到纯文本模式。
- SHIMO2_WORD 类文档中若含 **内嵌 base64 图片**，服务端会自动将其上传到 S3 并替换为 presigned GET URL；响应正文顶部会附加一段 HTML 注释，提示图片链接在约 **24小时** 后失效，请告知用户及时保存。
- 只有标题或关键词时，先用搜索工具定位，再读取

### 搜索定位

- 搜索是 Cooper 内容的跨域候选检索，结果可能是协作文档、知识页面、表格或空间资源
- 用户给了关键词时，直接用关键词搜索
- 用户说"最近""刚编辑过""刚看过"时，使用最近列表工具（按更新时间排序）
- 搜索结果命中后，先确认资源类型再决定后续操作：
  - 是协作表格 → 切到 `cooper-sheet`
  - 是知识页面且需要知识管理操作 → 切到 `cooper-knowledge`
  - 是普通文件（`file` 桶 / `FILE`）→ 按 cooper-shared 给出文件自身 URL；需要下载切到 `cooper-space`，不要 `readContent`
  - 其他 → 继续在当前 skill 读取或处理

**`search` 返回结构（每次都返回多个桶，大多数为空）：**

```json
{
  "document": { "totalCount": N, "items": [...] },   // SHIMO2_WORD 老版协作文档
  "allPages": { ... },                                // 新版文档(NEWDOC) + 知识页面(DK_PAGE)
  "excel": { ... },                                   // 协作表格(SHIMO2_EXCEL)
  "metis": { ... },                                   // 知识库
  "file": { ... },                                    // 普通上传文件
  "ppt" / "attachment" / "space" / "wiki" / "flow" / "mind": { ... }
}
```

- **新版文档（NEWDOC）和知识页面（DK_PAGE）都在 `allPages` 桶里**
- 每个 item 的 `resourceName` **带 `§§...§§` 高亮标记**，展示前应使用 `resourceOriginName` 字段
- 找资源时建议把所有非空桶的 items 合并后再按 `resourceType` 过滤，不要只看顶层

### URL 构造

按 `cooper-shared` 的 URL 拼接规则处理。优先使用工具返回的现成 URL 字段；缺失时按 resourceTypeStr 拼接。

### 编辑文档内容（v2 / anchor）

**默认且唯一推荐入口：`updateKnowledgeDocumentV2`。**

对齐 `dws doc update-v2` / smartwork-doc。didoc 已要求 v2（`operation: apply`）；旧工具 `updateKnowledgeDocument`（v1：`insert`/`replace`/`delete`/`fetch` 等）**已废弃**，会返回 `v1版本接口不再支持，请使用v2接口（operation: apply）`，**禁止再调用**。

> **环境说明：** `updateKnowledgeDocumentV2` 已在 **pre / prod** allowlist 开放。工具列表中若看不到该工具，说明当前 MCP 未挂载或未部署含 V2 的版本，可改用 `dws doc update-v2`，不要回退 v1。

#### 推荐流程（强制）

1. **`pull`**（或需要章节树时用 `list_sections`）观察当前**编辑态**结构。`pull` 返回的 `text` 仅作快速浏览；定位与修改必须以 `content` 节点与 `anchor` 为准。
2. 按可见文本找目标时用 **`locate`**（必须带 `text`），从响应选目标 `anchor`。
3. **`apply`** + `applyAction` 写入。
4. **每次 `apply` 后若继续编辑，必须重新 `pull` 或 `locate`** 拿最新 anchor；禁止复用修改前的 anchor。

**禁止：**
- 用 `readContent` / 已发布版本内容做编辑定位（`readContent` ≠ 编辑态）
- 猜测 `p1`、`h1` 等示例 anchor
- 调用已废弃的 `updateKnowledgeDocument`（v1）

#### 核心参数

| 参数 | 必填 | 说明 |
|------|------|------|
| `resourceId` | 是 | 纯数字 resourceId |
| `appId` | 是 | `2`=协作文档，`4`=知识库页面。**给错时报 `无权执行此操作`** |
| `operation` | 是 | `pull` \| `list_sections` \| `locate` \| `apply` |
| `sectionAnchor` | 否 | 仅 `pull`：只返回某章节子树 |
| `text` | 条件 | `locate` 必填；部分 `apply` 必填；**最长 3000** |
| `markdown` | 否 | 是否按 Markdown 解析 `text`，默认 `true` |
| `applyAction` | 条件 | **仅 `apply` 必填**，见下表 |
| `anchor` | 条件 | 目标 block anchor，**必须来自 pull/locate**，禁止猜测 |
| `position` | 条件 | `start` \| `end`，仅 `insert_blocks` / `insert_nodes` |
| `matchText` | 条件 | 块内可见文本精确匹配（文本级 apply） |
| `occurrence` | 否 | 第 N 次匹配（≥1），文本级 apply 用 |
| `expectedText` | 否 | 并发保护：块当前可见文本须相等 |
| `expectedNodeTextHash` | 否 | 并发保护：`sha256:<hex>` |
| `nodes` | 条件 | 结构节点 **JSON 数组字符串**（`insert_nodes*`） |
| `cells` | 条件 | 表格行 **JSON 数组字符串**（`append_table_row`） |
| `attrs` | 条件 | **JSON 对象字符串**（`update_node_attrs`） |

#### operation

| operation | 说明 | 要点 |
|-----------|------|------|
| `pull` | 返回 agent-readable 编辑态：可见文本、层级节点、章节 | 可选 `sectionAnchor`；不传 `applyAction`/`anchor`/`matchText` |
| `list_sections` | 返回 heading 章节树 | 无额外参数 |
| `locate` | 按可见文本查找，返回候选 block anchor | **必须** `text`；不要用空 locate；`matchText` 不能代替 locate 的 `text` |
| `apply` | 执行写入 | **必须** `applyAction`，再按 action 带齐参数 |

#### applyAction

| applyAction | 必填参数 | 说明 |
|-------------|---------|------|
| `insert_blocks` | `position`（start\|end）、`text` | 文档首/尾插入 Markdown/文本块 |
| `insert_blocks_before` / `insert_blocks_after` | `anchor`、`text` | 目标 block 前/后插块 |
| `replace_block` | `anchor`、`text` | 整块替换 |
| `delete_block` | `anchor` | 删整块 |
| `replace_text` | `anchor`、`matchText`、`text` | 块内替换匹配文本（MCP 入参扁平 `matchText`；下游映射为 `selector.matchText`） |
| `delete_text` | `anchor`、`matchText` | 块内删匹配文本 |
| `insert_text_before` / `insert_text_after` | `anchor`、`matchText`、`text` | 块内匹配文本前/后插入 |
| `insert_nodes` | `position`、`nodes` | 文档首/尾插结构节点 |
| `insert_nodes_before` / `insert_nodes_after` | `anchor`、`nodes` | block 前/后插结构节点；若 anchor 来自 locate，用一级 anchor，不要用 matchedParts 内的 |
| `append_table_row` | `anchor`、`cells` | 表格末尾追加行，列数须与首行一致 |
| `update_node_attrs` | `anchor`、`attrs` | 覆盖节点 attrs（JSON 对象字符串；当前下游仅 `text_diagram`） |

#### 替换文字

优先尝试 **`replace_text`**（`anchor` + `matchText` + `text`）。

- MCP 工具入参用扁平 `matchText`；服务端会映射为 didoc 的 `selector.matchText`。
- 若报 `必须传入 range.position、range.matchText…`：说明当前 MCP 未部署 selector 修复，**不要**改用 `replace_block` 糊弄过去；改用两步法或提示升级 MCP。

若 `replace_text` 不可用，用两步法（与 smartwork-doc 一致）：

1. `locate` 拿 anchor
2. `insert_text_before` / `insert_text_after` 插入新词，确认成功
3. **重新** `pull`/`locate` 拿最新 anchor
4. `delete_text` 删除旧词

**必须先 insert 成功再 delete**，否则会丢字。

**禁止**用 `replace_block` 做「只改几个字」——会抹掉块内加粗/链接等样式；段落短且纯文本时才可考虑。

#### 文档内嵌表格（`type: table`）单元格改字

`pull` 里若目标字在 `table > table_row > table_cell > paragraph` 中：

| 做法 | 是否允许 | 说明 |
|------|----------|------|
| **`replace_text`**（anchor = **单元格内 paragraph** 的嵌套 anchor，`matchText` = 原字） | ✅ **首选** | 文本级 action **支持嵌套 anchor**（与 list 内 paragraph 同理） |
| `insert_text_*` + `delete_text`（同一嵌套 paragraph anchor） | ✅ | `replace_text` 失败时的降级 |
| `replace_block` + 单元格内 paragraph anchor | ❌ | 常报 `ANCHOR_NOT_FOUND`：`replace_block` 只认顶层 block |
| `replace_block` + **table 级** anchor + **Markdown 表格文本**（`\| a \| b \|`） | ❌ **严禁** | Markdown **不会**解析成 `table` 节点，整表会变成普通 **paragraph**，结构永久丢失 |
| 必须整表重写时 | ✅ | `delete_block`/`replace_block` 删旧 table 后，用 **`insert_nodes*` + `type:"table"` + `rows`** 重建；或 `replace` 场景下先 `insert_nodes_after` 再删旧表 |

改多个单元格：每个单元格分别 `replace_text`（每次 apply 后重新 pull/locate）；不要用 Markdown 整表覆盖。

#### 结构节点（`nodes`）

`nodes` 必须是**非空 JSON 数组字符串**（即使只插一个节点也要 `[{...}]`）。仅支持：

| type | 必填 | 说明 |
|------|------|------|
| `file_card` | `attrs.title`、`attrs.href`；可选 `attrs.size` | 文件卡片；除 raster 图片外的文件（pdf、svg、视频、office 等）都用 file_card |
| `image` | `attrs.src`、`attrs.size` | 仅 raster（PNG/JPG/GIF/WebP 等），**不支持 SVG**（SVG 走 file_card） |
| `table` | `rows`（非空）；可选 `attrs.headerRow` | Markdown table **不会**被 `text` 解析成表格，必须用本节点 |
| `text_diagram` | `attrs.content`、`attrs.language` | 文本图表（如 mermaid/plantuml）；可用 `update_node_attrs` 改内容 |

**图片/附件 URL 来源（已知缺口）：** `attrs.src` / `file_card.attrs.href` 必须是已托管 URL。dws 可用 `doc upload` 先上传；**Cooper MCP 暂无对等上传 tool**（勿把本地路径或大段 base64 塞进 V2）。本地文件请先 `dws doc upload`（或已有链接）再 `insert_nodes*`。后续规划记在 mcp_server：`docs/backlog-mcp-doc-upload-tool.md`。

禁止：自造 type、未列 attrs、客户端传 `anchor`/`id`/`children` 等字段。

Markdown 不支持 table：建表用 `insert_nodes*` + `table`；已有表追加行用 `append_table_row`。

#### 最小可用入参模板

> 未列出的字段一律**省略**（不传），不要传空字符串。

```json
// A — 观察编辑态
{ "resourceId":"<纯数字ID>", "appId":2, "operation":"pull" }

// B — 章节树
{ "resourceId":"...", "appId":2, "operation":"list_sections" }

// C — 按可见文本定位
{ "resourceId":"...", "appId":2, "operation":"locate", "text":"待查找的原文" }

// D — 文末追加块
{ "resourceId":"...", "appId":2, "operation":"apply", "applyAction":"insert_blocks", "position":"end", "text":"## 新标题\n\n正文" }

// E — 在目标 block 后插入块（anchor 来自 pull/locate）
{ "resourceId":"...", "appId":2, "operation":"apply", "applyAction":"insert_blocks_after", "anchor":"<从pull/locate拿到的anchor>", "text":"新段落" }

// F — 块内替换文本
{ "resourceId":"...", "appId":2, "operation":"apply", "applyAction":"replace_text", "anchor":"<anchor>", "matchText":"旧词", "text":"新词" }

// G — 删除整块
{ "resourceId":"...", "appId":2, "operation":"apply", "applyAction":"delete_block", "anchor":"<anchor>" }

// H — 插入文件卡片（nodes 为 JSON 数组字符串）
{ "resourceId":"...", "appId":2, "operation":"apply", "applyAction":"insert_nodes_after", "anchor":"<anchor>", "nodes":"[{\"type\":\"file_card\",\"attrs\":{\"title\":\"需求.pdf\",\"href\":\"https://...\",\"size\":\"20KB\"}}]" }

// I — 创建表格
{ "resourceId":"...", "appId":2, "operation":"apply", "applyAction":"insert_nodes_after", "anchor":"<anchor>", "nodes":"[{\"type\":\"table\",\"attrs\":{\"headerRow\":true},\"rows\":[[\"阶段\",\"目标\"],[\"V1\",\"建设\"]]}]" }

// J — 表格追加行
{ "resourceId":"...", "appId":2, "operation":"apply", "applyAction":"append_table_row", "anchor":"<table-anchor>", "cells":"[\"V2\",\"追加\"]" }
```

#### 约束与排错

- `text` 最长 **3000** 字符；超出则拆成多段：先 `insert_blocks`/`insert_blocks_after`，再对上一段末尾唯一文本 `locate` 后继续追加。
- `markdown` 默认 `true`：会生成 paragraph/heading/code_block 等块；要在段内连续追加且不换行时传 `markdown: false`。
- Markdown 转义字面量用 `\*`、`\#`；`code_block` 内换行用真实 `\n`。
- 编辑前必须 `pull`/`locate`；**不要**用 `readContent` 当编辑态。
- 每次 `apply` 后 anchor 可能变；连续编辑必须重新定位。
- `matchText` 只用于文本级 apply，**不能**代替 `locate` 的 `text`。
- `file_card` / `image` 不支持文本级操作（`replace_text`/`delete_text` 等）。
- 原始 `docId` 长度 < 14 的老版本文档服务端可能暂不支持修改。
- 失败时（`success: false` 或上游 `ok: false`）**不要原参重试**；先 `pull`/`locate` 核对 anchor 与可见文本（注意全角半角、不可见字符）。
- 若报 `v1版本接口不再支持`：说明误调了 v1 工具，改用 `updateKnowledgeDocumentV2`。
- 若报 `ANCHOR_NOT_FOUND` 且 anchor 来自 table/list **内部** paragraph：不要改 `replace_block`；改用 `replace_text` / 文本级 action。
- 若 `locate` 命中内容变成整段 `\| ... \|` Markdown：说明表结构已被毁掉，须用 `insert_nodes*` + `table` 节点重建，不能继续当表格改。

## 跨域切换

- 用户要管理知识页面协作成员、标签、全文评论或发布状态 → 切到 `cooper-knowledge`；知识页面划线评论也由该技能处理
- 用户要读取或操作协作表格 → 切到 `cooper-sheet`
- 用户要确认文档存放位置、管理目录或管理协作文档协作成员 → 切到 `cooper-space`
- 搜索结果是协作表格 → 切到 `cooper-sheet`

## 输出要求

- 创建完成后，明确返回创建类型、resourceId 和可访问 URL
- 读取内容时，说明实际使用的 resourceId 和 appId
- 搜索结果要包含标题、资源类型、resourceId 和 URL
- 不支持的操作直接说明边界，不要虚构替代方案
