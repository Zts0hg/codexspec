# 提交和推送检查指南

这些钩子仅供 CodexSpec 仓库维护者使用。请将产品改动和本仓库的安装副本分开提交。推送前，两者必须同步。

## 安装

在仓库根目录分别安装提交和推送钩子。已经安装 `pre-commit` 的维护者也要执行第二条命令。

```bash
uv run --locked --extra dev pre-commit install
uv run --locked --extra dev python -m internal.pre_push --install
```

同一仓库的工作树共享原生 `pre-push` 钩子。重复安装同一版本不会改动它。如果仓库配置了自定义 `core.hooksPath` 或已存在其他 `pre-push` 钩子，安装程序会停止。保留原有配置，解决冲突后再安装。

只有当对应版本的推送钩子已生效时，本地提交才会推迟副本检查。否则提交仍跑完整测试。
如果待推送提交使用了不同版本的命令生成器，请切到使用对应生成器的工作树再检查。钩子只把待推送版本的内容当作数据读取。

## 哪一步检查什么

- **本地提交**　提交已暂存的 Python 文件时，`pre-commit` 会运行 pytest，仅推迟标有 `pytest.mark.self_bootstrap` 的仓库自用副本检查。产品测试照常执行，包括在临时项目中验证 `codexspec init` 的安装结果。
- **推送**　`pre-push` 逐一检查本次要推送的分支和标签指向的提交，包括非当前分支和仅修改 Markdown 的版本。删除引用时没有新版本需要检查。任一目标未通过，整次推送都会被阻止。工作区里尚未提交的修复不会改变结果。
- **完整验证**　直接运行 pytest 和 CI 的完整测试任务均保留自用副本检查。发布版本时，为受保护的 `codexspec:commit-staged` 调用设置 `CODEXSPEC_FULL_CHECKS=1`，详见[发布流程](../../internal/references/release.md)。

## 可用 Hooks

### Python 代码质量

| Hook | 说明 | 自动修复 |
|------|------|---------|
| **ruff** | Python 代码检查 | ✅ `--fix` |
| **ruff-format** | Python 代码格式化 | ✅ |
| **mypy** | 静态类型检查 | ❌ |
| **bandit** | 安全漏洞检查 | ❌ |

### 通用文件检查

| Hook | 说明 | 自动修复 |
|------|------|---------|
| **trailing-whitespace** | 移除行尾空格 | ✅ |
| **end-of-file-fixer** | 确保文件以换行结束 | ✅ |
| **check-yaml** | YAML 语法检查 | ❌ |
| **check-added-large-files** | 检查大文件（>500KB） | ❌ |
| **check-merge-conflict** | 检查合并冲突标记 | ❌ |
| **debug-statements** | 检查调试语句 | ❌ |

### 文档

| Hook | 说明 | 自动修复 |
|------|------|---------|
| **markdownlint** | Markdown 格式检查 | ✅ `--fix` |

### Shell 脚本

| Hook | 说明 | 自动修复 |
|------|------|---------|
| **shellcheck** | Shell 脚本检查 | ❌ |

### 依赖安全

| Hook | 说明 | 自动修复 |
|------|------|---------|
| **pip-audit** | 依赖安全检查 | ❌ |

### 本地 Hooks

| Hook | 说明 | 触发时机 |
|------|------|---------|
| **pytest** | 运行提交阶段的测试 | pre-commit |
| **internal.pre_push** | 比对待推送版本的源码与自用副本 | pre-push |
| **commitizen** | 提交信息格式检查 | commit-msg |

## 手动检查和修复

```bash
# 检查所有文件适用的提交钩子
uv run --locked --extra dev pre-commit run --all-files

# 只运行某个提交钩子，或对暂存文件运行适用的钩子
uv run --locked --extra dev pre-commit run markdownlint --all-files
uv run --locked --extra dev pre-commit run

# 运行完整测试
uv run --locked --extra dev python -m pytest

# 只读检查已提交的版本，无需连接远程仓库
uv run --locked --extra dev python -m internal.pre_push --check HEAD
```

如果要推送其他版本，把 `HEAD` 换成目标分支名、标签名或提交哈希。一次推送多个目标时，逐一检查对应的提交。

若副本与源码不一致，在对应分支核对源文件和发布模板，按[维护指南](../../CLAUDE.md)重新生成副本，检查安装清单并单独提交自用改动。对更新后的目标再次运行只读检查，确保所有适用的本地检查都通过后再推送。

## 配置文件

| 文件 | 用途 |
|------|------|
| `.pre-commit-config.yaml` | 提交钩子配置 |
| `internal/pre_push.py` | 原生推送钩子的安装与检查 |
| `.markdownlint.json` | Markdown 检查规则 |
| `pyproject.toml` | bandit 配置 |

## 常见问题

### 首次运行为什么很慢？

首次运行需要安装各个提交钩子的虚拟环境，可能需要几分钟。可以运行 `uv run --locked --extra dev pre-commit install-hooks` 提前准备环境。

### 如何更新提交钩子版本？

运行 `uv run --locked --extra dev pre-commit autoupdate`，再检查配置改动。原生 `pre-push` 钩子由仓库单独维护。

## CI 集成

[CI 验证流程](../../internal/references/ci.md)说明了完整测试、发布检查和验证记录的要求。
