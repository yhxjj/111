# 代谢组学 Python 环境

适用于 Linux x86_64、CPython 3.12 和 Git。项目使用独立的 `.venv-metabolomics`，保留原有 `.venv-thesis-omics`。新机器需要从 GitHub 和 Python 软件包源下载文件。请预留约 3 GB 可用空间。

## 首次安装与复查

在可信的本项目根目录执行以下命令。首次运行会初始化缺失的 SciAgent 子模块，并在没有同名目录时新建虚拟环境。再次运行会复查已有环境，保留已有文件。

```bash
bash environment/metabolomics/setup.sh
source .venv-metabolomics/bin/activate
python -m pip check
```

后续分析可直接使用 `.venv-metabolomics/bin/python`。新云任务若只有仓库文件，需重新运行安装脚本。若安装中断，请先确认虚拟环境归属，检查安装日志，再在该项目专用环境中按锁定清单补装并复查。

```bash
.venv-metabolomics/bin/python -m pip install --only-binary=:all: -r environment/metabolomics/requirements.lock.txt
bash environment/metabolomics/setup.sh
```

若旧克隆仍记录失效地址，请在确认子模块无本地修改后按[子模块说明](../../docs/sciagent-native-skills.md)同步。脚本只检查已检出的子模块，不覆盖不同版本或本地改动。

## 测试范围

每次运行都在 `work/metabolomics-check.*/` 新建目录。两个子目录的 `test_results.json` 保存测试结果，所有样本、谱图和本地集合均为模拟数据。

| 位置 | 验证内容 |
|---|---|
| `metabolomics/` | pyOpenMS 读写 mzML，matchms 读取 MGF 并验证正负对照，Excel 读写，模拟 HMDB XML 解析，RDKit 分子式，化合物过度富集概率校验 |
| `statistics/` | Welch 检验与 BH 校正、BH 已知值、含批次的线性模型、PCA、火山图、本地模拟基因集 ORA 和 GSEA |

需要检测 KEGG 联网时，运行 `bash environment/metabolomics/setup.sh --check-kegg`。这个选项只向 KEGG 查询公开示例 C00031 与 map00010 的关联，不发送项目数据。默认跳过在线查询。

## 分析前核对

- 定量表需提供样本编号、组别、批次、配对关系和质控说明。技术重复和生物学重复应分开处理。
- 质谱自检覆盖开放格式的模拟谱图。厂商 RAW 转换、仪器特定参数和完整真实样本分析需另行核对。
- 环境未附带 HMDB 全库、商业谱库或金钱松专属注释。鉴定需要可靠的参考谱和证据。植物代谢物通路分析应使用化合物标识、适用的映射和实际检测背景，不能直接使用基因集测试结果。
- 原始文件只读，输出另存。仓库不提交虚拟环境、缓存、测试输出或科研数据。

## 维护

`requirements.in` 引用原统计环境的直接依赖。锁定文件共 53 项，保留原统计环境的 34 项版本。需要更新时，在独立测试分支中用 Python 3.12 和 uv 重新解析，复查版本差异并在新环境运行上述测试。

```bash
uv pip compile --python 3.12 --only-binary :all: --no-header --no-annotate \
  -c environment/thesis-omics/requirements.lock.txt \
  environment/metabolomics/requirements.in \
  -o environment/metabolomics/requirements.lock.txt
```
