---
name: cooper-sheet
description: Cooper MCP 的协作表格技能。用于通过 MCP 工具创建协作表格、读取单元格区域、向表格追加数据。当任务重点是"创建表格""表格内容""单元格范围""追加数据"时使用；如果只是先按关键词或最近记录找表格，先切到 cooper-doc。
---

# Cooper MCP — Sheet

## CRITICAL

开始前必须先读取 [`../cooper-shared/SKILL.md`](../cooper-shared/SKILL.md)。

如果目标不是表格操作，应立即切换：

- 协作文档或知识页面正文：使用 `cooper-doc`
- 知识树、标签、评论、发布：使用 `cooper-knowledge`
- 空间目录、文件操作：使用 `cooper-space`

## 能力范围

**支持：**
- 创建协作表格
- 读取表格内容（支持指定单元格范围）
- 向表格追加二维字符串数据

**不支持（请勿承诺）：**
- 公式变更
- 工作表结构调整（新增 / 删除 / 重命名工作表，除追加时的 newSheet 外）
- 导入导出
- 单元格格式设置

## 快捷入口

| 用户意图 | 操作 |
|----------|------|
| 创建协作表格 | 使用"创建 Cooper 表格"工具，指定 spaceId、parentId |
| 读取表格内容或指定单元格区域 | 使用"读取内容"工具，指定 resourceId，appId=2，按需传 range |
| 向表格追加数据 | 使用"向 Cooper 表格追加数据"工具，指定 resourceId、range、content |

## 工作规则

### 创建表格

- spaceId=0 为个人空间，正整数为团队空间
- parentId=0 为根目录
- 不传 name 时服务端使用默认标题
- ⚠️ **返回同时包含 `docId` 和 `resourceId` 两个不同 ID**，后续所有读写操作（readContent / appendSheetData）**必须使用 `resourceId`**，不要使用 `docId`，用错会报找不到资源
- 创建后必须返回 resourceId 和访问 URL：`https://cooper.didichuxing.com/docs2/sheet/{resourceId}`
- 如需写入初始数据，先创建拿到 resourceId，再用追加工具写入

### 读取表格

- 已知 resourceId 时，直接使用读取内容工具，appId=2
- 需要指定范围时，传 range 参数，格式：`{工作表名}!{单元格范围}`，例如 `工作表1!A1:B10`
- ⚠️ **中文 Cooper 环境的默认工作表名是 `工作表1`，不是 `Sheet1`**；不确定时**先不带 range 调读取工具**，服务端会在错误信息里把可用工作表名告诉你
- 报错 `工作表 'Sheet1' 不存在` 时，根因 99% 是工作表名误用了英文 `Sheet1`，改成 `工作表1` 即可
- 数字单元格返回 number 类型，处理时注意类型转换

### 追加数据

- content 必须是二维字符串数组的 JSON 格式，例如 `[["a","b"],["c","123"]]`（数组中每个值必须为字符串）
- range 格式同样使用实际工作表名：`工作表1!A1`（不要写 `Sheet1!A1`）
- range 指定追加起始位置，数据将从该位置后面追加
- 只有用户明确要新建工作表时，才使用新建工作表参数
- ⚠️ 成功时返回纯字符串 `"写入成功"`，不是结构化 JSON；只要不含"失败"/"错误"字样即视为成功

### 定位表格

- 只有标题或关键词时，先切到 `cooper-doc` 使用搜索工具定位
- 确认是表格资源后，再回到当前 skill 执行读取或写入

## Cooper 协作表格 Web 链接

- 资源入口（不特指某张工作表）：`https://cooper.didichuxing.com/docs2/sheet/{resourceId}`
- 特指某张工作表时，追加 `?sheetId={sheetId}`，首张默认工作表 sheetId 固定为 `MODOC`
- 默认返回不带 sheetId 的链接；只有用户或场景需要深链到某张工作表时才追加

## 跨域切换

- 用户要的是文档或知识页面正文 → 切到 `cooper-doc`
- 用户要的是空间目录或文件操作 → 切到 `cooper-space`
- 搜索结果不是表格而是普通文档 → 切到 `cooper-doc`

## 输出要求

- 创建表格后，必须返回 resourceId 和访问 URL
- 读取时说明使用的 resourceId 和 range（若有）
- 写入时说明写入的行数 / 范围和结果
- 不支持的写操作直接说明边界
