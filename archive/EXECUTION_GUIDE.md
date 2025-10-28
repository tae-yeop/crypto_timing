# 🚀 실행 가이드 (Quick Start)

## 📋 현재 상황

✅ **기본 분석기**: `crypto_analyzer.py` (기술적 분석 + 파생상품)
✅ **추가 모듈 3개**: 
- `enhanced_analyzer.py` (Fear & Greed, BTC Dominance)
- `temporal_analyzer.py` (반감기, 계절성, 요일 패턴)
- `correlation_analyzer.py` (BTC-알트 상관, 상대강도)
✅ **통합 분석기**: `run_full_analysis.py` (모든 분석 통합)

---

## 🎯 어떤 코드를 실행할까?

### ✅ **추천 실행 순서**

#### 1단계: 모듈 테스트 (2분) ⭐⭐⭐⭐⭐
```bash
cd /home/tyk/fin_agents/timing
python3 test_modules.py
```

**무엇을 확인하나요?**
- Fear & Greed Index (현재 시장 심리)
- BTC Dominance (알트코인 강도)
- 반감기 사이클 (2025년 10월 = 18개월 차!)
- 상관관계 분석

**예상 결과:**
```
1️⃣  Fear & Greed Index...
   ✅ Value: 68 (Greed)
   📊 Signal: CAUTION
   
2️⃣  Bitcoin Dominance...
   ✅ BTC Dominance: 48.5%
   📊 BTC: Moderate dominance
   
3️⃣  Halving Cycle...
   ✅ BTC Halving cycle: Month 18 (late stage, caution)
   📊 Score adjustment: -5
```

---

#### 2단계: 기본 분석 vs 강화 분석 비교 (5분) ⭐⭐⭐⭐⭐

**A. 기본 분석 (기술적 지표만)**
```bash
python3 crypto_analyzer.py --ticker BTC --budget 5000000 --risk moderate
```

**B. 강화 분석 (기술 + 거시 + 시간 + 상관)**
```bash
python3 run_full_analysis.py --ticker BTC --budget 5000000 --risk moderate
```

**차이점:**
- 기본: 47점 (기술적 분석만)
- 강화: 80점 (모든 요소 고려)
- **신뢰도 차이 최대 30-40점!**

---

#### 3단계: 포트폴리오 분석 (10분) ⭐⭐⭐⭐

**강화 분석으로 4개 코인 동시 분석**
```bash
python3 run_full_analysis.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk moderate
```

**결과:**
- 각 코인별 완전한 분석
- Fear & Greed 반영
- 반감기 사이클 (BTC만)
- BTC-알트 상관관계 (ETH, SOL, XRP)
- 자동 비중 배분

---

### 🎮 **인터랙티브 메뉴 사용 (추천!)**

```bash
./run_analysis.sh
```

메뉴에서 선택:
- `0`: 모듈 테스트
- `1-3`: 기본 분석
- `4-6`: 강화 분석 ⭐
- `7-8`: 커스텀 입력

---

## 📊 실행 결과 예시

### 강화 분석 출력 구조:

```
======================================================================
  BTC Analysis Report
======================================================================

📊 MARKET OVERVIEW
  Current Price:     $121,477
  24h Change:        +1.2%
  Trend:             UPTREND

📈 TECHNICAL INDICATORS
  RSI (14):          58.3
  MACD:              Bullish
  ...

🟡 TRADING SIGNAL
  Action:            CAUTION
  Confidence:        62%  ← 기본 분석 점수
  
======================================================================
  ENHANCED ANALYSIS SUMMARY
======================================================================

📊 MACRO & SENTIMENT
  Fear & Greed: 68 (Greed)
    Signal: CAUTION

📅 TEMPORAL PATTERNS
  ✓ BTC Halving cycle: Month 18 (late stage, caution)  ← 중요!
  ~ Thu: Historically neutral day
  ✓ Seasonality: October historically strong
  
🎯 CONFIDENCE ADJUSTMENT
  Original: 62% (CAUTION)
  Adjustment: -8 points  ← Fear & Greed + 반감기
  Final: 54% (WAIT)      ← 액션 변경!
  
  ⚠️  ACTION CHANGED: CAUTION → WAIT  ← 추가 분석으로 판단 변경!
```

---

## 💡 핵심 인사이트

### 🚨 **2025년 10월 특별 상황**

```python
# 반감기 사이클: 18개월 차
2024년 4월 반감기 → 2025년 10월 = 18개월

역사적 패턴:
- 6-12개월: 강세장 초입 ✅
- 12-18개월: 강세장 정점 ⚠️  ← 현재!
- 18-24개월: 천장 형성/조정 🚨
- 24개월+: 약세장 진입 ❌

→ 지금은 신중한 매수 필요!
→ DCA 비중 높이고, 익절 준비
```

---

## 🔥 빠른 실행 명령어 모음

### 모듈 테스트
```bash
python3 test_modules.py
```

### BTC 완전 분석
```bash
python3 run_full_analysis.py --ticker BTC --budget 5000000 --risk moderate
```

### ETH 완전 분석
```bash
python3 run_full_analysis.py --ticker ETH --budget 5000000 --risk moderate
```

### 포트폴리오 완전 분석
```bash
python3 run_full_analysis.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk moderate
```

### 보수적 BTC 분석
```bash
python3 run_full_analysis.py --ticker BTC --budget 5000000 --risk conservative
```

### 공격적 포트폴리오
```bash
python3 run_full_analysis.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk aggressive
```

### 결과 JSON 저장
```bash
python3 run_full_analysis.py --ticker BTC --budget 5000000 --output btc_analysis.json
```

---

## ⚙️ 고급 옵션

### 다른 거래소 사용
```bash
python3 run_full_analysis.py --ticker BTC --budget 5000000 --exchange coinbase
```

### 원화 예산으로 입력 (환율 1400)
```bash
python3 run_full_analysis.py --ticker BTC --budget 5000000 --currency KRW --usdkrw 1400
```

---

## 🎯 추천 실행 순서 (최종)

```bash
# 1️⃣  모듈 테스트 (필수!)
python3 test_modules.py

# 2️⃣  BTC 단독 분석
python3 run_full_analysis.py --ticker BTC --budget 5000000 --risk moderate

# 3️⃣  포트폴리오 분석
python3 run_full_analysis.py --portfolio BTC ETH SOL XRP --budget 10000000 --risk moderate

# 4️⃣  관심 코인 추가 분석
python3 run_full_analysis.py --ticker SOL --budget 3000000 --risk moderate
```

---

## 📌 주의사항

### ⚠️ **API 제한**
- Fear & Greed Index: 무료, 제한 없음
- BTC Dominance: 무료, 제한 없음
- Binance 시장 데이터: 무료, Rate Limit 있음

### 🔒 **안전 장치**
- OI 데이터 없으면 BUY 신호 안 나옴
- 펀딩비 과열 시 점수 감점
- 반감기 18개월+ 시 자동 경고

---

## 🆘 문제 해결

### 오류: "Import Error"
```bash
pip install requests ccxt pandas ta numpy
```

### 오류: "Failed to fetch Fear & Greed"
→ 인터넷 연결 확인, API 일시 장애 가능 (분석은 계속 진행)

### 오류: "git fatal"
→ Git 경고일 뿐, 분석에는 영향 없음

---

## 📈 다음 단계

1. ✅ **지금**: `python3 test_modules.py` 실행
2. ✅ **5분 후**: `python3 run_full_analysis.py --ticker BTC --budget 5000000`
3. ✅ **10분 후**: 포트폴리오 분석
4. 📊 **결과 저장**: `--output result.json`
5. 🔄 **정기 실행**: 매일 또는 매주 분석 반복

---

**🎯 지금 바로 실행하세요!**

```bash
cd /home/tyk/fin_agents/timing
python3 test_modules.py
```
