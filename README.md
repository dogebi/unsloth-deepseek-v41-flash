# unsloth-deepseek-v41-flash

Unsloth Docs「DeepSeek-V4.1-Flash-1214：如何在本地运行」(2026-12-14)을 4개 언어로 정리한 노트.

- 라이브: https://dogebi.github.io/unsloth-deepseek-v41-flash/ (ko) · /en/ · /zh/ · /ja/
- 원문: https://unsloth.ai/docs/zh/mo-xing/deepseek-v4.1-flash (en: /docs/models/deepseek-v4.1-flash)

## 구성

- `scripts/build.py` — 4개 언어 index.html 생성
- `scripts/make_svgs.py` + `charts.json` — 언어별 SVG 차트 3종 (벤치마크, UD 양자화, Engram 테이블)
- `styles.css`(FileOS 다크/라이트) · `theme.js` — 테마 토글

## 갱신

```
python3 scripts/make_svgs.py --spec charts.json --out assets/svg
python3 scripts/build.py
git add -A && git commit -m "..." && git push origin main
```
