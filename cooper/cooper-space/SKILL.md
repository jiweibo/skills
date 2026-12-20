---
name: cooper-space
description: Cooper MCP 的协作空间技能。用于通过 MCP 工具列出团队空间、浏览空间目录、创建目录、上传下载文件，以及管理 Cooper 空间下文档/文件的协作成员（协作文档、协作表格、普通文件均支持）。当任务重点是"团队空间列表""确认 spaceId""目录结构""文件收发"或"文档/文件协作成员"时使用；如果只是先按关键词或最近记录找资源，先切到 cooper-doc。
---

# Cooper MCP — Space

## CRITICAL

开始前必须先读取 [`../cooper-shared/SKILL.md`](../cooper-shared/SKILL.md)。

如果目标不是存储语义或文档/文件协作成员管理，应立即切换：

- 协作文档新建、读取：使用 `cooper-doc`
- 协作表格读写：使用 `cooper-sheet`
- 知识库、知识页面协作成员、标签、评论：使用 `cooper-knowledge`；空间新文档全文评论使用 `cooper-doc`

## 能力范围

**支持：**
- 列出团队空间（按归属筛选）
- 浏览个人或团队空间目录
- 创建目录
- 上传文件到空间（Base64 直传）
- 下载空间文件
- 查询 Cooper 空间文档/文件协作成员（协作文档、协作表格、普通文件均支持，经实测验证）
- 添加 Cooper 空间文档/文件协作成员（协作文档、协作表格、普通文件均支持，经实测验证）
- 在团队空间创建协作文档或协作表格
- 查询/设置 Cooper 资源分享链接（协作文档、协作表格、普通文件均支持）
- 查询团队空间动态（文件下载、更新、删除等）
- 重命名空间文档、文件或文件夹；提交空间资源复制任务并查询复制结果

**不支持（请勿承诺）：**
- 空间资源移动、删除（新增的 `moveKnowledgePage` 仅适用于知识库页面）
- 容量查询
- 知识页面的协作成员管理（走专门的 `addKnowledgePageCooperator`，见 `cooper-knowledge`）
- 向外部团队空间（cooperate_type=IN_OUT）创建协作文档

## 快捷入口

| 用户意图 | 操作 |
|----------|------|
| 列出团队空间或确认 spaceId | 使用"获取团队空间列表"工具 |
| 浏览空间目录 | 使用"获取 Cooper 空间目录"工具，指定 spaceId、parentId |
| 创建目录 | 使用"在 Cooper 空间创建文件夹"工具 |
| 上传文件 | 使用"上传文件到 Cooper 空间"工具（`uploadFileToCooperSpace`） |
| 下载文件 | 使用"下载 Cooper 空间文件"工具 |
| 在空间创建协作文档 | 使用"创建 Cooper 文档"工具（指定 spaceId、parentId）|
| 在空间创建协作表格 | 使用"创建 Cooper 表格"工具（指定 spaceId、parentId）|
| 查询文档/文件协作成员 | 使用"查询 Cooper 文档协作者"工具（协作文档、协作表格、普通文件均可传其 resourceId） |
| 添加文档/文件协作成员 | 使用"给 Cooper 文档添加协作者"工具（协作文档、协作表格、普通文件均可传其 resourceId） |
| 查询分享链接 | 使用"查询 Cooper 资源分享链接"工具（`getCooperResourceShareLink`） |
| 设置分享链接 | 使用"设置 Cooper 资源分享链接"工具（`setCooperResourceShareLink`） |
| 重命名空间资源 | `renameCooperResource(resourceId, name)`：适用于空间文档、上传文件和文件夹 |
| 复制空间资源 | `copyCooperResources(resourceIds, toSpaceId, toParentId)`：提交任务；再用 `getCopyTaskResult(taskId, appId=2)` 查新资源 ID |
| 查看复制进度 | `getCooperCopyProgress(fileProgressId)` 仅返回计数，不能确认复制成功 |
| 查看团队空间动态 | `getCooperSpaceDynamic(spaceId, pageSize?, pageNum?)` |

## 工作规则

### 确认团队空间

- 用户按名称提到团队空间时，先列出团队空间确认 spaceId
- 用户未明确说"我拥有的"还是"我参与的"时，同时查询两种类型（type=1 和 type=2），去重后展示
- 个人空间固定 spaceId=0，不需要查询
- ⚠️ **外部团队空间**（返回结果中 `cooperate_type` = `IN_OUT` 的空间）：创建协作文档会被拒绝；上传文件也仅允许特定格式（文档、图片、音视频等）。遇到此类空间时先向用户说明限制。

### 目录操作

- 创建目录前，如果父目录可能已存在，先用目录工具检查，避免重复创建
- parentId=0 表示根目录
- 创建后返回新目录的 resourceId 和路径

**`getCooperSpaceDirectory` 返回字段释义：**

每个 item 关键字段：

| 字段 | 含义 |
|------|------|
| `id` | resourceId（注意字段名是 `id` 而不是 `resourceId`） |
| `type` | **数字编码**：0=普通文件，1=目录，2=协作表格，8=新版文档 |
| `space_resource_type` | 字符串类型，如 `DIR` / `FILE` / `SHIMO2_EXCEL` / `NEWDOC`，**判断资源类型推荐用这个字段** |
| `display_name` | 文件/目录名 |
| `has_child` | 是否有子项（目录可继续展开） |
| `parent_id` | 父目录 ID（`0` = 空间根目录） |

⚠️ 字段命名蛇形（`space_resource_type`、`display_name`）与驼峰（`permission`）混用，解析时注意。

### 重命名与复制空间资源

- `renameCooperResource` 的 `resourceId` 是空间资源 ID（`appId=2`），不是知识库 `pageId`；`name` 不可为空。业务端依资源类型校验权限和名称限制。先定位目标、确认新名称，失败时保留真实业务错误，不能一律解释为重名。
- `copyCooperResources` 接受 1–100 个源资源 ID 的**字符串数组** `resourceIds`，目标 `toSpaceId`（`0` 表示个人空间）、`toParentId`（`0` 表示空间根目录）也是 ID 字符串。确认源和目标并检查是否已有同名资源；不支持知识库与空间互转或整库克隆。
- 复制提交的 `accepted` 仅表示已受理，返回的 `taskIds`/单个 `taskId` 用于 `getCopyTaskResult(taskId, appId=2)` 查询各项真实 `sourceResourceId` / `newResourceId`。`pending` 继续查；`unknown`、过期或超时不得自动重交复制任务。只有查得 `succeeded` 且新 ID 有效，才可报告该顶层副本；`scope=top_level`、`subtreeStatus=unknown` 时不能宣称整个目录子树完成。复制权限与内容按业务层语义处理，不承诺与原资源完全一致。
- `getCooperCopyProgress(fileProgressId)` 中的 `fileProgressId` 取自复制提交结果；`copySize/totalSize` 是计数，不是完成状态或新资源映射。即使两者相等（包括均为零）也不能据此宣称成功；必要时回读目标目录核实。复制结果查询失败不等于任务失败。

### 上传文件

- 上传必须有真实文件内容和明确的目标目录（spaceId + parentId）
- 使用"上传文件到 Cooper 空间"工具（`uploadFileToCooperSpace`），以 Base64 编码传递文件字节。服务端会：
  - 自动校验空间容量配额；若剩余空间不足，直接返回错误
  - 自动检测同名文件：若目标目录已有同名文件，将复用该 resourceId 更新文件；否则自动在文件名后追加 `(1)`、`(2)` 等后缀避免重名
  - 分片上传（< 64MB 不分片，≥ 64MB 按 32MB 分片）并在服务端完成组合
  - 不支持向**外部团队空间**（cooperate_type=IN_OUT）上传除文档/图片/音视频等指定格式以外的文件
- 上传成功后必须返回文件自身 URL：优先用工具结果里的 `url`（`uploadFileToCooperSpace` / `createLargeFileUploadTask` 都会带 `resourceId` 和 `url`）。没有 `url` 时按 cooper-shared 的 `FILE` 规则用 resourceId 拼接。不要用空间首页或父目录链接代替。
- 如果用户真正要的是"读取文档正文"，不要走上传下载，改用 `cooper-doc` 的读取工具

#### `fileContentBase64` 获取方式

⚠️ **严禁让模型凭空生成 `fileContentBase64`**：模型无法获知本地文件真实内容，生成的内容是幻觉，上传后文件必然损坏，且长串 Base64 白白消耗大量 token。

**正确做法**：通过 Bash 工具执行系统命令读取本地文件，将输出直接作为参数值。按操作系统选择对应命令：

| 操作系统 | 命令 |
|----------|------|
| macOS | `base64 -i /path/to/file` |
| Linux | `base64 -w 0 /path/to/file` |
| Windows（PowerShell） | `[Convert]::ToBase64String([IO.File]::ReadAllBytes('C:\path\to\file'))` |

> `-w 0`（Linux）和 `-i`（macOS）均用于禁止输出换行符，确保得到连续的单行 Base64 字符串。Windows PowerShell 的 `ReadAllBytes` 方法天然不换行。

**典型步骤：**
1. 用户提供本地文件路径
2. 用 Bash 工具执行上述命令，得到 Base64 字符串
3. 将字符串填入 `fileContentBase64`，`fileName` 填写原文件名，调用工具上传

### 下载文件

- 下载必须有准确的 resourceId 和 spaceId
- ⚠️ **`downloadCooperFile` 返回的是带签名的临时下载 URL**，不是文件内容字节；URL 含 `expired` 参数有时效（实测约 3 天），拿到后需再发一次 HTTP GET 才能取到真实内容
- 如果用户要的是协作文档正文，不要下载文件字节，切到 `cooper-doc` 用 `readContent` 工具

### 文档/文件协作成员

- 支持 Cooper 空间下的协作文档、协作表格、普通文件（经实测验证，传各自 resourceId 即可）；知识页面走专门的 `addKnowledgePageCooperator`，不支持本工具（勿用本工具承诺）
- 查询时，只有需要过滤时才追加 keyword
- 添加时，permission 是权限位（可按位相加）：
  - `1`：只读
  - `2`：编辑
  - `32`：下载
  - 例如 `34` = 编辑 + 下载
- 是否发通知默认为 true；用户未提及时保留默认值
- ⚠️ **不支持修改已有协作者的权限**；如需变更权限，请告知用户到 Cooper 页面手动调整
- 用户要管理知识页面协作成员 → 切到 `cooper-knowledge`

### 空间动态

- `getCooperSpaceDynamic(spaceId, pageSize?, pageNum?)`：`pageNum` 从 0 开始，`pageSize` 默认 33；返回空间内文件下载、更新、删除等动态。
- `operationTime` 是这条动态发生的时间，`resourceLastModified`（epoch 毫秒）是该资源**当前**的最后修改时间，`resourceLastModifiedByMemberId` 是最后修改人组织成员 ID，两个时间可能不同，不要混用。
- 每次只为前若干个不同资源补充最后修改时间，其余用 `resourceLastModifiedMissingReason` 标注：`OVER_LIMIT` 超出上限、`RESOURCE_DELETED` 已删除、`DETAIL_UNAVAILABLE` 未查到或查询失败。时间不做时区转换。

### 分享链接

- 支持 Cooper 空间下的协作文档、协作表格、普通文件（传各自 resourceId 即可）
- ⚠️ **需要该资源的管理权限（所有者或管理员）**，仅有编辑/读取权限不足以设置分享链接（无论开启、修改还是关闭）；权限不足时工具会直接拒绝，不要建议用户绕过
- ⚠️ **外部团队空间（`cooperate_type=IN_OUT`）的资源有两条独立限制**，命中任一条都会被拒绝：(1) 不支持 `accessType=Public`（所有人可访问），只能用 `Secret`；(2) 不支持将 `expiration` 设为 `1`（永久有效），无论 accessType 是 Public 还是 Secret 都不允许永久
- `linkSelectType`：0=关闭分享链接（仅协作者可访问），1=开启
- 修改已存在的分享（切换 Secret/Public、改权限、改有效期或关闭）前，必须先调用"查询 Cooper 资源分享链接"工具获取 `inviteLinkId`，再传入设置工具；首次开启分享（从未配置过）不传 `inviteLinkId`
- `accessType` 仅支持 `Secret`（需密码访问，需同时传 `password`，6 位数字字符串）或 `Public`（所有人可访问），开启时必填
- `permission` 权限位（可选）：`1`=查看（必选/默认），`2`=编辑，`32`=下载，可按位相加（如 `3`=查看+编辑，`33`=查看+下载，`35`=查看+编辑+下载）
- `expiration` 有效期（可选）：`1`=永久，`2`=1个月，`3`=1周（服务端默认），`4`=1天
- `joinAsCollaborator`（可选，布尔）：通过分享链接访问的人是否自动加入协作者，默认 `true`（自动加入）；对应网关字段 `accessRole`（经实测确认：0=加入，1=不加入），工具内部自动转换，无需用户直接传 `accessRole`
- 从未开启过分享时直接调用关闭（`linkSelectType=0` 且未提供 `inviteLinkId`）会被工具判定为无操作，直接返回提示，不会报错

## 团队空间 URL

`https://cooper.didichuxing.com/team-file/{teamId}/home`

查询团队空间后，每条记录都要附上此格式的可点击访问链接。

## 跨域切换

- 用户要创建协作文档 → 切到 `cooper-doc`
- 用户要读取文档正文 → 切到 `cooper-doc`
- 用户要操作协作表格 → 切到 `cooper-sheet`
- 用户要管理知识页面协作成员 → 切到 `cooper-knowledge`
- 用户要按关键词找资源 → 先切到 `cooper-doc` 搜索定位

## 输出要求

- 团队空间列表：每条记录附上 spaceId/teamId 和访问 URL
- 目录操作：返回操作后的 spaceId、parentId 和 resourceId；普通文件按 cooper-shared 的 `FILE` 规则给出文件自身 URL
- 上传文件：必须给出 `resourceId` 和文件自身 `url`（`https://cooper.didichuxing.com/upload-file/{resourceId}`），不要用 `team-file/{spaceId}` 或父目录链接
- 协作成员操作：明确说明目标 resourceId 及成员变更内容
- 分享链接操作：明确说明目标 resourceId、开启/关闭状态、accessType（如有）；开启 Secret 分享时不要在对话中回显完整密码明文以外的额外信息
- 重命名与复制：分别报告新名称、源/目标 ID、任务 ID 和已验证的新资源 ID；`accepted`、计数完成与顶层副本完成须区分，不能虚构整个子树成功
- 不支持的操作直接说明边界
