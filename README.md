# RRF Channel Lens · 拆解多路召回的归一化排名贡献

我用它解释混合检索结果。对每个版本的条目，报告指出各路候选贡献了多少，以及为何开启一个没有结果的渠道也可能改变分数。

## 快速试用

在仓库根目录使用 Python 3.10+。主程序与单元测试只需要标准库。

```sh
python -B rrf.py sample.json
python -B -m unittest -v
```

## ✨ 改进点 (My Contributions)

- `rrf.py` 保留原始名次和版本身份，支持 1、3 等不连续名次，避免重新编号改变分数。
- 分离空渠道和权重为零的渠道，分母包含所有正权重渠道的理论首位贡献。
- 用分数运算完成排序，展示时转小数。遇到完全相同的得分，按 ID 升序、同 ID 的版本降序处理。

## 输入、结果与验证

每个 channel 有唯一 name、非负 weight 和 hits 列表。每个 hit 有字符串 id、非负整数 revision 和正整数 rank。单个渠道内名次严格递增，需按版本预先去重。至少一条渠道权重大于 0。输入使用 `sample.json` 的 channels 和可选 constant，默认常数为 60。

单路原始贡献是 weight / (constant + rank)。将它除以所有正权重渠道首位贡献之和即可得到可相加的归一化贡献。样例中 b 的两路贡献约为 0.32275 与 0.33333，总分约 0.65608。输出采用 0 到 1 的比例，不乘 100。它衡量排名支持程度，不代表正确概率。

`test_rrf.py` 检查空路、版本、跳号和非法输入。可选命令 `python -B check_fusion.py /path/to/powercontext` 需要 Pydantic 2，执行指定可信源码中的融合模块。100 组固定种子对照的 904 个分数最大绝对误差约 1.11 × 10⁻¹⁶。极近分数仍可能因上游浮点舍入产生不同次序。

## 来源与许可

个人独立实现和合成样例采用 [MIT](LICENSE) © 2026 hft25。设计参考 [oceanbase/powercontext](https://github.com/oceanbase/powercontext/tree/ad2c76dfd1f33a6d7c9175a2afeb5bef42ac1f3b)（Apache-2.0，© 2026 OceanBase）。仓库未包含上游实现、模型或生产数据。
