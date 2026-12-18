# 不可约 Boyd 第一聚点猜想

[黑白证明稿 PDF](manuscript/Boyd_First_Limit.pdf) · [LaTeX 主文件](manuscript/en/Boyd_First_Limit.tex) · [Lean 源码](first_limit_lean/)

设 \(\mathcal S\) 是常数项非零的一元不可约非互反整系数多项式的 Mahler 测度集合。论文的主命题是

\[
  \min \mathcal S' = M(1+x+y)=1.38135644\ldots .
\]

证明稿合并第 23 稿的稀疏商论证、第 26 稿的关系格和专门化、第 27 稿的多变量下界和聚点构造。纸面证明引用 Bombieri–Masser–Zannier 的有限关系定理。该输入见 [Amoroso–Sombra–Zannier, Theorem 2.2](https://doi.org/10.1007/s00209-017-1860-9)。稿件尚待独立同行审查。

## Lean 覆盖范围

| 证明步骤 | Lean 位置 |
| --- | --- |
| 第 23 稿的熵论证与有界长度商表示 | [D23Sparse.lean](first_limit_lean/D23Sparse.lean) 中的 Manuscript.D23.sparse |
| 第 26 稿的系数列表、关系格及约化多项式对 | [D26SparseWords.lean](first_limit_lean/D26SparseWords.lean)、[RelationLattice.lean](first_limit_lean/RelationLattice.lean)、[D26LimitPair.lean](first_limit_lean/D26LimitPair.lean) |
| 第 26 稿的专门化后测度收敛与低秩分支 | [D26BoydLawton.lean](first_limit_lean/D26BoydLawton.lean)、[D26SmallRank.lean](first_limit_lean/D26SmallRank.lean) |
| 第 27 稿的方向引理、两层系数估计和多变量下界 | [D27Geo.lean](first_limit_lean/D27Geo.lean) 至 [D27Sharp.lean](first_limit_lean/D27Sharp.lean)，结论为 FirstLimit.multivariate_lower_bound |
| 第 27 稿的不可约三项式序列和聚点存在性 | [D27Attainment.lean](first_limit_lean/D27Attainment.lean) 中的 FirstLimit.rho_mem_derivedSet |
| 从有限关系条件归约到一元最小性 | [D27LimitReduction.lean](first_limit_lean/D27LimitReduction.lean) 中的 FirstLimit.torsion_specialization_of_finite_relations 和 FirstLimit.lower_bound_of_torsion_specialization |

一般维数下的 FirstLimit.FiniteRelationBound 仍待完成。现有代码包含二元结式情形、高度与次数比较，以及大指数时的低维截面分支。最终无附加假设的 FirstLimit.first_limit 尚未建立。聚点部分沿用纸面稿的三项式方法，在 \(n=6k\) 的子列上排除公共因子。Lean 使用了保留关键不等式的有理界，纸面稿的逼近式引用 Boyd 和 Duke。

## 复核

在仓库根目录使用 Python 3、Elan 和仓库锁定的 Lean 4.37.0 与 Mathlib 版本。

~~~
lake exe cache get
lake env python first_limit_lean/verify.py --partial
python scripts/verify_first_limit.py
~~~

部分核验在临时目录重编译 Lean 源码并逐模块重放内核检查，核对传递公理依赖。原稿用 [sources.json](first_limit_lean/sources.json) 固定字节版本。新排版的稿件沿用这些原稿的证明路线，原稿哈希用于复现所核验的版本。

本次从源码编译并重放了 78 个 Lean 模块。2,375 个声明的传递公理依赖通过了白名单检查，允许的公理为 propext、Classical.choice 和 Quot.sound。[核验日志](first_limit_lean/verification.txt) 记录了模块哈希和内核重放结果。

在 manuscript/en 目录用 TeX Live 和 Annals of Mathematics 的 aomart 文档类生成 PDF。

~~~
latexmk -pdf Boyd_First_Limit.tex
~~~
