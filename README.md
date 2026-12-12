# WH40K 11th Edition Companion (GitHub Pages 모듈형 구조)

안정성·정확성과 빠른 초기 로딩 속도를 위해 데이터와 UI를 분리한 GitHub Pages 배포용 저장소 구조입니다.

## 폴더 구조

```text
/ (저장소 루트)
├── index.html                          # 경량 앱 셸 (UI 및 게임 로직)
├── data/
│   ├── core.json                       # 코어 룰, 키워드, 공용 스트라타젬, 미션
│   ├── layouts.json                    # 배치 맵 이미지 (백그라운드 지연 로딩)
│   └── factions/
│       ├── orks.bundle.json            # 브라우저 로딩용 오크 통합 번들
│       ├── orks/
│       │   ├── meta.json               # 오크 디태치먼트, 강화, 스트라타젬
│       │   └── units/*.json            # 오크 유닛별 개별 정본 JSON (53종)
│       ├── space_marines.bundle.json   # 브라우저 로딩용 스페이스 마린 통합 번들
│       └── space_marines/
│           ├── meta.json               # 스페이스 마린 디태치먼트, 강화, 스트라타젬
│           └── units/*.json            # 스페이스 마린 유닛별 개별 정본 JSON (87종)
├── datasheets/                         # (기존 유지) 원본 데이터시트 .webp 이미지 폴더
│   ├── orks/*.webp
│   └── space_marines/*.webp
├── scripts/
│   ├── validate.py                     # 데이터 무결성/OCR 오타/번역 자동 검사 게이트
│   └── build_bundles.py                # units/*.json -> *.bundle.json 컴파일러
└── .github/
    └── workflows/
        └── validate-and-build.yml      # GitHub Push 시 자동 검사 및 Pages 배포
```

## GitHub 설정 방법

1. 저장소 루트에 위 파일·폴더들을 그대로 업로드(Push)합니다. (기존 `datasheets/` 폴더는 그대로 두시면 됩니다.)
2. GitHub 저장소 상단 메뉴 **Settings** → 좌측 **Pages**로 이동합니다.
3. **Build and deployment** → **Source**를 **`GitHub Actions`**로 선택합니다.
4. 이후 `data/factions/.../units/*.json`에서 특정 유닛 파일만 수정해 Push하면, GitHub Actions가 자동으로 `validate.py` 검사와 `build_bundles.py` 번들링을 수행한 뒤 이상이 없을 때만 배포합니다.
