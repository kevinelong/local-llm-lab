| model                          |       size |     params | backend    | ngl |  n_cpu_moe | threads |  fa | rpk |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | ---------: | ------: | --: | --: | --------------: | -------------------: |
| qwen4exp 35B.A3B Q4_K - Medium |  30.63 GiB |    55.52 B | CUDA       |  99 |         40 |      16 |   1 |   0 |           pp512 |       447.67 ± 64.71 |
| qwen4exp 35B.A3B Q4_K - Medium |  30.63 GiB |    55.52 B | CUDA       |  99 |         40 |      16 |   1 |   0 |           tg128 |         47.91 ± 0.08 |

build: fdbe49388 (13333)
