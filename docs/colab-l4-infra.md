# Colab L4 部署

默认配置为 NVIDIA L4、会话 `l4`、llama.cpp `b13111` 和 **`gemma-4-31b-it-heretic-ara.i1-IQ4_XS.gguf`**（预设 `--model gemma4`，alias `gemma-4-31b-heretic`）；同时保留 `Qwen3.8-27B-Uncensored-Q4_K_M.gguf` 作为可选预设（`--model qwen`，alias `qwen3.8-27b-uncensored`）。服务在 VM 内监听 `127.0.0.1:18080`，默认单并发槽、量化 KV 缓存、`--batch-size 2048 --ubatch-size 512` 和 `n_ctx=131072`。本地客户端通过已登录的 Colab CLI 转发请求。 [llama.cpp b13111](https://github.com/ggml-org/llama.cpp/releases/tag/b13111)

## 脚本分工

| 脚本 | 职责 |
| --- | --- |
| `run_all.py` | 部署 Colab，并启动或复用本机代理。 |
| `infra/up.py` | 确保指定 Colab GPU 会话、运行部署、输出计时。带 `--status` 时只检查现有会话和服务。 |
| `infra/vm_llama_server.py` | 在 VM 检查 GPU 和磁盘，下载文件，启动或复用服务并执行短生成。 |
| `infra/colab_retry.py` | 后台持续申请，启用 `--boot` 时调用 `up.py`。 |
| `infra/colab_client.py` | 转发 OpenAI 兼容的聊天请求。 |
| `infra/local_proxy.py` | 将本机 HTTP 请求和 SSE 转发到 Colab。 |
| `infra/pdf_to_md.py` | 使用 MarkItDown 将 PDF 转成 Markdown。 |

## 调用

在仓库根目录运行。需要 Python 3.10 或更新版本，以及已登录的 Colab CLI。

```bash
colab sessions
python3 infra/up.py --gpu L4 --session l4
python3 infra/up.py --status --session l4
python3 infra/colab_client.py --session l4 --max-tokens 32 '用一句话确认服务在线。'
colab stop --session l4
colab sessions
```

`python3 infra/up.py` 默认选择 L4 和会话 `l4`。部署写入 `runs/l4-deploy-timing-<UTC timestamp>.json`，探活写入 `runs/l4-status-timing-<UTC timestamp>.json`。`--output PATH` 可覆盖报告路径。

`--retry 2` 最多额外申请两次。`--timeout 240` 设置 GPU 分配期限，`--deploy-timeout 1800` 设置部署期限，单位均为秒。

## 下载、实时进度和计时

`up.py` 和 `run_all.py` 会在每个 VM 阶段开始时显示进度（如 `[3/6] downloader_setup ...`），结束时立即显示耗时与状态。六个阶段依次是 GPU 与磁盘检查、llama.cpp 下载与解压、下载器准备、GGUF 下载、服务启动与就绪检查、冒烟推理。部署结束后仍会打印汇总表并保存 JSON。

- `downloader_setup` 记录 VM 是否已有 aria2c、需要通过 apt 安装、回退到 curl，或因 GGUF 已存在而跳过准备。GGUF 冷下载请求 16 个 aria2c 连接，分片下限为 1 MiB，禁用预分配。aria2c 无法安装或下载失败时回退到 curl。
- `gguf_download` 记录下载工具、文件大小、传输字节数和平均下载速率。1 MB 等于 1,000,000 字节。缓存命中时传输字节数为 0，速率为空。curl 会尝试续传其 `.part` 文件。
- `llama_cpp` 记录两个归档各自的下载及解压时间。VM 阶段使用单调时钟。GPU 申请耗时包括查询、申请和服务端确认。端到端总耗时还包括 Colab CLI 和连接开销。
- `server_ready` 探测 `/health` 和 `/props`，确认模型路径和上下文长度。显存单位为 MiB。冒烟延迟为 VM 内单条 HTTP 请求的墙钟时间，生成速度取自服务返回的 token 计时。 [llama.cpp 服务接口](https://raw.githubusercontent.com/ggml-org/llama.cpp/b13111/tools/server/README.md)

## L4 实测对比

下表是 2026 年 12 月 10 日（PST）使用 `n_ctx=262144` 的历史实测，比较 aria2c 优化前后的冷启动和同会话复跑。单位为秒。当前默认 128K 的六阶段部署尚无实测耗时。

| 阶段 | 优化前冷启动 | 优化前同会话复跑 | 优化后冷启动 | 优化后同会话复跑 |
| --- | ---: | ---: | ---: | ---: |
| GPU 分配与确认 | 31.266 | 1.103 | 32.194 | 1.344 |
| GPU 与磁盘检查 | 0.023 | 0.021 | 0.023 | 0.021 |
| llama.cpp 下载与解压 | 30.465 | 0.000576，缓存 | 40.811 | 0.000417，缓存 |
| aria2c 准备 | 不适用 | 不适用 | 32.762，已安装 | 0.000028，跳过 |
| GGUF 下载 | 309.881 | 0.000243，缓存 | 50.851 | 0.000033，缓存 |
| 服务启动或就绪检查 | 6.919 | 0.002473，复用 | 6.883 | 0.001833，复用 |
| 冒烟推理 | 1.278 | 1.259 | 1.274 | 1.258 |
| **端到端总耗时** | **440.252** | **52.283** | **225.173** | **5.139** |

- GGUF 为 16.811 GB。冷下载由原来的 curl 54.249 MB/s 提升到 aria2c 330.59 MB/s。优化后的总耗时包括安装 aria2c。
- 优化后冷启动就绪时占用 21,202 / 23,034 MiB，冒烟生成 16 个 token，速度为 14.70 token/s。复跑复用了健康服务。
- 上一轮申请曾连续收到 HTTP 503。下列优化后数据来自这次成功分配的新 VM。 [优化前冷启动](../runs/l4-deploy-timing-20261210T065441249821Z.json) · [优化前复跑](../runs/l4-deploy-timing-20261210T070211929385Z.json) · [优化后冷启动](../runs/l4-deploy-timing-20261210T190456773757Z.json) · [优化后复跑](../runs/l4-deploy-timing-20261210T190857084354Z.json)

### 128K 六阶段冷启动与并发压测（2026-12-11 UTC）

移除 GGUF SHA-256 校验并切换默认 `n_ctx=131072`、`--batch-size 2048 --ubatch-size 512` 后，单槽冷启动总耗时降至 **141.4 s**（GPU 分配 24.7 s + VM 部署 116.7 s，就绪显存 18,526 / 23,034 MiB）。

固定 `-c 131072`、每路 ~1,882 输入 tokens + `max_tokens=256`、`reasoning_effort="none"` 的并发压测结果（[原始数据](../runs/l4-batch-bench-20261211T015618301950Z.json)）：

| `--parallel` | 单槽上下文 | 墙钟耗时 | 总生成 tokens | 端到端聚合吞吐 | 单槽平均 Decode | 纯 Decode 阶段估算 | 峰值显存 (MiB) | 功耗 (W) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1` | 128K | 16.23 s | 202 | 12.45 tok/s | 14.64 tok/s | ~14.6 tok/s (1.0×) | 18,536 / 23,034 | 71.86 |
| `4` | 32K | 29.04 s | 847 | 29.17 tok/s | 11.62 tok/s | ~46.5 tok/s (3.2×) | 18,906 / 23,034 | 71.90 |
| `8` | 16K | 41.42 s | 1,623 | 39.18 tok/s | 8.81 tok/s | ~70.5 tok/s (4.8×) | 19,488 / 23,034 | 72.46 |

- **批量代理通道（`POST /v1/batch`）**：`infra/local_proxy.py` 新增 `/v1/batch`，通过单次 `colab exec` 在 VM 内线程池并发调用 `llama-server`。在 `--parallel 8` 下端到端实测 8 条请求全部 `200` 且顺序一致，VM 内墙钟 `25.30 s`（8 条单路延迟之和 `117.78 s`，有效加速 **4.65×**），客户端总耗时 `37.65 s`。
- **一键切换模型与并发模式**：
  - 默认 Gemma 4 31B（`1 × 128K`）：`python3 run_all.py`
  - Gemma 4 31B 批量模式（`4 × 32K`，128K 上限为 4 槽）：`python3 run_all.py --parallel 4`（或运行中热切：`python3 infra/up.py --reuse --restart --parallel 4`）
  - 切换 Qwen3.8-27B：`python3 run_all.py --model qwen`（批量可加 `--parallel 8`）
- **Gemma 4 31B 默认配置端到端验收（2026-12-11 UTC）**：零参数运行 `python3 run_all.py` 冷启动耗时 **130.3 s**（其中 `up.py` 117.3 s：L4 分配 5.5 s + 下载部署 111.8 s，就绪显存 `20,714 / 23,034 MiB`，冒烟 `13.98 tok/s`）；单路代理推理 `14.03 tok/s`；重复拉起保护 `1.11 s` 拦截成功；不带 `--model` 热切 `--parallel 4` 耗时 `23.80 s`；`POST /v1/batch` 4 路并发全部 `200` 且顺序一致，VM 内墙钟 `12.07 s`（有效加速 **2.21×**）。[原始数据](../runs/gemma4-default-e2e-20261211T041311373510Z.json)

## 常见问题

- **现有会话或服务**。默认情况下，如果同名 Colab 会话已在运行，`up.py` 和 `run_all.py` 会直接报错退出以防重复拉起；确认要复用已有同名会话时显式加 `--reuse`（且 GPU 类型必须匹配）。需要修改上下文或重启本仓库启动的服务时，显式加 `--reuse --restart`。
- **下载中断**。VM 缓存位于 `/content/colab-llm`。保留会话后重跑可复用已下载文件。curl 回退路径支持续传其 `.part` 文件。如果启动日志显示模型文件损坏，确认相关服务已停后移除该文件并重跑。
- **启动失败**。检查报告中的 `server_ready` 错误和 VM 内的 `/content/colab-llm/server.log`。部署默认使用 128K 上下文，诊断显存问题时可用 `--context` 指定较小值，并在重启现有服务时加 `--restart`。
- **再次使用**。保留同一会话以复用 VM 文件和服务。会话结束后，下一台 VM 会重新下载模型及二进制文件。
