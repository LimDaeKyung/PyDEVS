# PyDEVS

Python으로 구현된 DEVS(Discrete Event System Specification) 시뮬레이션 프레임워크입니다.
Classic DEVS, Dynamic DEVS, Multi-Resolution DEVS(MRDEVS) 세 가지 형식을 지원합니다.

---

## 폴더 구조

```
PyDEVS/
├── main.py                   # 시뮬레이션 실행 진입점
├── modeling/                 # 사용자 정의 모델 작성 영역
│   ├── outmost.py            # 최상위 Coupled 모델
│   └── model/
│       ├── coupled.py        # Coupled 모델 템플릿
│       └── atomic/
│           └── atomic.py    # Atomic 모델 템플릿
└── SimulationEngine/         # 시뮬레이션 엔진 코어 (수정 금지)
    ├── SimulationEngine.py
    ├── CouplingGraph.py
    ├── ClassicDEVS/
    ├── DynamicDEVS/
    ├── MRDEVS/
    ├── Utility/
    └── Visualzer/
```

---

## 클래스 상속 구조

```
DEVSModel (공통 베이스)
├── DEVSAtomicModel        ← Atomic 모델 기반
│   └── MRDEVSAtomicModel  ← MRDEVS Atomic
└── DEVSCoupledModel       ← Coupled 모델 기반
    └── DynamicDEVSCoupledModel  ← 런타임 커플링 변경
        └── MRDEVSCoupledModel   ← Multi-Resolution Coupled
```

---

## 사용 방법

### 1. Atomic 모델 작성 (`modeling/model/atomic/` 폴더 안에 파일 추가)

`DEVSAtomicModel`을 상속받아 아래 4개 함수를 구현합니다.

```python
from SimulationEngine.ClassicDEVS.DEVSAtomicModel import DEVSAtomicModel

INF = float('inf')

class MyAtomic(DEVSAtomicModel):
    def __init__(self, ID):
        super().__init__(ID)
        self.addStateVariable('state', 'IDLE')  # 상태 변수 등록
        self.addInputPort('in')                 # 입력 포트 등록
        self.addOutputPort('out')               # 출력 포트 등록

    def funcExternalTransition(self, strPort, event):
        # 외부 이벤트(메시지) 수신 시 호출
        # strPort: 수신 포트 이름, event: 수신 메시지
        if strPort == 'in':
            self.setStateValue('state', 'ACTIVE')

    def funcOutput(self):
        # 내부 전이 직전에 호출 → 출력 메시지 발송
        self.addOutputEvent('out', 'hello')

    def funcInternalTransition(self):
        # 내부 전이 후 상태 갱신
        self.setStateValue('state', 'IDLE')

    def funcTimeAdvance(self):
        # 다음 내부 이벤트까지의 시간 반환
        # INF 반환 시 스스로 깨어나지 않음 (passive)
        state = self.getStateValue('state')
        if state == 'ACTIVE':
            return 10
        return INF
```

**주요 메서드**

| 메서드 | 설명 |
|--------|------|
| `addStateVariable(name, value)` | 상태 변수 등록 |
| `addInputPort(name)` | 입력 포트 등록 |
| `addOutputPort(name)` | 출력 포트 등록 |
| `getStateValue(name)` | 상태 값 읽기 |
| `setStateValue(name, value)` | 상태 값 쓰기 |
| `addOutputEvent(port, message)` | `funcOutput()` 안에서 메시지 발송 |
| `continueTimeAdvance()` | 외부 전이 후 TA를 리셋하지 않음 |

---

### 2. Coupled 모델 작성 (`modeling/model/` 폴더 안에 파일 추가)

여러 Atomic/Coupled 모델을 포함하고 커플링을 정의합니다.

```python
from SimulationEngine.ClassicDEVS.DEVSCoupledModel import DEVSCoupledModel
from modeling.model.atomic.atomic import MyAtomic

class MyCoupled(DEVSCoupledModel):
    def __init__(self, ID):
        super().__init__(ID)

        # 자식 모델 추가
        self.modelA = MyAtomic('ModelA')
        self.modelB = MyAtomic('ModelB')
        self.addModel(self.modelA)
        self.addModel(self.modelB)

        # 내부 커플링: ModelA.out → ModelB.in
        self.addInternalCoupling(self.modelA, 'out', self.modelB, 'in')

        # 외부 입력 커플링: 이 모델의 'input' 포트 → ModelA.in
        self.addInputPort('input')
        self.addExternalInputCoupling('input', self.modelA, 'in')

        # 외부 출력 커플링: ModelB.out → 이 모델의 'output' 포트
        self.addOutputPort('output')
        self.addExternalOutputCoupling(self.modelB, 'out', 'output')
```

**커플링 종류**

| 메서드 | 설명 |
|--------|------|
| `addInternalCoupling(srcModel, srcPort, tarModel, tarPort)` | 자식 모델 간 연결 |
| `addExternalInputCoupling(srcPort, tarModel, tarPort)` | 외부 입력 → 자식 모델 |
| `addExternalOutputCoupling(srcModel, srcPort, tarPort)` | 자식 모델 → 외부 출력 |

---

### 3. Outmost 모델 설정 (`modeling/outmost.py`)

최상위 Coupled 모델입니다. `Configurator`를 통해 설정값을 하위 모델에 전달할 수 있습니다.

```python
from SimulationEngine.ClassicDEVS.DEVSCoupledModel import DEVSCoupledModel
from modeling.model.coupled import MyCoupled

class Outmost(DEVSCoupledModel):
    def __init__(self, ID, objConfiguration):
        super().__init__(ID)
        self.objConfiguration = objConfiguration

        self.myCoupled = MyCoupled('MyCoupled')
        self.addModel(self.myCoupled)
```

---

### 4. 시뮬레이션 실행 (`main.py`)

```python
from SimulationEngine.SimulationEngine import SimulationEngine
from SimulationEngine.Utility.Configurator import Configurator
from modeling.outmost import Outmost

config = Configurator()
config.addConfiguration('param1', 100)  # 설정값 추가

outmost = Outmost('Outmost', config)

engine = SimulationEngine()
engine.setOutmostModel(outmost)
engine.run(
    maxTime=1000,        # 최대 시뮬레이션 시간
    ta=-1,               # 강제 시간 스텝 (-1: 자동)
    visualizer=False,    # Matplotlib 시각화 여부
    logFileName='log.txt',
    logGeneral=False,
    logActivateState=False,
    logActivateMessage=False,
    logActivateTA=False,
    logStructure=False,
)
```

---

## 고급 기능

### Dynamic DEVS (런타임 커플링 변경)

`DynamicDEVSCoupledModel`을 상속받으면 실행 중 커플링을 추가/삭제할 수 있습니다.

```python
from SimulationEngine.DynamicDEVS.DynamicDEVSCoupledModel import DynamicDEVSCoupledModel

class MyDynamic(DynamicDEVSCoupledModel):
    def funcStateTransition(self, strPort, event):
        # 이벤트 발생 시 커플링 구조 변경
        self.removeInternalCoupling(self.modelA, 'out', self.modelB, 'in')
        self.addInternalCoupling(self.modelA, 'out', self.modelC, 'in')
```

### MRDEVS (Multi-Resolution DEVS)

해상도(resolution) 상태에 따라 활성화/비활성화되는 모델과 커플링을 정의합니다.

```python
from SimulationEngine.MRDEVS.MRDEVSCoupledModel import MRDEVSCoupledModel

class MyMR(MRDEVSCoupledModel):
    def __init__(self, ID):
        super().__init__(ID)
        # ...모델 추가...

        # 해상도 상태 'HIGH': modelA 활성, modelB 비활성
        self.addResolutionStructureInfo(
            'HIGH',
            activatedModels=[self.modelA],
            deactivatedModels=[self.modelB],
            couplingsToAdd=[],
            couplingsToRemove=[]
        )
        self.setResolutionState('HIGH')  # 초기 상태 설정
```

---

## Logger 설정

`engine.run()` 호출 시 로그 항목을 선택적으로 활성화합니다.

| 파라미터 | 설명 |
|----------|------|
| `logFileName` | 로그 파일명 (`-1`이면 콘솔 출력) |
| `logGeneral` | 시뮬레이션 타임 스텝 로그 |
| `logActivateState` | 상태 변화 로그 |
| `logActivateMessage` | 메시지 전달 로그 |
| `logActivateTA` | Time Advance 쿼리 로그 |
| `logStructure` | 커플링 구조 로그 |

---

## 의존성

```
numpy
matplotlib
scipy
```
