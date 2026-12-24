# 《阿基米德全集》（暨欧托基乌斯古注与羊皮纸重抄本新释）中文全译注本

> **[翻译路线](ROADMAP.md)**　只据原著逐句直译为现代书面汉语，按原有数学概念转写现代符号。起草、定词和校对都不得查阅或沿用已有中译本及其衍生资料。下文记载现有成书与文件结构。

[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red.svg)](LICENSE)

> **Archimedis Opera Omnia** — Archimedes of Syracuse（约前 287–前 212 年），人类公有 / CC BY 3.0 开放许可全本

## 项目说明

本项目按国际学界通用的海伯格第二版（J. L. Heiberg, 1910–1915）标准全集序，完成阿基米德传世全部 13 部著作、欧托基乌斯（Eutocius）3 部完整古注与阿基米德羊皮纸重抄本（Codex C）多光谱新释的原典直译与 TikZ 几何原图重建。

- **成书 PDF**：[`Archimedes_Opera_Omnia_PublicDomain.pdf`](./Archimedes_Opera_Omnia_PublicDomain.pdf)（共 **618 页**，XeLaTeX 零报错、零未定义引用编译）
- **收录全十三编**：
  - 卷首（版权说明、凡例、古代传记证言与抄本谱系）
  - 第一编《论球与圆柱》（卷一、卷二）、第二编《圆的度量》、第三编《论劈锥曲面与球体》、第四编《论螺线》
  - 第五编《论平面图形的平衡》（卷一、卷二）、第六编《数沙者》、第七编《抛物线求积》
  - 第八编《论浮体》（卷一、卷二）、第九编《十四巧板》、第十编《机械定理方法》
  - 第十一编《引理集》《群牛问题》与《残篇》、第十二编 欧托基乌斯古注全编、第十三编 历史互证与术语附录

## 法理底本与 CC BY 3.0 开放许可署名

1. **公有领域原典**：主据 J. L. Heiberg 编 *Archimedis Opera Omnia cum commentariis Eutocii*（第二版，3 卷，Teubner，1910–1915）希腊语原文，校以 1544 年巴塞尔首印本。仅有其他语种传本的篇段注明实际所据文本。外文译注用于版本定位。
2. **阿基米德羊皮纸重抄本（Codex C）CC BY 3.0 Unported 规范署名**：
   本书涉及羊皮纸重抄本（《论浮体》《机械定理方法》《十四巧板》等）之多光谱古希腊语释读，均引自 *The Archimedes Palimpsest Digital Edition*（许可协议：**CC BY 3.0 Unported**），谨此规范致谢：
   - **The Owner of the Archimedes Palimpsest**
   - **Reviel Netz** (Stanford University) & **Nigel Wilson** (Lincoln College, Oxford)
   - **The Walters Art Museum** (Baltimore, MD) & **OPenn / Archimedes Palimpsest Imaging Project**
3. **版权纯度声明**：本仓库已彻底物理隔离所有受现代版权保护的参考文献与私人研读笔记，全部几何插图均由自主 TikZ 源码重绘。详见 [`ROADMAP.md`](./ROADMAP.md)。

## 英文字母点标版

[阅读补丁版 PDF](Archimedes_Opera_Omnia_PublicDomain_LatinLabels.pdf)　·　[生成脚本](latin_labels.py)

正文、图题、公式下标和插图使用同一套点标。常规点标按希腊字母次序对应 A 到 Y，跳过 J。另以 J、Z 表示 Ϙ、Ϡ，小写分别用 j、z。ϛ 及《论浮体》卷二用于标点的 ς 记作 s。保留原有的撇号、左下撇和下标。详见卷首表一。

在本书仓库根目录运行 `python latin_labels.py`，使用 XeLaTeX 生成独立的补丁版。原稿和原版 PDF 保持不变。`--check` 可单独检查改写，`--source 新目录` 可导出排版用的 TeX 文件。

## 本地编译

在仓库根目录（Windows PowerShell）执行：

```powershell
.\book\build.ps1 -Target public
```

或进入 `book/` 目录手动运行两轮 `xelatex -interaction=nonstopmode main_public_domain.tex`。详见 [`book/README.md`](./book/README.md)。

## 许可证

本仓库中的中文译注、LaTeX 源码、TikZ 矢量图及脚本等原创内容采用 [MIT + NO CLAUDE License (MITNC-1.0)](LICENSE)（`LicenseRef-MITNC-1.0`）许可协议。历史原典底本属公有领域，上文所述 *The Archimedes Palimpsest Digital Edition* 引用部分的 **CC BY 3.0 Unported** 署名与许可声明保持不变。
