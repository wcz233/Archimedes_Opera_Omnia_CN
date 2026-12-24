# 《阿基米德全集》LaTeX 编纂与排版工程（`book/`）

按[翻译路线](../ROADMAP.md)从原典直译现代中文，数学符号只表达原文已有的关系。定词、起草、校对均不查阅已有中译本或其衍生材料。排版保留原作的句序、论证、图表和版本信息。

## 目录结构

- `macros/`
  - `archimedes_style.sty`：XeLaTeX + `ctexbook` + Windows 静态 TrueType 中文字体（宋体/黑体/楷体/微软雅黑/仿宋，确保以 `CIDFontType2` + `Adobe-Identity-0` + `ToUnicode` 完整嵌入以兼容各类 PDF 阅读器）+ `Libertinus Serif/Math` + `Gentium Plus`（多音符古希腊语与古记数符号）版式与古典学术配色体系；
  - `archimedes_semantics.sty` 保留题号 `\archid`、卷页行号 `\heibergref`、叶码 `\palimpsestref`、命题各段、穷竭法归谬分支及欧托基乌斯引文 `\eutociusref`。用 `\palimpsestnote` 标明重抄本异读，校记与正文分开。
  - `archimedes_tikz.sty`：TikZ 矢量几何原图统一样式与直立希腊字母标号规范。
- `figures/{sc,dc,cs,sl,pe,ar,qp,fb,st,mt,la,bp,fr,eut}/`：各篇独立 TikZ 矢量源码（严格复原海伯格 1910–1915 / Codex C 原图拓扑与希腊字母）。
- `public_chapters/`：**100% 公有领域 + CC BY 3.0 规范署名**源文，严禁混入任何现代受版权保护文本。
- `public_arabic_math_rebuild/` 是单独的研究目录。篇段若无可靠传本，正文保留缺文。
- `copyrighted_chapters/`：仅限本地私用之现代版权研读笔记（与 `main_public_domain.tex` 彻底物理隔离）。
- 主控文件：
  - `main_public_domain.tex`：人类公有/开放许可全本（可公开发布）
  - `main_complete_personal.tex`：完整个人研究版（含私用增补，仅本地留存）
  - `main_private_supplement.tex`：受版权增补与现代研读专册（仅本地留存）

## 编译方式（TeX Live 2024 + Windows PowerShell 5.1）

```powershell
# 默认编译人类公有/开放许可全本至 book/build/main_public_domain.pdf
.\book\build.ps1 -Target public

# 编译全部三册
.\book\build.ps1 -Target all
```
