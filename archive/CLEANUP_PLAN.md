# 📂 파일 정리 계획

## 현재 상태 (18개 파일)

### ✅ **핵심 파일 (유지)** - 7개
1. `crypto_analyzer.py` - 메인 분석 엔진
2. `enhanced_analyzer.py` - 거시 분석
3. `temporal_analyzer.py` - 시간 패턴 분석
4. `correlation_analyzer.py` - 상관관계 분석
5. `run_full_analysis.py` - **메인 실행 스크립트**
6. `requirements.txt` - 의존성
7. `README.md` - 메인 문서

### 📁 **문서 정리 (통합)** - 5개 → 1개
- ❌ `ANALYSIS_COMPLETENESS.md` (삭제, README에 통합)
- ❌ `EXECUTION_GUIDE.md` (삭제, README에 통합)
- ❌ `INDICATOR_CHECKLIST.md` (삭제, README에 통합)
- ❌ `NEW_INDICATORS_GUIDE.md` (삭제, README에 통합)
- ✅ `README.md` (확장하여 모든 정보 통합)

### 🗂️ **레거시/참고용 (archive 폴더로 이동)** - 4개
- 📦 `crypto_buy_planner.py` (원본 하드코딩 버전)
- 📦 `example_usage.py` (README 예제로 충분)
- 📦 `ChatGPT-암호화폐 매수 시기.md` (연구 자료)
- 📦 `result.json` (이전 실행 결과)

### 🧪 **테스트 파일 (tests 폴더로 이동)** - 2개
- 🧪 `test_modules.py`
- 🧪 `test_new_indicators.py`

### 🚀 **실행 스크립트 (scripts 폴더로 이동)** - 2개
- 🚀 `run_analysis.sh`
- 🚀 `quickstart.sh`

---

## 정리 후 구조

```
timing/
├── README.md                    # 📘 완전한 통합 문서
├── requirements.txt             # 📦 의존성
├── run_full_analysis.py        # 🎯 메인 실행 스크립트
│
├── analyzers/                   # 📊 분석 모듈들
│   ├── __init__.py
│   ├── crypto_analyzer.py
│   ├── enhanced_analyzer.py
│   ├── temporal_analyzer.py
│   └── correlation_analyzer.py
│
├── scripts/                     # 🚀 실행 스크립트
│   ├── run_analysis.sh
│   └── quickstart.sh
│
├── tests/                       # 🧪 테스트
│   ├── test_modules.py
│   └── test_new_indicators.py
│
└── archive/                     # 📦 참고 자료
    ├── crypto_buy_planner.py
    ├── example_usage.py
    ├── result.json
    ├── ANALYSIS_COMPLETENESS.md
    ├── EXECUTION_GUIDE.md
    ├── INDICATOR_CHECKLIST.md
    ├── NEW_INDICATORS_GUIDE.md
    └── ChatGPT-암호화폐 매수 시기.md
```

**파일 수: 18개 → 4개 (루트)**
**폴더 수: 0개 → 4개 (깔끔한 구조)**

---

## 실행 방법 (정리 후)

### 기본 사용
```bash
python3 run_full_analysis.py --portfolio BTC ETH --budget 10000000
```

### 빠른 시작
```bash
bash scripts/quickstart.sh
```

### 테스트
```bash
python3 tests/test_new_indicators.py
```

---

## 장점

✅ **루트 디렉토리가 깔끔함** (4개 핵심 파일만)
✅ **목적별로 폴더 분리**
✅ **하나의 통합 README로 모든 정보 제공**
✅ **레거시 파일들은 archive에 안전하게 보관**
✅ **테스트와 스크립트 분리로 유지보수 쉬움**
