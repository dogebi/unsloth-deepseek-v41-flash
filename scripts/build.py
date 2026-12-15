#!/usr/bin/env python3
"""unsloth-deepseek-v41-flash — Unsloth Docs(zh) DeepSeek-V4.1-Flash-1214 로컬 실행 가이드 정리, 4개 언어."""
import html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATE = "2026.12.15"
SLUG = "unsloth-deepseek-v41-flash"
BASE = f"https://dogebi.github.io/{SLUG}/"
SRC = "https://unsloth.ai/docs/zh/mo-xing/deepseek-v4.1-flash"
SRC_EN = "https://unsloth.ai/docs/models/deepseek-v4.1-flash"

T = {
"ko": {
 "title": "DeepSeek-V4.1-Flash-1214: 로컬에서 실행하는 방법 — Unsloth 가이드 정리",
 "desc": "Unsloth Docs의 DeepSeek-V4.1-Flash-1214 가이드(2026-12-14 최종 업데이트)를 정리한 4개 언어 노트: 233GB GGUF를 64GB 메모리에서 돌리는 Engram·MoE 오프로드, 하드웨어 요구사항, llama.cpp 실행 플래그, 공식·양자화 벤치마크.",
 "kicker": "자료 해부 · 오픈 웨이트 모델",
 "h1a": "233GB를", "h1b": "64GB로 돌리기", "h1e": "DeepSeek-V4.1-Flash-1214",
 "lede": "DeepSeek V4.1 Flash는 코딩·컴퓨터 조작·추론을 위한 오픈 웨이트 MoE 모델이다. 컨텍스트 100만 토큰, 552B 백본 + 196B Engram 파라미터. Unsloth 가이드는 이 모델을 로컬에서 어떻게 돌리고, 양자화가 얼마나 손실이 있는지 측정표와 함께 정리한다.",
 "meta": {"src": "원문", "upd": "최종 업데이트", "sub": "대상"},
 "subjects": "DeepSeek-V4.1-Flash-1214 · GGUF · Engram · llama.cpp · Unsloth Dynamic",
 "toc_title": "목차",
 "toc": [["s1", "한 줄 요약"], ["s2", "12월 14일 업데이트"], ["s3", "하드웨어 요구사항"], ["s4", "로컬 실행"], ["s5", "Engram 테이블"], ["s6", "권장 설정"], ["s7", "공식 벤치마크"], ["s8", "양자화·KLD 분석"], ["s9", "측정 방법론"], ["s10", "출처"]],
 "s1": {"h": "한 줄 요약",
   "p": "233GB짜리 GGUF가 64GB 메모리에서 돈다. 이유는 두 가지 — 110GB Engram 테이블을 디스크에서 스트리밍하고, 115GB MoE는 LRU 캐시로 작은 부분만 상주시키기 때문이다. Flash-1214는 Terminal-Bench 4.1이 39.2에서 61.1로, OSWorld V2.1이 74.9에서 83.3으로 올랐다.",
   "k": [["61.1", "Terminal-Bench 4.1 (1017: 39.2)"], ["83.3", "OSWorld V2.1 (1017: 74.9)"], ["1M", "컨텍스트 토큰"], ["552B + 196B", "백본 + Engram 파라미터"]],
   "note": "수치는 모두 Unsloth 가이드가 인용한 DeepSeek 공식 발표값입니다."},
 "s2": {"h": "12월 14일 업데이트",
   "p": "DeepSeek은 Flash-1214가 1017보다 코딩·컴퓨터 사용·수학 추론에서 향상됐다고 보고한다. Terminal-Bench 4.1 39.2→61.1, OSWorld V2.1 74.9→83.3, THU-ResearchMath 42.7→65.7, Terminal-Bench Science 0.1 11.3→46.5, SWE-sweep 4.9→13.1.",
   "p2": "또한 병렬 도구 호출로 여러 독립 작업을 한 번에 요청할 수 있다. 코딩 에이전트가 한 번의 왕복에서 여러 파일을 읽는 식이다. DeepSeek은 다단계 작업에서 대기 시간이 줄고 출력 토큰 수는 1017과 비슷하다고 한다."},
 "s3": {"h": "하드웨어 요구사항",
   "p": "RAM+VRAM(또는 통합 메모리) 기준: 1-bit 64–80GB, 2-bit 80–96GB, 3-bit 128GB, 4-bit 128–256GB, 8-bit 128–256GB. 2-bit는 UD-IQ2_XXS 80GB, UD-Q2_K_XL 86GB. 1-bit UD-IQ1_S는 Engram을 SSD에 두고 약 128GB RAM+VRAM이 필요하다.",
   "p2": "1-bit UD-IQ1_S GGUF는 5개 샤드 233GB다. 앞 4개 샤드에 122.4GB 가중치, 다섯째에 110.6GB Engram 테이블이 들어가므로 5개 모두 고속 SSD에 두고 컨텍스트·캐시·버퍼용 메모리를 남겨야 한다. Unsloth는 메모리가 부족해도 MoE와 Engram을 자동 오프로드한다.",
   "th": ["비트", "RAM+VRAM / 통합 메모리"],
   "tr": [["1-bit", "64–80 GB (UD-IQ1_S: 약 128 GB)"], ["2-bit", "80–96 GB"], ["3-bit", "128 GB"], ["4-bit", "128–256 GB"], ["8-bit", "128–256 GB"]]},
 "s4": {"h": "로컬 실행",
   "p": "llama.cpp를 DeepSeek-V4.1 지원과 함께 빌드한다. CUDA Ubuntu면 CUDA로, CPU 전용은 -DGGML_CUDA=OFF, macOS는 Metal 기본. UD-IQ1_S 폴더(233GB)를 SSD에 받아 5개 샤드를 같은 폴더에 두고 --model을 00001-of-00005.gguf로 지정한다.",
   "p2": "Engram을 SSD에 두고 --load-mode mmap, --lazy-mode on을 켜서 필요한 행만 읽게 한다. CPU 전용 시스템은 --no-repack으로 두 번째 가중치 복사본이 생기지 않게 한다. Unsloth Desktop(macOS·Windows·Linux)에서도 GGUF 검색·다운로드, CPU/GPU 오프로드 조정, 추론 설정이 가능하다.",
   "p3": "DSpark는 토큰을 먼저 제안하고 주 모델이 검증하는 투기적 디코딩이다. Engram n-gram 테이블과는 별개 — Engram은 학습된 기억, DSpark는 디코딩 가속이다. 지원 런타임과 같은 체크포인트용 드래프트 모델이 필요하며(1017에서 1.3–1.5×), 1017 드래프트 모델은 8GB(Q8_0) 또는 8.5GB(BF16)를 더 쓴다."},
 "s5": {"h": "Engram 테이블 혼용",
   "p": "UD-IQ1_S에는 IQ4_NL Engram 테이블이 들어 있다. 더 높은 정밀도를 원하면 테이블만 바꿀 수 있다 — Q6_K는 110.6GB를 161.3GB로 늘린다. DeepSeek 원본은 MXFP8이고 BF16은 이를 BF16으로 변환한 것인데, llama.cpp 메인라인은 MXFP8을 바로 못 읽는다(Unsloth 분기·Desktop은 가능).",
   "p2": "llama.cpp b12233 이상은 --ple로 Engram 테이블을 직접 지정할 수 있다. Unsloth에서는 모델 선택기 → 톱니바퀴 → 고급 설정 → Memory > Engram Table에서 고르고, CLI는 --engram을 쓴다. --ple을 지원하지 않는 구버전은 5 of 5 이름의 교체 테이블을 수동으로 배치한다.",
   "chart": "ref03",
   "th": ["테이블", "크기", "BF16 대비 RMSE", "사용처"],
   "tr": [["BF16", "393.2 GB", "0 (무손실)", "BF16 기본"],
          ["MXFP8", "202.8 GB", "0 (무손실)", "UD-Q8_K_XL 기본 · 메인라인 불가"],
          ["Q8_0", "208.9 GB", "0.0055", "UD-Q3_K_XL·UD-Q4_K_XL·Q8_0 기본"],
          ["Q6_K", "161.3 GB", "0.0172", "UD-IQ3_XXS·UD-IQ3_S 기본"],
          ["Q5_K", "135.2 GB", "0.0356", "UD-IQ2_XXS·UD-Q2_K_XL 기본"],
          ["IQ4_NL", "110.6 GB", "0.0762", "UD-IQ1_S·UD-IQ1_M 기본"]]},
 "s6": {"h": "권장 설정",
   "p": "DeepSeek 권장: temperature 1.0, top-p 1.0, top-k와 min-p 비활성, 최대 컨텍스트 1,048,576 토큰. 사고(추론)는 기본 켜짐이고 reasoning_effort=75(“high”)다. 1~100 정수를 넣을 수 있고 토큰 제한이 아니라 추론의 상세함을 조절한다. 템플릿은 low=50, medium=62, high=75, max=100을 받는다.",
   "th": ["파라미터", "값"],
   "tr": [["temperature", "1.0"], ["top_p", "1.0"], ["top_k · min_p", "비활성"], ["최대 컨텍스트", "1,048,576 토큰"], ["reasoning_effort", "기본 75 · low 50 / medium 62 / high 75 / max 100"]]},
 "s7": {"h": "공식 벤치마크",
   "p": "DeepSeek 공식 비교에서 Flash-1214는 Terminal-Bench 4.1 61.1로 GPT 6.2 Sol보다 0.4점 낮다. 모든 점수는 원본 모델 기준이라 로컬 GGUF 결과는 다를 수 있다. OSWorld V2.1 별표는 공식 82문항 오프라인 서브셋이며, Minimax·Kimi 점수는 각 모델 보고서 값이다.",
   "chart": "ref01",
   "th": ["벤치마크", "V4.1-Flash-1214", "V4.1-Flash-1017"],
   "tr": [["Terminal-Bench 4.1", "61.1", "39.2"],
          ["Terminal-Bench Science 0.1", "46.5", "11.3"],
          ["SWE-sweep", "13.1", "4.9"],
          ["OSWorld V2.1", "83.3", "74.9"],
          ["THU-ResearchMath", "65.7", "42.7"]],
   "p2": "참고로 1017 대 이전 V4.1-Flash 비교도 문서에 있다: HLE(무도구) 42.6 vs 36.8, Terminal-Bench 4.0 42.3 vs 31.2, DeepSWE v1.1 77.0 vs 74.2, Automation-Bench 60.5 vs 54.8, Apex Bench v1.1 72.1 vs 64.6, BabyVision 92.5 vs 89.6. 점수는 평가 설정·추론 강도·컨텍스트 예산에 따라 달라진다."},
 "s8": {"h": "양자화·KLD 분석",
   "p": "1017 GGUF를 wiki1100·long17k에서 DeepSeek 공식 기준과 비교한 표가 실려 있다. KL이 낮을수록 다음 토큰 확률이 가깝고, top-1이 높을수록 예측이 일치한다. UD-Q4_K_XL은 크기 500.7GB에 wiki1100 top-1 98.2%, UD-Q8_K_XL은 508.4GB에 98.5%다.",
   "chart": "ref02",
   "p2": "Unsloth는 GSQ-RCO의 복원율 주장을 재현하지 못했다고 적는다. AIME25에서 IQ1_M은 98.7% 주장 대비 97.24%[96.23, 98.21](p=0.0013), IQ2_XXS는 99.80% 주장 대비 98.38%(p=0.0001). 100% 주장 3종을 각 16회씩 30문항 측정한 결과 모든 비트폭이 100%에 이르지 못했다고 한다.",
   "p3": "KLD는 양자화의 1차 지표다 — 같은 텍스트에서 양자화 모델의 다음 토큰 예측이 참조 모델과 얼마나 어긋나는지를 잰다. KLD가 0이면 출력이 원본과 같다. Unsloth는 여러 홀드아웃 세트에서 UDv3.1이 GSQ-RCO보다 낫다고 주장한다. 양자화가 추론 길이를 늘린다는 점도 별도 절에서 다룬다.",
   "th": ["UD-IQ1_S부터 Q8_K_XL까지 (1017)", "크기", "wiki1100 KL / top-1", "long17k KL / top-1"],
   "tr": [["UD-IQ1_S", "233.0 GB", "0.457 / 82.8%", "0.364 / 85.1%"],
          ["UD-IQ1_M", "250.4 GB", "0.314 / 87.1%", "0.241 / 88.2%"],
          ["UD-IQ2_XXS", "300.5 GB", "0.203 / 90.5%", "0.142 / 91.2%"],
          ["UD-Q2_K_XL", "334.8 GB", "0.138 / 91.5%", "0.0879 / 93.3%"],
          ["UD-IQ3_XXS", "394.7 GB", "0.0625 / 94.6%", "0.043 / 95.1%"],
          ["UD-IQ3_S", "423.6 GB", "0.0316 / 96.0%", "0.0195 / 96.8%"],
          ["UD-Q3_K_XL", "485.1 GB", "0.0204 / 96.5%", "0.0114 / 97.4%"],
          ["UD-Q4_K_XL", "500.7 GB", "9.00e-03 / 98.2%", "4.46e-03 / 98.5%"],
          ["UD-Q8_K_XL", "508.4 GB", "4.76e-03 / 98.5%", "2.81e-03 / 98.7%"]],
   "p4": "UD-Q4_K_XL은 무손실 MXFP4 전문가 가중치를 유지하고 비전문가 가중치만 Q8_0으로 저장한다. 무손실 Engram 테이블과 함께 평균 KLD 0.0047, UD-Q8_K_XL 대비 top-1 일치율 97.8%(4,096토큰 블록 40개), 퍼플렉서티 차 0.04% 미만이다. 선택 가이드: IQ1_S는 Q8보다 디스크 약 54% 절약, IQ1_M은 17.4GB를 더 써서 wiki1100 top-1이 4.3%p 오른다."},
 "s9": {"h": "측정 방법론",
   "p": "에이전트 벤치마크는 512K 컨텍스트, 일반 벤치마크는 128K를 썼다. 기존 13억 토큰에서 351억 토큰으로 27배 늘렸고, AIME 2025는 64회, Terminal-Bench·DeepSWE는 3회 반복했다. KLD 측정은 12개 과제 영역 약 418K 토큰에서 비손실 BF16 GGUF와 비교했다.",
   "p2": "문서는 오픈 웨이트 1214가 1,043개 텐서를 무손실 재현한다고 적는다 — MoE 전문가 MXFP4 543.6B, Engram 196.6B, FP8 밀집 6.8B, BF16 1.4B, 라우터 등 F32 39.4M, 전부 불일치 0. UD-Q4_K_XL도 같은 무손실 MXFP4 전문가 가중치를 쓴다."},
 "s10": {"h": "출처",
   "p": "원문은 Unsloth Docs(2026-12-14 최종 업데이트) “DeepSeek-V4.1-Flash-1214：如何在本地运行”이다. 이 페이지는 원문의 수치와 구성을 요약·재구성한 노트이며 모든 수치·주장은 원문과 DeepSeek 발표에 귀속된다. Unsloth가 공개한 벤치마크·홍보 주장은 제3자 검증 전으로 읽어야 한다.",
   "links": [["원문 (중국어)", SRC], ["원문 (영어)", SRC_EN], ["Hugging Face 모델", "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214"]],
   "note": "원 문서의 표·그래프는 일부만 이 페이지에 재구성되어 있습니다. 전체 표와 그래프는 원문을 참고하세요."},
 "footer": ["원문: Unsloth Docs — DeepSeek-V4.1-Flash-1214: 如何在本地运行 (2026-12-14)", "정리: dogebi · 4개 언어(ko/en/zh/ja) 요약 노트"],
 "srcnote": "원문과 수치의 권리는 Unsloth Docs와 DeepSeek에 있습니다. 이 페이지는 요약·인용 노트이며 원문 링크를 함께 제공합니다.",
},
"en": {
 "title": "DeepSeek-V4.1-Flash-1214: how to run it locally — Unsloth guide digest",
 "desc": "A four-language digest of Unsloth Docs' DeepSeek-V4.1-Flash-1214 guide (updated 2026-12-14): running a 233GB GGUF on 64GB of memory with Engram and MoE offload, hardware requirements, llama.cpp flags, official and quantization benchmarks.",
 "kicker": "DOCS DIGEST · OPEN-WEIGHT MODELS",
 "h1a": "Running 233GB", "h1b": "on 64GB", "h1e": "DeepSeek-V4.1-Flash-1214",
 "lede": "DeepSeek V4.1 Flash is an open-weight MoE model for coding, computer use and reasoning: a 1M-token context, a 552B backbone and 196B Engram parameters. The Unsloth guide shows how to run it locally and measures how much its quantizations actually lose.",
 "meta": {"src": "Source", "upd": "Last updated", "sub": "Subject"},
 "subjects": "DeepSeek-V4.1-Flash-1214 · GGUF · Engram · llama.cpp · Unsloth Dynamic",
 "toc_title": "Contents",
 "toc": [["s1", "At a glance"], ["s2", "14 December update"], ["s3", "Hardware requirements"], ["s4", "Running locally"], ["s5", "Engram tables"], ["s6", "Recommended settings"], ["s7", "Official benchmarks"], ["s8", "Quantization and KLD"], ["s9", "Methodology"], ["s10", "Source"]],
 "s1": {"h": "At a glance",
   "p": "A 233GB GGUF runs on 64GB of memory for two reasons: the 110GB Engram table streams from disk and the 115GB MoE keeps only a small cache resident via LRU. Flash-1214 lifts Terminal-Bench 4.1 from 39.2 to 61.1 and OSWorld V2.1 from 74.9 to 83.3.",
   "k": [["61.1", "Terminal-Bench 4.1 (1017: 39.2)"], ["83.3", "OSWorld V2.1 (1017: 74.9)"], ["1M", "context tokens"], ["552B + 196B", "backbone + Engram parameters"]],
   "note": "All figures are DeepSeek's official numbers as quoted by the Unsloth guide."},
 "s2": {"h": "14 December update",
   "p": "DeepSeek reports Flash-1214 improves over 1017 in coding, computer use and mathematical reasoning: Terminal-Bench 4.1 39.2→61.1, OSWorld V2.1 74.9→83.3, THU-ResearchMath 42.7→65.7, Terminal-Bench Science 0.1 11.3→46.5, SWE-sweep 4.9→13.1.",
   "p2": "Parallel tool calls let 1214 request several independent operations at once — a coding agent reading several files in one round-trip, for example. DeepSeek reports shorter waits on multi-step tasks with output token counts roughly equal to 1017."},
 "s3": {"h": "Hardware requirements",
   "p": "RAM + VRAM (or unified memory): 1-bit 64–80GB, 2-bit 80–96GB, 3-bit 128GB, 4-bit 128–256GB, 8-bit 128–256GB. For 2-bit, 80GB covers UD-IQ2_XXS and 86GB covers UD-Q2_K_XL. The 1-bit UD-IQ1_S needs about 128GB RAM + VRAM with Engram on SSD.",
   "p2": "UD-IQ1_S is 233GB across five shards: the first four hold 122.4GB of weights, the fifth a 110.6GB Engram table. Keep all five on fast SSD and leave memory for context, cache lines and runtime buffers. Unsloth offloads MoE and Engram automatically even when memory is short.",
   "th": ["Bits", "RAM + VRAM / unified memory"],
   "tr": [["1-bit", "64–80 GB (UD-IQ1_S: about 128 GB)"], ["2-bit", "80–96 GB"], ["3-bit", "128 GB"], ["4-bit", "128–256 GB"], ["8-bit", "128–256 GB"]]},
 "s4": {"h": "Running locally",
   "p": "Build llama.cpp with DeepSeek-V4.1 support: CUDA on Ubuntu, -DGGML_CUDA=OFF for CPU-only, Metal on by default on macOS. Download the UD-IQ1_S folder (233GB) to SSD, keep the five shards together and point --model at the file ending 00001-of-00005.gguf.",
   "p2": "With Engram on SSD keep --load-mode mmap and --lazy-mode on so only needed rows are read. CPU-only systems add --no-repack to avoid a second copy of the weights. Unsloth Desktop (macOS, Windows, Linux) also searches and downloads GGUFs, sets CPU/GPU offload and edits inference settings.",
   "p3": "DSpark is speculative decoding: draft tokens, verified by the main model. It is separate from the Engram n-gram tables — Engram is learned memory, DSpark speeds decoding. It needs a supporting runtime and a draft model for the same checkpoint (1.3–1.5× on 1017); the 1017 draft model costs 8GB (Q8_0) or 8.5GB (BF16) more."},
 "s5": {"h": "Engram tables",
   "p": "UD-IQ1_S ships an IQ4_NL Engram table. You can swap just that table for higher precision — Q6_K grows it from 110.6GB to 161.3GB. DeepSeek stores the table as MXFP8; BF16 converts it to BF16 because mainline llama.cpp cannot load MXFP8 (Unsloth's fork and Desktop can).",
   "p2": "llama.cpp b12233+ loads a table directly with --ple. In Unsloth: model picker → gear → advanced settings → Memory > Engram Table; CLI uses --engram. Older builds without --ple need a manual swap with a replacement table named 5 of 5.",
   "chart": "ref03",
   "th": ["Table", "Size", "RMSE vs BF16", "Used by"],
   "tr": [["BF16", "393.2 GB", "0 (lossless)", "BF16 default"],
          ["MXFP8", "202.8 GB", "0 (lossless)", "UD-Q8_K_XL default · not mainline"],
          ["Q8_0", "208.9 GB", "0.0055", "UD-Q3_K_XL, UD-Q4_K_XL, Q8_0 default"],
          ["Q6_K", "161.3 GB", "0.0172", "UD-IQ3_XXS, UD-IQ3_S default"],
          ["Q5_K", "135.2 GB", "0.0356", "UD-IQ2_XXS, UD-Q2_K_XL default"],
          ["IQ4_NL", "110.6 GB", "0.0762", "UD-IQ1_S, UD-IQ1_M default"]]},
 "s6": {"h": "Recommended settings",
   "p": "DeepSeek recommends temperature 1.0, top-p 1.0, top-k and min-p disabled, and a maximum context of 1,048,576 tokens. Thinking is on by default with reasoning_effort=75 ('high'). It accepts integers 1–100 and is not a token limit; the template also takes low=50, medium=62, high=75 and max=100.",
   "th": ["Parameter", "Value"],
   "tr": [["temperature", "1.0"], ["top_p", "1.0"], ["top_k · min_p", "disabled"], ["max context", "1,048,576 tokens"], ["reasoning_effort", "default 75 · low 50 / medium 62 / high 75 / max 100"]]},
 "s7": {"h": "Official benchmarks",
   "p": "In DeepSeek's official comparison Flash-1214 scores 61.1 on Terminal-Bench 4.1, 0.4 behind GPT 6.2 Sol. All scores are for the original model; local GGUF results may differ. The starred OSWorld V2.1 score uses the official 82-task offline subset, and Minimax and Kimi numbers come from those models' own reports.",
   "chart": "ref01",
   "th": ["Benchmark", "V4.1-Flash-1214", "V4.1-Flash-1017"],
   "tr": [["Terminal-Bench 4.1", "61.1", "39.2"],
          ["Terminal-Bench Science 0.1", "46.5", "11.3"],
          ["SWE-sweep", "13.1", "4.9"],
          ["OSWorld V2.1", "83.3", "74.9"],
          ["THU-ResearchMath", "65.7", "42.7"]],
   "p2": "The document also compares 1017 with the earlier V4.1-Flash: HLE (no tools) 42.6 vs 36.8, Terminal-Bench 4.0 42.3 vs 31.2, DeepSWE v1.1 77.0 vs 74.2, Automation-Bench 60.5 vs 54.8, Apex Bench v1.1 72.1 vs 64.6, BabyVision 92.5 vs 89.6. Scores depend on evaluation settings, reasoning effort and context budget."},
 "s8": {"h": "Quantization and KLD",
   "p": "A table compares 1017 GGUF versions against DeepSeek's official numbers on wiki1100 and long17k. Lower KL means next-token probabilities closer to the reference; higher top-1 means more agreement. UD-Q4_K_XL is 500.7GB at 98.2% wiki1100 top-1; UD-Q8_K_XL is 508.4GB at 98.5%.",
   "chart": "ref02",
   "p2": "Unsloth says it could not reproduce GSQ-RCO's recovery claims. On AIME25, IQ1_M claims 98.7% while they measured 97.24% [96.23, 98.21] (p=0.0013); IQ2_XXS claims 99.80% while they measured 98.38% (p=0.0001). Testing three 100%-claim variants with 16 samples on each of 30 questions, not every bit width reached 100%.",
   "p3": "KLD is the primary quantization metric: how far the quantized model's next-token prediction drifts from the reference for the same text. At KLD 0 the output equals the original. Unsloth reports UDv3.1 beating GSQ-RCO across held-out sets. A separate section covers quantization lengthening reasoning.",
   "th": ["UD-IQ1_S to Q8_K_XL (1017)", "Size", "wiki1100 KL / top-1", "long17k KL / top-1"],
   "tr": [["UD-IQ1_S", "233.0 GB", "0.457 / 82.8%", "0.364 / 85.1%"],
          ["UD-IQ1_M", "250.4 GB", "0.314 / 87.1%", "0.241 / 88.2%"],
          ["UD-IQ2_XXS", "300.5 GB", "0.203 / 90.5%", "0.142 / 91.2%"],
          ["UD-Q2_K_XL", "334.8 GB", "0.138 / 91.5%", "0.0879 / 93.3%"],
          ["UD-IQ3_XXS", "394.7 GB", "0.0625 / 94.6%", "0.043 / 95.1%"],
          ["UD-IQ3_S", "423.6 GB", "0.0316 / 96.0%", "0.0195 / 96.8%"],
          ["UD-Q3_K_XL", "485.1 GB", "0.0204 / 96.5%", "0.0114 / 97.4%"],
          ["UD-Q4_K_XL", "500.7 GB", "9.00e-03 / 98.2%", "4.46e-03 / 98.5%"],
          ["UD-Q8_K_XL", "508.4 GB", "4.76e-03 / 98.5%", "2.81e-03 / 98.7%"]],
   "p4": "UD-Q4_K_XL keeps lossless MXFP4 expert weights and stores only non-expert weights as Q8_0. With a lossless Engram table its mean KLD is 0.0047, 97.8% top-1 agreement with UD-Q8_K_XL over 40 blocks of 4,096 tokens, and perplexity within 0.04%. Picking guide: IQ1_S saves about 54% disk versus Q8; IQ1_M costs 17.4GB more and raises wiki1100 top-1 by 4.3 points."},
 "s9": {"h": "Methodology",
   "p": "Agent benchmarks used a 512K context and general benchmarks 128K. Test volume rose 27× from 1.3B to 35.1B tokens; AIME 2025 ran 64 times, Terminal-Bench and DeepSWE three times. KLD was measured on about 418K tokens across 12 task domains against a lossless BF16 GGUF.",
   "p2": "The document says the open-weight 1214 reproduces all 1,043 tensors losslessly: MoE experts MXFP4 543.6B, Engram 196.6B, FP8 dense 6.8B, BF16 1.4B, router and other F32 39.4M, with zero mismatches. UD-Q4_K_XL keeps the same lossless MXFP4 expert weights."},
 "s10": {"h": "Source",
   "p": "The original is Unsloth Docs (last updated 2026-12-14), 'DeepSeek-V4.1-Flash-1214：如何在本地运行'. This page is a summary and restructuring of its figures; all numbers and claims belong to the original and to DeepSeek's release. Unsloth's published benchmarks and claims have not been independently verified.",
   "links": [["Original (Chinese)", SRC], ["Original (English)", SRC_EN], ["Hugging Face model", "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214"]],
   "note": "Only part of the original tables and charts are reconstructed here; see the original for the full set."},
 "footer": ["Source: Unsloth Docs — DeepSeek-V4.1-Flash-1214: 如何在本地运行 (2026-12-14)", "Digest: dogebi · four languages (ko/en/zh/ja)"],
 "srcnote": "Rights in the original text and figures belong to Unsloth Docs and DeepSeek. This page is a summary and quotes with links to the original.",
},
"zh": {
 "title": "DeepSeek-V4.1-Flash-1214：如何在本地运行 — Unsloth 指南整理",
 "desc": "对 Unsloth Docs《DeepSeek-V4.1-Flash-1214：如何在本地运行》（2026-12-14 最后更新）的四语整理：233GB GGUF 如何在 64GB 内存上运行（Engram 与 MoE 卸载）、硬件要求、llama.cpp 参数、官方与量化基准。",
 "kicker": "文档拆解 · 开放权重模型",
 "h1a": "233GB", "h1b": "跑在 64GB 上", "h1e": "DeepSeek-V4.1-Flash-1214",
 "lede": "DeepSeek V4.1 Flash 是面向编程、电脑操作与推理的开放权重 MoE 模型：100 万 token 上下文，552B 主干参数 + 196B Engram 参数。Unsloth 指南说明如何在本地运行，并用量化对照表给出精度损失。",
 "meta": {"src": "原文", "upd": "最后更新", "sub": "对象"},
 "subjects": "DeepSeek-V4.1-Flash-1214 · GGUF · Engram · llama.cpp · Unsloth Dynamic",
 "toc_title": "目录",
 "toc": [["s1", "一句话总结"], ["s2", "12 月 14 日更新"], ["s3", "硬件要求"], ["s4", "本地运行"], ["s5", "Engram 表"], ["s6", "推荐设置"], ["s7", "官方基准"], ["s8", "量化与 KLD"], ["s9", "评测方法"], ["s10", "来源"]],
 "s1": {"h": "一句话总结",
   "p": "233GB 的 GGUF 能在 64GB 内存上跑，原因有两点：110GB 的 Engram 表从磁盘流式读取，115GB 的 MoE 用 LRU 缓存只常驻一小部分。Flash-1214 把 Terminal-Bench 4.1 从 39.2 提到 61.1，OSWorld V2.1 从 74.9 提到 83.3。",
   "k": [["61.1", "Terminal-Bench 4.1（1017：39.2）"], ["83.3", "OSWorld V2.1（1017：74.9）"], ["1M", "上下文 token"], ["552B + 196B", "主干 + Engram 参数"]],
   "note": "所有数字均为 Unsloth 指南引用的 DeepSeek 官方值。"},
 "s2": {"h": "12 月 14 日更新",
   "p": "DeepSeek 称 Flash-1214 在编程、电脑使用与数学推理上优于 1017：Terminal-Bench 4.1 39.2→61.1，OSWorld V2.1 74.9→83.3，THU-ResearchMath 42.7→65.7，Terminal-Bench Science 0.1 11.3→46.5，SWE-sweep 4.9→13.1。",
   "p2": "并行工具调用让 1214 一次请求多个独立操作，例如编程代理一次往返读多个文件。DeepSeek 称多步任务等待时间更短，输出 token 数与 1017 大致相同。"},
 "s3": {"h": "硬件要求",
   "p": "RAM + VRAM（或统一内存）：1-bit 64–80GB，2-bit 80–96GB，3-bit 128GB，4-bit 128–256GB，8-bit 128–256GB。2-bit 中 UD-IQ2_XXS 建议 80GB，UD-Q2_K_XL 建议 86GB。1-bit UD-IQ1_S 把 Engram 放在 SSD 上时约需 128GB RAM+VRAM。",
   "p2": "UD-IQ1_S GGUF 共 233GB、5 个分片：前 4 个分片 122.4GB 权重，第 5 个是 110.6GB Engram 表，全部放在高速 SSD，并给上下文、缓存行和运行缓冲区留出内存。内存不足时 Unsloth 会自动卸载 MoE 与 Engram。",
   "th": ["位宽", "RAM+VRAM / 统一内存"],
   "tr": [["1-bit", "64–80 GB（UD-IQ1_S：约 128 GB）"], ["2-bit", "80–96 GB"], ["3-bit", "128 GB"], ["4-bit", "128–256 GB"], ["8-bit", "128–256 GB"]]},
 "s4": {"h": "本地运行",
   "p": "构建支持 DeepSeek-V4.1 的 llama.cpp：Ubuntu 用 CUDA，纯 CPU 用 -DGGML_CUDA=OFF，macOS 默认启用 Metal。把 UD-IQ1_S 文件夹（233GB）下到 SSD，5 个分片放在同一文件夹，--model 指向 00001-of-00005.gguf。",
   "p2": "Engram 在 SSD 上时保持 --load-mode mmap 与 --lazy-mode on，按需读取行。纯 CPU 系统加 --no-repack 避免分配第二份权重。Unsloth Desktop（macOS·Windows·Linux）可搜索下载 GGUF、调整 CPU/GPU 卸载与推理设置。",
   "p3": "DSpark 是投机解码：先提出多个 token 再由主模型验证。它与 Engram n-gram 表相互独立——Engram 是学得的记忆，DSpark 加速解码。需要支持的运行时与同一检查点的草稿模型（1017 上提升 1.3–1.5 倍），1017 草稿模型额外占 8GB（Q8_0）或 8.5GB（BF16）。"},
 "s5": {"h": "Engram 表",
   "p": "UD-IQ1_S 自带 IQ4_NL Engram 表。想要更高精度可只替换该表——Q6_K 将 110.6GB 增至 161.3GB。DeepSeek 原始存为 MXFP8，BF16 是把 MXFP8 转成 BF16，因为 llama.cpp 主线无法直接加载 MXFP8（Unsloth 分支与 Desktop 可以）。",
   "p2": "llama.cpp b12233 及以上可用 --ple 直接加载表。Unsloth 中：模型选择器 → 齿轮 → 高级设置 → Memory > Engram Table；命令行用 --engram。不支持 --ple 的旧版需手动替换 5 of 5 编号的表。",
   "chart": "ref03",
   "th": ["表", "大小", "相对 BF16 的 RMSE", "使用"],
   "tr": [["BF16", "393.2 GB", "0（无损）", "BF16 默认"],
          ["MXFP8", "202.8 GB", "0（无损）", "UD-Q8_K_XL 默认 · 主线不支持"],
          ["Q8_0", "208.9 GB", "0.0055", "UD-Q3_K_XL、UD-Q4_K_XL、Q8_0 默认"],
          ["Q6_K", "161.3 GB", "0.0172", "UD-IQ3_XXS、UD-IQ3_S 默认"],
          ["Q5_K", "135.2 GB", "0.0356", "UD-IQ2_XXS、UD-Q2_K_XL 默认"],
          ["IQ4_NL", "110.6 GB", "0.0762", "UD-IQ1_S、UD-IQ1_M 默认"]]},
 "s6": {"h": "推荐设置",
   "p": "DeepSeek 建议 temperature 1.0、top-p 1.0、禁用 top-k 与 min-p，最大上下文 1,048,576 token。默认开启思考，reasoning_effort=75（high），可填 1–100 的整数，不是 token 限制；模板也接受 low=50、medium=62、high=75、max=100。",
   "th": ["参数", "值"],
   "tr": [["temperature", "1.0"], ["top_p", "1.0"], ["top_k · min_p", "禁用"], ["最大上下文", "1,048,576 token"], ["reasoning_effort", "默认 75 · low 50 / medium 62 / high 75 / max 100"]]},
 "s7": {"h": "官方基准",
   "p": "在 DeepSeek 官方对比中，Flash-1214 的 Terminal-Bench 4.1 为 61.1，仅比 GPT 6.2 Sol 低 0.4 分。这些分数针对原模型，本地 GGUF 结果可能不同。OSWorld V2.1 带星号分数使用官方 82 题离线子集，Minimax、Kimi 分数来自各自模型报告。",
   "chart": "ref01",
   "th": ["基准", "V4.1-Flash-1214", "V4.1-Flash-1017"],
   "tr": [["Terminal-Bench 4.1", "61.1", "39.2"],
          ["Terminal-Bench Science 0.1", "46.5", "11.3"],
          ["SWE-sweep", "13.1", "4.9"],
          ["OSWorld V2.1", "83.3", "74.9"],
          ["THU-ResearchMath", "65.7", "42.7"]],
   "p2": "文档也给出 1017 对比早期 V4.1-Flash：HLE（不用工具）42.6 对 36.8，Terminal-Bench 4.0 42.3 对 31.2，DeepSWE v1.1 77.0 对 74.2，Automation-Bench 60.5 对 54.8，Apex Bench v1.1 72.1 对 64.6，BabyVision 92.5 对 89.6。得分取决于评测设置、推理强度与上下文预算。"},
 "s8": {"h": "量化与 KLD",
   "p": "文档给出 1017 GGUF 在 wiki1100 与 long17k 上对比 DeepSeek 官方基准的表。KL 越低下一个 token 概率越接近，top-1 越高预测越一致。UD-Q4_K_XL 为 500.7GB、wiki1100 top-1 98.2%；UD-Q8_K_XL 为 508.4GB、98.5%。",
   "chart": "ref02",
   "p2": "Unsloth 表示无法复现 GSQ-RCO 的恢复率数据。AIME25 上 IQ1_M 宣称 98.7%，实测 97.24%[96.23, 98.21]（p=0.0013）；IQ2_XXS 宣称 99.80%，实测 98.38%（p=0.0001）。对三种宣称 100% 的量化版本各 30 题×16 样本测试，并非所有位宽都能达到 100%。",
   "p3": "KLD 是量化的首要指标——同一段文本下，量化模型的下一个 token 预测与参考模型偏离多少。KLD 为 0 表示输出与原始一致。Unsloth 称在多个留出集上 UDv3.1 都优于 GSQ-RCO。文档另有小节讨论量化会拉长推理长度。",
   "th": ["UD-IQ1_S 至 Q8_K_XL（1017）", "大小", "wiki1100 KL / top-1", "long17k KL / top-1"],
   "tr": [["UD-IQ1_S", "233.0 GB", "0.457 / 82.8%", "0.364 / 85.1%"],
          ["UD-IQ1_M", "250.4 GB", "0.314 / 87.1%", "0.241 / 88.2%"],
          ["UD-IQ2_XXS", "300.5 GB", "0.203 / 90.5%", "0.142 / 91.2%"],
          ["UD-Q2_K_XL", "334.8 GB", "0.138 / 91.5%", "0.0879 / 93.3%"],
          ["UD-IQ3_XXS", "394.7 GB", "0.0625 / 94.6%", "0.043 / 95.1%"],
          ["UD-IQ3_S", "423.6 GB", "0.0316 / 96.0%", "0.0195 / 96.8%"],
          ["UD-Q3_K_XL", "485.1 GB", "0.0204 / 96.5%", "0.0114 / 97.4%"],
          ["UD-Q4_K_XL", "500.7 GB", "9.00e-03 / 98.2%", "4.46e-03 / 98.5%"],
          ["UD-Q8_K_XL", "508.4 GB", "4.76e-03 / 98.5%", "2.81e-03 / 98.7%"]],
   "p4": "UD-Q4_K_XL 保留无损 MXFP4 专家权重，仅把非专家权重存为 Q8_0。配合无损 Engram 表时平均 KLD 0.0047，在 40 个 4,096 token 文本块上与 UD-Q8_K_XL 的 top-1 一致率 97.8%，困惑度差不到 0.04%。选择建议：IQ1_S 比 Q8 省约 54% 磁盘；IQ1_M 多占 17.4GB，wiki1100 top-1 提高 4.3 个百分点。"},
 "s9": {"h": "评测方法",
   "p": "代理类基准使用 512K 上下文，通用基准使用 128K。测试量从 13 亿 token 增至 351 亿 token（27 倍）；AIME 2025 每种量化跑 64 次，Terminal-Bench、DeepSWE 各 3 次。KLD 在 12 个任务领域约 418K token 上与无损 BF16 GGUF 对比。",
   "p2": "文档称开源 1214 无损重建全部 1,043 个张量：MoE 专家 MXFP4 543.6B、Engram 196.6B、FP8 稠密 6.8B、BF16 1.4B、路由等 F32 39.4M，均无不匹配。UD-Q4_K_XL 也保留同样的无损 MXFP4 专家权重。"},
 "s10": {"h": "来源",
   "p": "原文为 Unsloth Docs（2026-12-14 最后更新）《DeepSeek-V4.1-Flash-1214：如何在本地运行》。本页是对其数字与结构的摘要，所有数字与主张归原文及 DeepSeek 发布所有。Unsloth 公布的基准与说法尚未经第三方验证。",
   "links": [["原文（中文）", SRC], ["原文（英文）", SRC_EN], ["Hugging Face 模型", "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214"]],
   "note": "原文档的表格与图表仅部分在本页重列，完整内容请查看原文。"},
 "footer": ["原文：Unsloth Docs — DeepSeek-V4.1-Flash-1214：如何在本地运行（2026-12-14）", "整理：dogebi · 四语（ko/en/zh/ja）摘要"],
 "srcnote": "原文与数字的权利归 Unsloth Docs 与 DeepSeek 所有。本页为摘要引用并附原文链接。",
},
"ja": {
 "title": "DeepSeek-V4.1-Flash-1214：ローカルで実行する方法 — Unsloth ガイド整理",
 "desc": "Unsloth Docs「DeepSeek-V4.1-Flash-1214：如何在本地运行」（2026-12-14 最終更新）の 4 言語整理：233GB の GGUF を 64GB メモリで動かす Engram・MoE オフロード、ハードウェア要件、llama.cpp フラグ、公式・量子化ベンチマーク。",
 "kicker": "ドキュメント解剖 · オープンウェイトモデル",
 "h1a": "233GB を", "h1b": "64GB で動かす", "h1e": "DeepSeek-V4.1-Flash-1214",
 "lede": "DeepSeek V4.1 Flash はコーディング・コンピュータ操作・推論のためのオープンウェイト MoE モデル。コンテキスト 100 万トークン、552B バックボーン + 196B Engram パラメータ。Unsloth のガイドはローカル実行手順と量子化による損失の測定表を示す。",
 "meta": {"src": "原文", "upd": "最終更新", "sub": "対象"},
 "subjects": "DeepSeek-V4.1-Flash-1214 · GGUF · Engram · llama.cpp · Unsloth Dynamic",
 "toc_title": "目次",
 "toc": [["s1", "一行まとめ"], ["s2", "12 月 14 日更新"], ["s3", "ハードウェア要件"], ["s4", "ローカル実行"], ["s5", "Engram テーブル"], ["s6", "推奨設定"], ["s7", "公式ベンチマーク"], ["s8", "量子化と KLD"], ["s9", "測定方法"], ["s10", "出典"]],
 "s1": {"h": "一行まとめ",
   "p": "233GB の GGUF が 64GB メモリで動く理由は 2 つ。110GB の Engram テーブルをディスクからストリーミングし、115GB の MoE は LRU キャッシュで小さな部分だけ常駐させる。Flash-1214 は Terminal-Bench 4.1 を 39.2→61.1、OSWorld V2.1 を 74.9→83.3 に上げた。",
   "k": [["61.1", "Terminal-Bench 4.1（1017：39.2）"], ["83.3", "OSWorld V2.1（1017：74.9）"], ["1M", "コンテキストトークン"], ["552B + 196B", "バックボーン + Engram パラメータ"]],
   "note": "数値はすべて Unsloth ガイドが引用した DeepSeek 公式値です。"},
 "s2": {"h": "12 月 14 日更新",
   "p": "DeepSeek は Flash-1214 が 1017 よりコーディング・コンピュータ操作・数学推論で向上したと報告する。Terminal-Bench 4.1 39.2→61.1、OSWorld V2.1 74.9→83.3、THU-ResearchMath 42.7→65.7、Terminal-Bench Science 0.1 11.3→46.5、SWE-sweep 4.9→13.1。",
   "p2": "並列ツール呼び出しにより 1214 は複数の独立した操作を一度に要求できる。コーディングエージェントが 1 往復で複数ファイルを読むなど。DeepSeek は多段タスクの待ち時間が減り、出力トークン数は 1017 とほぼ同じと述べる。"},
 "s3": {"h": "ハードウェア要件",
   "p": "RAM + VRAM（または統合メモリ）：1-bit 64–80GB、2-bit 80–96GB、3-bit 128GB、4-bit 128–256GB、8-bit 128–256GB。2-bit は UD-IQ2_XXS 80GB、UD-Q2_K_XL 86GB。1-bit UD-IQ1_S は Engram を SSD に置いて約 128GB RAM+VRAM が必要。",
   "p2": "UD-IQ1_S GGUF は 5 シャード 233GB。最初の 4 シャードに 122.4GB の重み、5 番目に 110.6GB の Engram テーブルが入るため、5 つとも高速 SSD に置き、コンテキスト・キャッシュ・バッファ用のメモリを残す。メモリ不足でも Unsloth は MoE と Engram を自動オフロードする。",
   "th": ["ビット", "RAM+VRAM / 統合メモリ"],
   "tr": [["1-bit", "64–80 GB（UD-IQ1_S：約 128 GB）"], ["2-bit", "80–96 GB"], ["3-bit", "128 GB"], ["4-bit", "128–256 GB"], ["8-bit", "128–256 GB"]]},
 "s4": {"h": "ローカル実行",
   "p": "DeepSeek-V4.1 対応で llama.cpp をビルドする。Ubuntu は CUDA、CPU のみは -DGGML_CUDA=OFF、macOS は Metal 既定。UD-IQ1_S フォルダ（233GB）を SSD に置き、5 シャードを同じフォルダに入れて --model を 00001-of-00005.gguf に向ける。",
   "p2": "Engram を SSD に置くときは --load-mode mmap と --lazy-mode on を有効にし、必要な行だけ読む。CPU 専用機は --no-repack で重みの二重コピーを避ける。Unsloth Desktop（macOS・Windows・Linux）でも GGUF の検索とダウンロード、CPU/GPU オフロード調整、推論設定ができる。",
   "p3": "DSpark はトークンを先に提案し主モデルが検証する投機的デコード。Engram n-gram テーブルとは別物で、Engram は学習された記憶、DSpark はデコード加速。対応ランタイムと同一チェックポイント用のドラフトモデルが必要（1017 で 1.3–1.5×）。1017 ドラフトモデルは 8GB（Q8_0）または 8.5GB（BF16）を追加で使う。"},
 "s5": {"h": "Engram テーブル",
   "p": "UD-IQ1_S には IQ4_NL Engram テーブルが付く。高精度にしたい場合はそのテーブルだけ交換できる——Q6_K で 110.6GB が 161.3GB になる。DeepSeek は MXFP8 で保存し、BF16 はそれを BF16 に変換したもの。llama.cpp メインラインは MXFP8 を直接読めない（Unsloth のフォークと Desktop は可能）。",
   "p2": "llama.cpp b12233 以降は --ple でテーブルを直接読み込める。Unsloth ではモデル選択 → 歯車 → 詳細設定 → Memory > Engram Table、CLI は --engram。--ple 非対応の旧版は 5 of 5 名の交換テーブルを手動で置く。",
   "chart": "ref03",
   "th": ["テーブル", "サイズ", "BF16 比 RMSE", "既定"],
   "tr": [["BF16", "393.2 GB", "0（無損失）", "BF16 既定"],
          ["MXFP8", "202.8 GB", "0（無損失）", "UD-Q8_K_XL 既定 · メインライン不可"],
          ["Q8_0", "208.9 GB", "0.0055", "UD-Q3_K_XL・UD-Q4_K_XL・Q8_0 既定"],
          ["Q6_K", "161.3 GB", "0.0172", "UD-IQ3_XXS・UD-IQ3_S 既定"],
          ["Q5_K", "135.2 GB", "0.0356", "UD-IQ2_XXS・UD-Q2_K_XL 既定"],
          ["IQ4_NL", "110.6 GB", "0.0762", "UD-IQ1_S・UD-IQ1_M 既定"]]},
 "s6": {"h": "推奨設定",
   "p": "DeepSeek 推奨は temperature 1.0、top-p 1.0、top-k と min-p 無効、最大コンテキスト 1,048,576 トークン。思考は既定で有効、reasoning_effort=75（high）。1〜100 の整数を入れられ、トークン上限ではなく推論の詳しさを調整する。テンプレートは low=50、medium=62、high=75、max=100 も受ける。",
   "th": ["パラメータ", "値"],
   "tr": [["temperature", "1.0"], ["top_p", "1.0"], ["top_k · min_p", "無効"], ["最大コンテキスト", "1,048,576 トークン"], ["reasoning_effort", "既定 75 · low 50 / medium 62 / high 75 / max 100"]]},
 "s7": {"h": "公式ベンチマーク",
   "p": "DeepSeek 公式比較で Flash-1214 の Terminal-Bench 4.1 は 61.1、GPT 6.2 Sol より 0.4 低い。スコアはすべて元モデル基準で、ローカル GGUF の結果は異なり得る。OSWorld V2.1 の星印は公式 82 問オフラインサブセット、Minimax・Kimi の点は各モデルの報告値。",
   "chart": "ref01",
   "th": ["ベンチマーク", "V4.1-Flash-1214", "V4.1-Flash-1017"],
   "tr": [["Terminal-Bench 4.1", "61.1", "39.2"],
          ["Terminal-Bench Science 0.1", "46.5", "11.3"],
          ["SWE-sweep", "13.1", "4.9"],
          ["OSWorld V2.1", "83.3", "74.9"],
          ["THU-ResearchMath", "65.7", "42.7"]],
   "p2": "1017 と旧 V4.1-Flash の比較もある：HLE（ツールなし）42.6 対 36.8、Terminal-Bench 4.0 42.3 対 31.2、DeepSWE v1.1 77.0 対 74.2、Automation-Bench 60.5 対 54.8、Apex Bench v1.1 72.1 対 64.6、BabyVision 92.5 対 89.6。スコアは評価設定・推論強度・コンテキスト予算で変わる。"},
 "s8": {"h": "量子化と KLD",
   "p": "1017 GGUF を wiki1100・long17k で DeepSeek 公式基準と比較した表がある。KL が低いほど次のトークン確率が近く、top-1 が高いほど予測が一致する。UD-Q4_K_XL は 500.7GB で wiki1100 top-1 98.2%、UD-Q8_K_XL は 508.4GB で 98.5%。",
   "chart": "ref02",
   "p2": "Unsloth は GSQ-RCO の回復率主張を再現できなかったと記す。AIME25 で IQ1_M は 98.7% 主張に対し 97.24%[96.23, 98.21]（p=0.0013）、IQ2_XXS は 99.80% 主張に対し 98.38%（p=0.0001）。100% 主張の 3 種を各 30 問×16 サンプルで測り、すべてのビット幅が 100% に達したわけではなかった。",
   "p3": "KLD は量子化の第一指標で、同じテキストで量子化モデルの次のトークン予測が参照モデルからどれだけずれるかを測る。KLD が 0 なら出力は元と同じ。Unsloth は複数のホールドアウトで UDv3.1 が GSQ-RCO を上回ると主張する。量子化が推論長を伸ばす点は別節で扱う。",
   "th": ["UD-IQ1_S〜Q8_K_XL（1017）", "サイズ", "wiki1100 KL / top-1", "long17k KL / top-1"],
   "tr": [["UD-IQ1_S", "233.0 GB", "0.457 / 82.8%", "0.364 / 85.1%"],
          ["UD-IQ1_M", "250.4 GB", "0.314 / 87.1%", "0.241 / 88.2%"],
          ["UD-IQ2_XXS", "300.5 GB", "0.203 / 90.5%", "0.142 / 91.2%"],
          ["UD-Q2_K_XL", "334.8 GB", "0.138 / 91.5%", "0.0879 / 93.3%"],
          ["UD-IQ3_XXS", "394.7 GB", "0.0625 / 94.6%", "0.043 / 95.1%"],
          ["UD-IQ3_S", "423.6 GB", "0.0316 / 96.0%", "0.0195 / 96.8%"],
          ["UD-Q3_K_XL", "485.1 GB", "0.0204 / 96.5%", "0.0114 / 97.4%"],
          ["UD-Q4_K_XL", "500.7 GB", "9.00e-03 / 98.2%", "4.46e-03 / 98.5%"],
          ["UD-Q8_K_XL", "508.4 GB", "4.76e-03 / 98.5%", "2.81e-03 / 98.7%"]],
   "p4": "UD-Q4_K_XL は無損失 MXFP4 エキスパート重みを保ち、非エキスパートだけ Q8_0 で保存する。無損失 Engram テーブルと併用で平均 KLD 0.0047、4,096 トークンブロック 40 個で UD-Q8_K_XL との top-1 一致率 97.8%、パープレキシティ差 0.04% 未満。選択指針：IQ1_S は Q8 よりディスク約 54% 節約、IQ1_M は 17.4GB 増で wiki1100 top-1 が 4.3 ポイント上がる。"},
 "s9": {"h": "測定方法",
   "p": "エージェント系ベンチは 512K コンテキスト、一般ベンチは 128K。テスト量を 13 億から 351 億トークンへ 27 倍に増やし、AIME 2025 は 64 回、Terminal-Bench・DeepSWE は 3 回反復した。KLD は 12 領域・約 418K トークンで無損失 BF16 GGUF と比較した。",
   "p2": "文書はオープンウェイト 1214 が 1,043 テンソルを無損失で再現すると記す——MoE エキスパート MXFP4 543.6B、Engram 196.6B、FP8 デンス 6.8B、BF16 1.4B、ルーター等 F32 39.4M、不一致ゼロ。UD-Q4_K_XL も同じ無損失 MXFP4 エキスパート重みを使う。"},
 "s10": {"h": "出典",
   "p": "原文は Unsloth Docs（2026-12-14 最終更新）「DeepSeek-V4.1-Flash-1214：如何在本地运行」。本ページは原文の数値と構成を要約したノートで、すべての数値と主張は原文と DeepSeek の発表に帰属する。Unsloth が公開したベンチと主張は第三者検証前と読むべきだ。",
   "links": [["原文（中国語）", SRC], ["原文（英語）", SRC_EN], ["Hugging Face モデル", "https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214"]],
   "note": "原文の表・グラフは一部のみ本ページに再構成しています。全体は原文を参照してください。"},
 "footer": ["原文：Unsloth Docs — DeepSeek-V4.1-Flash-1214：如何在本地运行（2026-12-14）", "整理：dogebi · 4 言語（ko/en/zh/ja）要約ノート"],
 "srcnote": "原文と数値の権利は Unsloth Docs と DeepSeek にあります。本ページは要約引用で原文リンクを併記します。",
},
}

SECTIONS = ["s1", "s2", "s3", "s4", "s5", "s6", "s7", "s8", "s9", "s10"]


def esc(s):
    return html.escape(str(s), quote=True)


def table(rows, head=None, cls=""):
    c = f' class="{cls}"' if cls else ""
    out = [f'<div class="tablewrap"><table{c}>']
    if head:
        out.append('<thead><tr>' + "".join(f'<th>{esc(h)}</th>' for h in head) + '</tr></thead>')
    out.append('<tbody>')
    for r in rows:
        out.append('<tr>' + "".join(f'<td>{esc(x)}</td>' for x in r) + '</tr>')
    out.append('</tbody></table></div>')
    return "".join(out)


def page(lang, t):
    pre = "" if lang == "ko" else "../"
    w = []
    w.append('<!doctype html>')
    w.append(f'<html lang="{lang}" data-theme-default="dark">')
    w.append('<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">')
    w.append(f'<title>{esc(t["title"])}</title>')
    w.append(f'<meta name="description" content="{esc(t["desc"])}">')
    w.append('<meta name="theme-color" content="#f6f5fa" media="(prefers-color-scheme: light)">')
    w.append('<meta name="theme-color" content="#0c0b14" media="(prefers-color-scheme: dark)">')
    w.append('<script>(function(){try{var s=localStorage.getItem("theme");if(s==="light"||s==="dark")document.documentElement.dataset.theme=s;}catch(e){}})();</script>')
    w.append(f'<link rel="stylesheet" href="{pre}styles.css">')
    for lg in ("ko", "en", "zh", "ja"):
        w.append(f'<link rel="alternate" hreflang="{lg}" href="{BASE}{"" if lg == "ko" else lg + "/"}">')
    w.append(f'<link rel="alternate" hreflang="x-default" href="{BASE}">')
    w.append('</head><body>')

    langs = [("ko", "", "KO"), ("en", "en/", "EN"), ("zh", "zh/", "中文"), ("ja", "ja/", "日本語")]
    links = "".join(f'<a{" class=\"on\"" if lg == lang else ""} href="{pre}{href}">{lbl}</a>' for lg, href, lbl in langs)
    theme_btn = ('<button class="themebtn" type="button" data-theme-toggle aria-label="Toggle dark mode">'
                 '<span class="moon" aria-hidden="true"></span><span class="sun" aria-hidden="true"></span></button>')
    w.append(f'<div class="topbar"><div class="wrap"><span>{esc(t["kicker"])} / {DATE}</span>'
             f'<span class="right">{theme_btn}<span class="langs">{links}</span></span></div></div>')

    w.append('<header class="wrap"><div class="hero"><div>')
    w.append(f'<p class="kicker">{esc(t["kicker"])}</p>')
    w.append(f'<h1>{esc(t["h1a"])}<br>{esc(t["h1b"])}<br><em>{esc(t["h1e"])}</em></h1>')
    w.append(f'<p class="lede">{esc(t["lede"])}</p>')
    w.append('</div><dl class="hero-meta">')
    w.append(f'<dt>{esc(t["meta"]["src"])}</dt><dd>Unsloth Docs<br>「DeepSeek-V4.1-Flash-1214：如何在本地运行」</dd>')
    w.append(f'<dt>{esc(t["meta"]["upd"])}</dt><dd>2026-12-14</dd>')
    w.append(f'<dt>{esc(t["meta"]["sub"])}</dt><dd>{esc(t["subjects"])}</dd>')
    w.append('</dl></div></header>')

    w.append('<div class="wrap"><div class="shell"><aside class="toc">')
    w.append(f'<div class="toc-title">{esc(t["toc_title"])}</div>')
    for hid, label in t["toc"]:
        w.append(f'<a href="#{hid}">{esc(label)}</a>')
    w.append('</aside><main>')

    for i, key in enumerate(SECTIONS, 1):
        s = t[key]
        w.append(f'<section id="{key}"><h2><span class="num">{i:02d}</span>{esc(s["h"])}</h2>')
        if "p" in s:
            w.append(f'<p>{esc(s["p"])}</p>')
        if key == "s1":
            w.append('<div class="kpis">')
            for v, k in s["k"]:
                w.append(f'<div class="kpi"><span class="v">{esc(v)}</span><span class="k">{esc(k)}</span></div>')
            w.append('</div>')
            w.append(f'<p class="small">{esc(s["note"])}</p>')
        if "tr" in s:
            w.append(table(s["tr"], s["th"]))
        if "chart" in s:
            cid = s["chart"]
            w.append(f'<figure><img src="{pre}assets/svg/{lang}/{cid}.svg" alt="{esc(s["h"])}" width="1600" height="900">'
                     f'<figcaption><b>{esc(cid)}</b></figcaption></figure>')
        if "p2" in s:
            w.append(f'<p>{esc(s["p2"])}</p>')
        if "p3" in s:
            w.append(f'<p>{esc(s["p3"])}</p>')
        if "p4" in s:
            w.append(f'<p>{esc(s["p4"])}</p>')
        if "links" in s:
            for label, url in s["links"]:
                w.append(f'<p><a href="{esc(url)}" target="_blank" rel="noopener">{esc(label)}</a></p>')
        if "note" in s and key != "s1":
            w.append(f'<p class="small">{esc(s["note"])}</p>')
        w.append('</section>')

    w.append(f'<p class="small" style="padding-bottom:40px">{esc(t["srcnote"])}</p>')
    w.append('</main></div></div>')
    w.append('<footer><div class="wrap">')
    w.append(f'<div>{esc(t["footer"][0])}<br>정리 dogebi</div><div>{esc(t["footer"][1])}<br>{DATE}</div>')
    w.append('</div></footer>')
    w.append(f'<script>window.LANG="{lang}";</script>')
    w.append(f'<script src="{pre}theme.js" defer></script>')
    w.append('<script>')
    w.append('document.documentElement.style.scrollBehavior="auto";')
    w.append('const links=[...document.querySelectorAll("aside.toc a")];')
    w.append('const secs=links.map(a=>document.querySelector(a.getAttribute("href"))).filter(Boolean);')
    w.append("const obs=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)links.forEach(a=>a.classList.toggle(\"on\",a.getAttribute(\"href\")===\"#\"+e.target.id));}),{rootMargin:\"-15% 0px -70% 0px\"});")
    w.append('secs.forEach(s=>obs.observe(s));')
    w.append('</script></body></html>')
    return "\n".join(w) + "\n"


def main():
    for lang, t in T.items():
        d = ROOT if lang == "ko" else ROOT / lang
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(page(lang, t), encoding="utf-8")
        print("wrote", d / "index.html")


if __name__ == "__main__":
    main()
