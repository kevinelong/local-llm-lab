| model                          |       size |     params | backend    | ngl |  n_cpu_moe | threads |  fa |            test |                  t/s |
| ------------------------------ | ---------: | ---------: | ---------- | --: | ---------: | ------: | --: | --------------: | -------------------: |
| qwen4exp 35B.A3B Q4_K - Medium |  30.63 GiB |    55.52 B | CUDA       |  99 |         40 |      16 |   1 |           pp512 |       430.80 ± 54.09 |
| qwen4exp 35B.A3B Q4_K - Medium |  30.63 GiB |    55.52 B | CUDA       |  99 |         40 |      16 |   1 |           tg128 |         43.80 ± 0.79 |

build: fe1563f36 (13267)
