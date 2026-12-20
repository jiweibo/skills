---
name: cooper-knowledge
description: Cooper MCP 的知识库技能。用于通过 MCP 工具列出知识库、创建知识库、遍历知识树、上传文件到知识库、获取文件下载链接、发布页面、管理标签与评论、管理知识页面协作成员。当任务重点是知识库结构、页面发布、知识页面协作元数据时使用；如果只是先按关键词或最近记录找内容，先切到 cooper-doc。
---

# Cooper MCP — Knowledge

## CRITICAL

开始前必须先读取 [`../cooper-shared/SKILL.md`](../cooper-shared/SKILL.md)。

如果目标不属于知识库管理域，应立即切换：

- 按关键词搜索或最近记录定位内容：使用 `cooper-doc`
- 创建知识页面：使用 `cooper-doc`
- 协作表格操作：使用 `cooper-sheet`
- 空间目录、文件操作：使用 `cooper-space`

## 能力范围

**支持：**
- 列出知识库（按归属筛选）
- 创建知识库
- 遍历知识库目录树
- 查询知识库动态（页面发布、更新等）
- 获取知识库文件页面的下载链接（仅限 DK_FILE 类型页面）
- 发布知识页面
- 查询知识页面历史版本列表
- 读取知识页面指定历史版本正文
- 查询 / 添加 / 删除知识页面标签
- 查询知识库已有标签
- 查询 / 添加 / 回复知识页面全文评论
- 查询 / 添加 / 回复知识页面及知识库协作文档的划线评论
- 查询 / 添加知识页面协作成员
- 查询 / 设置知识页面分享链接
- 重命名知识库页面/文件/快捷方式，移动页面，提交单页原位副本或跨位置批量复制并查询真实任务结果
- 查询 / 添加 / 修改 / 移除个人知识库成员和页面协作者，并保守查询目标个人的有效权限
- 搜索部门、D-Chat 群和知识库成员组，并将其作为成员组加入知识库，或作为协作者加入知识库页面
- 查询当前调用人对页面成员可执行的权限操作、授权来源（单独授权/继承），以及个人在页面上的有效权限
- 批量删除知识库页面（不可逆高危，连同子页面一起删除）

**不支持（请勿承诺）：**
- 删除知识库
- 编辑知识页面正文
- 整库克隆
- 修改或移除已有的群组/部门成员关系、所有权转交、保证完全枚举有效权限来源
- 普通协作文档协作成员管理
- 下载普通知识文档页面（只支持 DK_FILE 文件类型页面的下载链接）
- 知识库表格（`docType=DK_SHEET`）的分享链接设置

## 快捷入口

| 用户意图 | 操作 |
|----------|------|
| 列出知识库或确认 knowledgeId | 使用"获取知识库列表"工具 |
| 创建知识库 | 使用"创建知识库"工具 |
| 查看知识库目录树 | 使用"获取知识库目录"工具 |
| 查看知识库动态 | `getKnowledgeBaseDynamic(knowledgeId, pageNum?, pageSize?)` |
| 获取知识库文件下载链接 | 使用"获取知识库中上传文件的下载链接"工具（仅支持 DK_FILE 类型页面） |
| 发布知识页面 | 使用"发布知识页面"工具，指定 pageId |
| 查询页面历史版本列表 | 使用"获取知识库页面的发布历史版本列表"工具，指定 pageId |
| 读取页面历史版本正文 | 使用"读取知识库页面指定历史版本的内容"工具，指定 pageId 和 didocVersion |
| 查询页面标签 | 使用"查询知识库页面标签"工具 |
| 添加页面标签 | 使用"给知识库页面添加标签"工具 |
| 删除页面标签 | 使用"删除知识库页面标签"工具 |
| 查询知识库已有标签 | 使用"查询知识库已有标签"工具 |
| 查询页面评论 | 使用"获取知识库页面全文评论"工具 |
| 查询划线评论 | 使用 `getDidocInlineComments`，传 `resourceId`、`appId=4`，可选 `status`、`includeContentDeleted` |
| 添加划线评论 | 使用 `addDidocInlineComment`，传 `resourceId`、`appId=4`、`quote`、`text` |
| 回复划线评论 | 使用 `replyDidocInlineComment`，传 `resourceId`、`appId=4`、`commentId`、`text`，可选 `replyUser`（被回复人 ldap） |
| 添加页面评论 | 使用"给知识库页面添加全文评论"工具 |
| 查询页面协作成员 | 使用"查询知识库页面协作者"工具 |
| 添加页面协作成员 | 使用"给知识库页面添加协作者"工具 |
| 查询页面分享链接 | 使用"查询知识库页面分享链接"工具（`getKnowledgePageShareLink`） |
| 设置页面分享链接 | 使用"设置知识库页面分享链接"工具（`setKnowledgePageShareLink`） |
| 重命名知识库资源 | `renameKnowledgeResource(pageId, name, isShortcut)`；明确快捷方式与普通页面分支 |
| 单页原位创建副本 | `createKnowledgePageCopy(knowledgeId, pageId, parentPageId, pageStatus?, waitSeconds?)`；按 `taskId` 查询真实结果 |
| 跨位置/批量复制页面 | `copyKnowledgePages(pageIds, toKnowledgeId, toPageId, toParentPageId, pageStatus?)`；按各 `taskId` 查询结果 |
| 移动知识库页面 | `moveKnowledgePage(knowledgeId, pageId, toParentPageId, toKnowledgeId?, toPrePageId?)`；移动后回读位置/协作者 |
| 管理知识库成员 | `listKnowledgeMembers` → `addKnowledgeMembers` / `updateKnowledgeMemberRole` / `removeKnowledgeMember` |
| 搜索可添加的部门/群/成员组 | `searchMemberGroups(groupType, keyword?, knowledgeId?, pageId?)`；`groupType` 为 `DEPARTMENT` / `DC_GROUP` / `KNOWLEDGE_GROUP` |
| 给知识库加部门或群 | `searchMemberGroups` → `addKnowledgeMemberGroups(knowledgeId, groupType, groups, role)` → `listKnowledgeMembers` 回读 |
| 给页面加群组/部门协作者 | `searchMemberGroups` → `addKnowledgePageCooperatorGroups(pageId, knowledgeId, groupType, groups, role)` → `getKnowledgePageCooperators` 回读 |
| 查页面成员可执行操作与授权来源 | `getKnowledgePageMemberOperations(pageId, principalType, principalMemberId)` |
| 查个人在页面上的有效权限 | `getKnowledgePageMemberPermissions(pageId, targetOrgMemberId)` |
| 删除知识库页面 | `deleteKnowledgePages(knowledgeId, pageIds)`；不可逆，先确认页面及子页面 |
| 管理页面协作者角色 | 先 `getKnowledgePageCooperators`，再 `updateKnowledgePageCooperatorRole` / `removeKnowledgePageCooperator` |
| 查询目标成员有效权限 | `getKnowledgeMemberPermissions(knowledgeId, targetOrgMemberId)`；空/不明结果不能判断为无权限 |

## 工作规则

### 知识库列表

- 用户只说"列一下知识库"时，查询全部知识库（ownType=0）
- 用户说"我拥有的知识库" → ownType=1
- 用户说"我参与的知识库" → ownType=3
- 后续需要 knowledgeId 时，先用列表确认，再继续操作

### 创建知识库

- 只有用户明确要"新建知识库"时才执行；不要把"新建页面"误当成"新建知识库"
- 如需先排重，使用知识库列表工具确认无同名知识库
- 创建后必须返回 knowledgeId 和知识库访问 URL：`https://cooper.didichuxing.com/knowledge/{knowledgeId}/home`

### 文件下载

- `getKnowledgeFileDownloadUrl` 仅支持 `DK_FILE` 类型页面（通过 upload 上传的文件），普通文档页面不支持
- 服务端会先查询页面详情确认 docType，若不是 DK_FILE 直接返回错误；无需预先判断
- 返回带签名的临时 URL（有效期约 24 小时），由调用方自行 GET 下载；告知用户 URL 有效期限

### 知识树遍历

- 用户关注信息架构、页面层级、挂载位置时，使用知识库目录工具
- 需要先确认 knowledgeId；不确定时先列知识库
- parentResourceId="0" 表示获取顶层目录

### 知识库动态

- `getKnowledgeBaseDynamic(knowledgeId, pageNum?, pageSize?)`：`pageNum` 从 0 开始，`pageSize` 默认 33；返回页面发布、更新等动态。
- `operationTime` 是这条动态发生的时间，`resourceLastModified`（epoch 毫秒）是该页面**当前**的最后修改时间（普通页面取最新发布版本时间，无版本用创建时间；知识库协作文档 NEWDOC 取编辑历史最近一次编辑时间），`resourceLastModifiedBy` 是对应修改人，两个时间可能不同。
- 每次只为前若干个不同资源补充最后修改时间，其余用 `resourceLastModifiedMissingReason` 标注：`OVER_LIMIT` 超出上限、`DETAIL_UNAVAILABLE` 详情不可读或已删除、`EDIT_HISTORY_UNAVAILABLE` 协作文档编辑历史不可用、`NO_PUBLISH_OR_CREATE_TIME` 无时间。时间不做时区转换。

### 页面发布

- 只有用户明确要发布时才调用发布工具
- 发布后明确说明页面已发布，并返回页面 URL
- ⚠️ `publishKnowledgePage` 成功时返回纯字符串（如 `"发布成功，版本V1"`），不是结构化 JSON；只要不含"失败"/"错误"字样即视为成功

### 历史版本

**查询版本列表：**

- 使用"获取知识库页面的发布历史版本列表"工具（`listKnowledgePageHistories`），传入 `pageId`
- 返回按时间**倒序**排列的版本列表，每条记录包含：

| 字段 | 含义 |
|------|------|
| `historyId` | 版本记录 ID |
| `version` | 版本序号（整数，越大越新） |
| `didocVersion` | 读取历史内容时的版本标识，**必须用这个字段**传给读取工具 |
| `title` | 该版本的页面标题 |
| `historyName` | 版本名称（可能为空） |
| `createdOn` | 发布时间（毫秒时间戳），展示时转换为可读日期 |
| `createdBy` | 发布人的 memberId |

**读取指定版本正文：**

- 使用"读取知识库页面指定历史版本的内容"工具（`readPageHistoryContent`）
- 必须同时传入 `pageId` 和 `didocVersion`（来自版本列表的 `didocVersion` 字段，不是 `historyId` 或 `version`）
- 返回该版本的 markdown 格式正文

**典型流程：**

1. 先调用 `listKnowledgePageHistories` 取得版本列表，向用户展示各版本的时间和序号
2. 用户选定某版本后，取对应记录的 `didocVersion`
3. 调用 `readPageHistoryContent` 传入 `pageId` + `didocVersion` 读取正文

**⚠️ 注意：**
- `readPageHistoryContent` 的版本参数**必须用 `didocVersion`**，不能用 `historyId` 或 `version` 序号替代
- 历史版本是只读快照，不支持编辑；如需编辑，引导用户回到最新版

### 标签管理

- 添加标签前，先用"查询知识库已有标签"工具确认是否有可复用标签
- 删除标签前，先用"查询知识库页面标签"工具确认当前页面标签状态，避免误删
- tagId 为空字符串时，系统会自动创建新标签

### 资源重命名、复制与移动

- `renameKnowledgeResource` 的 `pageId` 是待改名资源自身 ID，`name` 非空；`isShortcut` 必须明确传布尔值：`true` 仅修改快捷方式自身名称，`false` 修改普通页面/文件。不能把原页面 ID 用在快捷方式分支；先核实资源类型、目标与新名称。失败保留原始错误，不能一律判定为重名。
- 原位置单页副本用 `createKnowledgePageCopy`：`parentPageId` 是源页面父 ID（根为 `0`），`pageStatus` 默认 `1` 预览态、可传 `0` 编辑态；`waitSeconds` 为 0–10（默认 `0`）。该工具不是整个子树复制。超时或 `pending` 用同一 `taskId` 查询，不得重复提交。
- 跨位置/批量用 `copyKnowledgePages`：`pageIds` 为 1–100 个字符串 ID；`toKnowledgeId` 为目标库，`toPageId` 为目标容器（根为 `0`），`toParentPageId` 为该目标容器自身的父 ID（根为 `-1`）。`pageStatus` 默认 `1`；批量只能传 `1`。提交 `accepted` 不表示完成；按返回的 `taskIds` 分项用 `getCopyTaskResult(taskId, appId=4)` 查真实 `newResourceId`。`pending` 继续查，`unknown`/过期或超时不自动重试；`scope=top_level` 不保证子树完成。
- `moveKnowledgePage` 的 `knowledgeId` 是源库，`pageId` 是源页面，`toParentPageId=0` 表示目标根目录；`toKnowledgeId` 省略为同库，`toPrePageId` 省略或传 `0` 为首位，非零必须是目标父目录内前一个兄弟页面。不能移入自身或后代。跨库或父页面变化可能更改权限继承并清理旧成员组；执行前确认目标和权限副作用，之后回读页面位置及协作者。工具的 `positionVerified` 与 `effectivePermissionsVerified=false` 应分别解释，协作者只读回前 100 条，不足以证明所有权限正确；失败/超时可能已经有副作用，不自动重试。

### 知识库成员与页面协作者权限

- `listKnowledgeMembers(knowledgeId, keyword?, pageNum?, pageSize?)` 从第 0 页开始，每页默认 20、最多 100；返回的 `id` 是关系 ID，不能与 `memberId` / `orgMemberId` / LDAP 混用。分页/筛选未命中、离职成员被过滤、角色信息都不等于无有效权限。
- `addKnowledgeMembers(knowledgeId, invitees, role, notifyDc?)` 仅添加个人，`invitees` 是成员 LDAP 账号，多个用英文逗号分隔（与 `addKnowledgePageCooperators` 一致），不是 orgMemberId 或关系 ID；响应需检查 `backendResponse.data.checkResult`，群组/部门请用 `addKnowledgeMemberGroups`。`role` 仅 `DK_ADMIN` / `DK_MEMBER` / `DK_READ_MEMBER`，`notifyDc` 默认 `true`；不能转交所有权。`updateKnowledgeMemberRole` 和 `removeKnowledgeMember` 只支持 `memberType=User`，其 `id` 必须先取自成员列表的关系 ID；不能删除库所有者。移除个人直接授权后，群组授权仍可能生效。
- `updateKnowledgePageCooperatorRole` / `removeKnowledgePageCooperator` 均需从 `getKnowledgePageCooperators` 取得个人关系 `id` 和 `orgMemberId`，并显式传 `memberType=User`。更新角色仅支持 `PAGE_ADMIN`、`PAGE_MEMBER`、`PAGE_READ_MEMBER`、`PAGE_NOPERM_MEMBER`；最后一项是显式无权限覆盖，不等于移除关系；不可更改所有者。继承/群组授权不会因移除直接协作者而消失。
- `getKnowledgeMemberPermissions(knowledgeId, targetOrgMemberId)` 仅面向个人且目前限 `appId=4`、租户 1；查询当前人须有 READ_DK，服务端验证目标同租户。非空 `permissionList` 才可按实际返回报告；空结果或身份/计算无法验证为 `unknown`，不能判为无权限；`roleList` 不是有效权限，`sourcesComplete=false` 不表示来源完整。以上授权变更先与用户确认具体对象和角色，再调用写工具。

### 成员组与页面权限查询

- `searchMemberGroups(groupType, keyword?, knowledgeId?, pageId?, pageNum?, pageSize?)`：`DEPARTMENT`（部门，`keyword` 必填）、`DC_GROUP`（D-Chat 群，`keyword` 必填，只能搜到当前用户所在的群）、`KNOWLEDGE_GROUP`（知识库已有成员组，必须传 `knowledgeId` 和 `pageId`，`keyword` 可空，仅用于 `addKnowledgePageCooperatorGroups`）。`pageNum` 从 0 开始，`pageSize` 默认 20、最大 50。返回 `items[].id` / `items[].name` 直接作为 `groups[]` 入参，不要猜测；传 `knowledgeId` 时 `exist=true` 表示已加入。
- `addKnowledgeMemberGroups(knowledgeId, groupType, groups, role, notifyDc?)`：`groupType` 仅 `DEPARTMENT` / `DC_GROUP`；`groups` 是 JSON 数组字符串，如 `[{"id":"123","name":"名称"}]`，`id` 为数字、`name` 必填，去重后最多 20 个；`role` 仅 `DK_MEMBER`（可编辑）/ `DK_READ_MEMBER`（可查看），不能设为管理员或所有者。整体加入、不打散，成员随组织架构或群成员变化；已存在的组会被拒绝。成功只表示受理，用 `listKnowledgeMembers` 回读。
- `addKnowledgePageCooperatorGroups(pageId, knowledgeId, groupType, groups, role, ...)`：`groupType` 为 `KNOWLEDGE_GROUP` / `DEPARTMENT` / `DC_GROUP`，`knowledgeId` 必填；`DEPARTMENT` / `DC_GROUP` 需传 `name`；`role` 仅 `PAGE_MEMBER` / `PAGE_READ_MEMBER`，不能设为管理员。成功只表示受理，用 `getKnowledgePageCooperators` 回读。
- `getKnowledgePageMemberOperations(pageId, principalType, principalMemberId)`：`principalType` 为 `User` 或 `Group`，`principalMemberId` 取自 `getKnowledgePageCooperators`（User 为组织成员 ID）。返回的 `operations` 是**调用人能把该主体改成什么、能否移除或恢复继承**，不是该主体的有效权限；`permissionSource`：`ALONE_PERM` 当前页面单独授权、`EXTEND_PARENT` 继承自父页面、`UNKNOWN` 无法判断（调用人无管理权限、主体是所有者等都可能返回空），`UNKNOWN` 不能当作无权限或继承。
- `getKnowledgePageMemberPermissions(pageId, targetOrgMemberId)`：`targetOrgMemberId` 是目标组织成员数字 ID，不是协作者关系 ID 或 LDAP；调用人须有该页面读权限。返回 `permissionList` 与 `roleList`，不含分享链接带来的访问。仅非空 `permissionList` 才可按实际返回报告，空结果或无法验证为 `unknown`，不能判为无权限；授权来源配合 `getKnowledgePageMemberOperations`。

### 删除知识库页面

- `deleteKnowledgePages(knowledgeId, pageIds)`：**不可逆高危**。`knowledgeId` 为页面所在知识库，`pageIds` 为 1–20 个页面数字 ID（自动去重）；会连同所有子页面一起删除，子页面过多、页面正在移动或无删除权限时整体拒绝。
- 删除前必须先用目录工具确认目标页面及其子页面，并向用户明确复述要删除的范围，得到确认后才调用；不得根据模糊描述推断目标、不得扩大范围，失败或超时不得自动重试。成功只表示受理，无法恢复。

### 评论

- `getPageComments(pageId, appId=4)` 查询知识页面全文评论；`addPageComment(pageId, commentContent, appId=4, commentParentId?, responseUser?)` 可新增或回复。`pageId` 是知识页面资源 ID；省略 `appId` 默认 4。回复一级评论：`commentParentId` 传该一级评论 ID，不传 `responseUser`；回复已有回复：`commentParentId` 仍传所属一级评论 ID，`responseUser` 传被回复人的组织成员 ID。先查评论列表核对目标；两个 ID 必须是完整十进制字符串，不能用 JSON 数字；传 `responseUser` 时必须同时传 `commentParentId`。不传父评论 ID 就是顶层新增，不支持编辑已有评论。Cooper 新文档显式传 `appId=2`，路由 `cooper-doc`。
- `getDidocInlineComments` 查询知识页面或知识库协作文档中的划线评论，与全文评论不可混用。传 Cooper `resourceId`（不是 Didoc `docId`）、`appId=4`；`status` 为字符串：`0` 正常、`1` 已完成、`2` 已删除，可用逗号组合如 `"0,1"`，不传默认 `0`；`includeContentDeleted` 为布尔值，默认 `false`，在返回根数组或 `data` 数组时过滤 `contentDeleted=true`；其他响应结构或解析失败可能原样返回，不能据此保证绝无此类评论。用户要看这类评论时传 `true`。添加用 `addDidocInlineComment(resourceId, appId=4, quote, text)`，`quote` 须完整出现在同一个段落或块内；回复用 `replyDidocInlineComment(resourceId, appId=4, commentId, text, replyUser?)`，`commentId` 来自查询或添加结果，`replyUser` 可选（被回复人 ldap）。写入身份是当前登录用户，不要传评论人 username。
- 服务端自行取得当前用户的 Didoc `accessToken`，不要让用户提供 Bearer Token
- 新增评论是协作写操作；内容可能影响他人时，先确认意图再执行
- 查询评论后，明确列出评论人、内容和时间

### 页面协作成员

- 协作成员工具只支持知识库页面，不支持普通 Cooper 协作文档
- 查询时，只有需要过滤时才追加 keyword
- 添加时，role 取值：`PAGE_MEMBER`（可编辑）或 `PAGE_READ_MEMBER`（只读）
- 是否发通知默认为 true；用户未提及时保留默认值
- ⚠️ `addKnowledgePageCooperators` 仅用于新增；修改已有个人协作者角色需先查询关系 `id` 和 `orgMemberId`，再使用 `updateKnowledgePageCooperatorRole`。群组/继承权限不能用该工具直接修改。
- ⚠️ **`addKnowledgePageCooperators` 是"静默部分失败"语义**，顶层 `success:true` **不代表实际加成功**：
  - 必须检查返回的 `data.checkResult.validInvitees`（实际加成功的用户）
  - `invalidInvitees`（不存在的 ldap）、`leaveInvitees`（已离职）、`repeatInvitees`（已是成员）都不算成功
  - 推荐策略：若 `validInvitees.length < 入参 invitees 数量`，警告用户哪些没加上
  - 同样语义：`addCooperDocumentCooperators` 也建议检查 `data.checkResult`，不要只看顶层 `success`

### 分享链接

- 支持知识库页面（传 pageId 即可），走 metis 独立实现，与 `cooper-space` 里 Cooper 文档/文件的分享链接接口不是同一套后端逻辑，字段含义以本节为准，不要混用
- ⚠️ **需要该页面的管理权限（MANAGE_PAGE_MEMBER）**，仅有编辑/读取权限不足以设置分享链接（无论开启、修改还是关闭）；权限不足时工具会直接拒绝，不要建议用户绕过
- ⚠️ **知识库表格（`docType=DK_SHEET`）不支持设置分享链接**，会被拒绝；不要承诺或重试绕过
- `linkSelectType`：0=关闭分享链接（仅协作者可访问），1=开启
- 修改已存在的分享（切换 Secret/Public、改权限、改有效期或关闭）前，必须先调用"查询知识库页面分享链接"工具获取 `invite_link_id`，再传入设置工具；首次开启分享（从未配置过）不传 `inviteLinkId`
- `accessType` 开启时必填，仅支持 `Secret`（需密码访问，需同时传 `password`，6 位数字字符串）或 `Public`（所有人可访问）
- `permission` 权限位（经实测确认）：`1`=只读（默认），`34`=编辑+下载，可按位相加，与 `cooper-space` 协作成员的权限位定义一致
- `expiration` 有效期（经实测确认）：`1`=永久、`2`=1个月、`3`=1周（服务端默认）、`4`=1天
- `joinAsCollaborator`（可选，布尔）：通过分享链接访问的人是否自动加入协作者，默认 `true`（自动加入）；对应网关字段 `accessRole`（经实测确认：0=加入，1=不加入），工具内部自动转换，无需用户直接传 `accessRole`
- 从未开启过分享时直接调用关闭（`linkSelectType=0` 且未提供 `inviteLinkId`）会被工具判定为无操作，直接返回提示，不会报错

## 跨域切换

- 用户要创建知识页面 → 切到 `cooper-doc`
- 用户要按关键词搜索或定位内容 → 切到 `cooper-doc`
- 用户要读取知识页面正文 → 切到 `cooper-doc`（使用读取内容工具，appId=4）
- 用户要管理普通协作文档协作成员 → 切到 `cooper-space`

## 输出要求

- 创建知识库后，必须返回 knowledgeId 和访问 URL
- 页面操作后，说明操作的 pageId 和结果
- 协作成员操作后，明确说明目标 resourceId 和成员变更内容
- 分享链接操作后，明确说明目标 pageId、开启/关闭状态、accessType（如有）及有效期；开启 Secret 分享时不要在对话中回显除密码本身以外的额外信息
- 不支持的操作直接说明边界，不要虚构替代方案
