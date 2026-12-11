# 本版本相对原生 labelme 的改动说明

## 基线

- **上游源码**：`wkentaro/labelme` 官方 main 分支快照（2026-12-03），存放于 `labelme-main/`
- **安装/显示版本**：`7.11.2.dev0`（源码版本号由 Git 元数据生成，因下载的是 zip 无 `.git`，安装时用 `SETUPTOOLS_SCM_PRETEND_VERSION` 指定）
- **兼容参考对象**：`H:\autoTest_new\labelmeApp_config` 中的旧版 `labelme 4.1.4` 及其配置
- **改造目标**：保留新版功能，兼容旧版命令行与配置，打包成可拷贝、免安装、配置外置的便携版 exe

源码核心标注功能、AI 标注功能、测试用例等均保持上游原样；改动集中在**旧版兼容层、便携化配置加载、标注输出目录、打包脚本**四块。

---

## 一、改动总览

| 类别 | 原生 labelme | 本版本 |
|---|---|---|
| 运行方式 | 需 Python 环境 + `pip install` | 单文件 `labelme.exe`，双击即用，无需 Python |
| 控制台窗口 | 有 | 无（`console=False`） |
| 标签/标志配置 | 命令行传入或内置 | 从 **exe 同目录**的 `labels.txt` / `flags.txt` / `label-flags.json` 读取，可直接编辑 |
| 旧版 4.1.4 参数 | 部分不支持 | 增加兼容别名，旧脚本可继续用 |
| 标注输出位置 | 图片所在目录 | 默认与图片同目录；点界面按钮可改到指定目录（仅本次有效） |
| 界面按钮 | 无 | 工具栏与 File 菜单新增中文 **标注输出目录…** 按钮 |
| 配置模板 | 无 | 内置旧版 `.labelmerc`（从 4.1.4 迁移逻辑自动处理旧键） |

---

## 二、新增文件

| 文件 | 作用 |
|---|---|
| `labelme-main/labelme/_legacy_portable.py` | 便携/兼容核心模块：判断是否冻结运行、读取 exe 同目录外部配置、读取内嵌 `.labelmerc`、保存本次会话的输出目录 |
| `labelme-main/labelme/_legacy_data/` | 从 4.1.4 参考目录复制的配置：`.labelmerc`（**内嵌**）、`labels.txt`、`label-flags.json`（后两者仅作模板，实际外置） |
| `labelme_entry.py` | PyInstaller 入口包装，调用 `multiprocessing.freeze_support()` 后进入 `main()`；解决直接分析 `__main__.py` 时相对导入失败 |
| `labelme_onefile.spec` | PyInstaller 单文件打包配置（详见第五节） |
| `run_labelme.bat` | 源码版双击启动脚本，固定使用 `C:\Program Files\Python312\python.exe`，不依赖 PATH |
| `labelme_portable/` | 交付目录：`labelme.exe` + 3 个可编辑配置文件 |
| `.gitignore` | 忽略 `build/`、`dist*/`、`*.exe`、`*.zip`、`*.log`、`*.out`、`.workbuddy/` 等，保证仓库轻量 |

---

## 三、修改的源码文件

### 1. `labelme/__main__.py`

- **新增旧版命令行别名**（4.1.4 用法，保持旧脚本可用）：
  - `--nodata` → 不存图片数据（新版默认）
  - `--autosave` → 自动保存（新版默认开启）
  - `-O` / `-o` → `--output`，指定标注输出目录
  - `--labelflags` → `--label-flags`（普通别名，不输出 FutureWarning）
  - `--nosortlabels` → `--no-sort-labels`
  - `--validatelabel` → `--validate-label`
  - `--logger-level fatal` → 自动映射为新版的 `critical`
- **外部配置加载**：冻结运行时，若命令行未显式指定 `--labels` / `--flags` / `--label-flags`，自动读取 exe 同目录的 `labels.txt`、`flags.txt`、`label-flags.json`；显式传参优先级更高。
- **启动日志**：打印 `Loaded config from exe folder: labels.txt, flags.txt, label-flags.json`，便于确认配置是否生效。

### 2. `labelme/_app.py`

- 在 `__init__` / 工具栏 / File 菜单中新增动作 `change_output_dir_global`，文案硬编码为中文 **标注输出目录…**，提示“选择标注 JSON 的保存目录；默认与图片同目录”。
- 新增 `prompt_output_dir_global()`：弹出目录选择框（标题“选择标注输出目录”），自动创建所选目录，写入进程内会话状态，并同步到已打开文件夹；状态栏显示 `标注输出目录：<路径>（本次有效）`。
- `_remembered_output_dir()` 在未单独设置目录时回退到会话输出目录；原生对当前文件夹的 **Change Annotation Folder…** 功能保留，且选“与图片同目录”可显式覆盖全局默认。

### 3. `labelme/_config/__init__.py`

- 冻结运行时 `get_user_config_file()` 优先返回 `_legacy_data/.labelmerc`，让旧版配置在新版中开箱即用。旧键（`store_data`、`shortcuts.edit_polygon` 等）由上游自带的 `_migration.py` 自动迁移。

### 4. 输出目录逻辑（跨 `__main__.py` / `_app.py`）

- 原生：标注 JSON 保存在图片所在目录。
- 本版：默认仍是图片同目录；通过界面按钮或 `--output` 选择后，JSON 按图片目录的相对结构写入目标目录，图片本身不移动、不复制。
- 会话目录只存在内存中，不写任何配置文件，关闭程序即恢复默认。

---

## 四、外部配置文件（可随时编辑，无需重新打包）

位于 `labelme_portable/`，与 `labelme.exe` 放在一起：

| 文件 | 内容 |
|---|---|
| `labels.txt` | 11 个标签：DTP 相关类别 |
| `flags.txt` | Must / Expect / Continuous / Serious / Type |
| `label-flags.json` | `.*` → 上述 5 个标志（所有标签可选这些标志） |

拷贝到其他电脑时，把这 4 个文件放在同一个文件夹即可。

---

## 五、打包配置要点（`labelme_onefile.spec`）

- `console=False`：无控制台窗口，排错日志写入 `%LOCALAPPDATA%\labelme\labelme.log`
- 收集**所有已安装发行版的 metadata**，解决 `gdown` 等包 `PackageNotFoundError` 导致 `osam.Client` 导入失败的问题
- `collect_data_files("osam")` + `collect_submodules("osam")`：带上 CLIP tokenizer 数据 `bpe_simple_vocab_16e6.txt.gz`，否则启动时 `FileNotFoundError`
- 过滤 `collect_data_files("labelme")` 中的 `_legacy_data` 条目，**只内嵌 `.labelmerc`**，标签/标志配置不进 exe
- 使用 `SPECPATH` 相对定位源码与入口，仓库可克隆到任意路径后直接打包
- 入口为 `labelme_entry.py`（`freeze_support()` 包装）

重新打包命令：

```cmd
cd /d H:\autoTest_new\workbuddy-join-autotest
set SETUPTOOLS_SCM_PRETEND_VERSION=7.11.2.dev0
python -m PyInstaller --clean --noconfirm labelme_onefile.spec
```

---

## 六、行为对照速查

| 场景 | 原生 7.x | 本版本 |
|---|---|---|
| 双击启动 | 需命令行/快捷方式 | `labelme.exe` 双击直接打开，无黑窗口 |
| `--nodata --autosave` | 部分参数不存在 | 可用，等价于新版默认 |
| 旧 `.labelmerc`（4.1.4） | 需手动迁移 | 自动迁移旧键 |
| 改标签列表 | 命令行或改代码 | 记事本改 exe 同目录 `labels.txt` |
| 改标注保存位置 | 只能图片同目录或 `--output` | 界面中文按钮选择，或 `--output` |
| 关闭后输出目录 | 不保留 | 不保留（本次有效），恢复图片同目录 |

---

## 七、已知限制

- `labelme.exe`（约 141 MB）被 `.gitignore` 排除，不在 Git 仓库中；克隆仓库后需另行拷贝 exe，或按第五节自行打包。
- 本机代理环境变量会导致 Git 访问 GitHub 出现 `schannel` / `CONNECT tunnel failed 502`。已设置 `git config --global "http.https://github.com/.proxy" ""` 让 GitHub 绕过代理；直连可用。
- 首次启动会有 WebGPU 能力探测的 DEBUG 日志，属正常回退，不影响标注。
