# 使用本地外部图库

[English](external-gallery.md) · [首页](../README.zh-CN.md)

在获准工作区内、Skill 安装目录之外创建图库。每套图库的索引、案例记录和图像放在同一个图库根目录下。索引保留案例记录的确切相对链接，提供中性教学视图时可指向该视图。案例 ID 应稳定，且在此次所选图库中唯一。在索引开头声明版本，已接纳的清单变化后调整版本，并更新以后任务的声明。

| 模式 | 搜索范围 |
| --- | --- |
| `builtin` | 只搜索内置起步图库。 |
| `combined` | 搜索内置起步图库和声明的本地索引。 |
| `exclusive` | 只搜索声明的本地索引。 |

可在请求中写「使用 `combined`，外部索引为 `example-gallery/index.md`，版本为 `local-demo-1`」，也可以指定 `exclusive`。相对路径基于任务文件目录或当前工作目录解析。要长期使用时，可以明确要求将选择保存为偏好。

## 最小索引和案例模板

下例借用现有的 Apache-2.0 闭环图，用于练习本地索引解析。维护自己的图库时，使用获准图像并填写对应的读者问题、表达、科学范围和归属。可追加目标尺寸预览或可编辑源的相对链接。

```text
workspace/
  .agents/skills/editable-scientific-diagrams/
  example-gallery/
    index.md
    local-loop-demo/
      case.md
      figure.png
      LICENSE
```

将以下内容写入 `example-gallery/index.md`：

```markdown
# 本地图库

Revision `local-demo-1`.

| Case ID | 读者问题 | 表达重点 |
| --- | --- | --- |
| [local-loop-demo](local-loop-demo/case.md) | 校准什么时候重复，什么时候停止？ | 返回路径和明确的停止条件 |
```

将以下内容写入 `example-gallery/local-loop-demo/case.md`：

```markdown
# local-loop-demo

来源：可编辑科研示意图 starter-8-standalone 原创闭环反馈图的未修改副本。
许可：Apache-2.0，见[许可文件](LICENSE)。

读者问题：校准什么时候重复，什么时候停止？
科学范围：示意装置。超过容差时调节同一装置并复测，等于或低于容差时接受并停止。
表达：分支标签区分互斥条件。一条路径回到测量，另一条在接受结果后结束。
借鉴范围：可借鉴可追踪的回路和出口。测量、目标、容差和调节由当前任务确定。

[全图](figure.png)
```

创建目录并将两个 Markdown 文件保存为 UTF-8 后，在工作区运行以下命令。按实际安装目录设置 `$skill`。

```powershell
$skill = '.agents/skills/editable-scientific-diagrams'
Copy-Item -LiteralPath "$skill/assets/examples/closed-loop-feedback/figure.png" -Destination 'example-gallery/local-loop-demo/figure.png'
Copy-Item -LiteralPath "$skill/LICENSE" -Destination 'example-gallery/local-loop-demo/LICENSE'
python -B "$skill/scripts/resolve_gallery.py" --mode builtin --builtin-version starter-8-standalone
python -B "$skill/scripts/resolve_gallery.py" --mode combined --builtin-version starter-8-standalone --external "example-gallery/index.md::local-demo-1"
python -B "$skill/scripts/resolve_gallery.py" --mode exclusive --external "example-gallery/index.md::local-demo-1"
```

本例的三条命令应分别解析出 8、9、1 条唯一记录。在组合或独占模式中追加 `--case-id local-loop-demo` 可以定位该案例。接下来打开解析出的 PNG，确认可读且与读者问题相关。解析器检查路径、版本、ID 和图像是否存在，Skill 仍需实际读图。

遇到缺少版本、版本不符、案例 ID 冲突或缺少相关图像时，在获准图库内处理。仍找不到合适的可视图像时，Skill 报告缺口并停在草稿前。需使用其他本地案例时，先声明并授权相应索引。[案例使用规则](../references/example-use.md#gallery-inputs)
