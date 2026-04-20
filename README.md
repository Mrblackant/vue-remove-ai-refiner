# Vue Business Code Refiner

一个面向 **Vue 项目业务代码精修** 的 Skill。

它不是简单套用通用规范，而是先从你过去 **明确是手写** 的 Vue 项目里学习稳定风格，再把这套风格沉淀成可复用的 **profile + rules**，然后用于目标项目的 **规划、patch、直改、复检**。

---

## 这版能做什么

### 1. 学习你的历史手写风格
支持从 **一个或多个** 历史 Vue 项目中学习：

- `.vue`
- `.js`
- `.ts`
- `.css`
- `.scss`

重点学习这些维度：

- `.vue` 文件块顺序
- 命名习惯
- 模板层复杂度与条件下沉习惯
- Options API / Composition API 组织方式
- 注释密度与注释目的
- CSS / SCSS 命名、嵌套、状态类与块级组织方式
- 业务表达更偏“线性流程”还是“细碎抽象”

### 2. 生成可复用的风格画像
Skill 会生成：

```text
.style-profile/
├── style-profile.json
├── style-profile.md
├── rewrite-rules.json
├── rewrite-rules.md
├── compatibility.json
└── compatibility-report.md
```

### 3. 按 profile 规划目标项目
会生成：

```text
style-driven-plan.md
style-driven-plan.json
```

规划会细到每个文件，包括：

- 文件角色
- 优先级
- 当前问题
- 可应用的风格规则
- 具体改造动作
- 风险提示
- 验证建议

### 4. 按 profile 做 patch 或低风险直改
这版增强了 `apply_refactor.py`：

- 支持读取 `style-profile`、`rewrite-rules`、`style-driven-plan`
- 能按目标文件的角色和上下文做更稳的低风险命名收敛
- 会删除明显复述型注释
- 会整理 import 与主体逻辑间空行
- 会对过长模板内联事件做保守收敛
- 会生成每个文件的改造报告

产物：

```text
apply-refactor-report.jsonl
```

### 5. 做 style-fit + 逻辑风险复检
会生成：

```text
style-driven-recheck.md
```

---

## 核心约束

这个 Skill 必须始终遵守：

- 不改业务逻辑
- 不改页面交互
- 不改接口协议
- 不改整体架构
- 不做大规模目录迁移
- 不把项目强行改造成一套通用模板风格
- 学习风格，但不继承样本里的明显脏代码、历史兼容 hack 或低质量包袱

它只做这些层面的改造：

- 命名
- 条件表达
- 模板薄化
- 组件内部组织
- 注释密度治理
- CSS / SCSS 组织与嵌套
- 小范围重复逻辑收敛
- 与历史手写风格的贴合

---

## 最推荐的使用方式：VS Code + Codex

### 推荐目录结构

```text
your-project/
├── AGENTS.md
├── vue-business-code-refiner/
│   ├── SKILL.md
│   ├── README.md
│   ├── scripts/
│   └── references/
├── old-handwritten-project-a/
├── old-handwritten-project-b/
└── target-project/
```

### 推荐的 `AGENTS.md`

在项目根目录放一个 `AGENTS.md`：

```md
当任务涉及 Vue 业务代码精修、历史手写风格学习、style profile 生成、按 profile 改造目标项目时，优先按 ./vue-business-code-refiner/SKILL.md 执行。
必须先学习 profile，再规划，再实施，再复检。
不得改变业务逻辑、交互、接口协议或整体架构。
```

### 最短提示词

#### 先学习历史风格

```text
请读取 ./vue-business-code-refiner/SKILL.md，先学习 old-handwritten-project-a 和 old-handwritten-project-b 的手写风格，生成可复用的 style-profile 和 rewrite-rules。
```

#### 再输出目标项目的分文件计划

```text
请基于已有 style-profile，分析 target-project，输出尽可能详细的分文件实施计划，不要直接改代码。
```

#### 再 patch 高风险文件

```text
请基于已有 style-profile，先用 patch 模式处理 target-project 中的 P0 和 P1 文件，并说明每个文件应用了哪些风格规则。
```

#### 最后复检

```text
请对照 style-profile 复检 target-project，输出风格贴合度、剩余偏差和建议人工验证点。
```

---

## 能不能直接让 AI 读取 `SKILL.md` 然后执行

可以。

例如：

```text
请读取 ./vue-business-code-refiner/SKILL.md，然后按里面的流程执行。先学习历史项目风格，再规划 target-project，不要直接改文件。
```

但更稳的做法仍然是：

1. 把 Skill 放进仓库
2. 在项目根目录放 `AGENTS.md`
3. 再让 AI 按 `AGENTS.md + SKILL.md` 执行

一句话总结：

- **临时试跑**：可以直接让 AI 读 `SKILL.md`
- **团队长期使用**：建议 `AGENTS.md + SKILL.md`

---

## 典型工作流

### Workflow 1：风格学习

输入：一个或多个历史手写项目。

目标：学习稳定风格，而不是把历史代码当模板照搬。

### Workflow 2：风格驱动规划

输入：

- 已存在的 `style-profile`
- 一个目标项目

目标：输出详细分文件计划，不直接改文件。

### Workflow 3：风格驱动实施

支持两种模式：

#### patch 模式
先生成 diff，适合：

- 核心页面
- 表单主流程
- 权限页面
- 多 watch / computed 联动文件

#### write 模式
直接改低风险文件，适合：

- 次要业务组件
- 表达层简单的业务页面
- 样式整理文件

### Workflow 4：风格驱动复检

目标：

- 检查风格贴合度
- 检查剩余偏差
- 检查逻辑边界风险
- 给出人工回归建议

---

## 主要脚本说明

### `scripts/detect_stack.py`
识别目标项目技术栈：

- Vue 版本
- JS / TS
- Options / Composition / Mixed
- 状态管理
- 构建工具
- UI 库

### `scripts/classify_files.py`
识别业务代码候选文件，并输出：

- 文件角色
- 优先级
- 原因
- 评分

### `scripts/learn_style_profile.py`
从多个历史项目学习风格，输出：

- `style-profile.json`
- `style-profile.md`

### `scripts/build_style_rules.py`
把风格画像转成：

- 强规则
- 中规则
- 弱偏好
- 禁忌模式

### `scripts/map_style_compatibility.py`
比较样本项目风格与目标项目技术栈，输出：

- compatibility level
- 可安全迁移项
- 需要谨慎迁移项

### `scripts/build_plan.py`
基于分类结果、rules 和 compatibility 生成：

- `style-driven-plan.md`
- `style-driven-plan.json`

### `scripts/apply_refactor.py`
增强版改写器。

#### 当前能力
- 读取 rules / profile / plan
- 做更稳的局部命名改造
- 删除明显复述型注释
- 收敛部分模板内联事件
- 输出逐文件改造报告

#### 当前定位
它仍然是 **低风险、保守型** 自动改写器。

它适合做：
- patch 预处理
- 低风险文件直改
- 大改前的第一轮粗整理

它不应该直接承担：
- 大规模结构重构
- 深层业务逻辑拆分
- watch / lifecycle 大迁移
- 复杂模板逻辑重建

### `scripts/recheck_project.py`
输出：

- 剩余明显偏差
- 风格拟合情况
- 高风险文件提醒
- 建议人工验证点

---

## 这版 `apply_refactor.py` 的增强点

相比骨架版，这版新增了：

### 1. profile-aware 命名收敛
会结合：

- 文件路径
- 文件角色
- 样本风格规则
- 局部上下文

对明显空泛命名做更保守的局部重命名，例如：

- `res -> response`
- `list -> items / rows / listData`
- `data -> formData / pageData / payloadData`
- `info -> detailInfo`

### 2. 冗余注释清理
会删除一些明显复述代码的注释，例如：

- `// 获取数据`
- `// 处理数据`
- `// 提交表单`
- `// 初始化`

### 3. 模板内联事件收敛
对过长内联事件做保守收敛，但会在报告里提醒你人工确认。

### 4. 逐文件报告
每次执行会生成：

```text
apply-refactor-report.jsonl
```

字段包括：

- `changed`
- `applied_rules`
- `renames`
- `manual_followups`
- `high_risk`

这很适合团队做二次 review。

---

## 一套推荐命令顺序

> 下面是脚本层面的最小命令示例。你可以直接让 AI 按 `SKILL.md` 自动调用，也可以自己手动执行。

### 1）识别目标项目技术栈

```bash
python scripts/detect_stack.py ./target-project > ./target-project/target-stack.json
```

### 2）学习历史手写风格

```bash
python scripts/learn_style_profile.py ./old-handwritten-project-a ./old-handwritten-project-b --output-dir ./target-project/.style-profile
```

### 3）生成改写规则

```bash
python scripts/build_style_rules.py ./target-project/.style-profile/style-profile.json
```

### 4）识别目标项目业务代码

```bash
python scripts/classify_files.py ./target-project --output ./target-project/classified.json
```

### 5）兼容性判断

```bash
python scripts/map_style_compatibility.py ./target-project/.style-profile/style-profile.json ./target-project/target-stack.json --output-dir ./target-project/.style-profile
```

### 6）生成详细分文件计划

```bash
python scripts/build_plan.py ./target-project/classified.json ./target-project/.style-profile/rewrite-rules.json ./target-project/.style-profile/compatibility.json --output-md ./target-project/style-driven-plan.md --output-json ./target-project/style-driven-plan.json
```

### 7）先 patch 高风险文件

```bash
python scripts/apply_refactor.py patch ./target-project/src/views/Example.vue --rules ./target-project/.style-profile/rewrite-rules.json --profile ./target-project/.style-profile/style-profile.json --plan ./target-project/style-driven-plan.json --report-file ./target-project/apply-refactor-report.jsonl
```

### 8）再写回低风险文件

```bash
python scripts/apply_refactor.py write ./target-project/src/components/LowRisk.vue --rules ./target-project/.style-profile/rewrite-rules.json --profile ./target-project/.style-profile/style-profile.json --plan ./target-project/style-driven-plan.json --report-file ./target-project/apply-refactor-report.jsonl
```

### 9）最后复检

```bash
python scripts/recheck_project.py ./target-project ./target-project/.style-profile/style-profile.json --output ./target-project/style-driven-recheck.md
```

---

## 最推荐的团队使用方式

### 第一步：先学习 profile
沉淀一份团队认可的手写风格画像。

### 第二步：先规划，不改代码
先看计划和风险，避免直接全量重写。

### 第三步：核心文件先 patch
先让人 review diff。

### 第四步：低风险文件再 write
控制改动范围。

### 第五步：统一复检
确认风格贴合度与关键逻辑边界。

---

## 当前已知边界

这版虽然比骨架版强很多，但仍然是 **保守、渐进** 的实现。

它现在还不追求这些能力：

- AST 级别的深度安全重构
- 复杂模板条件自动下沉成 script 具名表达式
- 深层 watch / computed / lifecycle 重组
- 大规模 SCSS 结构重排
- 跨文件风格统一重命名

如果你下一步要继续增强，最值得做的是：

1. AST 级 JS / Vue script 改写
2. 更强的 template 条件提取器
3. 更强的 SCSS 块级重排器
4. 更细的“按样本项目权重学习”能力
5. 更强的 patch 解释器

---

## 最后结论

这个 Skill 的最佳用法不是“一次性全改”，而是：

1. 先学习你的历史手写风格
2. 生成 profile + rules
3. 先做详细计划
4. 高风险文件先 patch
5. 低风险文件再 write
6. 最后统一复检

这样既能尽量贴近你的真实手写风格，也更容易控制风险。
