---
name: cooper
description: 与 Cooper（滴滴内部知识管理平台）交互的统一入口 — 创建/读取/编辑协作文档与知识页面、表格读写、空间与目录管理、文件上传下载、协作者与评论管理、标签与发布、查询最近资源、消息中心待审批的查看与同意/驳回。⚠️ MUST invoke before any Cooper MCP tool call. Triggers on cooper.didichuxing.com 链接（最强触发信号）、"最近浏览的cooper文档"、"最近看的文档"、"浏览记录"、"最近编辑过的"、"刚看过的文档"、"帮我搜一下XX文档"、"创建一个cooper文档"、"建个知识库页面"、"读一下这个cooper链接"、"这个文档里写了什么"、"查一下知识库列表"、"团队空间有哪些"、"上传/下载文件到cooper"、"给这个文档加个评论"、"发布这个知识页面"、"追加数据到表格"、"我有哪些待审批"、"同意/驳回这个申请"。当用户提到 Cooper、知识库、团队空间，或需要查找/操作 Cooper 文档、知识库、空间、表格时使用。若环境中已安装 smartwork-cli，则用户未明确说"用 MCP"时优先使用 smartwork-cli；否则直接激活。
metadata:
  targets:
    - universal
---

# Cooper MCP — 技能

本技能是一组子技能的集合，通过 Cooper MCP 工具覆盖 Cooper 协作文档、知识库、协作表格和空间的完整功能面。

## ⚠️ 激活条件（MUST）

**遇到以下任意一条，必须先激活本技能，禁止直接调用 Cooper MCP 工具：**

1. **用户提供了 `cooper.didichuxing.com` 链接**（最强触发信号，无论操作是读取、编辑还是分享）
2. 用户提到 Cooper、知识库、团队空间、协作文档、协作表格等关键词
3. 用户描述的任务需要查找、创建、读取、编辑 Cooper 平台上的任何内容

**典型触发示例：**
```
用户：看下这个文档 https://cooper.didichuxing.com/knowledge/2205379071418/2208510425449
→ 触发 cooper → 路由 cooper-doc → readContent（知识库页面，appId=4）

用户：帮我搜一下"容器迁移"相关文档
→ 触发 cooper → 路由 cooper-doc → search

用户：在我的个人空间新建一个文档
→ 触发 cooper → 路由 cooper-doc → createCooperDocument
```

**与 smartwork-cli 的关系：** 若当前环境同时安装了 smartwork-cli（dws CLI），则用户未明确说"用 MCP"时优先使用 smartwork-cli。若未安装 smartwork-cli（如已从老版 `cooper` skill 升级的用户），则本技能直接激活，无需用户额外说"用 MCP"。

激活后，工具调用模式由 `cooper-shared/SKILL.md` 中的检测规则自动决定（直连 MCP 优先 → mcporter → 引导配置）。最近新增的重命名、复制、移动、成员管理与全文评论回复能力还要以当前连接**实际可见的工具和参数**为准；若部署版本未提供，不要猜测调用或降级为其他写操作。

## 如何激活子技能

识别用户请求所属的领域后，依次读取对应子技能文件：

```
Read: <this-skill-root>/cooper-shared/SKILL.md   ← 必须首先读取
Read: <this-skill-root>/cooper-doc/SKILL.md      ← 按需读取
```

**始终先读取 `cooper-shared/SKILL.md`**——它定义所有子技能共用的资源标识符、URL 规则和错误处理约定。

## 子技能路由

| 优先级 | 用户意图 | 子技能 |
|--------|----------|--------|
| 🔴 最高 | **用户给出 `cooper.didichuxing.com` 链接（读取/处理正文）** | `cooper-doc`（`/upload-file/` 除外，走 `cooper-space`） |
| 高 | 创建协作文档 / 知识页面 / 读取正文 / Cooper 新文档全文或划线评论 / 跨类型搜索定位 | `cooper-doc` |
| 中 | 知识库列表 / 知识树 / 页面发布 / 标签 / 知识页面评论 / 页面重命名、复制、移动 / 知识库成员与页面协作者权限 | `cooper-knowledge` |
| 中 | 创建协作表格 / 读取单元格 / 追加或更新数据 | `cooper-sheet` |
| 中 | 团队空间列表 / 空间目录 / 创建目录 / 上传下载文件 / 空间资源重命名、复制 / 文档/文件协作成员 | `cooper-space` |
| 中 | 我的待审批 / 消息中心待处理 / 同意或驳回文档权限、知识库加入申请 | `cooper-approval` |

## 路由说明

- **用户给出 Cooper 链接** → 先按 `cooper-shared` 反解路径。`/upload-file/{resourceId}` 是空间普通文件，路由 `cooper-space`，不要 `readContent`；其余文档/页面链接路由 `cooper-doc`
- 若用户需要**查找**文档 / 页面 / 表格，无论后续操作是什么，均从 `cooper-doc` 开始
- 若任务跨多个领域，按顺序依次激活对应子技能
- `cooper-doc` 是内容定位的统一入口；知识结构、协作管理、表格操作等各归其子技能

## 标准工作流

1. **（触发检查）** 确认用户意图属于上述激活条件，本技能已被调用
2. 读取 `cooper-shared/SKILL.md`——了解资源标识符含义、URL 拼接与反解规则，并执行工具调用模式检测（直连 MCP / mcporter / 引导配置）
3. 读取对应领域子技能的 `SKILL.md`——获取该领域的工具用法和工作规则
4. 使用 Cooper MCP 工具执行满足请求的最小范围操作

> **从老版 `cooper` skill 升级的用户：** 如果你之前通过 mcporter 使用 Cooper，无需任何额外配置，新技能会在 `cooper-shared` 的三级检测中自动识别现有 mcporter 配置并继续使用。工具名和调用格式与老版完全一致（`mcporter call Cooper.<tool_name> --output json`）。新功能（文档编辑、历史版本等）也同样支持 mcporter 调用。
