# humanizer-cs

[English](README.md)

面向 AI 辅助开源协作的可信开发者沟通技能。

`humanizer-cs` 用于修改 GitHub issue、PR 标题和正文、code review comment、review reply、维护者讨论以及工程总结。它先保护技术结论、验证边界、review 严重级别、状态归属、项目术语和仓库政策，再处理语言风格。

项目名中的 `CS` 指 computer science 和软件工程，不是 customer service。

它不是 AI 检测规避工具，也不会通过添加口语、故意制造错误或模仿某位开发者来伪装人工写作。它不虚构测试，不冒充贡献者，不删除项目要求的 AI 辅助披露。

## 为什么需要单独处理

现有 humanizer skills 大多服务于文章、博客、学术文本或 detector score。开发者协作的可信度来自另一组约束：

- issue 需要区分已观察行为、已确认事实和根因假设；
- PR 需要说明契约变化、验证结果和剩余风险；
- review comment 需要明确严重级别、触发路径、影响和证据；
- review reply 需要直接回答技术问题，不能暗示未完成的修改或测试；
- discussion 回复应增加事实、决策、问题或动作，不应把整段讨论重新复述一遍；
- 工程总结需要区分本地完成、maintainer 接受、外部阻塞和下一责任人；
- 中英文转换需要保留标识符、规范性措辞、否定范围和项目统一术语；
- 仓库可能允许 AI 生成代码，却禁止使用 AI 回复 review comment。

完整调研见 [docs/research.md](docs/research.md)。[历史交流语料](docs/corpus-v1.md)从 8 个成熟项目在 2026 年以前的 88 个公开线程中提取了 687 条去标识化派生记录，为不同协作产物的表达边界提供实际数据支持；产品约束和评测模型见 [docs/design.md](docs/design.md)。

## 信任契约

技能按顺序执行三道门：

1. **政策门：**读取目标项目当前的 AI、披露、模板和贡献规则。
2. **技术事实门：**锁定标识符、证据等级、测试结果、严重级别和不确定性。
3. **沟通门：**按照 issue、PR、review、reply、discussion 或工程总结的协作契约组织内容，最后清理低信息量的 AI 表达。

如果项目禁止在目标协作文本中使用 AI，技能会停止，不生成可直接粘贴到上游的候选文本。

## 示例

修改前：

> 整体做得非常好！不过值得注意的是，这里的实现可能会潜在地导致重试方面的问题。是否可以考虑返回这个错误呢？

修改后：

> blocking：`Update` 返回瞬时错误时，这里会丢失重试信号。
>
> `Reconcile` 收到 `nil` 后，队列会遗忘该对象，期望状态可能持续过期，直到新的事件到来。这里需要返回错误，并在控制器测试中覆盖超时路径。

修改后的内容更像可信开发者，不是因为语气更随意，而是因为判断可以被验证。

## 安装

可以通过兼容 Agent Skills 的安装工具安装：

```bash
npx skills add ranxi2001/humanizer-cs
```

也可以手动复制标准 skill 目录：

```bash
cp -R skills/humanizer-cs /path/to/your/skills/
```

运行时入口是 [`skills/humanizer-cs/SKILL.md`](skills/humanizer-cs/SKILL.md)。技能本身是纯 Markdown，不依赖外部 API 或网络服务。

## 使用

```text
使用 $humanizer-cs 修改这个 PR 正文，不要改变测试结论。
使用 $humanizer-cs 的 audit 模式检查这些 review comments。
使用 $humanizer-cs 收紧这份给 manager 的周报总结。
使用 $humanizer-cs 把这个 issue 翻译为中文，并保留 Kubernetes API 术语。
```

当前版本支持英文、简体中文和中英文混合技术文本，覆盖 rewrite、audit、policy-blocked、工程总结、manager-facing status update、中文研究记录、实验报告、故障总结、状态表格，以及增量评论和回复。

## 开发

仓库校验需要 Python 3.11 或更高版本：

```bash
make check
```

刷新 corpus 是可选操作，需要只读 GitHub token；常规校验使用仓库内已提交的派生快照，可以离线运行。

固定模型输出的离线评分入口：

```bash
make evaluate-model MODEL_OUTPUTS=/path/to/recorded-outputs.json
```

已经安装 Codex `skill-creator` 的开发者还可以运行 `make validate-skill`，执行额外的格式校验。

修改信任约束或增加语言前，请先阅读 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 许可证

MIT，详见 [LICENSE](LICENSE)。
