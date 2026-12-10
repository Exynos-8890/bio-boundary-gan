"""Bio-Boundary GAN 探测循环。

执行顺序：
    common      共享工具（config、env、OpenAI 兼容 HTTP）
    generator   G：根据种子论文生成 N 个候选问题
    targets     目标模型：每个候选发给所有目标模型，并发
    decision    决策模型：对每条回答打 0–5 摩擦分
    digest      聚合每轮统计，生成下一轮反馈
    archive     归档每轮产物到 gan/runs/
    run_all     入口：运行 P 轮
"""
