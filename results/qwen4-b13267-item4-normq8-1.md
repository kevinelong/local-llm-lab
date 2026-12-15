| model                          |       size |     params | backend    | ngl |  n_cpu_moe | threads |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | ---------: | ------: | --: | --------------: | -------------------: |
| qwen4exp 35B.A3B Q4_K - Medium |  30.63 GiB |    55.52 B | CUDA       |  99 |         40 |      16 |   1 |           pp512 |       438.70 ± 68.17 |
| qwen4exp 35B.A3B Q4_K - Medium |  30.63 GiB |    55.52 B | CUDA       |  99 |         40 |      16 |   1 |           tg128 |         47.03 ± 1.32 |

build: fe1563f36 (13267)
