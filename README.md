# Astra Research Kit · 长程科研工具包

**[下载 Windows x64 便携版](https://github.com/KaymasterTX/astra-research-kit/releases/latest)**。在 Assets 中选择 `astra-research-kit-v1.0.0-win-x64.zip`，全部解压后双击 **`Preview.cmd`**。预览自带 Python，无需登录、联网或安装软件。GitHub 自动生成的 Source code 压缩包不含运行时。

预览只显示计划。**真实审查需要自行安装并登录 Codex CLI，确认资料有权提交且接受可能产生的费用后，手动加上 `--run`。** 下载包不含账号、密钥或模型额度。

把一个科研问题拆成最多三轮审查，保存每轮的证据、反例与待核实事项。适合用来准备文献综述、讨论实验设计，或在不同会话间交接尚未完成的课题。

| 想做的事 | 入口 |
| --- | --- |
| 单独使用研究提示词 | [研究指令](PROMPTS.md) |
| 让 Codex 按统一方法开展工作 | [bounded-autoresearch 技能](bounded-autoresearch/SKILL.md) |
| 预览或运行多轮审查 | [Python 脚本](ultra_rounds.py) 和 [示例课题](example-brief.md) |
| 留下可核查的记录 | [证据表](evidence.template.tsv) 和 [交接模板](HANDOFF.template.md) |
| 查看配置和其他研究工具 | [工具说明](TOOLS.md) |

## 先在本机预览

使用便携版时，在解压目录打开 PowerShell，先执行下行命令。随后本页命令中的 `python` 均可改为 `& $py`。该变量只在当前窗口有效。

```powershell
$py = '.\runtime\python.exe'
& $py -B -X utf8 ultra_rounds.py --brief example-brief.md --out trial-01 --rounds 1
```

源码版需要 Python 3.10 及以上版本，只用标准库。在仓库根目录运行以下命令。**预览无需安装 Codex CLI，不联网、不创建结果目录、不消耗模型额度。**

```powershell
python -X utf8 ultra_rounds.py --brief example-brief.md --out trial-01 --rounds 1
```

检查终端打印的轮数、超时、模型、网页搜索状态和拟执行的命令。将课题写入自己的 UTF-8 文件，文件大小最多 60,000 字节。请提供研究对象、对照、判断依据与可能推翻结论的观察。没有授权的资料不要放进文件。

## 提交一次审查

实际运行需要安装并登录可用的 Codex CLI，Windows 需要能从 PATH 找到原生 `codex.exe`。先运行 `codex exec --help`，确认参数与本机版本兼容。示例中的 `trial-01` 必须尚不存在。实际研究应选择私人、可信且未同步给他人的输出目录。

**加上 `--run` 后，脚本会把课题和前几轮报告提交给模型服务，通常需要联网，并可能消耗订阅额度或产生 API 费用。** 默认关闭网页搜索，模型请求仍会发出。务必先核对服务商、账号、连接器、MCP、hooks 与当前目录的配置。使用者应自行设置可接受的服务端用量限制。

```powershell
python -X utf8 ultra_rounds.py --brief example-brief.md --out trial-01 --rounds 1 --minutes 10 --run
```

示例课题需要原始论文才能形成充分结论。默认模式只要求模型核查给定材料，可能得到“证据不足”。如需搜索公开论文，在下一次预览中使用新的目录并加入 `--web`。搜索词可能传递给外部服务。

## 控制范围

| 参数 | 默认值 | 用途 |
| --- | --- | --- |
| `--rounds` | 3 | 1 至 3 轮。先界定问题和证据，再核对反例，最后裁决。短流程会把裁决并入末轮 |
| `--agents` | 0 | 默认请求串行核查。可请求 1 至 12 个并行子代理，客户端支持情况、可用槽位与实际消耗可能不同 |
| `--minutes` | 45 | 本地总时限，1 至 240 分钟 |
| `--per-round` | 20 | 每轮本地时限，1 至 240 分钟 |
| `--model`、`--effort` | CLI 默认值 | 仅在当前客户端和账号支持时指定模型及推理档位 |
| `--web` | 关闭 | 允许使用网页搜索，仅适合公开课题 |
| `--run` | 关闭 | 提交真实任务 |

脚本向 CLI 请求只读沙箱，关闭交互审批、命令工具、插件、应用和记忆读取。Python 进程仍会写入新的输出目录。脚本使用 `--skip-git-repo-check` 支持新目录，请自行确认父目录可信。外层控制不能保证第三方服务隔离或账单上限。遇到不兼容参数应先排查版本，避免随意移除权限设置。

## 查看结果和停止

输出目录下，每轮保存 `01.input.md`、`01.log`、`01.json` 和 `01.md` 等文件。它们可能包含原始资料、路径和日志，请勿上传。审阅报告时，应回到原文验证关键引文、数字与结论。可将核实的内容整理到证据表中。

要提前停止，在本次输出目录中创建名为 `STOP` 的空文件，或按 Ctrl+C。

```powershell
New-Item -ItemType File -Path .\trial-01\STOP
```

`STOP_REASON.txt` 记录本地结束原因。结果为 `done` 时程序返回 0。缺资料、重复报告、时间或轮数耗尽、主动中断及 CLI 异常等情况会返回非零值。停止本地 CLI 后，请另行确认服务端任务和用量。恢复时先核实上一批状态，再将必要的已脱敏摘录写入新课题，指定新输出目录。

## 离线验证

```powershell
python -B -X utf8 -m unittest -v
```

测试模拟 CLI 返回，覆盖预览、可选参数、拒绝覆盖已有目录、多轮交接、异常输出、停止与重复结果检测。测试不发起模型调用，无法保证特定账号或版本支持全部参数。

## 署名分享与商业授权

Windows 便携版内含 CPython 3.13.17 x64 及配套组件，许可见解压目录的 `runtime\LICENSE.txt`。嵌入式解释器只供本工具使用，不修改系统 PATH。

欢迎署名分享原版及非商业修改版。请注明 [KaymasterTX](https://github.com/KaymasterTX) 和[项目出处](https://github.com/KaymasterTX/astra-research-kit)，保留许可及版权声明，并说明所做修改。**商业使用须事先取得明确书面授权。**

详见[使用许可](LICENSE)。以上条件只适用于作者有权授权的部分。第三方组件及上游贡献保留各自许可。
