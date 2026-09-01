# humanizer-cs

[English](README.md)

面向 AI 辅助开源协作的可信开发者沟通技能。

`humanizer-cs` 用于修改 GitHub issue、PR 标题和正文、code review comment、review reply、维护者讨论、周报以及工程总结。它先保护技术结论、验证边界、review 严重级别、状态归属、项目术语和仓库政策，再处理语言风格。

项目名中的 `CS` 指 computer science 和软件工程，不是 customer service。

它不是 AI 检测规避工具，也不会通过添加口语、故意制造错误或模仿某位开发者来伪装人工写作。它不虚构测试，不冒充贡献者，不删除项目要求的 AI 辅助披露。

## 为什么需要单独处理

现有 humanizer skills 大多服务于文章、博客、学术文本或 detector score。开发者协作的可信度来自另一组约束：

- issue 需要区分已观察行为、已确认事实和根因假设；
- PR 需要说明契约变化、验证结果和剩余风险；
- review comment 需要明确严重级别、触发路径、影响和证据；
- review reply 需要直接回答技术问题，不能暗示未完成的修改或测试；
- discussion 回复应增加事实、决策、问题或动作，不应把整段讨论重新复述一遍；
- 平铺或多人 thread 中，如果明确收件人、交接对象或所回复的具体观点有助于协作，应保留或加入已提供、已核实的 `@handle` 和最小必要引用；
- 最终标题和总结应说明仓库已接受的状态，不应把仅在会话中被弃用的方案写成项目历史；
- 周报或工程总结需要把相关活动归并为少量独立结果，让读者快速看到结果和下一步，并把详细证明留在已有证据层；
- 中英文转换需要保留标识符、规范性措辞、否定范围和项目统一术语；
- 仓库可能允许 AI 生成代码，却禁止使用 AI 回复 review comment。

完整调研见 [docs/research.md](docs/research.md)。[历史交流语料](docs/corpus-v1.md)从 8 个成熟项目在 2026 年以前的 88 个公开线程中提取了 687 条去标识化派生记录，为不同协作产物的表达边界提供实际数据支持；产品约束和评测模型见 [docs/design.md](docs/design.md)。

## 信任契约

技能按顺序执行四道门：

1. **政策门：**读取目标项目当前的 AI、披露、模板和贡献规则。
2. **技术事实门：**锁定标识符、证据等级、测试结果、严重级别和不确定性。
3. **沟通门：**按照 issue、PR、review、reply、discussion 或工程总结的协作契约组织内容，最后清理低信息量的 AI 表达。
4. **格式门：**拒绝按 80 字符或其他固定列宽机械拆分自然段，同时保留 Markdown 结构和仓库明确要求的换行。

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
npx skills add ranxi2001/humanizer-cs --copy
```

也可以手动复制标准 skill 目录：

```bash
cp -R skills/humanizer-cs /path/to/your/skills/
```

运行时入口是 [`skills/humanizer-cs/SKILL.md`](skills/humanizer-cs/SKILL.md)。改写和审计仍在本地完成，不会联网。可选更新器需要 Python 3.10 或更高版本，并且只访问 `ranxi2001/humanizer-cs` 对应的 GitHub API 和 codeload 地址。

### 更新检查

从 `v0.4.6` 开始，已安装的 skill 在被使用时可以检查稳定 GitHub Release。成功检查会在 skill 目录外缓存 24 小时。检查本身不会安装新版本：Agent 会先展示精确 tag 和 commit，只有用户明确确认后才会替换文件。

`v0.4.5` 及更早版本不包含更新器，需要手动重装一次，之后才能进入这条更新链路：

```bash
mv /path/to/your/skills/humanizer-cs /path/to/your/skills/humanizer-cs-v0.4.5.backup
npx skills add ranxi2001/humanizer-cs --global --skill humanizer-cs --copy
```

请把示例路径换成实际安装位置。这里先移动旧目录，是因为 `skills` CLI 没有覆盖安装参数；旧版仍会作为备份保留，之后按提示选择目标 Agent。若使用其他安装器，也可以先移动旧目录，再重复原来的安装命令。

也可以直接运行内置更新器：

```bash
python3 /path/to/humanizer-cs/scripts/update.py check --force --json
python3 /path/to/humanizer-cs/scripts/update.py upgrade \
  --version v0.5.2 --release-id RELEASE_ID --commit FULL_COMMIT_SHA \
  --confirm CONFIRMATION_KEY_FROM_CHECK
```

请在已安装 skill 目录之外运行 `upgrade`。升级命令只接受用户已确认的那次检查返回的 release ID、commit 和 confirmation key，不得换成后续检查的新值。它先核对当前安装的 manifest，在临时目录下载并校验用户确认的 commit，然后替换目录并保留旧版本备份。发现本地修改时会停止，不会静默覆盖。设置 `HUMANIZER_CS_NO_UPDATE_CHECK=1` 可以关闭被动检查。更新器不发送遥测或本地内容。

## 使用

```text
使用 $humanizer-cs 修改这个 PR 正文，不要改变测试结论。
使用 $humanizer-cs 的 audit 模式检查这些 review comments。
使用 $humanizer-cs 收紧这份给 manager 的周报总结。
使用 $humanizer-cs 把这份包含大量证明细节的报告改成 15 秒可读的摘要，同时保留技术证据。
使用 $humanizer-cs 把这个 issue 翻译为中文，并保留 Kubernetes API 术语。
```

当前版本支持英文、简体中文和中英文混合技术文本，覆盖 rewrite、audit、policy-blocked、结果优先的周报和执行摘要、manager-facing status update、中文研究记录、实验报告、故障总结、状态表格，以及带上下文 `@handle`、聚焦引用和 inline-reply 反例保护的增量评论与回复。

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
