#!/usr/bin/env python3
"""使用本目录中的译稿生成独立的英文字母点标版，原稿和原 PDF 不变。

python latin_labels.py                  # 用 XeLaTeX 编译
python latin_labels.py --check          # 只检查字段及版本标记
python latin_labels.py --source 新目录  # 仅导出可编译的 TeX 源码
python latin_labels.py --personal       # 仅生成本地个人研究版，不纳入版本库
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'book'
ENTRY = 'main_public_domain.tex'
OUTPUT = ROOT / 'Archimedes_Opera_Omnia_PublicDomain_LatinLabels.pdf'
FOLDERS = ('figures', 'macros', 'public_chapters',)
EDITION = '英文字母点标版'


def replace_once(s: str, old: str, new: str) -> str:
    if s.count(old) != 1:
        raise ValueError(f'需要重新核对唯一的字段 {old[:60]!r}')
    return s.replace(old, new)


GREEK = 'ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
LATIN = 'ABCDEFGHIKLMNOPQRSTUVWXY'
# 两个大写补充标记占用余下的 J、Z。浮体卷二以 ς 表示古字母 ϛ。
TABLE = str.maketrans(GREEK + 'ϘϠϙϡϛς', LATIN + 'JZjzss')
GEOMETRY = re.compile(r'\\(?:glet|anglegrc|arc)\{(?:[^{}\n]|\\text\{-\})*\}')
# 限于图中的独立字段，不截取希腊词的首字母或词尾 ς。
WORD = r'[\u0370-\u03ff\u1f00-\u1fff\u0300-\u036f]'
FIGURE = re.compile(r'(?<!' + WORD + ')[' + GREEK + 'ϘϠϙϡϛς]+(?!' + WORD + ')')


def guide(text: str) -> str:
    text = replace_once(text, '证明次序和原图标记', '证明次序和原图中的对应关系')
    a = text.index(r'\textbf{几何字母与 TikZ')
    b = text.index('圆弧以', a)
    text = text[:a] + (
        r'\textbf{几何标记}\quad 正文、公式和图中用直立英文字母标记同一对象'
        r'（见表~\ref{tab:greek-letters}）。例如，原图的 \grc{ΗΘ} 在本版作 \glet{ΗΘ}。'
        r'引文和讨论抄本字形的校记保留原字。'
    ) + text[b:]
    a = text.index(r'\caption{全书几何点标')
    b = text.index(r'\end{table}', a)
    rows = [
        r'  \caption{几何标记的原字与本版用字}',
        r'  \label{tab:greek-letters}',
        r'  \small\setlength{\tabcolsep}{3.2pt}\renewcommand{\arraystretch}{1.12}',
        r'  \begin{tabular}{@{}l*{12}{c}@{}}',
        r'    \toprule',
    ]
    names = ('Alpha Beta Gamma Delta Epsilon Zeta Eta Theta Iota Kappa Lambda Mu '
             'Nu Xi Omicron Pi Rho Sigma Tau Upsilon Phi Chi Psi Omega').split()
    for i in (0, 12):
        for heading, alphabet, command in (('原字', GREEK, r'\grc'), ('本版', LATIN, r'\glet')):
            row = [heading] + [command + '{' + c + '}' for c in alphabet[i:i + 12]]
            rows.append('    ' + ' & '.join(row) + r' \\')
        names_row = ['字母名'] + [r'\footnotesize ' + c for c in names[i:i + 12]]
        rows.append('    ' + ' & '.join(names_row) + r' \\')
        rows.append(r'    \midrule' if not i else r'    \bottomrule')
    rows.extend([
        r'  \end{tabular}\par\smallskip',
        r'  \begin{minipage}{.91\linewidth}\footnotesize',
        r'  常用字母跳过 J。另有 \grc{Ϙ}、\grc{Ϡ}，分别作 J、Z，'
        r'小写 \grc{ϙ}、\grc{ϡ} 作 j、z。\grc{ϛ}（《论浮体》卷二作 \grc{ς}）记为 s。'
        r'撇号、左下撇与下标仍用来区别不同的点。',
        r'  \end{minipage}',
    ])
    return text[:a] + '\n'.join(rows) + '\n' + text[b:]


def critical_notes(text: str) -> str:
    """在字形论述中明示原字，在图号、比式和校改后的读法中使用本版点标。"""
    for old, new in [
        (r'对应希腊字母 \glet{Α, Β, Γ, Δ}', r'对应 \grc{Α, Β, Γ, Δ}，本版作 \glet{Α, Β, Γ, Δ}'),
        (r'希腊文 66.19 处误排作 \glet{ΠΡ}', r'希腊文 66.19 处误排作 \grc{ΠΡ}（本版 \glet{ΠΡ}）'),
        (r'抄本 A、B 误作 \glet{ΠΣ}', r'抄本 A、B 误作 \grc{ΠΣ}（本版 \glet{ΠΣ}）'),
        (r'（古希腊字母 stigma——', r'（原字 \grc{ϛ}，stigma——'),
        (r'古希腊补充字母 \glet{Ϡ}、\glet{Ϙ}', r'古希腊补充字母 \grc{Ϡ}、\grc{Ϙ}'),
        (r'两古补充字母 \glet{Ϡ}（Sampi）与 \glet{Ϙ}（Koppa）',
         r'两个补充字母 \grc{Ϡ}（本版 \glet{Ϡ}）与 \grc{Ϙ}（本版 \glet{Ϙ}）'),
        (r'标准字母用至 \glet{Ω}', r'标准字母用至 \grc{Ω}'),
        (r'古希腊字母 Koppa \glet{Ϙ}', r'古希腊字母 Koppa \grc{Ϙ}'),
        (r'古字母 Koppa（\glet{Ϙ}）', r'古字母 Koppa（\grc{Ϙ}）'),
        (r'古字母 \glet{Ϙ} 与 \glet{Ϡ}', r'古字母 \grc{Ϙ} 与 \grc{Ϡ}'),
        (r'标准希腊字母（\glet{Α}--\glet{Ω}）', r'标准希腊字母（\grc{Α}--\grc{Ω}）'),
        (r'古希腊数字字母 \glet{Ϙ}（koppa）与 \glet{Ϡ}（sampi）',
         r'古字母 \grc{Ϙ}、\grc{Ϡ}（本版 \glet{Ϙ}、\glet{Ϡ}）'),
        (r'古希腊数字字母 \glet{Ϙ}（koppa，表 90）与 \glet{Ϡ}（sampi，表 900）'
         r'标注右图直径 \glet{ΟΡ} 上的上端两点，译文与插图忠实保留原貌。',
         r'两个古字母标注右图直径 \glet{ΟΡ} 上的上端两点，本版分别作 \glet{Ϙ}、\glet{Ϡ}。'
         r'这两个字母用作数码时分别表示 90 和 900。'),
        (r'转写希腊字母 \glet{Θ}', r'转写希腊字母 \grc{Θ}'),
        (r'以 $C$ 代 \glet{Τ}', r'以 $C$ 代 \grc{Τ}'),
        (r'以 $C$ 代希腊字母 \glet{Τ}', r'以 $C$ 代希腊字母 \grc{Τ}'),
        ('本书统一还原为阿基米德原始希腊大写字母', r'本版把 \grc{Θ}、\grc{Τ} 分别记作 \glet{Θ}、\glet{Τ}'),
        ('都已精准还原为希腊字母', '中两点均分别标为'),
        ('为全书希腊字母系统连贯统一，译文按莫尔贝克在本篇的固定转写对照', '本版按莫尔贝克在本篇的转写关系'),
        ('一律还原为希腊大写字母，并与各图保持严格一致', '统一转成与各图一致的英文字母'),
        ('字母按全篇统一对照还原为希腊大写字母', '字母按全篇对照表转成本版点标'),
        ('希腊原文字母完全吻合', '希腊原文中的标记逐一对应'),
        (r'本应作 \glet{Υ} 的字母写为古希腊古体字母 koppa \glet{Ϙ}',
         r'本应作 \grc{Υ} 的字母写为古字母 koppa \grc{Ϙ}'),
        (r'古希腊古体字母 koppa \glet{ϙ}、sampi \glet{Ϡ}、stigma \glet{ς}',
         r'古字母 \grc{ϙ}、\grc{Ϡ}、\grc{ς}（本版 \glet{ϙ}、\glet{Ϡ}、\glet{ς}）'),
        ('全图忠实保留海伯格 34 处古希腊字母标号', '本图逐一转写海伯格本的 34 处标号'),
        (r'古数字字母 \glet{ϛ}（6）、\glet{ϙ}（90）、\glet{ϡ}（900），再启用',
         r'三个补充字母，本版分别记作 \glet{ϛ}、\glet{ϙ}、\glet{ϡ}。'
         r'这三个字母用作数码时分别表示 6、90、900。欧托基乌斯又启用'),
        (r'古数字字母 \glet{ϛ}、\glet{ϙ}、\glet{ϡ}', r'补充标记 \glet{ϛ}、\glet{ϙ}、\glet{ϡ}'),
    ]:
        text = text.replace(old, new)
    return text


def patch(name: Path, text: str) -> str:
    if name.parts[0] == 'figures':
        return FIGURE.sub(lambda m: m[0].translate(TABLE), text)
    if name.parts[0] != 'public_chapters':
        return text

    if name.stem == '00_frontmatter':
        text = guide(text)
    elif name.stem == '10_methodus':
        text = replace_once(
            text,
            r'\Sigma\Xi^2 + \Sigma\Pi^2 = \Sigma\Pi \cdot (\Sigma\Pi + \Pi M) = M\Sigma \cdot \Sigma\Pi',
            r'\glet{ΣΞ}^2 + \glet{ΣΠ}^2 = \glet{ΣΠ} \cdot (\glet{ΣΠ} + \glet{ΠΜ}) = \glet{ΜΣ} \cdot \glet{ΣΠ}')
        text = replace_once(text, r'$A\Upsilon + \Phi X$', r'$\glet{ΑΥ} + \glet{ΦΧ}$')
    elif name.stem == '12_eutocius_pe':
        text = replace_once(text, '{ΒΔ = 4 ΚΖ = 4 ΒΣ}', '{BD = 4 KF = 4 BS}')

    # 这些旁注直接使用 TeX 名称，指图上的差量面积、重量、平面与坐标下标。
    # 只处理有图文对应的用例，保留 Δx、Δθ、阈值判别式及 Σ_seg。
    rules = {
        '01_de_sphaera_et_cylindro_1': [(r'\\Theta', 'H', 6)],
        '08_de_corporibus_fluitantibus_1': [
            (r'\\Pi', 'Q', 9), (r'\\Gamma', 'C', 11), (r'(?<=_)\\Delta', 'D', 11)],
        '08_de_corporibus_fluitantibus_2': [
            (r'(?<=_)\\Theta', 'H', 4), (r'(?<=_)\\Omega', 'Y', 5)],
    }
    for pattern, letter, expected in rules.get(name.stem, []):
        text, n = re.subn(pattern + r'(?![a-zA-Z])', lambda _: r'{\mathrm{' + letter + '}}', text)
        if n != expected:
            raise ValueError(f'{name} 中的 {pattern} 需要复核')

    text = critical_notes(text)
    text = GEOMETRY.sub(lambda m: m[0].translate(TABLE), text)
    if re.search(r'\\(?:glet|anglegrc|arc)\{[^}\n]*[Α-ΩϠϡϘϙϛς]', text):
        raise ValueError(f'{name} 中仍有未识别的标记')
    return text


def prepare(out: Path, entry: str, folders: tuple[str, ...]) -> None:
    """只读取列出的 TeX 目录，拒绝链接和未识别的扉页。"""
    paths = [SOURCE / entry]
    for folder in folders:
        base = SOURCE / folder
        if base.resolve() != base or not base.is_dir():
            raise FileNotFoundError(base)
        paths.extend(sorted(f for f in base.rglob('*') if f.suffix in ('.tex', '.sty', '.cls')))
    changed = covers = titles = 0
    for source in paths:
        if source.resolve() != source or not source.is_file():
            raise ValueError(source)
        name = source.relative_to(SOURCE)
        original = source.read_text(encoding='utf-8-sig')
        text = patch(name, original)
        if name.name == '00_frontmatter.tex':
            text = replace_once(text, '第一阶段翻译与结构化编纂版', EDITION)
            covers += 1
        text, count = re.subn(r'(pdftitle\s*=\s*\{[^{}]+)\}', r'\1 · ' + EDITION + '}', text)
        titles += count
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open('x', encoding='utf-8', newline='\n') as f:
            f.write(text)
        changed += (text != original)
    if (covers, titles) != (1, 1):
        raise ValueError(f'扉页或标题计数异常 {covers}, {titles}')
    print(f'{entry}  核对 {len(paths)} 个文件，修改 {changed} 个。', flush=True)


def typeset(out: Path, entry: str, dest: Path) -> None:
    if dest.resolve() != dest or dest.is_symlink() or not dest.stem.endswith('_LatinLabels'):
        raise ValueError(dest)
    job = out / Path(entry).stem
    prev = None
    for step in range(1, 6):
        command = ['xelatex', '-no-shell-escape', '-interaction=nonstopmode',
                   '-file-line-error', '-halt-on-error', entry]
        run = subprocess.run(command, cwd=out, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        if run.returncode or not job.with_suffix('.pdf').is_file():
            raise RuntimeError(run.stdout[-2400:].decode('utf-8', 'replace'))
        aux = [p.read_bytes() for p in sorted(out.iterdir()) if p.suffix in ('.aux', '.toc', '.out')]
        print(f'{entry}  第 {step} 遍', flush=True)
        if aux and aux == prev:
            break
        prev = aux
    else:
        raise RuntimeError('交叉引用未稳定')
    log = job.with_suffix('.log').read_text(encoding='utf-8', errors='replace')
    errors = [s for s in log.splitlines() if re.search(
        r'Missing character:|undefined (?:references|citations)|multiply defined labels|'
        r'Rerun to get|Label\(s\) may have changed|LaTeX Error', s, re.I)]
    if errors:
        raise RuntimeError('\n'.join(errors[:8]))
    # 先完成全部校验。在目标目录内原子替换同名的补丁版。
    with tempfile.TemporaryDirectory(prefix='labels-', dir=dest.parent) as tmp:
        if Path(tmp).resolve().parent != dest.parent:
            raise ValueError(tmp)
        scratch = Path(tmp) / dest.name
        shutil.copyfile(job.with_suffix('.pdf'), scratch)
        scratch.replace(dest)
    print(dest)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--check', action='store_true')
    mode.add_argument('--source', type=Path, metavar='DIR')
    parser.add_argument('--personal', action='store_true')
    args = parser.parse_args()
    entry, dest, folders = ENTRY, OUTPUT, FOLDERS
    if args.personal:
        entry = 'main_complete_personal.tex'
        dest = ROOT / OUTPUT.name.replace('_PublicDomain_', '_Personal_')
    with tempfile.TemporaryDirectory(prefix='latin-labels-', dir=ROOT) as tmp:
        out = Path(tmp)
        if out.resolve().parent != ROOT:
            raise ValueError(out)
        prepare(out, entry, folders)
        if args.source:
            shutil.copytree(out, args.source)
        elif not args.check:
            typeset(out, entry, dest)


if __name__ == '__main__':
    main()
