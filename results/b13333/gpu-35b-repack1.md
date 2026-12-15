| model                          |       size |     params | backend    | ngl |  n_cpu_moe | threads |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | ---------: | ------: | --: | --------------: | -------------------: |
| qwen4exp 35B.A3B Q4_K - Medium |  30.63 GiB |    55.52 B | CUDA       |  99 |         40 |      16 |   1 |           pp512 |       449.93 ± 59.66 |
| qwen4exp 35B.A3B Q4_K - Medium |  30.63 GiB |    55.52 B | CUDA       |  99 |         40 |      16 |   1 |           tg128 |         45.92 ± 1.31 |

build: fdbe49388 (13333)
