# Cooper Skill 使用说明

## 功能简介

Cooper skill 让你可以通过自然语言与 Cooper（滴滴内部知识管理平台）进行交互，管理团队空间、知识库，读取/创建/编辑文档与知识页面，操作协作表格，收发文件，管理标签、评论与协作者等。

本 skill 采用**入口 + 领域子技能**架构：`SKILL.md` 是统一入口，负责识别用户意图并路由到对应的领域子技能；`cooper-shared` 定义所有子技能共用的资源标识符、URL 规则和错误处理约定；`cooper-doc`、`cooper-knowledge`、`cooper-sheet`、`cooper-space`、`cooper-approval` 分别覆盖文档、知识库、表格、空间及审批。

## 目录结构

```
cooper/
├── SKILL.md              # 入口技能：激活条件、子技能路由
├── README.md             # 本文件
├── cooper-shared/
│   └── SKILL.md          # 公共基础：资源标识符、URL 拼接/反解、通用错误处理
├── cooper-doc/
│   └── SKILL.md          # 协作文档：创建/读取/编辑正文、搜索定位
├── cooper-knowledge/
│   └── SKILL.md          # 知识库：知识树、发布、标签、评论、页面协作者、历史版本
├── cooper-sheet/
│   └── SKILL.md          # 协作表格：创建、读取单元格、追加数据
├── cooper-space/
│   └── SKILL.md          # 团队空间：目录、文件上传下载、文档/文件协作者
└── cooper-approval/
    └── SKILL.md          # 审批：消息中心待处理列表、同意/驳回申请
```

激活时**始终先读取 `cooper-shared/SKILL.md`**，再按用户意图读取对应领域子技能。

## 核心功能

### 1. 🏢 团队空间管理（`cooper-space`）
- 列出我拥有或参与的团队空间
- 浏览空间目录结构（含个人空间）
- 在空间中创建文件夹进行分类整理
- 在空间或文件夹中创建文档 / 表格
- 上传文件到 Cooper 空间、下载空间文件
- 查询 / 添加 Cooper 空间文档/文件的协作者（协作文档、协作表格、普通文件均支持）
- 重命名空间文档/文件/文件夹；提交空间资源复制任务并按任务 ID 查询真实新资源 ID
- 查询 / 设置空间文档、表格、文件的分享链接（需资源管理权限）
- 查看团队空间动态（文件下载、更新、删除等）

### 2. 📚 知识库管理（`cooper-knowledge`）
- 创建新的知识库、列出我的知识库
- 浏览知识库目录结构
- 发布知识库页面（对外可见）
- 查询知识页面历史版本列表、读取指定历史版本正文
- 管理知识库页面标签（查看、添加、删除）
- 管理知识库页面评论（查看、新增、回复）
- 查询 / 添加知识库页面协作者
- 获取知识库文件（DK_FILE 类型页面）的下载链接
- 重命名知识页面/文件/快捷方式，单页原位置创建副本、跨位置/批量复制与页面移动
- 管理个人知识库成员、页面协作者角色，并保守查询目标成员有效权限
- 搜索部门、D-Chat 群和知识库成员组，作为成员组加入知识库或作为协作者加入页面
- 查询当前调用人对页面成员可执行的操作与授权来源（单独授权/继承），以及个人在页面上的有效权限
- 批量删除知识库页面（不可逆，连同子页面一起删除，必须先确认范围）
- 查询 / 设置知识库页面分享链接（需页面管理权限，知识库表格不支持）
- 查看知识库动态（页面发布、更新等）

### 3. 📄 文档操作（`cooper-doc`）
- 创建协作文档 / 知识库页面
- 读取文档正文（支持普通文档和知识库文档，appId 可不传，服务端自动探测）
- **编辑文档正文（v2）**：`updateKnowledgeDocumentV2`，流程 `pull` / `list_sections` / `locate` / `apply`，基于稳定 `anchor` 做块级/文本级/结构节点写入（对齐 `dws doc update-v2`）；旧 v1 工具已废弃
- 关键词搜索或最近记录定位内容对象（跨协作文档、知识页面、表格、空间资源）
- 支持直接传入 `cooper.didichuxing.com` 链接，自动反解出 resourceId / appId
- 查询文档/页面元数据（不读正文）、访问记录、编辑历史与最近编辑者
- 长文档分层读取（Sweet Spot）：先看摘要或章节目录，再按章节读正文，仅支持 Cooper didoc 文档

### 4. 📊 表格操作（`cooper-sheet`）
- 创建 Cooper 表格
- 读取表格指定单元格范围（如 `工作表1!A1:D10`）
- 向表格追加数据（支持二维数组批量写入）

### 5. 📎 文件管理（`cooper-space`）
- 从空间中下载附件文件
- 上传文件到 Cooper 空间（Base64 编码，本地文件需先用系统命令转码，禁止模型凭空生成 Base64）

### 6. 🔍 搜索功能（`cooper-doc`）
- 全文搜索所有内容（跨文档、知识页面、表格、空间资源）
- 快速找到需要的文档

### 7. 🏷️ 标签管理（`cooper-knowledge`，仅知识库页面）
- 查询知识库已有标签列表
- 查看页面已有标签（含安全等级标签和自定义标签）
- 给知识库页面添加标签（支持自动创建新标签）
- 删除知识库页面标签

### 8. 💬 评论管理（`cooper-knowledge` / `cooper-doc`）
- 查看/新增/回复知识库页面与 Cooper 新文档全文评论：知识库 `appId=4`（默认），Cooper 新文档须显式 `appId=2`；回复需用十进制字符串传父评论 ID（回复已有回复时还需被回复人组织成员 ID），不支持编辑已有评论
- 查看/新增/回复知识库页面、知识库协作文档和 Cooper 新文档的划线评论（查询可用状态 `0` 正常、`1` 已完成、`2` 已删除，可组合；可选包含正文已被删除的评论。添加需 `quote`+`text`，回复需 `commentId`+`text`，可选 `replyUser`）

### 9. 👥 协作者管理（`cooper-knowledge` / `cooper-space`）
- 查询 / 添加知识库页面协作者（编辑 `PAGE_MEMBER` / 只读 `PAGE_READ_MEMBER`）
- 查询 / 添加 Cooper 空间文档/文件协作者（协作文档、协作表格、普通文件均支持；细粒度权限：只读 / 编辑 / 下载，可按位相加）

### 10. ✅ 审批（`cooper-approval`）
- 查看消息中心「待处理」里的待审批消息
- 同意 / 驳回文档权限申请、文档协作申请、申请加入团队空间、知识库页面加入申请、知识库加入申请（`listPendingApprovals` / `handleApproval`）
- 其他待处理类型（空间/文档所有权转交等）暂不支持，仅展示
- 审批不可撤销：必须逐条向用户确认，禁止批量自动审批

### 11. 📊 最近资源（`cooper-doc`）
- 查看最近访问的文档
- 查看最近编辑的文档
- 查看与我分享的文档
- 按类型过滤（文档、表格、PPT、文件等）

## 快速开始

### 调用通道（三级优先级，自动检测，全程只需判断一次）

1. **🚀 直连 MCP（优先）**：若当前 agent 已直连 Cooper MCP server（工具列表中可见 `listCooperSpaces`、`readContent` 等工具），直接调用，无需任何额外配置。
2. **mcporter 转发**：若未直连，检测 `~/.mcporter/mcporter.json` 是否已有可用的 Cooper 配置（`baseUrl` 正确、`Authorization` 有效、`Accept` 含 Streamable HTTP 双类型），缺失项可自动修复后继续调用。
3. **引导配置**：两者均不可用时，优先引导配置直连 MCP，其次引导安装配置 mcporter。

> **从老版 `cooper` skill 升级的用户**：如果你之前通过 mcporter 使用 Cooper，无需任何额外配置，新技能会在 `cooper-shared` 的检测中自动识别现有 mcporter 配置并继续使用，工具名和调用格式与老版完全一致。若调用出现 HTTP 405/406，技能会自动补齐 `Accept: application/json, text/event-stream`。

### mcporter 配置（若走 mcporter 通道）

1. 确保已安装 mcporter：
```bash
npm install -g mcporter
```

2. 配置 Cooper MCP 服务（配置文件：`~/.mcporter/mcporter.json`）：
```json
{
  "mcpServers": {
    "Cooper": {
      "baseUrl": "http://127.0.0.1:28582/v1/hub/cooper_mcp",
      "headers": {
        "Authorization": "Bearer YOUR_TOKEN",
        "Accept": "application/json, text/event-stream"
      }
    }
  }
}
```

> **`Accept` 必填**：Cooper MCP 使用 Streamable HTTP 传输，请求必须同时声明可接受 `application/json` 与 `text/event-stream`，否则服务端返回 **406 Not Acceptable**；旧客户端若按 HTTP+SSE 先 GET 则可能 **405**。技能在检测配置时会自动补齐该 header。

3. 从 MCP Hub 获取 Token：https://mcphub.intra.xiaojukeji.com/square/Cooper

### 基本用法

只需用自然语言告诉 Claude 你想做什么：

```
用户：列出我的知识库
用户：看看我参与了哪些团队空间
用户：在我的个人空间里创建一个文件夹叫"2026年工作"
用户：搜索关于"API文档"的内容
用户：查看我最近访问的文档
用户：读取文档 ID 为 12345 的内容
用户：读取表格 工作表1 的 A1 到 D10 区域
用户：下载空间里的这个文件
用户：帮我把这段结论追加到这篇文档末尾
用户：看下这个文档 https://cooper.didichuxing.com/knowledge/2205379071418/2208510425449
```

## 常见使用场景

### 场景 1：浏览知识库

```
用户：我有哪些知识库？
Claude：[列出你的所有知识库，包括名称、描述、成员数量等]

用户：打开"个人知识库"
Claude：[显示知识库的目录结构]

用户：读取"欢迎页面"的内容
Claude：[显示页面完整内容]
```

### 场景 2：搜索文档

```
用户：搜索关于"ElasticSearch"的文档
Claude：[显示搜索结果，包含文档名称、描述、链接]

用户：打开第一个结果
Claude：[显示文档内容]
```

### 场景 3：查看最近活动

```
用户：我最近访问了哪些文档？
Claude：[列出最近访问的文档，包括时间、类型、所属空间]

用户：我最近编辑了什么？
Claude：[显示最近编辑的文档列表]
```

### 场景 4：创建并编辑文档

```
用户：在"个人知识库"中创建一个新页面"会议记录"
Claude：[创建页面并返回创建结果]

用户：在文末追加一段"下周计划"
Claude：[updateKnowledgeDocumentV2：pull 观察编辑态 → apply insert_blocks position=end]

用户：把文档里的"旧词"改成"新词"
Claude：[locate 拿 anchor → apply replace_text（或 insert_text + delete_text）]
```

### 场景 5：管理标签

```
用户：我的知识库有哪些标签？
Claude：[列出知识库中所有已有标签，包括标签ID和名称]

用户：看看这个页面有哪些标签，页面ID是 12345
Claude：[显示页面的所有标签，包括安全等级标签和自定义标签]

用户：给这个页面加个"技术文档"的标签
Claude：[添加标签到页面，如果标签不存在会自动创建]
```

### 场景 6：管理团队空间

```
用户：看看我参与了哪些团队空间
Claude：[列出你参与的所有团队空间，包括空间名称和 ID]

用户：浏览"搜索产品"空间里有什么
Claude：[显示空间的目录结构，包含文件夹和文档]

用户：在里面创建一个文件夹叫"Q2规划"，然后新建一个文档叫"项目排期"
Claude：[先创建文件夹，然后在文件夹中创建文档]
```

### 场景 7：读取和写入表格

```
用户：帮我读取那个数据报表，ID 是 888，看 工作表1 的 A1 到 F20
Claude：[读取表格指定范围的数据]

用户：往这张表格追加几行数据
Claude：[按二维字符串数组格式追加数据]
```

### 场景 8：下载 / 上传文件

```
用户：帮我下载团队空间 sp-456 里的那个附件
Claude：[下载文件，返回带时效的签名 URL]

用户：把 /path/to/report.pdf 上传到我的个人空间
Claude：[用系统命令将文件转 Base64 后上传，不凭空生成内容]
```

### 场景 9：处理 Cooper 链接

```
用户：看下这个文档 https://cooper.didichuxing.com/knowledge/2205379071418/2208510425449
Claude：[从链接反解出 knowledgeId/pageId，识别为知识库页面，appId=4，读取正文]
```

## 支持的操作一览

### 团队空间操作（cooper-space）
- `listCooperSpaces` - 列出团队空间（我拥有的/我参与的）
- `getCooperSpaceDirectory` - 获取空间目录结构（含个人空间）
- `createCooperDirectory` - 在空间中创建文件夹
- `createCooperDocument` / `createCooperSheet` - 在空间中创建文档 / 表格
- `downloadCooperFile` - 下载空间中的文件
- `uploadFileToCooperSpace` - 上传文件到空间（Base64 编码）；成功后返回文件自身 `url`（`/upload-file/{resourceId}`）
- `getCooperDocumentCooperators` / `addCooperDocumentCooperators` - 查询 / 添加文档/文件协作者（协作文档、协作表格、普通文件均支持）
- `renameCooperResource` - 重命名空间文档、上传文件或文件夹
- `copyCooperResources` / `getCooperCopyProgress` / `getCopyTaskResult(appId=2)` - 提交空间资源复制、看计数或按任务 ID 查询真实新资源 ID；计数不代表成功
- `getCooperResourceShareLink` / `setCooperResourceShareLink` - 查询 / 设置空间资源分享链接（需管理权限；修改已有分享前先查 `inviteLinkId`）
- `getCooperSpaceDynamic` - 团队空间动态；`operationTime` 是动态发生时间，`resourceLastModified` 是资源当前最后修改时间

### 知识库操作（cooper-knowledge）
- `createKnowledgeBase` - 创建新的知识库
- `listKnowledgeBases` - 列出知识库
- `getKnowledgeDirectory` - 获取知识库目录
- `publishKnowledgePage` - 发布知识库页面（对外可见）
- `listKnowledgePageHistories` / `readPageHistoryContent` - 查询历史版本列表 / 读取指定历史版本正文
- `getKnowledgeFileDownloadUrl` - 获取知识库文件页面下载链接（仅 DK_FILE）
- `getKnowledgeBaseTags` / `getPageTags` / `addPageTag` / `removePageTag` - 标签管理
- `getPageComments` / `addPageComment` - 知识页面全文评论（默认 `appId=4`）或 Cooper 新文档全文评论（显式 `appId=2`）；支持新增顶层评论和回复，不支持编辑
- `getDidocInlineComments` / `addDidocInlineComment` / `replyDidocInlineComment` - 文档划线评论的查询、添加与回复
- `getKnowledgePageCooperators` / `addKnowledgePageCooperators` / `updateKnowledgePageCooperatorRole` / `removeKnowledgePageCooperator` - 页面个人协作者管理
- `listKnowledgeMembers` / `addKnowledgeMembers` / `updateKnowledgeMemberRole` / `removeKnowledgeMember` / `getKnowledgeMemberPermissions` - 知识库个人成员及有效权限查询（空结果不等于无权限）
- `renameKnowledgeResource` / `moveKnowledgePage` - 知识库资源重命名或页面移动（移动前确认权限继承变化）
- `createKnowledgePageCopy` / `copyKnowledgePages` / `getCopyTaskResult(appId=4)` - 单页原位副本或跨位置复制；需按任务 ID 确认真实结果
- `searchMemberGroups` - 按关键字查找可添加的部门（`DEPARTMENT`）、D-Chat 群（`DC_GROUP`）或知识库成员组（`KNOWLEDGE_GROUP`）
- `addKnowledgeMemberGroups` - 给知识库添加部门或 D-Chat 群作为成员组（整体加入，role 仅 `DK_MEMBER` / `DK_READ_MEMBER`）
- `addKnowledgePageCooperatorGroups` - 给知识库页面添加群组/部门协作者（role 仅 `PAGE_MEMBER` / `PAGE_READ_MEMBER`）
- `getKnowledgePageMemberOperations` - 查询调用人对页面某成员/群组可执行的操作及授权来源（不是该主体的有效权限）
- `getKnowledgePageMemberPermissions` - 查询个人在页面上的有效权限（空结果为 unknown，不等于无权限）
- `deleteKnowledgePages` - 【不可逆高危】批量删除知识库页面（1–20 个，连同子页面），必须先向用户确认范围
- `getKnowledgePageShareLink` / `setKnowledgePageShareLink` - 查询 / 设置知识库页面分享链接（需页面管理权限，`DK_SHEET` 不支持）
- `getKnowledgeBaseDynamic` - 知识库动态（页面发布、更新等）

### 文档操作（cooper-doc）
- `createKnowledgePage` - 创建知识库页面。`pageKind=page`（默认）是需发布页面；`pageKind=collab` 是知识库内协作文档，创建后即可阅读
- `readContent` - 读取文档内容（支持表格范围读取，appId 可不传自动探测）
- `updateKnowledgeDocumentV2` - 编辑文档编辑态正文（pull / list_sections / locate / apply；基于 anchor）
- `updateKnowledgeDocument` - **已废弃**（v1），勿用；didoc 会返回「请使用 v2 接口」
- `search` - 搜索内容
- `listRecent` - 查看最近资源（支持按类型过滤）
- `getDocumentMetadata` - 查询文档/页面元数据（不读正文）；`appId=4` 另返回发布信息，NEWDOC 带最近编辑者
- `listDocumentVisitRecords` - 查询文档/页面访问记录（空列表不代表无人访问）
- `listDocumentEditHistories` - 查询 NEWDOC 编辑历史与最近编辑者（不是发布版本，发布版本用 `listKnowledgePageHistories`）
- `getSweetSpotStat` / `getSweetSpotData` - 分层读取 didoc 文档：先查各层状态，再按 `attr`（`abstract` / `outline` / `content`）读取

### 审批操作（cooper-approval）
- `listPendingApprovals` - 列出消息中心待处理的审批消息
- `handleApproval` - 同意 / 驳回一条审批（需用户逐条确认；同意时可用 `write` / `download` 指定授予的编辑 / 下载权限）

### 表格操作（cooper-sheet）
- `createCooperSheet` - 创建协作表格
- `readContent` - 读取表格指定单元格范围
- `appendSheetData` - 向表格追加数据（二维字符串数组）

## 参数说明

### spaceId
- `"0"` - 个人空间
- 其他值 - 团队空间 ID（从 `listCooperSpaces` 获取）

### knowledgeId
知识库的唯一标识符，通常是数字 ID

### resourceId / pageId
文档、页面或文件的唯一标识符；知识库页面场景下二者通常等值

### parentId
父目录 ID，根目录使用 `"0"`

### appId
- `2` - Cooper 协作文档（含 NEWDOC / SHIMO2_WORD / COOPER_DOC 等）
- `4` - 知识库页面（DK_PAGE）
- `readContent` 读取场景可不传，服务端自动探测；`updateKnowledgeDocumentV2`、`appendSheetData` 等写操作必须显式传入正确值，传错会报"无权执行此操作"（易被误判为权限问题）

### range（readContent / appendSheetData）
表格单元格范围，格式：`{工作表名}!A1:B2`（如 `工作表1!A1:D10`）。**中文 Cooper 环境默认工作表名是 `工作表1`，不是 `Sheet1`**，不确定时先不带 range 调用，服务端会在报错信息中提示可用工作表名。

### 标签参数（addPageTag / getPageTags / getKnowledgeBaseTags）
- `tagId` — 已有标签传入 ID；新标签传空字符串 `""` 自动创建
- `tagName` — 标签名称，`tagId` 为空时用于自动创建
- 标签仅支持知识库页面，不支持 Cooper 空间文档

### 协作者权限参数
- 知识库页面（`addKnowledgePageCooperators`）：`role` 取 `PAGE_MEMBER`（编辑）或 `PAGE_READ_MEMBER`（只读）
- Cooper 文档/文件（`addCooperDocumentCooperators`）：协作文档、协作表格、普通文件均支持（经实测验证，传各自 resourceId 即可）；`permission` 按位相加 — 只读 `1`、编辑 `2`、下载 `32`（如 `33` = 只读+下载）
- ⚠️ 两种**新增协作者**工具均有“静默部分失败”语义：顶层 `success:true` 不代表全部加成功，需检查 `data.checkResult`。知识页面已有个人协作者角色可通过 `updateKnowledgePageCooperatorRole` 修改（须先查关系 ID），空间文档/文件的已有协作者权限暂不支持修改。

### 全文评论回复
- `addPageComment` 新增顶层评论时不传 `commentParentId`/`responseUser`；回复一级评论传该评论 ID 为 `commentParentId`，不传 `responseUser`；回复已有回复时，`commentParentId` 仍传所属一级评论 ID，`responseUser` 传被回复人的组织成员 ID。
- 两个可选 ID 都传完整十进制**字符串**，不可用 JSON 数字以免精度丢失。先查评论核实目标；不支持编辑已有评论。

### 复制任务结果
- 空间资源 `copyCooperResources(resourceIds, toSpaceId, toParentId)` 后逐项 `getCopyTaskResult(taskId, appId=2)`；知识库页面 `copyKnowledgePages` 或 `createKnowledgePageCopy` 后逐项 `getCopyTaskResult(taskId, appId=4)`。
- `accepted` 仅表示受理，进度计数相等不能证明成功；按任务 ID 查真实 `newResourceId`，顶层成功不等于整个子树成功。超时或 unknown 不自动重复提交。

### queryType（listRecent）
- `1` - 最近访问　`2` - 最近编辑　`3` - 与我分享　`4` - 最近互动　`5` - DC 消息

### type（listRecent）
- `all` / `coo_doc` / `coo_sheet` / `coo_ppt` / `coo_file` / `flow` / `mind`

## 使用技巧

1. **先激活入口，再按需路由**：始终从 `SKILL.md` 出发，先读 `cooper-shared` 拿公共约定，再读命中的领域子技能
2. **先列出，再浏览**：使用 `listKnowledgeBases` / `getCooperSpaceDirectory` / `listCooperSpaces` 查看全貌，再深入操作
3. **善用搜索**：不确定文档在哪个知识库时，直接搜索关键词，或用最近列表快速定位
4. **正确指定 appId**：写操作时务必按资源类型传入正确的 appId，读取场景可省略
5. **编辑正文走 v2**：先 `updateKnowledgeDocumentV2` 的 `pull`/`locate` 拿编辑态 `anchor`，再 `apply`；不要用 `readContent` 做定位，也不要调用已废弃的 v1 `updateKnowledgeDocument`
6. **表格工作表名注意中文环境**：默认是 `工作表1`，不是 `Sheet1`
7. **上传文件前必须走系统命令转码**：严禁凭空生成 `fileContentBase64`，务必用 `base64 -i <file>`（macOS）等命令读取真实文件内容
8. **需发布的知识库页面（`pageKind=page`）创建后，要调用 `publishKnowledgePage` 才对外可见。知识库内协作文档（`pageKind=collab`）创建后即可阅读，不要再发布**
9. **协作者/权限变更结果需二次确认**：不要只看顶层 `success`，检查 `data.checkResult` 判断哪些用户真正加成功

## 故障排查

### 问题 1：无法连接到 Cooper
- 若走直连 MCP：检查 agent 的 MCP 配置和网络连接
- 若走 mcporter：检查网络连接、`~/.mcporter/mcporter.json` 路径和格式是否正确

### 问题 1b：HTTP 405 / 406 / `SSE error: Non-200`
- 多为 MCP Streamable HTTP 传输协商失败，不是业务权限问题
- 确认 `headers.Accept` 为 `application/json, text/event-stream`（技能检测时应自动修复）
- 修复后重试一次；仍失败则升级 mcporter，或改用 agent 直连 MCP（`type: "http"`）
- 自检：`POST` 到 `baseUrl` 时带上正确 `Accept` 应返回 200

### 问题 2：返回 401/403 错误
- 令牌可能已过期，重新从 [MCP Hub](https://mcphub.intra.xiaojukeji.com/square/Cooper) 获取
- 确认令牌格式为 `Bearer <token>`

### 问题 3：找不到文档 / 报"无权执行此操作"
- 检查 `resourceId` 是否正确
- **优先检查 `appId` 是否与资源类型匹配**（协作文档=2，知识页面=4），此报错文案极易被误判为权限不足
- 确认是否有访问权限

### 问题 4：搜索无结果
- 尝试不同的关键词
- 检查搜索范围和权限
- 使用更通用的搜索词

### 问题 5：编辑文档失败 / v1 报错 / anchor 未命中
- 若 msg 含 `v1版本接口不再支持`：改用 `updateKnowledgeDocumentV2`（`operation: apply` + `applyAction`），不要再调 v1
- 若工具列表无 `updateKnowledgeDocumentV2`：先核对当前环境的实际工具列表/部署版本；不要回退 v1，可在具备权限和 CLI 能力时使用 `dws doc update-v2`
- anchor / 文本未命中：不要原参重试；重新 `pull` 或 `locate` 核对可见文本与 anchor（注意全角/半角、不可见字符）；每次 apply 后 anchor 可能变化

### 问题 6：表格报"工作表 'Sheet1' 不存在"
- 中文 Cooper 环境默认工作表名是 `工作表1`，改用该名称重试

## 验证配置

**直连 MCP：** 检查当前 agent 工具列表中是否存在 `listCooperSpaces`、`readContent` 等 Cooper 工具。

**mcporter：**
```bash
# 查看配置
mcporter config get Cooper

# 测试连接
mcporter call Cooper.listKnowledgeBases ownType=1 --output json
```

## 相关链接

- MCP Hub（获取令牌）: https://mcphub.intra.xiaojukeji.com/square/Cooper
- Cooper 平台: https://cooper.didichuxing.com/
- 技术支持: 联系 Cooper 团队

## 示例对话

```
用户：帮我找一下关于"搜索优化"的文档

Claude：好的，我来搜索相关文档。
[调用 search 工具搜索"搜索优化"]

找到了 5 个相关文档：

1. **搜索性能优化实践** - 知识库：搜索产品
   描述：介绍搜索系统性能优化的实践方案...

2. **ElasticSearch 调优指南** - 知识库：技术文档
   描述：ES 性能调优的详细说明...

需要我读取某个文档的内容吗？

用户：打开第一个

Claude：[读取并显示文档完整内容]
```

## 注意事项

1. **权限要求**：只能访问有权限的知识库和文档
2. **令牌安全**：妥善保管令牌，不要泄露
3. **网络环境**：需要在内网环境访问
4. **数据修改**：创建 / 编辑 / 删除类操作会真实生效，请谨慎操作
5. **图片链接时效**：读取含内嵌图片的文档时，服务端生成的图片 presigned URL 约 24 小时后失效，请及时保存
6. **下载链接时效**：`downloadCooperFile` 返回的签名 URL 约 3 天后失效；`getKnowledgeFileDownloadUrl` 返回的约 24 小时后失效

---

## 更新日志

### v2.3 (2026-11-23)

**同步 Cooper MCP 近期新增能力**

| 子技能 | 新增工具 | 说明 |
|--------|----------|------|
| cooper-doc | `getDocumentMetadata`、`listDocumentVisitRecords`、`listDocumentEditHistories` | 文档元数据、访问记录、编辑历史与最近编辑者 |
| cooper-doc | `getSweetSpotStat`、`getSweetSpotData` | didoc 文档分层读取（摘要 / 目录 / 章节正文） |
| cooper-knowledge | `searchMemberGroups`、`addKnowledgeMemberGroups`、`addKnowledgePageCooperatorGroups` | 部门、D-Chat 群、知识库成员组授权 |
| cooper-knowledge | `getKnowledgePageMemberOperations`、`getKnowledgePageMemberPermissions` | 页面成员可执行操作、授权来源与个人有效权限 |
| cooper-knowledge | `deleteKnowledgePages` | 批量删除知识库页面（不可逆） |
| cooper-knowledge | `getKnowledgeBaseDynamic` | 知识库动态 |
| cooper-space | `getCooperSpaceDynamic` | 团队空间动态 |
| cooper-doc / cooper-knowledge | `addDidocInlineComment`、`replyDidocInlineComment` | 划线评论的添加与回复 |
| cooper-knowledge / cooper-space | `renameKnowledgeResource`、`renameCooperResource`、`moveKnowledgePage`、`createKnowledgePageCopy`、`copyKnowledgePages`、`copyCooperResources`、`getCooperCopyProgress`、`getCopyTaskResult` | 资源重命名、移动、复制及复制结果查询 |
| cooper-knowledge | `listKnowledgeMembers`、`addKnowledgeMembers`、`updateKnowledgeMemberRole`、`removeKnowledgeMember`、`getKnowledgeMemberPermissions`、`updateKnowledgePageCooperatorRole`、`removeKnowledgePageCooperator` | 个人成员与页面协作者管理、有效权限查询 |

**行为与文档修正**

- `addKnowledgeMembers` 入参改为 `invitees`（LDAP 账号，英文逗号分隔），不再是组织成员 ID 数组
- `addPageComment` 支持回复已有全文评论，`getPageComments` / `addPageComment` 支持 Cooper 新文档（显式 `appId=2`）
- 知识页面个人协作者角色可用 `updateKnowledgePageCooperatorRole` 修改；空间文档/文件的已有协作者权限仍不支持修改
- 「不支持」清单移除已过时的「删除知识库页面」「群组/部门成员关系编辑」
- README 补齐此前未列出的分享链接工具：`getKnowledgePageShareLink`、`setKnowledgePageShareLink`、`getCooperResourceShareLink`、`setCooperResourceShareLink`

### v2.2 (2026-08-11)

**补充创建文档时的表格写法指引与标题禁空规则**

- 实测澄清：`createCooperDocument`/`createKnowledgePage` 的 `content` 参数支持标准 GFM Markdown 表格，创建时会被正确解析成真正的 `table` 节点（与 `updateKnowledgeDocumentV2` 编辑态的表格限制不是同一套解析器，不能混用结论）
- 补充实测发现的表格拍扁真实诱因及对照写法：数据行列数与表头不一致、全角竖线 `｜`、缺分隔线行、单元格内塞真实换行符
- 补充实测发现的表格结构拉平问题：表格写在列表项内部（缩进嵌套）会被整体拽出列表，不保留嵌套关系
- 补充 `name` 不能为空的规则：必须从用户意图或内容主题提炼有意义标题，禁止留空导致落地为「无标题文档」

### v2.1 (2026-07-27)

**文档编辑切换到 v2（破坏性变更）**

- 编辑入口由 `updateKnowledgeDocument`（v1）改为 **`updateKnowledgeDocumentV2`**
- 推荐流程：`pull`（或 `list_sections`）→ `locate` → `apply`（`applyAction` + `anchor`）
- 对齐 `dws doc update-v2` / smartwork-doc：支持块级、文本级、结构节点（`file_card` / `image` / `table`）、`append_table_row`；`text` 最长 3000
- **禁止**再调用 v1（didoc 已返回「v1 版本接口不再支持，请使用 v2 接口」）
- 环境：MCP 侧 v2 工具 **pre / prod allowlist** 均已开放（部署后生效）

### v2.0 (2026-07-22)

**架构重构（含破坏性变更）**

将原单文件 `cooper` skill 重构为"入口 + 领域子技能"架构，共 6 个文件：

| 文件 | 职责 |
|------|------|
| `SKILL.md` | 统一入口，识别激活条件并路由到对应子技能 |
| `cooper-shared/SKILL.md` | 公共基础：资源标识符、URL 拼接/反解规则、通用错误处理 |
| `cooper-doc/SKILL.md` | 协作文档：创建、读取、编辑正文、搜索定位 |
| `cooper-knowledge/SKILL.md` | 知识库：知识树、发布、标签、评论、页面协作者、历史版本 |
| `cooper-sheet/SKILL.md` | 协作表格：创建、读取单元格、追加数据 |
| `cooper-space/SKILL.md` | 团队空间：目录、文件收发、文档/文件协作者 |
| `cooper-approval/SKILL.md` | 审批：消息中心待处理列表、同意/驳回申请 |

**新增能力**

- 文档正文在线编辑：v2.1 起统一为 `updateKnowledgeDocumentV2`（见上方更新日志）；v2.0 时期曾使用 v1 七种操作（已废弃）
- 知识页面历史版本查询与只读回溯（`listKnowledgePageHistories` + `readPageHistoryContent`）
- 知识库文件下载链接获取（`getKnowledgeFileDownloadUrl`，仅 DK_FILE 类型页面）
- 完整的 Cooper 链接 URL 反向解析规则：给一个 `cooper.didichuxing.com` 链接自动提取 resourceId / appId / knowledgeId
- URL 正向拼接规则覆盖全部资源类型（协作文档、表格、PPT、流程图、思维导图、知识库、团队空间、Wiki 等）

**调用通道升级**

- 由"仅支持 mcporter 转发"升级为三级优先级检测：**直连 Cooper MCP 工具（若 agent 已接入）优先** → 已配置可用的 mcporter → 引导配置（优先推荐直连 MCP，其次 mcporter）
- 完全向下兼容现有 mcporter 用户，无需重新配置即可继续使用
- mcporter 配置校验逻辑保留并细化：`baseUrl` 自动修正、`Authorization` 长度校验、`Accept: application/json, text/event-stream` 自动补齐（Streamable HTTP）、令牌获取页跳转（更新为 `/square/Cooper` 精确页面）
- 通用错误处理补充 HTTP 405/406 / `SSE error` 传输协商失败路径，避免误判为权限或服务宕机

**细节修复与文档增强**

- 明确 `appId` 判断规则及"给错 appId 报『无权执行此操作』"的排错提示
- 补充中文 Cooper 环境默认工作表名为 `工作表1` 而非 `Sheet1` 的提示
- 明确协作者添加接口"静默部分失败"语义，要求检查 `data.checkResult` 而非只看顶层 `success`
- 明确外部团队空间（`cooperate_type=IN_OUT`）的操作限制
- 明确各类资源"不支持的操作"边界，避免虚构承诺

### v1.3 (2026-06-03)

新增 12 个 MCP 工具支持：

**表格操作（2 个）**

| 工具 | 功能 |
|------|------|
| `createCooperSheet` | 在 Cooper 空间中创建表格 |
| `appendSheetData` | 向表格追加数据（支持二维字符串数组批量写入） |

**协作者管理（4 个）**

| 工具 | 功能 |
|------|------|
| `getKnowledgePageCooperators` | 查询知识库页面协作者列表 |
| `addKnowledgePageCooperators` | 给知识库页面添加协作者（编辑/只读） |
| `getCooperDocumentCooperators` | 查询 Cooper 文档协作者列表 |
| `addCooperDocumentCooperators` | 给 Cooper 文档添加协作者（只读/编辑/下载细粒度权限） |

**评论管理（5 个）**

| 工具 | 功能 |
|------|------|
| `getPageComments` | 获取知识库页面或 Cooper 新文档全文评论；新文档显式传 `appId=2` |
| `getDidocInlineComments` | 获取知识库页面/协作文档及 Cooper 新文档划线评论；status 可传 `"0,1"`；`includeContentDeleted=true` 时包含正文已被删除的评论 |
| `addDidocInlineComment` | 按正文原文添加划线评论；传 `resourceId`、`appId`（2 或 4）、`quote`、`text` |
| `replyDidocInlineComment` | 回复已有划线评论；传 `resourceId`、`appId`、`commentId`、`text`，可选 `replyUser`（被回复人 ldap） |
| `addPageComment` | 新增/回复知识页面或 Cooper 新文档的全文评论；新文档显式传 `appId=2`，回复使用字符串 `commentParentId`，回复已有回复时再传 `responseUser` |

**知识库高级操作（3 个）**

| 工具 | 功能 |
|------|------|
| `createKnowledgeBase` | 创建新的知识库 |
| `publishKnowledgePage` | 发布知识库页面（发布后对外可见） |
| `removePageTag` | 删除知识库页面标签 |

**文件操作（1 个）**

| 工具 | 功能 |
|------|------|
| `uploadFileToCooperSpace` | 上传文件到 Cooper 空间（支持 Base64 编码及 data URL）；成功返回文件自身 `url`（`/upload-file/{resourceId}`） |

### v1.2 (2026-04-14)

新增 3 个知识库标签管理工具：`getKnowledgeBaseTags`、`getPageTags`、`addPageTag`

### v1.1 (2026-04-03)

新增 5 个 MCP 工具支持：`listCooperSpaces`、`getCooperSpaceDirectory`、`createCooperDirectory`、`createCooperDocument`、`downloadCooperFile`

### v1.0 (2026-03-16)

- 初始版本，支持知识库管理、文档读取、搜索、最近资源查询

---

**维护者**：quanfeihu
