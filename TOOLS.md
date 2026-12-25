# 工具与配置

## 使用研究技能

直接阅读 [SKILL.md](bounded-autoresearch/SKILL.md) 即可采用其中的方法。需要在某个项目使用时，在仓库根目录打开 PowerShell，执行以下命令并输入该项目的本机绝对路径。命令只复制技能目录，遇到同名目录会停止。

```powershell
$project = Read-Host '目标项目的绝对路径'
if (-not (Test-Path -LiteralPath $project -PathType Container)) { throw '找不到项目目录' }
$parent = Join-Path $project '.agents\skills'
$dest = Join-Path $parent 'bounded-autoresearch'
if (Test-Path -LiteralPath $dest) { throw '同名技能已存在' }
New-Item -ItemType Directory -Path $parent -Force | Out-Null
Copy-Item -LiteralPath '.\bounded-autoresearch' -Destination $dest -Recurse -ErrorAction Stop
```

在目标项目新开会话，检查客户端是否识别该技能。可按下列方式点名使用。

```text
$bounded-autoresearch 核查我提供的两段研究摘要。只使用给定资料，只读、串行、不委派，不运行实验。列出能直接验证的主张和待查证事项。
```

技能本身提供工作方法。提交这段提示仍会调用所选模型。可用工具和权限以实际会话为准。

## 选配 CLI

[astra-research.config.toml](astra-research.config.toml) 是配置示例。请按自己的客户端版本逐项核对，不要覆盖已有配置或在仓库内保存凭据。Python 脚本单独传入运行参数，不自动加载示例文件。

- 预览 `python -X utf8 ultra_rounds.py --help` 查看脚本的有效选项。
- 运行 `codex exec --help` 检查客户端的参数支持。脚本需要严格配置检查、只读沙箱、临时会话、控制子代理与网页检索的开关，以及结构化结果输出。
- 需要复用 Astra 与 Ultra 的组合时，先自行核对账号是否支持，再在预览命令中加 `--model gpt-6.3-astra --effort ultra`。
- 遇到 `cli_error`，先在本机检查对应轮次的日志。公开求助前删除提示正文、服务地址、用户目录和账号信息。

## 其他可选工具

下列链接供进一步了解不同的研究工作流。本仓库没有内置或自动安装这些项目。安装前请自行审阅相应许可、执行脚本、网络权限和用量。

| 项目 | 可参考的内容 |
| --- | --- |
| [Udit Goenka · AutoResearch](https://github.com/uditgoenka/autoresearch) | 用固定指标比较小步改动 |
| [ARIS](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep) | 按研究阶段选用技能 |
| [Driveline Research](https://github.com/drivelineresearch/autoresearch-claude-code) | 组织有边界的实验循环 |
| [Karpathy · autoresearch](https://github.com/karpathy/autoresearch) | 用统一评价协议对照实验 |

如需实验，请使用获准的隔离环境和固定预算，记录输入版本、基线、评价方法及失败条件。脚本本身只用于审查和设计。
